---
title: Node.js Event Loop Explained - Phases, Microtasks, process.nextTick, libuv, the Thread Pool and Keeping the Loop Fast
date: 2026-12-28
summary: An in-depth guide to the Node.js event loop, covering libuv and its phases, timers, setImmediate, process.nextTick and the microtask queue, the thread pool, CommonJS vs ESM ordering, blocking and starvation, measuring loop delay, worker threads and the pitfalls that slow production services, with every example tested on Node 20 and Node 26.
tag: javascript, nodejs, event-loop, libuv, concurrency
draft: false
related: next-tick-queue-vs-micro-task-queue-in-node-js,java-virtual-threads-internals,completable-future-in-java,next-tick-in-vue-js,message-queues-a-field-guide-to-the-options-out-there
---

## Introduction

A Node.js API server can hold tens of thousands of open connections and serve thousands of requests per second while running all of your JavaScript on **one thread**. Then one day somebody adds a `JSON.parse` of a 40 MB payload, or a `crypto.pbkdf2Sync` in the login route, or a regular expression with a nested quantifier, and latency for *every* user jumps from 5 ms to 900 ms. Health checks time out, the load balancer marks the instance unhealthy, and the pod restarts.

Both the good behaviour and the bad one come from the same mechanism: the **event loop**. It is the reason Node can do a lot of I/O with very few threads, and the reason a single slow function hurts everybody. Most Node developers know it exists. Fewer can say which phase a `setImmediate` callback runs in, why `process.nextTick` can freeze a server while `setImmediate` can't, why `fs.readFile` uses threads but `socket.write` doesn't, or why the same five lines print in a different order in an `.mjs` file.

This article covers:

- Why Node uses an event loop at all, and how it compares to thread-per-request servers.
- The parts: V8, libuv, the operating system's readiness APIs and the thread pool.
- What the loop actually does in each iteration, phase by phase, including the libuv 1.45 change to when timers run.
- Timers in depth: the 1 ms floor, how Node stores them, `ref`/`unref`, and `timers/promises`.
- `process.nextTick`, promises and `queueMicrotask`: when each queue is drained and in what order.
- The classic ordering puzzles, worked through, and the CommonJS vs ES module difference.
- The libuv thread pool: what uses it, what doesn't, and how to size it.
- Blocking the loop and starving it, and what to do instead: async APIs, partitioning, worker threads.
- Measuring loop health with `monitorEventLoopDelay` and `eventLoopUtilization`.
- How the Node loop differs from the browser's, process lifetime and graceful shutdown.
- Misconceptions, pitfalls with fixes, and a cheat sheet.

Every complete program below was run on **Node.js 20.14.0** (libuv 1.48.0) and **Node.js 26.15.1** (libuv 1.52.1) on macOS. Outputs shown are what those runs printed. Where an order isn't guaranteed, the text says so. All the examples need at least Node 18 (one uses the global `fetch`).

## Why Node.js Uses an Event Loop

### The problem: waiting

A typical web request spends very little time computing and a lot of time waiting: for the database, for another HTTP service, for the disk. A request that takes 50 ms end to end might use 1 ms of CPU.

The traditional answer, used by classic Java servlet containers, Apache's prefork model and most early web servers, is **one thread per request**. The thread calls the database, the call blocks, the operating system parks the thread and runs another one. The code is simple and sequential. The cost is the thread: each one needs a stack (typically 512 KB to 1 MB reserved for a platform thread on the JVM), a kernel scheduling entity and context switches. Ten thousand concurrent slow connections means ten thousand threads, which is where the "C10k problem" of the late 1990s came from.

### The alternative: don't wait, get told

Operating systems offer another way to do network I/O. Instead of blocking on `read()` for one socket, a program can register many sockets with the kernel and ask, "wake me when any of these is readable or writable":

| OS | Readiness API |
|---|---|
| Linux | `epoll` |
| macOS, FreeBSD | `kqueue` |
| Windows | I/O completion ports (IOCP) |
| SunOS / illumos | event ports |

A single thread can then serve thousands of connections: sleep until the kernel reports activity, handle each ready socket quickly, go back to sleep. This is the **reactor pattern**, used by nginx, Redis, Netty and many others.

Node.js, released in 2009, put JavaScript on top of this model. JavaScript was a good fit because it already had no threads, first-class functions for callbacks, and an ecosystem with no blocking I/O libraries to unlearn. The price is a rule you can't escape: **while your JavaScript runs, nothing else in that thread does**. The event loop only gets to look for new work when your code returns.

### How this compares with other models

| Model | Example | Concurrency unit | Cost of a waiting request | What hurts |
|---|---|---|---|---|
| Thread per request | Servlet containers, Spring MVC | OS thread | A whole thread and its stack | Too many threads, context switching |
| Event loop | Node.js, nginx, Netty | Callback / promise continuation | A small object on the heap | Any CPU-heavy or blocking code in the loop thread |
| Virtual threads / green threads | Java 21+, Go | Lightweight thread multiplexed onto a few OS threads | A small growable stack | Pinning, blocking native calls |

Java's virtual threads reach the same goal from the other direction: they keep the sequential blocking style and make the thread cheap. If you want to compare the two in depth, the internals are in *[How Java Virtual Threads Work](/blog/java-virtual-threads-internals)*.

## The Moving Parts

"Node is single-threaded" is half true. A running Node process has one thread executing your JavaScript, plus several others you don't see.

```text
┌──────────────────────────────── Node.js process ────────────────────────────────┐
│                                                                                 │
│  Main thread                                                                    │
│  ┌───────────────────────────────┐   ┌───────────────────────────────────────┐  │
│  │ V8                            │   │ Node.js core (lib/*.js + C++)         │  │
│  │  - call stack, heap           │   │  - fs, net, http, crypto, timers ...  │  │
│  │  - microtask queue (promises) │   │  - nextTick queue                     │  │
│  └───────────────────────────────┘   └───────────────────────────────────────┘  │
│                    │                                │                           │
│                    └──────────────┬─────────────────┘                           │
│                                   ▼                                             │
│  ┌───────────────────────────── libuv ───────────────────────────────────────┐  │
│  │  event loop: timers, I/O watchers, immediates (check), close handles      │  │
│  │  epoll / kqueue / IOCP  ◄── sockets, pipes, signals, child processes      │  │
│  └───────────────────────────────────────────────────────────────────────────┘  │
│                                   │ work requests                               │
│                                   ▼                                             │
│  libuv thread pool (default 4 threads): fs, dns.lookup, crypto, zlib            │
│                                                                                 │
│  V8 background threads: garbage collection, JIT compilation                     │
│  Worker threads (if you create them): each with its own V8 isolate and loop     │
└─────────────────────────────────────────────────────────────────────────────────┘
```

**V8** is the JavaScript engine. It owns the call stack, the heap and the **microtask queue**, where promise reactions (`.then`, `await` continuations) and `queueMicrotask` callbacks wait. V8 doesn't know anything about files, sockets or timers.

**libuv** is a C library written for Node and now used by other projects too. It provides the event loop itself, a cross-platform wrapper over `epoll`/`kqueue`/IOCP, timers, signal handling, child processes and a **thread pool** for work that the OS can't do asynchronously.

**Node.js core** is the glue: JavaScript modules such as `fs`, `net` and `http` that call into C++ bindings, which in turn call libuv. Node also keeps its own **nextTick queue** in JavaScript, separate from V8's microtask queue.

Two libuv terms appear everywhere:

- A **handle** is a long-lived object that can produce events repeatedly: a TCP server, a socket, a timer, a signal watcher, the check handle behind `setImmediate`.
- A **request** is a short-lived operation that completes once: a file read, a DNS lookup, a write to a socket.

The loop keeps running as long as there are **active, referenced handles or pending requests**. When there are none, `uv_run` returns, and Node, after emitting `beforeExit`, exits. That is why a script with an open server never exits and a script with only `console.log` finishes at once.

### Network I/O versus file I/O

The two kinds of I/O take different paths, and the difference explains a lot of Node's behaviour.

**Network sockets** are watched by the kernel. When you call `server.listen()`, libuv registers the listening socket with `epoll`/`kqueue`. When a client connects or sends data, the kernel marks the descriptor ready, the loop wakes up in its poll phase, libuv reads the data without blocking, and Node runs your `'data'` or `'request'` callback. No extra thread is involved, no matter how many sockets are open.

**Files** are different. Regular files are always "ready" as far as `epoll` is concerned, so readiness notification is useless for them, and portable asynchronous file APIs are either missing or unreliable across platforms. So libuv runs file operations as ordinary blocking calls **on its thread pool**. When the call finishes, the worker thread wakes the loop through an internal async handle, and the callback runs on the main thread in the poll phase.

```text
fs.readFile('orders.csv', cb)
  main thread: queue a work request ──► thread pool: open(), fstat(), read() ... (blocking)
  main thread: keeps running the loop       │
  poll phase: woken by the pool  ◄──────────┘
  main thread: cb(err, data) runs
```

libuv 1.45 added `io_uring` support for some file operations on recent Linux kernels. After kernel bugs and a 2024 privilege issue in Node (CVE-2024-22017, where `setuid()` didn't drop privileges held by an existing `io_uring` instance), libuv made it opt-in through the `UV_USE_IO_URING` environment variable. For practical purposes, assume file I/O in Node goes through the thread pool on every platform.

## One Iteration of the Loop

The Node.js documentation describes the loop as six phases. Each phase has a queue of callbacks. When the loop enters a phase, it runs that phase's callbacks until the queue is empty or a limit is reached, then moves on.

```text
              ┌───────────────────────────┐
  start ────► │ timers (once, before loop)│
              └─────────────┬─────────────┘
                            ▼
           ┌───────────────────────────────────┐
     ┌───► │ pending callbacks                 │  I/O callbacks deferred from the last iteration
     │     └────────────────┬──────────────────┘
     │     ┌────────────────┴──────────────────┐
     │     │ idle, prepare                     │  internal use only
     │     └────────────────┬──────────────────┘
     │     ┌────────────────┴──────────────────┐     ┌──────────────────────┐
     │     │ poll                              │ ◄───┤ sockets, pipes,      │
     │     │ wait for I/O, run its callbacks   │     │ thread pool results  │
     │     └────────────────┬──────────────────┘     └──────────────────────┘
     │     ┌────────────────┴──────────────────┐
     │     │ check                             │  setImmediate callbacks
     │     └────────────────┬──────────────────┘
     │     ┌────────────────┴──────────────────┐
     │     │ close callbacks                   │  'close' after socket.destroy() etc.
     │     └────────────────┬──────────────────┘
     │     ┌────────────────┴──────────────────┐
     └──── │ timers                            │  expired setTimeout / setInterval
           └───────────────────────────────────┘
       Between every single callback above: drain nextTick queue, then microtasks
```

Older diagrams, including the one in the Node docs, put **timers** at the top of the cycle. Since libuv 1.45.0 (first shipped in Node 20), timers run once *after* the poll phase in each iteration, plus once before the loop starts for backwards compatibility. Earlier versions ran them both before and after poll. Because the loop is a cycle, "timers first" and "timers last" describe the same order once the loop is running. The difference shows up only around startup and in a few edge cases with `setImmediate`.

In simplified C, libuv's `uv_run` in default mode looks like this:

```c
int uv_run(uv_loop_t* loop, uv_run_mode mode) {
  int alive = uv__loop_alive(loop);         /* any active handles or requests? */

  if (alive) {                              /* kept for backwards compatibility */
    uv__update_time(loop);
    uv__run_timers(loop);
  }

  while (alive && !loop->stop_flag) {
    uv__run_pending(loop);                  /* pending callbacks */
    uv__run_idle(loop);                     /* idle handles      */
    uv__run_prepare(loop);                  /* prepare handles   */

    int timeout = uv__backend_timeout(loop); /* how long poll may block */
    uv__io_poll(loop, timeout);             /* poll: epoll_wait / kevent / GetQueuedCompletionStatus */

    uv__run_check(loop);                    /* check: setImmediate */
    uv__run_closing_handles(loop);          /* close callbacks */

    uv__update_time(loop);
    uv__run_timers(loop);                   /* timers */

    alive = uv__loop_alive(loop);
  }
  return alive;
}
```

Node calls `uv_run`, and when it returns, emits `process.on('beforeExit')`. If a `beforeExit` listener schedules more work, the loop starts again. Otherwise Node emits `'exit'` and the process ends.

### The loop's clock

libuv caches the current time at the start of each iteration (`uv__update_time`) and compares timers against that cached value rather than reading the clock for every timer. That's cheap, and it's one reason timers can fire "late": if a callback runs for 30 ms, timers due during those 30 ms are only noticed when the loop next updates its time.

### Timers phase

This phase runs `setTimeout` and `setInterval` callbacks whose threshold has passed. A timer's delay is a **minimum**, not a schedule: the callback runs as soon as the loop gets to the timers phase after the delay has elapsed. If the loop is busy in a 200 ms callback, a 10 ms timer fires after 200 ms.

### Pending callbacks phase

A few I/O callbacks are deferred to the next iteration instead of running in the poll phase. The Node docs give the example of some TCP errors: on some Unix systems, when a connection attempt fails with `ECONNREFUSED`, the error callback is queued here. You rarely need to think about this phase.

### Idle and prepare phases

These are used internally. Node uses an idle handle to keep the poll phase from blocking while `setImmediate` callbacks are waiting, and prepare/check handles for bookkeeping such as loop metrics.

### Poll phase

This is where the loop spends most of its life, and where most of your callbacks run. The poll phase does two things:

1. Works out how long it may block. If there are pending immediates, pending closes, or the loop is stopping, the timeout is 0. Otherwise it's the time until the nearest timer expires, or infinite if there are no timers.
2. Calls `epoll_wait` (or the platform equivalent) with that timeout, then runs the callbacks for every I/O event that came back: new connections, incoming data, completed writes, results from the thread pool.

An idle HTTP server with no timers is sitting in `epoll_wait` with an infinite timeout, using no CPU. A server with a 5-second keep-alive timer is sitting in `epoll_wait` with a timeout of up to 5 seconds.

### Check phase

`setImmediate` callbacks run here, right after poll. The point of `setImmediate` is exactly this: "run this after the I/O callbacks of the current iteration, without waiting for a timer". Immediates that are scheduled while the check phase is running are not run in the same phase; they wait for the next iteration. That's what makes recursive `setImmediate` safe, as you'll see in the starvation section.

```js
setImmediate(() => {
  console.log('immediate 1');
  setImmediate(() => console.log('immediate 3 (queued during check, runs next iteration)'));
});
setImmediate(() => console.log('immediate 2'));

// immediate 1
// immediate 2
// immediate 3 (queued during check, runs next iteration)
```

### Close callbacks phase

When a handle is closed abruptly, for example with `socket.destroy()`, its `'close'` event is emitted in this phase. Handles closed in other ways may emit `'close'` through `process.nextTick` instead.

```js
const net = require('node:net');

const server = net.createServer((socket) => socket.end());
server.listen(0, () => {
  const client = net.connect(server.address().port, () => {
    client.destroy(); // abrupt close: the handle is closed in the close-callbacks phase
    setImmediate(() => console.log('setImmediate (check phase)'));
    process.nextTick(() => console.log('nextTick'));
  });
  client.on('close', () => {
    console.log("client 'close' event");
    server.close();
  });
});

// nextTick
// setImmediate (check phase)
// client 'close' event
```

The check phase comes just before close callbacks, so the immediate wins.

## Timers in Depth

### The 1 ms floor and the 32-bit ceiling

Node's `setTimeout(fn, delay)` treats any delay below 1, or above 2,147,483,647 ms (2^31 − 1, about 24.8 days), as **1 ms**. The upper case also prints a `TimeoutOverflowWarning`. That makes a "monthly" timer fire almost immediately:

```js
const t0 = performance.now();
setTimeout(() => console.log('0 ms timer really waited', (performance.now() - t0).toFixed(2), 'ms'), 0);
setTimeout(
  () => console.log('"one month" timer fired after', (performance.now() - t0).toFixed(2), 'ms'),
  30 * 24 * 60 * 60 * 1000,
);

// (node) TimeoutOverflowWarning: 2592000000 does not fit into a 32-bit signed integer.
// Timeout duration was set to 1.
// 0 ms timer really waited 1.05 ms
// "one month" timer fired after 1.09 ms
```

The exact milliseconds vary from run to run (on Node 20 the same program printed about 3.9 ms). For anything scheduled days ahead, use a job scheduler or a database-backed queue, not an in-process timer: the process will be restarted before then anyway.

### How Node stores timers

Node doesn't create one libuv timer per `setTimeout`. It keeps all JavaScript timers in its own structure (`lib/internal/timers.js`):

- Timers with the **same duration** go into one linked list, in insertion order. Ten thousand requests that each set a 30-second timeout share one list, and appending to it is O(1).
- The lists sit in a **binary heap** ordered by their next expiry time.
- A **single** libuv timer handle is armed for the earliest expiry in the heap.

When that libuv timer fires, Node walks the due lists and runs every expired callback, draining the nextTick and microtask queues after each one. This design is why creating and clearing large numbers of timeouts, which every HTTP server does for its sockets, stays cheap.

### Timer objects, `ref` and `unref`

In Node, `setTimeout` returns a `Timeout` object, not a number as in browsers:

```js
const handle = setTimeout(() => {}, 1000);
console.log(typeof handle, handle.constructor.name);  // object Timeout
console.log(process.getActiveResourcesInfo());        // includes 'Timeout' (stdout can add 'TTYWrap' or 'PipeWrap')
handle.unref();
console.log('hasRef after unref:', handle.hasRef());  // hasRef after unref: false
```

An **unref'd** timer still fires if the loop is alive for other reasons, but doesn't by itself keep the process running. This is the right tool for background work such as metrics flushing or cache cleanup, which should never be the reason a CLI tool or a test run hangs. `ref()` reverses it. Servers, sockets and child processes have the same `ref`/`unref` methods.

`Timeout` also implements `Symbol.toPrimitive`, so `+handle` gives a numeric id you can pass to `clearTimeout` later, which is handy when you have to store it in a plain data structure.

### `setInterval` drift and overlap

`setInterval(fn, 1000)` doesn't promise a call every 1000 ms. It re-arms the timer after each run, so a slow loop delays it, and it never "catches up" with missed runs. And if `fn` starts asynchronous work that takes longer than the interval, runs overlap: the second report generation starts while the first is still waiting on the database.

For async work, a loop that waits for each run to finish before scheduling the next is almost always what you want. `timers/promises` (stable since Node 16) gives you promise-based timers and an async iterator for intervals, both cancellable with an `AbortSignal`:

```js
const { setTimeout: sleep, setInterval: every } = require('node:timers/promises');

async function pollJobStatus(signal) {
  let attempt = 0;
  for await (const _ of every(50, undefined, { signal })) {
    attempt++;
    console.log(`checking export job, attempt ${attempt}`);
    if (attempt === 3) return 'done';
  }
}

(async () => {
  const value = await sleep(20, 'warmed up');
  console.log(value);

  console.log(await pollJobStatus(AbortSignal.timeout(1000)));

  try {
    await pollJobStatus(AbortSignal.timeout(75));
  } catch (err) {
    console.log('second poll aborted:', err.name);
  }
})();

// warmed up
// checking export job, attempt 1
// checking export job, attempt 2
// checking export job, attempt 3
// done
// checking export job, attempt 1
// second poll aborted: AbortError
```

Ticks of the async iterator don't pile up while the loop body is awaiting; the body runs at most once at a time.

## process.nextTick, Promises and the Microtask Queues

The six phases are libuv's. On top of them, Node runs two queues that **are not phases** and that run far more often than any phase:

| Queue | Filled by | Owned by |
|---|---|---|
| nextTick queue | `process.nextTick(fn)` | Node.js (JavaScript) |
| Microtask queue | Promise reactions (`.then`, `.catch`, `.finally`, `await` continuations), `queueMicrotask(fn)` | V8 |

### When they are drained

Every time a callback that Node called from C++ finishes and the JavaScript stack is empty again, Node drains both queues before returning to libuv. The core of that logic, in `lib/internal/process/task_queues.js`, looks like this:

```js
function processTicksAndRejections() {
  let tock;
  do {
    while ((tock = queue.shift()) !== null) {
      // ... run tock.callback(...tock.args)
    }
    runMicrotasks();          // drain V8's microtask queue completely
  } while (!queue.isEmpty() || processPromiseRejections());
  // ...
}
```

So the rules are:

1. **Run the whole nextTick queue**, including ticks added while it runs.
2. **Run the whole microtask queue**, including microtasks added while it runs.
3. If step 2 added nextTicks, go back to step 1. Report unhandled promise rejections when both queues are empty.
4. Only then return to the event loop.

"After every callback" matters. Since **Node 11**, this happens between *individual* `setTimeout` and `setImmediate` callbacks, the same way browsers behave. Before Node 11, Node drained the queues only between phases, so two timers due together both ran before either one's promises. Today:

```js
// Two timers that are due at the same time
setTimeout(() => {
  console.log('timer A');
  Promise.resolve().then(() => console.log('  promise from A'));
  process.nextTick(() => console.log('  nextTick from A'));
}, 0);
setTimeout(() => {
  console.log('timer B');
  Promise.resolve().then(() => console.log('  promise from B'));
}, 0);

// timer A
//   nextTick from A
//   promise from A
// timer B
//   promise from B
```

### Why nextTick usually goes first, and when it doesn't

Because the drain loop starts with the nextTick queue, a tick scheduled from ordinary callback code runs before a promise scheduled at the same time. But if you are *already inside* the microtask drain, for example in a `.then` callback or after an `await`, a new tick has to wait until the whole microtask queue is empty:

```js
Promise.resolve().then(() => {
  process.nextTick(() => console.log('nextTick queued from a promise'));
  Promise.resolve().then(() => console.log('promise queued from a promise'));
});

// promise queued from a promise
// nextTick queued from a promise
```

In modern code most logic runs after some `await`, which means it runs inside the microtask drain, and "nextTick first" is often not what you'll see. The short comparison of the two queues is in *[Next Task Queue vs Micro Task Queue in Node.js](/blog/next-tick-queue-vs-micro-task-queue-in-node-js)*.

### What `await` really schedules

An `async` function runs **synchronously** until its first `await`. The rest of the function is a promise reaction, a microtask. Each `await` costs at least one trip through the microtask queue, even `await null`. An async function is not a background thread: if the code before its first `await` loops for a second, the caller is blocked for a second.

### What `process.nextTick` is for

The Node docs say plainly that `process.nextTick` fires "more immediately" than `setImmediate`, and that the names would be swapped if they could be. The legitimate uses are narrow:

- **Emit an event after the constructor returns**, so the caller has time to attach a listener:

  ```js
  const { EventEmitter } = require('node:events');

  class PaymentGatewayClient extends EventEmitter {
    constructor() {
      super();
      // Emitting here directly would fire before the caller could attach a listener.
      process.nextTick(() => this.emit('ready'));
    }
  }

  const gateway = new PaymentGatewayClient();
  gateway.on('ready', () => console.log('gateway ready'));
  console.log('listener attached');

  // listener attached
  // gateway ready
  ```

- **Keep an API consistently asynchronous.** A function that calls its callback synchronously on a cache hit and asynchronously on a miss (a "Zalgo" API) produces ordering bugs in its callers. Deferring the cache-hit path with `process.nextTick` (or `queueMicrotask`) makes both paths behave the same.
- **Library internals**, such as streams, that need to run cleanup before any I/O is processed.

For application code, prefer `queueMicrotask` when you need "after the current code, before I/O", and `setImmediate` when you need "after pending I/O".

### EventEmitter is synchronous

A common surprise: `emit` calls every listener synchronously, in registration order, before it returns. Events in Node are a calling convention, not a queue.

```js
const { EventEmitter } = require('node:events');
const orders = new EventEmitter();
orders.on('placed', (id) => console.log(`listener handles order ${id}`));
console.log('before emit');
orders.emit('placed', 1001);
console.log('after emit');

// before emit
// listener handles order 1001
// after emit
```

A slow `'placed'` listener blocks the code that called `emit`, and through it the event loop.

## Ordering Puzzles, Worked Through

### setTimeout(0) vs setImmediate in the main module

```js
setTimeout(() => console.log('timeout'), 0);
setImmediate(() => console.log('immediate'));
```

The order is **not deterministic**. Running this 20 times printed `immediate` first 17 times on Node 20 and 19 times on Node 26; the rest printed `timeout` first. Here's why: the 0 becomes 1 ms. When the loop starts, libuv runs timers once. If at least 1 ms has passed since the timer was created, which depends on how long process startup took and on the machine's load, the timeout fires first. If not, the loop goes to poll (with a timeout of 0, because an immediate is waiting), then check, and the immediate fires first.

### Inside an I/O callback the order is fixed

Inside an I/O callback you are in the poll phase. Check comes next, timers come later, so the immediate always wins. This puzzle combines all the queues:

```js
const fs = require('node:fs');

async function chargePayment(orderId) {
  console.log(`2. charging ${orderId}`);
  await null;
  console.log(`5. charge for ${orderId} resumed after await`);
}

fs.readFile(__filename, () => {
  console.log('1. readFile callback (poll phase)');

  setTimeout(() => console.log('8. setTimeout (timers phase, next iteration)'), 0);
  setImmediate(() => {
    console.log('7. setImmediate (check phase, same iteration)');
    process.nextTick(() => console.log('7a. nextTick queued inside setImmediate'));
  });

  chargePayment('order-1001');
  Promise.resolve().then(() => console.log('6. promise.then'));
  process.nextTick(() => console.log('4. process.nextTick'));

  console.log('3. end of readFile callback');
});

// 1. readFile callback (poll phase)
// 2. charging order-1001
// 3. end of readFile callback
// 4. process.nextTick
// 5. charge for order-1001 resumed after await
// 6. promise.then
// 7. setImmediate (check phase, same iteration)
// 7a. nextTick queued inside setImmediate
// 8. setTimeout (timers phase, next iteration)
```

Step by step:

- **1–3**: synchronous code, including the part of `chargePayment` before its `await`.
- **4**: the callback returned; Node drains the nextTick queue first.
- **5, 6**: then the microtask queue in FIFO order. The `await` continuation was queued before the `.then`, so it runs first.
- **7**: poll is done; check runs the immediate.
- **7a**: after that callback, the queues are drained again, before anything else in the loop.
- **8**: close callbacks (none), then timers.

### A top-level mix

At the top level of a CommonJS script, synchronous code runs first, then the queues are drained, then the loop starts:

```js
console.log('1: script start');
setTimeout(() => console.log('timeout'), 0);
Promise.resolve().then(() => console.log('promise'));
queueMicrotask(() => console.log('microtask'));
process.nextTick(() => console.log('nextTick'));
console.log('2: script end');

// 1: script start
// 2: script end
// nextTick
// promise
// microtask
// timeout
```

## CommonJS vs ES Modules

Put these three lines in a `.js` (CommonJS) file and in a `.mjs` file:

```js
Promise.resolve().then(() => console.log('promise'));
process.nextTick(() => console.log('nextTick'));
console.log('sync');
```

| File | Node 20.14 | Node 22.24 | Node 24.24 | Node 26.15 |
|---|---|---|---|---|
| `orders.cjs` / `.js` (CommonJS) | sync, nextTick, promise | sync, nextTick, promise | sync, nextTick, promise | sync, nextTick, promise |
| `orders.mjs` (ES module) | sync, **promise, nextTick** | sync, **promise, nextTick** | sync, **promise, nextTick** | sync, nextTick, promise |
| `.mjs` with a top-level `await` before these lines | sync, promise, nextTick | sync, promise, nextTick | sync, promise, nextTick | sync, promise, nextTick |

In CommonJS, the module body runs as a plain synchronous call, so the usual "nextTick first" rule applies. Up to Node 24, the entry ES module's code ran inside the microtask drain, because module evaluation is driven by promises. By the rule from the previous section, a tick scheduled inside the microtask drain waits until the microtask queue is empty, so the promise printed first. In the Node 26.15.1 run, an entry module without top-level `await` printed `nextTick` first, the same as CommonJS. A module that has a top-level `await` before those lines still runs that code as an `await` continuation, so promise comes first there on every version.

The lesson isn't the table. It's this: **don't write code whose correctness depends on the relative order of `process.nextTick` and promise callbacks.** That order depends on whether you're already inside a microtask, which depends on details like the module format and the Node version.

## The libuv Thread Pool

### What uses it

| Uses the thread pool | Does not use it |
|---|---|
| All `fs` APIs except `fs.watch` (`fs.readFile`, `fs.promises.*`, streams on files) | TCP, UDP, HTTP, HTTPS, WebSocket I/O |
| `dns.lookup()`, which is what `http.get('http://api.example.com')` and `net.connect` use by default | `dns.resolve*()` and `dns.promises.Resolver` (c-ares, in the loop) |
| Async `crypto`: `pbkdf2`, `scrypt`, `randomBytes`, `randomFill`, `generateKeyPair`, `hkdf` | Pipes, TTYs, signals, child process I/O |
| Async `zlib` (`gzip`, `deflate`, `brotliCompress` with a callback or stream) | Synchronous `*Sync` APIs (they block the main thread instead) |
| Native addons that use `uv_queue_work` / N-API async work | Hashing with `crypto.createHash` (runs synchronously on the main thread) |

The pool is shared by the whole process, including all worker threads.

### Default size and what happens when it's full

The pool has **4 threads** by default. You can change it with the `UV_THREADPOOL_SIZE` environment variable, up to 1024. The pool is created the first time it is used, so set the variable in the environment that starts Node rather than in code.

When more than four jobs are queued, the fifth waits for a free thread. Eight slow password hashes on the default pool finish in two waves:

```js
const crypto = require('node:crypto');
const start = Date.now();
for (let i = 1; i <= 8; i++) {
  crypto.pbkdf2('correct horse battery staple', 'salt-' + i, 200_000, 64, 'sha512', () => {
    console.log(`hash ${i} done after ${Date.now() - start} ms`);
  });
}

// Node 26 on an 8-core machine, default pool (completion order of each wave varies):
// hash 2 done after 49 ms
// hash 1 done after 49 ms
// hash 3 done after 50 ms
// hash 4 done after 50 ms
// hash 5 done after 96 ms
// hash 6 done after 98 ms
// hash 7 done after 99 ms
// hash 8 done after 99 ms
```

With `UV_THREADPOOL_SIZE=8 node hashes.js`, all eight finished in one wave, between 69 and 87 ms. Each hash got a little slower because eight threads were now competing for the CPU, but the last one finished sooner.

The danger is that the pool is shared by **unrelated** work. If DNS is slow and twenty outbound requests are each waiting in `dns.lookup()`, every `fs.readFile`, every `zlib.gzip` and every `crypto.randomBytes` in the process is waiting behind them. The symptom is an event loop that looks healthy (low delay, low CPU) while file reads and logins take seconds.

What to do:

- **Size the pool** for your workload. If a service does a lot of file, crypto or compression work, 8 to 16 threads is a common starting point; measure rather than guess, and keep in mind that more threads than cores doesn't make CPU-bound work faster.
- **Keep DNS off the pool** where you can: reuse connections with keep-alive agents so lookups are rare, cache lookups, or use `dns.resolve*` for hostnames that don't need `/etc/hosts`.
- **Limit concurrency** of fan-out. `Promise.all(files.map(readFile))` over 50,000 files puts 50,000 requests in the pool's queue, and everything else waits behind them. A small limiter keeps the queue short:

```js
const fs = require('node:fs/promises');

async function mapWithConcurrency(items, limit, worker) {
  const results = new Array(items.length);
  let next = 0;
  async function runner() {
    while (next < items.length) {
      const index = next++;
      results[index] = await worker(items[index], index);
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, runner));
  return results;
}

(async () => {
  const invoiceFiles = Array.from({ length: 200 }, () => __filename); // stand-in for real paths
  const sizes = await mapWithConcurrency(invoiceFiles, 8, async (path) => (await fs.stat(path)).size);
  console.log(`stat'ed ${sizes.length} files, at most 8 at a time`);
})();

// stat'ed 200 files, at most 8 at a time
```

`next++` is safe without locks here because all the runners share one JavaScript thread: nothing can run between reading `next` and incrementing it.

## Blocking the Event Loop

### What "blocking" means

The loop thread can only do one thing at a time. While a callback runs, no other callback runs: no new connections are accepted, no responses are written, no timers fire. Node's throughput rests on every callback being short. A callback is "blocking" when it takes long enough for other clients to notice, which for a web server usually means anything over a few milliseconds.

Here's a server where one endpoint does 400 ms of CPU work. The client runs in a worker thread so that its timing isn't distorted by the server it's measuring. It asks for `/report`, then 50 ms later for `/health`:

```js
const http = require('node:http');
const crypto = require('node:crypto');
const { Worker } = require('node:worker_threads');

function buildMonthlyReportSync() {
  // Stand-in for CPU-heavy work: ~400 ms of hashing on the main thread
  let digest = 'seed';
  const end = Date.now() + 400;
  while (Date.now() < end) digest = crypto.createHash('sha256').update(digest).digest('hex');
  return { digest };
}

const server = http.createServer((req, res) => {
  if (req.url === '/report') {
    res.end(JSON.stringify(buildMonthlyReportSync()));
  } else {
    res.end('ok');
  }
});

// The client runs in a worker thread, with its own event loop, so the server can't block it.
const clientCode = `
  const { workerData, parentPort } = require('node:worker_threads');
  const time = async (path) => {
    const t = performance.now();
    await fetch(workerData.base + path).then((r) => r.text());
    return path + ' took ' + Math.round(performance.now() - t) + ' ms';
  };
  (async () => {
    const report = time('/report');
    await new Promise((resolve) => setTimeout(resolve, 50)); // ask for /health while the report is being built
    const results = await Promise.all([report, time('/health')]);
    parentPort.postMessage(results.join('\\n'));
  })();
`;

server.listen(0, () => {
  const base = `http://localhost:${server.address().port}`;
  const client = new Worker(clientCode, { eval: true, workerData: { base } });
  client.once('message', (text) => {
    console.log(text);
    server.close();
  });
});

// /report took 427 ms
// /health took 360 ms
```

`/health` should take a millisecond or two. It took 360 ms because it arrived while the loop was stuck in `buildMonthlyReportSync` and had to wait for the remaining ~350 ms of it. Under real traffic, every request that arrives during those 400 ms is delayed the same way, and if they arrive faster than the loop can clear them, the queue keeps growing.

### The usual culprits

| Culprit | Why it blocks | Instead |
|---|---|---|
| `fs.readFileSync`, `fs.writeFileSync`, `fs.existsSync` in a request path | Disk I/O on the main thread | `fs.promises` APIs; the sync versions are fine at startup |
| `crypto.pbkdf2Sync`, `scryptSync`, `generateKeyPairSync` | Deliberately slow CPU work on the main thread | The async versions, which use the thread pool |
| `zlib.gzipSync` on large bodies | CPU work on the main thread | `zlib` streams or async functions |
| `JSON.parse` / `JSON.stringify` on multi-megabyte payloads | Linear in size, can't be interrupted | Limit body size; stream large data; parse in a worker |
| A regex with nested quantifiers such as `/^(\w+\s?)*$/` on hostile input | Catastrophic backtracking (ReDoS), exponential time | Simpler patterns, input length limits, a linear-time engine such as RE2 |
| Sorting, filtering or aggregating large arrays | O(n log n) work in one callback | Push it to the database; partition it; use a worker |
| `child_process.execSync`, `spawnSync` | Waits for another process | `exec`, `spawn` |
| Heavy template rendering, image resizing, PDF generation | CPU-bound | Worker threads or a separate service |

Node has a flag for finding the synchronous I/O ones: `node --trace-sync-io app.js` prints a warning with a stack trace whenever a sync I/O API is used after the first turn of the loop.

### Fix 1: use the asynchronous API

For I/O and for crypto, zlib and DNS, the fix is just the non-`Sync` version. The work moves to the kernel or the thread pool, and the loop is free in the meantime.

### Fix 2: partition the work

For CPU work in JavaScript that is moderate in size, split it into chunks and yield to the loop between them. `setImmediate` is the right way to yield: timers, I/O and other requests get to run before the next chunk.

```js
const { setImmediate: yieldToLoop } = require('node:timers/promises');

const invoices = Array.from({ length: 200_000 }, (_, i) => ({ id: i, amountCents: (i * 7919) % 100_000 }));

async function totalInChunks(items, chunkSize = 10_000) {
  let total = 0;
  for (let i = 0; i < items.length; i += chunkSize) {
    const end = Math.min(i + chunkSize, items.length);
    for (let j = i; j < end; j++) total += items[j].amountCents;
    await yieldToLoop(); // let timers, I/O and other requests run between chunks
  }
  return total;
}

let heartbeats = 0;
const heartbeat = setInterval(() => heartbeats++, 1);

totalInChunks(invoices).then((total) => {
  clearInterval(heartbeat);
  console.log('total cents:', total);
  console.log('heartbeats while summing:', heartbeats > 0 ? 'yes' : 'no');
});

// total cents: 9999900000
// heartbeats while summing: yes
```

Partitioning keeps latency down for everyone else, but it doesn't make the work itself faster, and it still uses the one thread. Pick a chunk size that keeps each chunk to a few milliseconds.

Don't yield with `await Promise.resolve()` or `process.nextTick`: those run before the loop gets a turn, so they don't let anything else in. That's the subject of the next section.

### Fix 3: worker threads

For real CPU work (image processing, large parses, report generation, heavy validation), use `worker_threads`, stable since Node 12. Each worker has its own V8 isolate, heap, event loop and queues, and runs in parallel with the main thread on another core:

```js
const { Worker, isMainThread, parentPort, workerData } = require('node:worker_threads');

function fib(n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); }

if (isMainThread) {
  const started = Date.now();
  const ticker = setInterval(() => console.log(`main loop alive at ${Date.now() - started} ms`), 100);

  const worker = new Worker(__filename, { workerData: { n: 38 } });
  worker.once('message', (result) => {
    console.log(`fib(38) = ${result} computed off the main thread`);
    clearInterval(ticker);
  });
  worker.once('error', (err) => { console.error(err); clearInterval(ticker); });
} else {
  parentPort.postMessage(fib(workerData.n));
}

// main loop alive at 101 ms
// main loop alive at 202 ms
// main loop alive at 303 ms
// fib(38) = 39088169 computed off the main thread
```

The main loop kept ticking every 100 ms while the worker computed. (How many ticks appear depends on the machine's speed.) Practical notes:

- **Starting a worker costs milliseconds and memory** (a new isolate). Don't start one per request. Use a pool of long-lived workers; libraries such as Piscina do this.
- **Data is copied** between threads with the structured clone algorithm. To avoid copying large binary data, transfer an `ArrayBuffer` (ownership moves) or share a `SharedArrayBuffer` and coordinate with `Atomics`.
- **Workers aren't for I/O.** The main loop already does I/O concurrently; adding workers only adds overhead.
- For isolation, not just parallelism, use separate processes: `child_process`, the `cluster` module, or simply several instances behind a load balancer. Each process has its own loop.

## Starving the Event Loop

Blocking is one long callback. **Starvation** is a stream of short ones that never lets the loop move on. Because the nextTick and microtask queues are drained *completely*, including entries added while draining, a callback that keeps re-scheduling itself in either queue keeps the loop from ever reaching the next phase:

```js
const start = Date.now();
setTimeout(() => console.log(`timer fired after ${Date.now() - start} ms`), 0);

let ticks = 0;
function auditNextOrder() {
  ticks++;
  if (Date.now() - start < 1000) process.nextTick(auditNextOrder); // keeps the tick queue non-empty
  else console.log(`ran ${ticks} nextTick callbacks before the loop could move on`);
}
process.nextTick(auditNextOrder);

// ran 12951982 nextTick callbacks before the loop could move on
// timer fired after 1000 ms
```

A 0 ms timer waited a full second. Without the 1-second cut-off, it would wait forever, and so would every socket. The same happens with a promise chain that recursively schedules `.then`, or an async function that loops over `await` on values that are already resolved: each `await` of a resolved promise is only a microtask, so the loop never gets a turn.

The same structure with `setImmediate` doesn't starve, because immediates queued during the check phase wait for the next iteration, and every iteration passes through timers and poll:

```js
const start = Date.now();
setTimeout(() => console.log(`timer fired after ${Date.now() - start} ms, ${batches} batches in`), 5);

let batches = 0;
function processBatch() {
  batches++;
  if (Date.now() - start < 50) setImmediate(processBatch); // yields to the loop each time
  else console.log(`finished after ${batches} batches`);
}
setImmediate(processBatch);

// timer fired after 5 ms, 351 batches in
// finished after 3912 batches
```

The counts vary from run to run. What matters is that the 5 ms timer fired after about 5 ms, in the middle of the work.

Rule: **use `setImmediate` to defer work that should let I/O through; use `process.nextTick` and microtasks only for small amounts of work that must finish before the loop moves on.**

## Measuring Event Loop Health

You can't see the loop in a CPU graph: a service at 30% CPU can still have 500 ms stalls. Measure the loop directly.

### Event loop delay

`perf_hooks.monitorEventLoopDelay` (Node 11.10+) samples how late a timer fires compared to when it was due, and records the values in a histogram, in nanoseconds:

```js
const { monitorEventLoopDelay, performance } = require('node:perf_hooks');

const histogram = monitorEventLoopDelay({ resolution: 10 });
histogram.enable();
let lastElu = performance.eventLoopUtilization();

// Simulate a service that blocks the loop for 120 ms every 500 ms
const busy = setInterval(() => {
  const end = Date.now() + 120;
  while (Date.now() < end);
}, 500);

const report = setInterval(() => {
  const elu = performance.eventLoopUtilization(lastElu); // delta since last report
  lastElu = performance.eventLoopUtilization();
  console.log(
    `delay p50=${(histogram.percentile(50) / 1e6).toFixed(1)}ms ` +
    `p99=${(histogram.percentile(99) / 1e6).toFixed(1)}ms ` +
    `max=${(histogram.max / 1e6).toFixed(1)}ms ` +
    `utilization=${(elu.utilization * 100).toFixed(0)}%`
  );
  histogram.reset();
}, 1000);

setTimeout(() => { clearInterval(busy); clearInterval(report); histogram.disable(); }, 3100);

// delay p50=11.0ms p99=11.1ms max=127.9ms utilization=12%
// delay p50=11.0ms p99=11.1ms max=126.5ms utilization=24%
// delay p50=11.0ms p99=11.1ms max=128.0ms utilization=24%
```

Read it like this:

- The recorded values include the sampling interval, so with `resolution: 10` a healthy loop shows about 10–11 ms. Subtract the resolution to get the actual delay.
- **max** catches the 120 ms stalls even though they are rare. The p99 depends on how many stalls fall in the window: two stalls in a window of about 100 samples sit right at the 99th percentile, so they appear there in some windows and not in others. Export max and a high percentile, and alert on both.
- Reset the histogram after each report, or old stalls hide new ones.

### Event loop utilization

`performance.eventLoopUtilization()` (Node 14.10+ and 12.19+) reports the share of time the loop spent **doing work** rather than waiting in poll. Passing a previous reading returns the change since then. The run above reads 24%: 120 ms busy every 500 ms. ELU is a better saturation signal than CPU usage for Node services, because CPU also counts GC and thread pool threads. As ELU approaches 100%, the loop has no slack left and latency climbs quickly. Some teams autoscale on it.

### Finding what's blocking

- `node --cpu-prof app.js` writes a `.cpuprofile` on exit that Chrome DevTools can open as a flame chart. Long, flat bars on the main thread are your blocking functions.
- `node --inspect app.js` lets you attach DevTools to a running process and record a profile around a slow request.
- `node --trace-sync-io` flags synchronous I/O, as above.
- `process.getActiveResourcesInfo()` (Node 17.3+) lists the kinds of resources keeping the loop alive, which helps when a process won't exit.

## Node's Loop vs the Browser's

Both run JavaScript on one thread with a task loop and a microtask queue, and both drain microtasks after each task. The details differ:

| | Node.js | Browser (HTML spec) |
|---|---|---|
| Implemented by | libuv plus Node's own queues | The browser engine (Blink, WebKit, Gecko) |
| Structure | Fixed phases: timers, pending, poll, check, close | Several task queues chosen by the browser, then microtasks, then possibly a render step |
| Rendering | None | `requestAnimationFrame`, style, layout and paint, usually up to 60 times a second or at the display's refresh rate |
| `process.nextTick` | Yes, drained before promise microtasks | Doesn't exist |
| `setImmediate` | Yes (check phase) | Not standard; use `MessageChannel` or `scheduler.postTask` where supported |
| `setTimeout` return value | `Timeout` object with `ref`/`unref` | A number |
| Nested timer clamping | 1 ms minimum | Clamped to at least 4 ms after five levels of nesting |
| Background work | Thread pool, worker threads | Web Workers, service workers |

Frameworks build on these queues too: Vue's `nextTick`, for example, schedules its DOM-update flush as a microtask, covered in *[nextTick() in Vue.js](/blog/next-tick-in-vue-js)*.

## Process Lifetime and Graceful Shutdown

The loop's "alive" rule also decides when your process exits, which matters in two places.

**A process that won't exit** has a referenced handle somewhere: an open database pool, a `setInterval`, a server, a stdin listener. `process.getActiveResourcesInfo()` tells you what kinds of resources are left; closing them, or calling `.unref()` on the ones that shouldn't keep the process alive, fixes it. Calling `process.exit()` to "fix" it skips pending writes, including log lines still buffered for a pipe.

**A service that should exit cleanly** on `SIGTERM` (from Kubernetes, systemd or a deploy script) should stop accepting new work, let in-flight requests finish, close its connections, and let the loop run dry:

```js
const http = require('node:http');

const server = http.createServer((req, res) => {
  setTimeout(() => res.end('order accepted\n'), 50); // simulated in-flight work
});

server.listen(0, () => {
  console.log('listening');
  // Simulate a deploy sending SIGTERM while a request is in flight
  fetch(`http://localhost:${server.address().port}/orders`)
    .then((res) => res.text())
    .then((body) => console.log('client got:', body.trim()));
  setTimeout(() => process.kill(process.pid, 'SIGTERM'), 10);
});

process.once('SIGTERM', () => {
  console.log('SIGTERM: closing server');
  server.close(() => console.log('server closed, loop will drain and exit'));
  server.closeIdleConnections(); // keep-alive sockets with no request in flight (Node 18.2+)
  // Hard deadline that doesn't itself keep the process alive
  setTimeout(() => {
    console.error('forcing exit');
    process.exit(1);
  }, 10_000).unref();
});

// listening
// SIGTERM: closing server
// client got: order accepted
// server closed, loop will drain and exit
```

`server.close()` stops accepting connections, and its callback fires once every existing connection has ended. The unref'd deadline guarantees the process eventually exits even if a connection hangs, without keeping the loop alive when everything closed in time. Since Node 19, `server.close()` also closes idle keep-alive connections on its own; calling `closeIdleConnections()` makes that explicit for older versions too.

## Common Misconceptions

| Belief | Reality |
|---|---|
| "Node is single-threaded." | Your JavaScript runs on one thread. libuv's pool, V8's GC and compiler threads, and any worker threads run alongside it. |
| "`setTimeout(fn, 0)` runs next." | It runs after the current code, all nextTicks and microtasks, and at least 1 ms later, in a timers phase. |
| "`setImmediate` runs immediately." | It runs in the check phase of the current or next iteration. `process.nextTick` is the more immediate one. |
| "Promises are asynchronous, so they can't block." | The microtask queue is drained completely before the loop continues. A long chain of microtasks blocks just like a loop. |
| "An `async` function runs in the background." | It runs synchronously until its first `await`, on the same thread as everything else. |
| "Events are queued." | `EventEmitter.emit` calls listeners synchronously. |
| "All async I/O uses the thread pool." | Network I/O uses the OS readiness APIs and no pool threads. Files, `dns.lookup`, crypto and zlib use the pool. |
| "A bigger thread pool makes Node faster." | Only for pool-bound work, and only up to the number of cores for CPU-bound work. It does nothing for JavaScript running on the main thread. |
| "Low CPU means the loop is fine." | A loop can stall on a single long callback with average CPU low. Measure delay and utilization. |
| "Worker threads make I/O faster." | They help with CPU work. I/O is already concurrent on the main loop. |

## Pitfalls and Fixes

**1. A synchronous API in a hot path.**
`const template = fs.readFileSync('invoice.html')` inside the request handler blocks every request on disk I/O. Read it once at startup, or use `await fs.promises.readFile(...)` and cache the result.

**2. Parsing a huge body in one go.**
`JSON.parse(body)` on a 50 MB upload blocks for hundreds of milliseconds. Enforce a body size limit at the framework or proxy, stream large data (NDJSON, CSV) record by record, or hand the parse to a worker.

**3. A backtracking regex on user input.**
`/^(a+)+$/.test(userInput)` can run for seconds on a crafted string. Avoid nested quantifiers, cap input length before matching, or use a linear-time engine (the `re2` package).

**4. Recursive `process.nextTick` or promise loops.**
They starve I/O and timers, as shown above. Yield with `setImmediate` (or `timers/promises`' `setImmediate`) between batches.

**5. `setInterval` around async work.**
Runs overlap when the work is slower than the interval, and errors become unhandled rejections. Use `for await (const _ of setInterval(...))` from `timers/promises`, or a `setTimeout` that re-arms itself after the work finishes.

**6. Unbounded fan-out.**
`Promise.all(hugeList.map(fetchOrReadFile))` floods the thread pool or the remote service and uses memory for every pending promise. Limit concurrency, as in the `mapWithConcurrency` example.

**7. Thread pool starvation from DNS.**
Slow `dns.lookup` calls occupy pool threads and stall file and crypto work. Use keep-alive agents, cache lookups, raise `UV_THREADPOOL_SIZE`, or use `dns.resolve*` where `/etc/hosts` isn't needed.

**8. Depending on nextTick-vs-promise order.**
It differs between CommonJS and ESM, between Node versions, and between code inside and outside a microtask. If B must run after A, call B from A or chain them.

**9. Timers longer than 24.8 days.**
They fire after 1 ms with only a warning. Clamp the delay and re-arm, or use a scheduler.

**10. A process that hangs on exit or exits too early.**
Forgotten intervals, open pools and listeners keep it alive; `process.exit()` in the wrong place cuts off pending writes. Close resources explicitly, `unref()` background timers, and let the loop drain.

**11. Treating `await` in a loop as parallel.**
`for (const id of orderIds) await chargePayment(id)` runs the payments one after another. That's sometimes what you want (ordering, rate limits). When it isn't, start them together with a concurrency limit.

**12. Starting a worker per request.**
Worker start-up costs milliseconds and a new heap. Keep a fixed pool of workers and send them jobs.

## Cheat Sheet

| I want to... | Use |
|---|---|
| Run something after the current function, before any I/O | `queueMicrotask(fn)` (or `process.nextTick` in library code) |
| Emit an event after the constructor returns | `process.nextTick(() => this.emit(...))` |
| Yield to I/O between chunks of work | `await setImmediate()` from `node:timers/promises` |
| Run something after a delay | `setTimeout`, or `await setTimeout(ms)` from `node:timers/promises` |
| Repeat async work without overlap | `for await (const _ of setInterval(ms, undefined, { signal }))` |
| Cancel a timer-based wait | Pass an `AbortSignal` (e.g. `AbortSignal.timeout(ms)`) |
| Keep a background timer from holding the process open | `timer.unref()` |
| Do file, crypto or zlib work | The async APIs (thread pool); size it with `UV_THREADPOOL_SIZE` |
| Do heavy CPU work | A pool of `worker_threads` |
| Isolate crashes or use all cores for a server | Multiple processes (`cluster`, containers, a process manager) |
| Find blocking code | `--cpu-prof`, `--inspect`, `--trace-sync-io` |
| Watch loop health in production | `monitorEventLoopDelay` (max and p99) and `eventLoopUtilization` |
| Find out why the process won't exit | `process.getActiveResourcesInfo()` |

Execution order, from most to least urgent:

1. The synchronous code currently running
2. The `process.nextTick` queue (all of it)
3. The microtask queue: promise reactions, `await` continuations, `queueMicrotask` (all of it)
4. The next event-loop callback: timers, I/O (poll), `setImmediate` (check) or close callbacks, depending on where the loop is, followed by steps 2 and 3 again

Questions to ask about any code that runs on the main thread:

- How long can this take with the largest input it could ever receive?
- Does it call a `*Sync` API, parse or serialize large data, or run a regex on user input?
- Does it schedule work in a loop with `nextTick` or promises that never yields?
- How many thread pool jobs can it queue at once?
- Is loop delay measured and alerted on?

## Conclusion

The Node.js event loop is libuv's loop: a cycle of phases that runs timers, waits for I/O in the poll phase, runs `setImmediate` callbacks in the check phase and handles closed resources, with Node draining its nextTick queue and V8's microtask queue after every single callback. Network I/O is watched by the kernel and costs no threads; files, DNS lookups, crypto and compression go to a small shared thread pool.

Everything else follows from one fact: your JavaScript has the thread to itself while it runs, and the loop only gets a turn when you give it back. Keep each callback short, keep CPU-heavy work in workers, yield with `setImmediate` rather than `nextTick`, watch the pool, and measure loop delay instead of guessing. Do that and the health check answers in under a millisecond, even while the monthly report is being built.

## Sources

- Node.js Learn, [The Node.js Event Loop](https://nodejs.org/en/learn/asynchronous-work/event-loop-timers-and-nexttick)
- Node.js Learn, [Don't Block the Event Loop (or the Worker Pool)](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop)
- Node.js API: [process.nextTick](https://nodejs.org/api/process.html#processnexttickcallback-args), [Timers](https://nodejs.org/api/timers.html), [Performance measurement APIs](https://nodejs.org/api/perf_hooks.html), [Worker threads](https://nodejs.org/api/worker_threads.html), [DNS](https://nodejs.org/api/dns.html)
- libuv documentation: [Design overview](https://docs.libuv.org/en/v1.x/design.html) and [Thread pool work scheduling](https://docs.libuv.org/en/v1.x/threadpool.html)
- WHATWG HTML Standard, [Event loops](https://html.spec.whatwg.org/multipage/webappapis.html#event-loops)
- NVD, [CVE-2024-22017](https://nvd.nist.gov/vuln/detail/CVE-2024-22017)
