---
title: Garbage Collection in Go vs Java - Design, Internals, Benchmarks and Tuning
date: 2026-12-25
summary: An in-depth comparison of garbage collection in Go 1.27 and Java 27, covering memory layout, allocation, the collectors' internals, measured benchmarks, tuning, observability, memory leaks and how to choose.
tag: go, java, garbage-collection, jvm, performance
draft: false
related: types-of-garbage-collectors-in-java,zgc-inside-javas-low-latency-garbage-collector,shenandoah-gc,want-a-faster-java-program-meet-epsilon-gc-and-its-dangerous-tradeoffs,eliminate-obsolete-references-in-java,virtual-memory-explained
---

## Introduction

Go and Java are both garbage-collected, both run large server workloads, and both have collectors that do most of their work while your code keeps running. Yet they made almost opposite design choices.

Go ships **one** collector. It never moves objects, has no generations, and gives you essentially two settings. HotSpot, the standard Java virtual machine, ships **several** collectors. Most of them move objects, the main ones are generational, and there are hundreds of flags for those who want them.

Neither choice is a mistake. Each follows from how the language lays out data, how it compiles code and what its designers refused to give up. This article explains both designs, measures them on the same workload, and shows how to tune, observe and debug each one.

The versions discussed are **Go 1.27** and **JDK 27**, the current releases at the time of writing. A lot changed recently on both sides: Go switched to the Green Tea marking algorithm, and Java made G1 the default everywhere and shrank object headers. Advice written a few years ago is often wrong today.

## The Short Answer

| | Go 1.27 | Java (HotSpot, JDK 27) |
| --- | --- | --- |
| Collectors | One | Serial, Parallel, G1 (default), ZGC, Shenandoah, Epsilon |
| Algorithm | Concurrent tri-color mark-sweep | Mostly copying and compacting, varies by collector |
| Moves objects | No | Yes (all except Epsilon) |
| Generational | No | G1, Parallel and Serial yes; ZGC only generational; Shenandoah optional |
| Allocation | Per-processor free lists by size class | Pointer bump in a thread-local buffer |
| Barriers | Write barrier, active only while marking | Write barriers always; load barriers in ZGC and Shenandoah |
| Stop-the-world pauses | Two short ones per cycle | Sub-millisecond (ZGC, Shenandoah) to proportional to survivors (G1, Parallel) |
| Heap size control | Proportional to live data (`GOGC`), plus a soft limit (`GOMEMLIMIT`) | A maximum (`-Xmx`), default 25% of the machine or container memory |
| Main settings | `GOGC`, `GOMEMLIMIT` | Collector choice, `-Xmx`, pause target, many more |
| Object header | None | 8 bytes by default since JDK 27 |
| Typical strength | Small footprint, short pauses, no tuning | Allocation throughput, compaction, choice of trade-off |

If you remember one thing, make it this: **Go spends CPU to keep the heap small and the runtime simple; Java spends memory to make allocation and collection cheap**. Both can be pushed the other way, but that is where each one starts.

## Garbage Collection in Five Ideas

Skip this section if you already know the vocabulary.

**1. Reachability.** A tracing collector starts from the *roots* (local variables on thread or goroutine stacks, global or static variables, runtime internals) and follows every reference. What it reaches is *live*. Everything else is garbage, including groups of objects that point only at each other. Neither Go nor HotSpot uses reference counting, so cycles are not a problem.

**2. Sweeping vs moving.** After finding live objects, a collector can *sweep*: walk the heap and mark the dead slots as free. Objects stay where they are. Or it can *move* (copy or compact): relocate the live objects next to each other and reclaim the emptied area as one block. Moving removes fragmentation and makes allocation trivial, but every reference to a moved object has to be updated.

**3. Generations.** Most objects die young: the temporary string, the request DTO, the iterator. A *generational* collector keeps new objects in a young area and collects it often, so it only pays for the few that survive. To do this without scanning the whole old area, it must remember which old objects point to young ones.

**4. Barriers.** A *barrier* is a little code the compiler adds around reference reads or writes, so the collector can keep track of what the application is changing. Barriers are what make generational and concurrent collection possible, and they are a cost paid by your code, not by the GC threads.

**5. Concurrent vs stop-the-world.** A *stop-the-world* (STW) collector pauses every application thread while it works. A *concurrent* collector does its work alongside them, with short pauses to switch phases.

### The tri-color abstraction

Both runtimes describe concurrent marking with three colors:

```
white  = not seen yet (garbage if still white at the end)
grey   = seen, but its references have not been scanned
black  = seen and fully scanned

roots ──> [black] ──> [grey] ──> [white]
```

The danger is that the application rearranges references while the collector is walking them. If a black object receives a pointer to a white object, and the last other path to that white object is removed, the collector would free something that is still in use. Barriers exist to make that impossible.

### The triangle

Every collector trades between three things: **throughput** (CPU left for your code), **latency** (how long any request is held up) and **footprint** (memory used). You can favour two at the expense of the third. Most of the differences below are two teams picking different corners.

## Memory Layout: Where Garbage Comes From

The cheapest object to collect is the one that was never allocated, and the two languages differ a lot in how many objects the same data model needs.

### Value types vs references

Take an order with five line items:

```go
type Item struct {
    SKU        string
    Quantity   int
    PriceCents int64
}

type Order struct {
    ID    int64
    Items []Item // the items live inside one backing array
}
```

```java
record Item(String sku, int quantity, long priceCents) {}

record Order(long id, Item[] items) {} // the array holds references, not items
```

The equivalent data looks like this in memory:

```
Go: 2 objects

  Order                 backing array
  +----------------+    +--------+--------+--------+--------+--------+
  | ID | Items ----+--> | Item 0 | Item 1 | Item 2 | Item 3 | Item 4 |
  +----------------+    +--------+--------+--------+--------+--------+

Java: 7 objects

  Order              Item[]
  +-------------+    +---+---+---+---+---+
  | id | items -+--> | * | * | * | * | * |
  +-------------+    +-|-+-|-+-|-+-|-+-|-+
                       v   v   v   v   v
                     Item Item Item Item Item   (each with its own header)
```

This program counts the Go allocations, and also shows that Go behaves like Java if you choose to store pointers:

```go
package main

import (
    "fmt"
    "testing"
)

type Item struct {
    SKU        string
    Quantity   int
    PriceCents int64
}

type Order struct {
    ID    int64
    Items []Item
}

type PointerOrder struct {
    ID    int64
    Items []*Item
}

var (
    sink        *Order
    pointerSink *PointerOrder
)

func main() {
    values := testing.AllocsPerRun(1000, func() {
        o := &Order{ID: 1, Items: make([]Item, 0, 5)}
        for q := range 5 {
            o.Items = append(o.Items, Item{"PEN-2", q, 150})
        }
        sink = o
    })
    pointers := testing.AllocsPerRun(1000, func() {
        o := &PointerOrder{ID: 1, Items: make([]*Item, 0, 5)}
        for q := range 5 {
            o.Items = append(o.Items, &Item{"PEN-2", q, 150})
        }
        pointerSink = o
    })
    fmt.Println("values:", values)     // values: 2
    fmt.Println("pointers:", pointers) // pointers: 7
}
```

Fewer objects means fewer allocations, fewer references to trace and better locality. It does not automatically mean fewer bytes. In this example Go uses 192 bytes (a 32-byte `Order` and a 160-byte array, since each `Item` is 32 bytes with its 16-byte string header), while Java uses 176 bytes across its seven objects, thanks to 4-byte compressed references.

Java is working to close the object-count gap. Project Valhalla's **value classes** ([JEP 401](https://openjdk.org/jeps/401)) let the JVM flatten objects that have no identity into their containers. It is slated to arrive as a preview feature in JDK 28, so it is not something to rely on in production yet.

### Object headers

Every Java object carries a header for its class pointer, lock state, identity hash and GC age. It was typically 12 bytes; [compact object headers](https://openjdk.org/jeps/534), on by default since JDK 27, make it 8 (switch them off with `-XX:-UseCompactObjectHeaders`).

Go objects have **no header** in the usual sense. The type information is known from the pointer's static type or an interface value, mark bits are kept outside the object, and there is no per-object lock: a `sync.Mutex` is a field you declare only where you need it.

### Escape analysis: avoiding the heap entirely

Both compilers try to prove that an object does not outlive the code that creates it.

**Go** decides at compile time whether a value goes on the stack or the heap:

```go
package main

import "fmt"

type Money struct {
    Cents    int64
    Currency string
}

// The result is copied back to the caller, so nothing needs the heap.
func total(a, b int64) Money {
    m := Money{a + b, "EUR"}
    return m
}

// The pointer outlives the function, so m is moved to the heap.
func totalPtr(a, b int64) *Money {
    m := Money{a + b, "EUR"}
    return &m
}

func main() {
    x := total(100, 250)
    y := totalPtr(100, 250)
    fmt.Println(x.Cents, y.Cents) // 350 350
}
```

The compiler will tell you what it decided:

```
$ go build -gcflags=-m ./escape
escape/main.go:11:6: can inline total
escape/main.go:18:2: moved to heap: m
escape/main.go:25:13: ... argument does not escape
escape/main.go:25:15: x.Cents escapes to heap
```

(Output trimmed. The last line is there because passing an integer to `fmt.Println` boxes it into an interface.) Note that `totalPtr` can be inlined into its caller, in which case the caller may be able to keep the value on its own stack after all.

**Java** has no stack-allocated objects in the source language. Instead the C2 JIT compiler performs *scalar replacement*: if an object never escapes a compiled method, its fields become local variables and the object is never created. You can watch it happen by asking the JVM how many bytes a thread has allocated:

```java
import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;

public class AllocationDemo {
    record Item(String sku, int quantity, long priceCents) {}

    record Order(long id, Item[] items) {}

    static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();
    static Object sink;
    static long total;

    static Order order(int size) {
        var items = new Item[size];
        for (int q = 0; q < size; q++) items[q] = new Item("PEN-2", q, 150);
        return new Order(1, items);
    }

    // The Item never leaves this method, so C2 can remove the allocation.
    static long lineTotal(int quantity) {
        var item = new Item("PEN-2", quantity, 150);
        return item.quantity() * item.priceCents();
    }

    static long bytesPerCall(Runnable task) {
        int calls = 1_000_000;
        long before = THREADS.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < calls; i++) task.run();
        return Math.round((THREADS.getCurrentThreadAllocatedBytes() - before) / (double) calls);
    }

    public static void main(String[] args) {
        for (int round = 0; round < 5; round++) { // let the JIT warm up
            long escaping = bytesPerCall(() -> sink = order(5));
            long local = bytesPerCall(() -> total += lineTotal(3));
            if (round == 4) {
                System.out.println("escaping order: " + escaping + " bytes"); // 176 bytes
                System.out.println("local item: " + local + " bytes");        // 0 bytes
            }
        }
    }
}
```

With `-XX:-DoEscapeAnalysis` the second number becomes 24, the size of one `Item`. With `-XX:-UseCompactObjectHeaders` the first grows from 176 to 224.

The practical difference: Go's decision is static, visible and the same on every run. HotSpot's depends on what the JIT inlined, which makes it powerful but harder to predict, and it does nothing until the code is hot.

### Allocation itself

**Java** gives each thread a *thread-local allocation buffer* (TLAB) carved out of the young generation. Allocating is adding the object size to a pointer and checking a limit. No lock, no search. This is possible because a moving collector hands back large empty regions.

**Go** cannot bump a pointer through reusable memory in general, because its collector leaves live objects where they are, with free slots between them. Its allocator is derived from TCMalloc:

```
goroutine ──> mcache (per processor P, no lock)
                 |  one span per size class
                 v
              mcentral (per size class, locked)
                 |  hands out spans with free slots
                 v
              mheap (global) ──> operating system
```

- Small objects (up to 32 KB) are rounded up to one of 67 **size classes** (8, 16, 24, 32, 48, 64 ... 32768 bytes). Each 8 KB-page *span* holds objects of one class, which keeps fragmentation bounded without moving anything.
- A **tiny allocator** packs small pointer-free values into shared 16-byte blocks.
- Large objects come straight from the heap.

The fast path is good, and Go 1.27 made it better with size-specialized allocation functions (the release notes report up to 30% cheaper allocation for some objects under 80 bytes, about 1% overall in allocation-heavy programs). It is still more work than a pointer bump, and it shows up in profiles.

## How Go's Collector Works

Go's collector is a **concurrent, tri-color, mark-sweep collector that is non-moving and non-generational**.

### Why non-moving and non-generational

The Go team explained the reasoning in a 2018 talk, [Getting to Go](https://go.dev/blog/ismmkeynote):

- **Non-moving**: a pointer's value never changes under your feet, which keeps interaction with C code simple, allows interior pointers (a pointer to a field or slice element) cheaply, and kept the compiler simpler. Size-segregated spans were expected to keep fragmentation low.
- **Non-generational**: they built and tried generational designs. The write barrier that must always be on, to track old-to-young pointers, cost more than it saved. Escape analysis already keeps many short-lived values on the stack, which removes much of the benefit a young generation would have delivered.

### The four phases of a cycle

```
      STW                concurrent               STW           concurrent
  ┌──────────┐   ┌──────────────────────────┐   ┌─────────┐   ┌────────────┐
  │  sweep   │   │         marking          │   │  mark   │   │  sweeping  │
  │  term.   │──>│  write barrier ON        │──>│  term.  │──>│  on demand │
  │ barrier  │   │  25% of CPUs + assists   │   │ barrier │   │ + backgrnd │
  │   on     │   │                          │   │   off   │   │            │
  └──────────┘   └──────────────────────────┘   └─────────┘   └────────────┘
```

1. **Sweep termination** (STW): finish any leftover sweeping and turn the write barrier on.
2. **Mark** (concurrent): scan stacks and globals, then trace the heap. New objects are allocated already black.
3. **Mark termination** (STW): confirm marking is complete and turn the barrier off.
4. **Sweep** (concurrent): free slots are reclaimed gradually, mostly as the allocator needs them.

The pauses do a small, bounded amount of work, so they stay well under a millisecond on most heaps.

### The write barrier

Go uses a *hybrid* barrier, introduced in Go 1.8, that combines two classic ideas. The runtime source describes it in pseudocode:

```
writePointer(slot, ptr):
    shade(*slot)                  // Yuasa: protect the value being overwritten
    if current stack is grey:
        shade(ptr)                // Dijkstra: protect the value being stored
    *slot = ptr
```

*Shade* means "turn grey if white". The benefit of the combination is that a goroutine stack needs to be scanned only once per cycle, with no STW rescan at the end ([design proposal](https://github.com/golang/proposal/blob/master/design/17503-eliminate-rescan.md)). Outside the marking phase the barrier is switched off.

### The pacer and GC assist

Go has no "maximum heap". Instead it decides when the next cycle should *finish*, based on how much survived the last one:

```
target heap = live heap + (live heap + GC roots) * GOGC / 100
```

With the default `GOGC=100` and 200 MB of live data, the heap is allowed to grow to roughly 400 MB. The **pacer** starts marking early enough that it should finish near that target.

Marking gets 25% of the available processors. If the application allocates faster than that can keep up with, the allocating goroutines are drafted to help: **mark assist**. A goroutine that allocates heavily during a cycle pays for it with some of its own time. This is Go's back-pressure mechanism, and a common reason for slower requests while the GC is running, even though the STW pauses are tiny. Idle processors may also pick up marking work.

Two more rules: the target heap is never less than 4 MB, and a cycle is forced if none has run for two minutes.

### Green Tea: the new marking algorithm

Classic graph traversal pops an object, scans it, and pushes what it points to. The next object is wherever the pointer leads, so the CPU spends much of marking waiting for memory.

**Green Tea**, experimental in Go 1.25 and [the default since Go 1.26](https://go.dev/doc/go1.26), changes the unit of work from an object to a **span** (page). When a pointer to a small object (16 to 512 bytes) is discovered, the object is noted on its span and the span is queued, first in, first out. While the span waits, more objects on it tend to be noted. When it is finally scanned, they are processed together, in memory order:

```
Classic:     object on page 7, page 2, page 9, page 7, page 2 ...   (random jumps)
Green Tea:   page 7: objects 1, 4, 5, 9   then page 2: objects 0, 3 ...
```

On newer x86 processors (Intel Ice Lake or AMD Zen 4 onwards) it also scans with vector instructions. The Go team [expects a 10 to 40% reduction in GC overhead](https://go.dev/blog/greenteagc) in GC-heavy programs, while warning that not every workload benefits: if each queued page yields only one object, the batching buys nothing. You will see both outcomes in the benchmark below. It is still a mark-sweep, non-moving collector; only marking changed.

### Goroutine stacks

Stacks matter to a garbage collector because they are roots and they use memory. A goroutine starts with a **2 KB** stack. When it runs out, the runtime allocates one twice as large and copies the contents (stacks are the one thing Go does move). The GC can shrink a stack that is using less than a quarter of its size.

Java's virtual threads take a comparable approach: their stacks are stored on the Java heap as *stack chunks* that the GC manages like other objects. [Java Virtual Threads Internals](/blog/java-virtual-threads-internals) covers that in detail.

### Returning memory

A background *scavenger* gives unused pages back to the operating system, gradually, so a process's resident memory falls after a spike.

## How Java's Collectors Work

HotSpot does not have "the" garbage collector. It has a GC interface with several implementations, each with its own barriers, heap layout and goals. You pick one at startup.

### The generational heap

The classic shape, used by Serial, Parallel and (with regions) G1:

```
|<------------ young generation ----------->|<------- old generation ------->|
|   eden (new objects)   | survivor | surv. |        promoted objects        |
```

New objects go to eden. A *young collection* copies the survivors to a survivor space and empties eden in one go. Objects that survive enough collections (the threshold is at most 15) are *promoted* to the old generation. The cost of a young collection is proportional to what **survives**, not to what was allocated, so a workload where almost everything dies young is very cheap.

To find old-to-young pointers without scanning the old generation, HotSpot keeps a **card table**: one byte per 512-byte chunk of heap. A write barrier dirties the card when a reference is stored, and the young collection scans only dirty cards.

### Serial and Parallel

**Serial GC** (`-XX:+UseSerialGC`) does everything on one thread with the world stopped. It has the least overhead and suits tiny heaps and short-lived tools.

**Parallel GC** (`-XX:+UseParallelGC`) is the same idea with many threads. It is still fully stop-the-world, and it is often the highest-throughput choice: ideal for batch jobs where a pause of a few hundred milliseconds does not matter.

### G1: the default

**G1** (Garbage-First) splits the heap into equal regions, each of which can be eden, survivor, old, or *humongous* (for objects larger than half a region).

```
+----+----+----+----+----+----+----+----+
| E  | O  | S  |    | O  | E  | H  | H  |    E = eden   S = survivor
+----+----+----+----+----+----+----+----+    O = old    H = humongous
| O  |    | E  | O  |    | O  | E  |    |    blank = free
+----+----+----+----+----+----+----+----+
```

- **Young collections** are stop-the-world and copy live objects out of the young regions.
- When the heap fills past a threshold (initially 45%, then adjusted automatically), a **concurrent marking** cycle measures how much is live in each old region.
- **Mixed collections** then evacuate the young regions plus the old regions with the most garbage (hence "garbage first"). This compacts the heap a piece at a time.
- G1 sizes the young generation to try to meet `-XX:MaxGCPauseMillis` (default 200 ms). It is a target, not a guarantee.
- If there is nowhere left to copy to, you get an *evacuation failure* and possibly a **full GC**, which compacts everything while the application waits.

Two recent changes matter. In JDK 26, [JEP 522](https://openjdk.org/jeps/522) gave G1 a second card table so application threads and GC threads stop contending, shrinking the write barrier on x64 from about 50 instructions to 12, with reported [throughput gains of 5 to 15%](https://inside.java/2026/06/09/jdk-26-performance-improvements/) in reference-heavy workloads. In JDK 27, [JEP 523](https://openjdk.org/jeps/523) made G1 the default **everywhere**; earlier versions silently chose Serial GC on machines with one CPU or less than about 1.8 GB of memory, which caught out many small containers.

### ZGC: pauses independent of heap size

**ZGC** (`-XX:+UseZGC`) marks *and moves* objects concurrently. It stores metadata bits inside references ("colored pointers") and uses a **load barrier**: whenever the application reads a reference from the heap, a few instructions check whether it is stale and fix it if so. Its pauses only switch phases, so they do not grow with the heap or the live set. A generational mode arrived in JDK 21, and since JDK 24 it is the only mode.

The price is barrier overhead, no compressed references (so a larger footprint), and a need for spare heap: if the application allocates faster than ZGC can reclaim, threads hit an **allocation stall** and wait. The full story is in [ZGC: Inside Java's Low-Latency Garbage Collector](/blog/zgc-inside-javas-low-latency-garbage-collector).

### Shenandoah

**Shenandoah** (`-XX:+UseShenandoahGC`) has the same goal and also compacts concurrently, using a different barrier design that works with compressed references. A generational mode became a production feature in JDK 25; as of JDK 27 you still opt into it with `-XX:ShenandoahGCMode=generational`. When it cannot keep up it falls back to a *degenerated* (stop-the-world) collection, and in the worst case a full GC. See [Shenandoah GC - The Quiet Revolution in Low-Latency Java](/blog/shenandoah-gc).

### Epsilon

**Epsilon** allocates and never collects. It is for benchmarking and very short-lived programs, as explained in [Want a Faster Java Program? Meet Epsilon GC](/blog/want-a-faster-java-program-meet-epsilon-gc-and-its-dangerous-tradeoffs).

For a one-line summary of each, see [Types of Garbage Collectors in Java](/blog/types-of-garbage-collectors-in-java).

## Side by Side: The Design Decisions

### Moving or not

| | Non-moving (Go) | Moving (Java) |
| --- | --- | --- |
| Allocation | Find a free slot in a size class | Bump a pointer |
| Fragmentation | Bounded by size classes, never repaired | Removed by compaction |
| Cost of dead objects | Sweep them (cheap) | Nothing: only live objects are copied |
| Pointer stability | Addresses never change | Objects relocate; native code needs pinning or handles |
| Extra memory during GC | Little | Space to copy into |

Go's weak spot is a program that allocates many objects of one size, frees most of them, and then needs a different size. The remaining live objects can pin partly empty spans, and nothing will compact them.

### Generational or not

This is the biggest difference in practice. A generational collector's frequent work is proportional to **survivors**. Go marks the **entire live heap** on every cycle. So if a Go service holds a 4 GB in-memory cache and churns through small requests, every cycle traces the cache again. Java's young collections skip it.

Go's answer is to run cycles less often (the heap target is proportional to the live set, so a bigger cache also means more room between cycles) and to make marking cheaper (Green Tea).

### Barriers

| Collector | On reference write | On reference read |
| --- | --- | --- |
| Go | Only during marking | None |
| Serial, Parallel | Always (card marking) | None |
| G1 | Always (card marking), plus marking barrier during a cycle | None |
| ZGC (generational) | Always | Always |
| Shenandoah | During marking, and always in generational mode | Yes |

Go's mutator overhead outside a GC cycle is close to zero. Java pays a little all the time and gets cheaper collections in return.

### One collector or many

Go's single collector means there is nothing to choose and nothing to get wrong, and every improvement reaches every program on upgrade. The limit is that if it does not suit your workload, your only options are two settings and changing your code.

Java's choice means a batch job and a trading gateway can each get a collector built for them. The limit is that someone has to know which, and a set of flags copied from a five-year-old blog post can make things worse.

## Benchmarking the Same Workload

Claims are cheap, so here are two programs that do the same work.

**The workload** is a simplified order service. It keeps a cache of orders in memory (the live set). Eight workers each handle requests; every request builds an order with one to eight line items, allocates a response buffer of 256 to 1023 bytes, and reads a random cached order. One order in ten replaces a cached one, so there is a steady stream of objects that live for a while and then die. Both programs use the same random number generator and print the same checksum, which proves they did identical work.

Each language is written the way you would normally write it, so Go's items are values in a slice and Java's are records in an array. That is part of what is being compared.

**Setup**: a 16-CPU Linux machine with 15 GB of RAM, Go 1.27.5 and OpenJDK 27.0.1. Each run warms up first, then measures. Every number is the median of three runs.

### The Go program

```go
package main

import (
    "flag"
    "fmt"
    "math/bits"
    "runtime"
    "runtime/metrics"
    "strconv"
    "sync"
    "sync/atomic"
    "syscall"
    "time"
)

type Item struct {
    SKU        string
    Quantity   int
    PriceCents int64
}

type Order struct {
    ID         int64
    Customer   string
    Items      []Item
    TotalCents int64
}

var skus = []string{"BOOK-1", "PEN-2", "MUG-3", "LAMP-4"}

// rng is a small xorshift generator so Go and Java do identical work.
type rng uint64

func (r *rng) next(n int) int {
    x := uint64(*r)
    x ^= x << 13
    x ^= x >> 7
    x ^= x << 17
    *r = rng(x)
    return int((x >> 1) % uint64(n))
}

func newOrder(id int64, r *rng) *Order {
    items := make([]Item, 1+r.next(8))
    var total int64
    for i := range items {
        items[i] = Item{skus[r.next(len(skus))], 1 + r.next(5), int64(100 + r.next(9900))}
        total += int64(items[i].Quantity) * items[i].PriceCents
    }
    return &Order{id, "customer-" + strconv.Itoa(r.next(100_000)), items, total}
}

type result struct {
    checksum int64
    latency  [64 * 16]int64 // log-scaled histogram
    payload  []byte         // keeps the response buffer on the heap
    max      time.Duration
}

func bucket(ns int64) int {
    if ns < 16 {
        return int(ns)
    }
    exp := 63 - bits.LeadingZeros64(uint64(ns))
    return exp*16 + int((ns>>(exp-4))&15)
}

func bucketValue(b int) int64 {
    if b < 16 {
        return int64(b)
    }
    return int64(16+b%16) << (b/16 - 4)
}

func run(cache []atomic.Pointer[Order], workers, requests, rate int, seed uint64) []*result {
    results := make([]*result, workers)
    var wg sync.WaitGroup
    for w := range workers {
        res := &result{}
        results[w] = res
        wg.Add(1)
        go func() {
            defer wg.Done()
            r := rng(seed + uint64(w)*7919)
            batch := rate / 1000 / workers // requests per millisecond; 0 means no limit
            next := time.Now()
            for i := range requests / workers {
                if batch > 0 && i%batch == 0 {
                    next = next.Add(time.Millisecond)
                    time.Sleep(time.Until(next))
                }
                start := time.Now()
                order := newOrder(int64(i), &r)
                res.payload = make([]byte, 256+r.next(768))
                res.checksum += order.TotalCents
                if r.next(10) == 0 { // one order in ten survives in the cache
                    cache[r.next(len(cache))].Store(order)
                }
                if old := cache[r.next(len(cache))].Load(); old.TotalCents < 0 {
                    panic("corrupt order")
                }
                d := time.Since(start)
                res.latency[bucket(int64(d))]++
                res.max = max(res.max, d)
            }
        }()
    }
    wg.Wait()
    return results
}

func cpuSeconds() float64 {
    var u syscall.Rusage
    syscall.Getrusage(syscall.RUSAGE_SELF, &u)
    return float64(u.Utime.Nano()+u.Stime.Nano()) / 1e9
}

func read(name string) metrics.Value {
    s := []metrics.Sample{{Name: name}}
    metrics.Read(s)
    return s[0].Value
}

func main() {
    live := flag.Int("live", 100_000, "orders kept in the cache")
    requests := flag.Int("requests", 8_000_000, "measured requests")
    workers := flag.Int("workers", 8, "concurrent workers")
    rate := flag.Int("rate", 0, "requests per second (0 = as fast as possible)")
    flag.Parse()

    cache := make([]atomic.Pointer[Order], *live)
    r := rng(42)
    for i := range cache {
        cache[i].Store(newOrder(int64(i), &r))
    }
    run(cache, *workers, *requests/4, 0, 1) // warm-up, not measured

    var before, after runtime.MemStats
    runtime.ReadMemStats(&before)
    gcCPU := read("/cpu/classes/gc/total:cpu-seconds").Float64()
    idleCPU := read("/cpu/classes/gc/mark/idle:cpu-seconds").Float64()
    cpu, start := cpuSeconds(), time.Now()

    results := run(cache, *workers, *requests, *rate, 1000)

    elapsed, cpu := time.Since(start), cpuSeconds()-cpu
    runtime.ReadMemStats(&after)
    gcCPU = read("/cpu/classes/gc/total:cpu-seconds").Float64() - gcCPU

    var hist [64 * 16]int64
    var checksum, total int64
    var worst time.Duration
    for _, res := range results {
        checksum += res.checksum
        worst = max(worst, res.max)
        for b, n := range res.latency {
            hist[b] += n
            total += n
        }
    }
    percentile := func(p float64) int64 {
        var seen int64
        for b, n := range hist {
            seen += n
            if float64(seen) >= p*float64(total) {
                return bucketValue(b)
            }
        }
        return 0
    }
    var maxPause uint64
    cycles := after.NumGC - before.NumGC
    for i := range min(cycles, 256) {
        maxPause = max(maxPause, after.PauseNs[(after.NumGC+255-i)%256])
    }
    pauses := after.PauseTotalNs - before.PauseTotalNs

    idleCPU = read("/cpu/classes/gc/mark/idle:cpu-seconds").Float64() - idleCPU

    fmt.Printf("checksum=%d seconds=%.2f cpu=%.2f allocGB=%.1f p99us=%.1f p999us=%.1f maxms=%.2f",
        checksum, elapsed.Seconds(), cpu, float64(after.TotalAlloc-before.TotalAlloc)/1e9,
        float64(percentile(0.99))/1e3, float64(percentile(0.999))/1e3, worst.Seconds()*1e3)
    fmt.Printf(" cycles=%d pauseTotalMs=%.2f pauseMaxMs=%.3f gcCPU=%.2f gcIdleCPU=%.2f\n",
        cycles, float64(pauses)/1e6, float64(maxPause)/1e6, gcCPU, idleCPU)
}
```

### The Java program

```java
import com.sun.management.OperatingSystemMXBean;
import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicReferenceArray;
import java.util.concurrent.locks.LockSupport;

public class OrderLoad {
    record Item(String sku, int quantity, long priceCents) {}

    record Order(long id, String customer, Item[] items, long totalCents) {}

    static final String[] SKUS = {"BOOK-1", "PEN-2", "MUG-3", "LAMP-4"};

    /** A small xorshift generator so Go and Java do identical work. */
    static final class Rng {
        private long x;

        Rng(long seed) { x = seed; }

        int next(int n) {
            x ^= x << 13;
            x ^= x >>> 7;
            x ^= x << 17;
            return (int) ((x >>> 1) % n);
        }
    }

    static Order newOrder(long id, Rng r) {
        var items = new Item[1 + r.next(8)];
        long total = 0;
        for (int i = 0; i < items.length; i++) {
            items[i] = new Item(SKUS[r.next(SKUS.length)], 1 + r.next(5), 100 + r.next(9900));
            total += items[i].quantity() * items[i].priceCents();
        }
        return new Order(id, "customer-" + r.next(100_000), items, total);
    }

    static final class Result {
        long checksum;
        final long[] latency = new long[64 * 16]; // log-scaled histogram
        byte[] payload;                           // keeps the response buffer on the heap
        long max;
    }

    static int bucket(long ns) {
        if (ns < 16) return (int) ns;
        int exp = 63 - Long.numberOfLeadingZeros(ns);
        return exp * 16 + (int) ((ns >> (exp - 4)) & 15);
    }

    static long bucketValue(int b) {
        return b < 16 ? b : (long) (16 + b % 16) << (b / 16 - 4);
    }

    static ArrayList<Result> run(AtomicReferenceArray<Order> cache, int workers, int requests,
            int rate, long seed) throws InterruptedException {
        var results = new ArrayList<Result>();
        var threads = new ArrayList<Thread>();
        for (int w = 0; w < workers; w++) {
            var res = new Result();
            results.add(res);
            var r = new Rng(seed + w * 7919L);
            threads.add(Thread.ofPlatform().start(() -> {
                int batch = rate / 1000 / workers; // requests per millisecond; 0 means no limit
                long next = System.nanoTime();
                for (int i = 0; i < requests / workers; i++) {
                    if (batch > 0 && i % batch == 0) {
                        next += 1_000_000;
                        LockSupport.parkNanos(next - System.nanoTime());
                    }
                    long start = System.nanoTime();
                    Order order = newOrder(i, r);
                    res.payload = new byte[256 + r.next(768)];
                    res.checksum += order.totalCents();
                    if (r.next(10) == 0) { // one order in ten survives in the cache
                        cache.set(r.next(cache.length()), order);
                    }
                    if (cache.get(r.next(cache.length())).totalCents() < 0) {
                        throw new IllegalStateException("corrupt order");
                    }
                    long d = System.nanoTime() - start;
                    res.latency[bucket(d)]++;
                    res.max = Math.max(res.max, d);
                }
            }));
        }
        for (var t : threads) t.join();
        return results;
    }

    static long percentile(long[] hist, long total, double p) {
        long seen = 0;
        for (int b = 0; b < hist.length; b++) {
            seen += hist[b];
            if (seen >= p * total) return bucketValue(b);
        }
        return 0;
    }

    public static void main(String[] args) throws InterruptedException {
        int live = args.length > 0 ? Integer.parseInt(args[0]) : 100_000;
        int requests = args.length > 1 ? Integer.parseInt(args[1]) : 8_000_000;
        int workers = args.length > 2 ? Integer.parseInt(args[2]) : 8;

        int rate = args.length > 3 ? Integer.parseInt(args[3]) : 0; // requests per second

        var cache = new AtomicReferenceArray<Order>(live);
        var r = new Rng(42);
        for (int i = 0; i < live; i++) cache.set(i, newOrder(i, r));
        run(cache, workers, requests / 4, 0, 1); // warm-up, not measured

        var os = (OperatingSystemMXBean) ManagementFactory.getOperatingSystemMXBean();
        var mx = (ThreadMXBean) ManagementFactory.getThreadMXBean();
        long allocated = mx.getTotalThreadAllocatedBytes(); // JDK 21+
        long cpu = os.getProcessCpuTime(), start = System.nanoTime();
        System.out.println("MEASURE-START");

        var results = run(cache, workers, requests, rate, 1000);

        long elapsed = System.nanoTime() - start;
        cpu = os.getProcessCpuTime() - cpu;
        allocated = mx.getTotalThreadAllocatedBytes() - allocated;
        System.out.println("MEASURE-END");

        var hist = new long[64 * 16];
        long checksum = 0, total = 0, worst = 0;
        for (var res : results) {
            checksum += res.checksum;
            worst = Math.max(worst, res.max);
            for (int b = 0; b < hist.length; b++) {
                hist[b] += res.latency[b];
                total += res.latency[b];
            }
        }
        System.err.printf("checksum=%d seconds=%.2f cpu=%.2f allocGB=%.1f p99us=%.1f p999us=%.1f maxms=%.2f%n",
                checksum, elapsed / 1e9, cpu / 1e9, allocated / 1e9,
                percentile(hist, total, 0.99) / 1e3, percentile(hist, total, 0.999) / 1e3, worst / 1e6);
    }
}
```

Build and run them like this:

```bash
go build -o orderload .
GOMEMLIMIT=1GiB GOGC=off ./orderload -live 1000000 -requests 5000000 -rate 500000

javac OrderLoad.java
java -Xmx1g -XX:+UseZGC -Xlog:gc,gc+phases OrderLoad 1000000 5000000 8 500000
```

### How to read the numbers

- **CPU** is total CPU seconds of the process during measurement, application and GC together.
- **Peak memory** is the maximum resident set size of the whole process.
- **Worst request** is the slowest single request. It is timed from when a worker *starts* the request, so it does not include time a queued request would have waited behind a stall. Treat tail numbers as a lower bound.
- **Longest pause** is not measured identically. For Go it is the largest total stop-the-world time of one cycle (both pauses, including the time to stop goroutines), from the runtime's memory statistics. For Java it is the longest single `Pause` line in the GC log, which leaves out the time threads took to reach a safepoint.

### Test 1: a steady, realistic load

The service handles 500,000 requests per second, allocating about 450 MB per second, for 10 seconds. The cache holds one million orders (roughly 220 MB live in Java, 310 MB in Go).

| Configuration | CPU (s) | Peak memory (MB) | p99.9 (µs) | Worst request (ms) | Longest pause (ms) |
| --- | --- | --- | --- | --- | --- |
| Go, default (`GOGC=100`) | 17.6 | 577 | 17 | 2.1 | 0.24 |
| Go, `GOGC=off GOMEMLIMIT=1GiB` | 11.1 | 931 | 17 | 2.1 | 0.22 |
| Java G1, `-Xmx512m` | 8.5 | 579 | 4.1 | 83 | 72 |
| Java G1, `-Xmx1g` | 5.9 | 907 | 6.4 | 17 | 17 |
| Java Parallel, `-Xmx1g` | 5.2 | 700 | 4.1 | 6.7 | 6.4 |
| Java ZGC, `-Xmx1g` | 7.7 | 1304 | 5.6 | 0.19 | 0.03 |
| Java generational Shenandoah, `-Xmx1g` | 7.1 | 1100 | 5.4 | 0.31 | 0.29 |

With a small cache of 100,000 orders (about 25 MB live):

| Configuration | CPU (s) | Peak memory (MB) | p99.9 (µs) | Worst request (ms) | Longest pause (ms) |
| --- | --- | --- | --- | --- | --- |
| Go, default | 18.2 | 72 | 53 | 2.0 | 0.38 |
| Go, `GOGC=off GOMEMLIMIT=1GiB` | 7.8 | 933 | 18 | 3.1 | 0.20 |
| Java G1, `-Xmx128m` | 5.8 | 182 | 4.1 | 4.3 | 4.1 |
| Java G1, `-Xmx1g` | 4.1 | 613 | 6.4 | 5.5 | 5.4 |
| Java Parallel, `-Xmx1g` | 4.2 | 353 | 4.0 | 5.1 | 4.8 |
| Java ZGC, `-Xmx1g` | 5.5 | 984 | 6.1 | 5.5 | 0.02 |
| Java generational Shenandoah, `-Xmx1g` | 4.2 | 1064 | 8.7 | 0.41 | 0.26 |

What stands out:

- **Go's footprint is in a different class when the live set is small**: 72 MB, against 182 MB for the smallest Java configuration tested.
- **Go pays for it in CPU.** At default settings it used two to four times as much as Java here; with a 1 GiB limit, about 1.3 to 2 times as much. Part of the difference is Go marking on otherwise idle processors (about a third of the 18.2 seconds in the small-cache default run), which a busier machine would not have available to spend.
- **ZGC and Shenandoah had the lowest worst case** with the large cache: under a third of a millisecond. Go was consistently around 2 ms, far better than G1. The small cache did not show the same gap: ZGC's worst request there was 5.5 ms although its pauses stayed around 0.02 ms.
- **G1 at 512 MB was too tight.** It ran two full collections, hence the 83 ms. At 1 GB the worst case fell to 17 ms.
- **Go's longest pause is tiny (0.4 ms or less), but its worst request is 2 ms or more.** Pause time is not the same as latency: assists and GC workers competing for CPU do not show up as pauses.

### Test 2: allocating as fast as possible

Now the workers never wait: 40 million requests, flat out. This allocates about 36 GB at around 2 to 13 GB per second, far beyond most services. It is a stress test of throughput and of what happens when a collector falls behind.

Large cache (one million orders):

| Configuration | Time (s) | CPU (s) | Peak memory (MB) | Worst request (ms) | Trouble seen in the run |
| --- | --- | --- | --- | --- | --- |
| Go, `GOGC=50` | 15.5 | 212 | 631 | 43 | |
| Go, default | 10.9 | 144 | 860 | 25 | |
| Go, `GOGC=200` | 6.3 | 76 | 1688 | 6 | |
| Go, `GOGC=off GOMEMLIMIT=1GiB` | 8.4 | 108 | 968 | 15 | |
| Java G1, `-Xmx512m` | 3.9 | 40 | 579 | 108 | 4 full GCs |
| Java G1, `-Xmx1g` | 3.4 | 34 | 1105 | 106 | 3 full GCs |
| Java G1, default heap (about 3.8 GB) | 2.8 | 24 | 3763 | 31 | |
| Java Parallel, `-Xmx512m` | 3.4 | 30 | 579 | 98 | Old-generation collections |
| Java Parallel, `-Xmx1g` | 2.8 | 24 | 1099 | 121 | Old-generation collections |
| Java ZGC, `-Xmx1g` | 7.6 | 67 | 1395 | 35 | About 2,900 allocation stalls |
| Java ZGC, `-Xmx4g` | 5.4 | 50 | 4667 | 138 | About 250 allocation stalls |
| Java Shenandoah, `-Xmx1g` | 5.7 | 52 | 1125 | 155 | 57 degenerated, 14 full GCs |
| Java Shenandoah, `-Xmx4g` | 5.7 | 50 | 4330 | 353 | 14 degenerated, 4 full GCs |

Small cache (100,000 orders):

| Configuration | Time (s) | CPU (s) | Peak memory (MB) | Worst request (ms) |
| --- | --- | --- | --- | --- |
| Go, `GOGC=50` | 12.0 | 131 | 73 | 14 |
| Go, default | 7.2 | 79 | 75 | 3.4 |
| Go, `GOGC=200` | 5.2 | 56 | 183 | 3.2 |
| Go, `GOGC=off GOMEMLIMIT=1GiB` | 4.1 | 38 | 960 | 4.0 |
| Java G1, `-Xmx128m` | 3.2 | 30 | 195 | 17 |
| Java G1, `-Xmx1g` | 2.3 | 19 | 1055 | 6.8 |
| Java Parallel, `-Xmx128m` | 2.5 | 20 | 188 | 14 |
| Java Parallel, `-Xmx1g` | 2.3 | 19 | 1009 | 5.2 |
| Java ZGC, `-Xmx1g` | 4.3 | 35 | 1191 | 40 |
| Java Shenandoah, `-Xmx1g` | 3.4 | 32 | 1126 | 41 |

What stands out:

- **Java's generational collectors have far higher throughput under heavy allocation**: at comparable memory, G1 and Parallel finished in roughly a quarter to a half of Go's time.
- **Not all of that gap is GC.** A CPU profile of the Go program with little GC work (1 GiB limit, small cache, GC about 14% of CPU) showed about 27% of samples in `runtime.mallocgc`, the allocator. And the two compilers generate different code.
- **The roles reverse for worst-case latency.** With a large cache, Go's 25 ms at default settings beat every Java configuration here. Go slows allocating goroutines down gradually through mark assist. In most of the Java configurations the collector ran short of free space and had to stop or stall threads.
- **"Low-latency collector" does not mean low latency at any allocation rate.** ZGC's pauses stayed under 0.1 ms while its worst requests took 35 to 138 ms. Watch for stalls, not only pauses.
- **`GOGC` behaves as documented.** With the large cache, halving it to 50 raised GC CPU from 97 to 156 seconds; doubling it to 200 lowered it to 33 and used about twice the memory.

### Green Tea and compact headers, on and off

Both runtimes' newest changes can be switched off, which makes them easy to measure. From the flat-out test:

| Change | Cache | With | Without |
| --- | --- | --- | --- |
| Green Tea: GC CPU seconds | 100,000 | 42 | 51 |
| Green Tea: GC CPU seconds | 1,000,000 | 97 | 85 |
| Compact headers (G1, 1 GB): run time, s | 100,000 | 2.29 | 2.45 |
| Compact headers (G1, 1 GB): run time, s | 1,000,000 | 3.35 | 3.70 |

Green Tea cut GC CPU by about 17% with the small cache and *raised* it by about 13% with the large one. This synthetic cache of randomly linked objects is exactly the kind of case where batching by page can fail to pay off, and it is one workload on one machine. Measure yours. To compare, build with `GOEXPERIMENT=nogreenteagc`: the Go 1.26 notes expected this opt-out to disappear in 1.27, but 1.27.5 still accepts it.

Compact headers reduced allocated bytes by about 6% and run time by 6 to 10%.

### The limits of this benchmark

It is one synthetic workload. It has no I/O, few threads compared with a real server, a simple object graph, and no tuning beyond heap size. Use it to understand the *shape* of each collector's behaviour, then benchmark your own application with production-like load. To report latency properly, measure percentiles, not averages.

## Tuning

### Go: two settings

**`GOGC`** (default 100) sets how much the heap may grow relative to live data. Doubling it roughly doubles heap overhead and halves GC CPU cost. `GOGC=off` disables collection unless a memory limit is set.

**`GOMEMLIMIT`** (since Go 1.19) is a soft limit on all memory the runtime manages. As the heap approaches it, the GC runs more often to stay under.

Set them by environment variable or in code:

```go
package main

import (
    "fmt"
    "runtime/debug"
)

func main() {
    oldPercent := debug.SetGCPercent(200)  // same as GOGC=200
    oldLimit := debug.SetMemoryLimit(1 << 30) // same as GOMEMLIMIT=1GiB
    fmt.Println(oldPercent, oldLimit > 1<<40) // 100 true (when neither variable is set)
}
```

The patterns that work:

| Goal | Setting |
| --- | --- |
| Leave it alone | Default. Start here. |
| Less GC CPU, memory to spare | Raise `GOGC` (200 to 400) |
| Containers: stay under the limit | Add `GOMEMLIMIT` with 5 to 10% headroom |
| Service owns its whole container and memory use is well understood | `GOGC=off` plus `GOMEMLIMIT` |
| Memory is scarce, CPU is not | Lower `GOGC` (50) |

Two warnings:

- **Go does not set `GOMEMLIMIT` from your container limit.** Since Go 1.25 the runtime does take a container's CPU limit into account for `GOMAXPROCS`, but memory is up to you. Without it, a heap that doubles during a spike can get the process OOM-killed.
- **A limit smaller than your live data does not save you.** The GC would run constantly. The runtime caps GC CPU at about 50% and lets memory exceed the limit, so the program stays alive but can run about twice as slowly.

For a Kubernetes deployment:

```yaml
resources:
  limits:
    memory: 1Gi
env:
  - name: GOMEMLIMIT
    value: "900MiB"
```

### Java: choose a collector, size the heap

Start with these two decisions, and only then consider anything else.

| Your priority | Collector | Start with |
| --- | --- | --- |
| Balanced services (the default) | G1 | `-Xmx`, maybe `-XX:MaxGCPauseMillis` |
| Batch jobs, maximum throughput | Parallel | `-XX:+UseParallelGC` |
| Tail latency matters, heap has headroom | ZGC or generational Shenandoah | `-XX:+UseZGC` |
| Tiny single-threaded tool | Serial | `-XX:+UseSerialGC` |

The JVM does read container limits, but its default maximum heap is only **25%** of the available memory, which wastes most of a dedicated container:

```bash
java -XX:MaxRAMPercentage=75 -jar app.jar
```

Leave room for the memory outside the heap: metaspace, thread stacks, JIT code cache, direct buffers and the GC's own structures.

Other options worth knowing:

| Flag | Effect |
| --- | --- |
| `-Xms` = `-Xmx`, `-XX:+AlwaysPreTouch` | Commit memory up front for steadier latency |
| `-XX:MaxGCPauseMillis=50` | G1: aim for shorter pauses, at some throughput cost |
| `-XX:SoftMaxHeapSize=2g` | ZGC and Shenandoah: try to stay below this, expand only if needed |
| `-XX:+UseStringDeduplication` | Share identical string contents |
| `-XX:+HeapDumpOnOutOfMemoryError` | Keep evidence when you run out |

`SoftMaxHeapSize` is the closest thing Java has to `GOMEMLIMIT`, with the difference that `-Xmx` remains a hard ceiling: exceed it and you get an `OutOfMemoryError`, where Go would keep going past its soft limit.

Do not set the young generation size (`-Xmn`) with G1. It overrides the mechanism G1 uses to meet its pause target.

## Observability

Tune from data, not from habit.

### Go

`GODEBUG=gctrace=1` prints one line per cycle. This one is from the benchmark:

```
gc 14 @0.641s 11%: 0.085+33+0.023 ms clock, 1.3+86/130/131+0.37 ms cpu, 523->619->318 MB, 615 MB goal, 0 MB stacks, 0 MB globals, 16 P
```

| Field | Meaning |
| --- | --- |
| `gc 14 @0.641s` | Cycle number and time since start |
| `11%` | Share of available CPU used by the GC since start |
| `0.085+33+0.023 ms clock` | STW pause, concurrent marking, STW pause |
| `86/130/131` | Mark CPU time: assists / background / idle |
| `523->619->318 MB` | Heap at start, at end, and live |
| `615 MB goal` | The target from the pacer formula |

Large assist numbers mean allocation is outrunning background marking.

In a running service, export `runtime/metrics`:

```go
package main

import (
    "fmt"
    "runtime"
    "runtime/metrics"
)

var sink []byte

func main() {
    for range 100_000 {
        sink = make([]byte, 10_240)
    }
    runtime.GC()

    samples := []metrics.Sample{
        {Name: "/gc/heap/live:bytes"},
        {Name: "/gc/heap/goal:bytes"},
        {Name: "/gc/cycles/total:gc-cycles"},
        {Name: "/cpu/classes/gc/total:cpu-seconds"},
        {Name: "/sched/pauses/total/gc:seconds"},
    }
    metrics.Read(samples)
    for _, s := range samples {
        switch s.Value.Kind() {
        case metrics.KindUint64:
            fmt.Println(s.Name, s.Value.Uint64())
        case metrics.KindFloat64:
            fmt.Println(s.Name, s.Value.Float64())
        case metrics.KindFloat64Histogram:
            var n uint64
            for _, c := range s.Value.Float64Histogram().Counts {
                n += c
            }
            fmt.Println(s.Name, "pauses recorded:", n)
        }
    }
}
```

To find what allocates, use `pprof`:

```bash
# total allocations since start: what drives GC frequency
go tool pprof -sample_index=alloc_space http://localhost:6060/debug/pprof/heap
# memory held right now: what drives marking cost
go tool pprof -sample_index=inuse_space http://localhost:6060/debug/pprof/heap
```

(Those endpoints require importing `net/http/pprof` and serving on a port that is not public.) `go tool trace` shows GC phases and assists on a timeline.

### Java

Unified logging is built in and cheap enough for production:

```bash
java -Xlog:gc*:file=gc.log:time,uptime,level,tags:filecount=5,filesize=20M -jar app.jar
```

A young collection line reads as occupancy before, after, (committed heap) and duration:

```
[0.938s][info][gc] GC(27) Pause Young (Normal) (G1 Evacuation Pause) 798M->314M(885M) 12.089ms
```

Words to search for: `Pause Full`, `Evacuation Failure`, `Allocation Stall` (ZGC), `Degenerated GC` (Shenandoah).

The same figures are available in-process:

```java
import java.lang.management.ManagementFactory;

public class GcStats {
    static byte[] sink;

    public static void main(String[] args) {
        for (int i = 0; i < 200_000; i++) sink = new byte[10_240];

        for (var gc : ManagementFactory.getGarbageCollectorMXBeans()) {
            // e.g. "G1 Young Generation: 29 collections, 21 ms"; values vary
            System.out.println(gc.getName() + ": " + gc.getCollectionCount()
                    + " collections, " + gc.getCollectionTime() + " ms");
        }
        var heap = ManagementFactory.getMemoryMXBean().getHeapMemoryUsage();
        System.out.println("used MB: " + (heap.getUsed() >> 20));
    }
}
```

For deeper work, use **JDK Flight Recorder** (`-XX:StartFlightRecording`) with JDK Mission Control, which records allocation hot spots and every pause, and `jcmd <pid> GC.heap_info` or `jcmd <pid> GC.class_histogram` for a quick look at a live process. The histogram triggers a full GC, so use it carefully.

## Reducing GC Pressure

The same principle works in both languages: allocate less, and keep less alive.

### In Go

**Preallocate when you know the size.** Growing a slice or map reallocates and copies.

```go
items := make([]Item, 0, len(lines))
byID := make(map[int64]*Order, len(rows))
```

**Prefer values over pointers** for small structs. `[]Item` is one object with no indirection; `[]*Item` is one plus one per element.

**Keep big data pointer-free.** The GC does not scan memory that contains no pointers. An index map such as `map[int64]int32` pointing into a slice costs far less to mark than `map[string]*Order`. Within a struct, putting pointer fields first lets scanning stop earlier.

**Reuse temporary buffers with `sync.Pool`:**

```go
var buffers = sync.Pool{
    New: func() any { return new(bytes.Buffer) },
}

func renderInvoice(w io.Writer, inv Invoice) error {
    buf := buffers.Get().(*bytes.Buffer)
    buf.Reset()
    defer buffers.Put(buf)

    fmt.Fprintf(buf, "Invoice %s: %d cents\n", inv.ID, inv.TotalCents)
    _, err := w.Write(buf.Bytes())
    return err
}
```

The pool may drop its contents at any GC, so it is for reuse, not for caching. Do not use the buffer after putting it back.

**Use `strings.Builder` and `strconv`** instead of `+=` in loops and `fmt.Sprintf` on hot paths.

### In Java

**Let the JIT help.** Small methods inline, and inlined objects can be scalar-replaced. Do not pool small objects "to help the GC": a pooled object gets promoted to the old generation, where it is more expensive than a fresh one that dies young. Pool things that are costly to create, such as [database connections](/blog/java-connection-pooling-libraries) and large buffers.

**Avoid accidental boxing.**

```java
Long total = 0L;                       // allocates on almost every iteration
for (long price : prices) total += price;

long sum = 0;                          // allocates nothing
for (long price : prices) sum += price;
```

**Size collections up front** (`new ArrayList<>(n)`, `HashMap.newHashMap(n)` since Java 19), and use primitive arrays or primitive streams for large numeric data.

**Keep humongous allocations in mind with G1.** Objects over half a region take a slower path; chunk very large arrays or raise `-XX:G1HeapRegionSize`.

## Finalizers, Cleanups and Weak References

Neither GC closes your files or sockets promptly. Use `defer f.Close()` in Go and [try-with-resources](/blog/prefer-try-with-resources-over-try-finally-in-java) in Java. Cleanup hooks are a safety net, not a resource manager, because nothing guarantees when, or whether, they run.

Both languages moved away from finalizers, which can resurrect objects and delay reclamation ([JavaScript's Deja Vu](/blog/javascripts-deja-vu-repeating-javas-finalization-mistake) tells that story). Java's `finalize()` is deprecated for removal; use `Cleaner`. In Go, prefer `runtime.AddCleanup` and the `weak` package (both since Go 1.24) over `runtime.SetFinalizer`.

```go
package main

import (
    "fmt"
    "runtime"
    "time"
    "weak"
)

type Report struct{ body []byte }

func main() {
    report := &Report{body: make([]byte, 1<<20)}
    ref := weak.Make(report) // does not keep the report alive

    released := make(chan string)
    runtime.AddCleanup(report, func(name string) {
        released <- name // runs after the report is found unreachable
    }, "monthly-report")

    fmt.Println(ref.Value() != nil) // true
    runtime.KeepAlive(report)       // last use of the report

    runtime.GC()
    select {
    case name := <-released:
        fmt.Println("cleaned:", name) // cleaned: monthly-report
    case <-time.After(time.Second):
        fmt.Println("cleanup has not run yet")
    }
    fmt.Println(ref.Value() != nil) // false
}
```

```java
import java.lang.ref.Cleaner;
import java.lang.ref.WeakReference;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

public class CleanupDemo {
    static final Cleaner CLEANER = Cleaner.create();

    record Report(byte[] body) {}

    public static void main(String[] args) throws InterruptedException {
        var report = new Report(new byte[1 << 20]);
        var ref = new WeakReference<>(report); // does not keep the report alive

        var released = new CountDownLatch(1);
        // The action must not capture `report`, or it would never become unreachable.
        CLEANER.register(report, released::countDown);

        System.out.println(ref.get() != null); // true
        report = null;

        System.gc(); // a request, not a command; used here only for the demo
        System.out.println(released.await(1, TimeUnit.SECONDS)); // true
        System.out.println(ref.get() != null); // false
    }
}
```

Java also has `SoftReference` (cleared only under memory pressure) and `PhantomReference`. Go has no equivalent of a soft reference. For real caches in either language, a size-bounded cache with an eviction policy is more predictable.

## Memory Leaks With a Garbage Collector

A GC frees what is unreachable. A leak is memory that is **reachable but no longer wanted**.

### Go: leaked goroutines

A blocked goroutine is never collected, and neither is anything its stack references.

```go
package main

import (
    "os"
    "runtime/pprof"
    "time"
)

func fetchPrice(sku string) int {
    time.Sleep(10 * time.Millisecond)
    return len(sku) * 100
}

func priceWithTimeout(sku string) (int, bool) {
    result := make(chan int) // bug: unbuffered
    go func() {
        result <- fetchPrice(sku) // blocks forever if nobody receives
    }()
    select {
    case p := <-result:
        return p, true
    case <-time.After(time.Millisecond):
        return 0, false // the goroutine above is now leaked
    }
}

func main() {
    for range 100 {
        priceWithTimeout("BOOK-1")
    }
    time.Sleep(100 * time.Millisecond)
    // Go 1.27+: asks the GC which goroutines can never be woken again.
    pprof.Lookup("goroutineleak").WriteTo(os.Stdout, 1)
}
```

The output starts with `goroutineleak profile: total 100` and points at the line that blocks. The fix is `make(chan int, 1)`, so the send always succeeds.

This [goroutine leak profile](https://go.dev/doc/go1.27), generally available in Go 1.27, is a neat use of the garbage collector: if the channel a goroutine is blocked on is not reachable from any goroutine that can still run, nothing can ever wake it. It can miss goroutines blocked on channels that are still reachable, for example through a global.

### Go: a small slice holding a large array

```go
package main

import (
    "fmt"
    "runtime"
    "slices"
)

func heapMB() uint64 {
    runtime.GC()
    var m runtime.MemStats
    runtime.ReadMemStats(&m)
    return m.HeapAlloc >> 20
}

func header(file []byte) []byte { return file[:16] } // keeps all of file alive

func headerCopy(file []byte) []byte { return slices.Clone(file[:16]) }

func main() {
    kept := header(make([]byte, 64<<20))
    fmt.Println("subslice:", heapMB(), "MB") // subslice: 64 MB
    runtime.KeepAlive(kept)

    kept = headerCopy(make([]byte, 64<<20))
    fmt.Println("copy:", heapMB(), "MB") // copy: 0 MB
    runtime.KeepAlive(kept)
}
```

Substrings of a large string behave the same way; `strings.Clone` detaches them.

### Java: views, thread locals and forgotten listeners

Java's `subList` is a view that keeps the whole parent list alive. Copy it if you keep it:

```java
List<Order> recent = new ArrayList<>(allOrders.subList(0, 10));
```

`ThreadLocal` values on pooled threads live as long as the thread does. Always remove them:

```java
static final ThreadLocal<RequestContext> CONTEXT = new ThreadLocal<>();

void handle(Request request) {
    CONTEXT.set(RequestContext.of(request));
    try {
        process(request);
    } finally {
        CONTEXT.remove();
    }
}
```

The other usual suspects are static collections that only grow, listeners that are registered and never removed, [non-static inner classes](/blog/prefer-static-member-classes-over-non-static-member-classes) holding their outer instance, and class loader leaks on redeploy. [Eliminate Obsolete References in Java](/blog/eliminate-obsolete-references-in-java) goes deeper.

### In both: maps do not give memory back

Deleting entries from a Go map or a Java `HashMap` does not shrink its internal table. If a map once held ten million entries, copy the survivors into a new one to reclaim the space.

### Finding the leak

- **Go**: take two `inuse_space` heap profiles some minutes apart and compare with `go tool pprof -base first.pb.gz second.pb.gz`. Check the goroutine count too.
- **Java**: take a heap dump (`jcmd <pid> GC.heap_dump app.hprof`) and open it in Eclipse MAT. Look at the dominator tree and the paths to GC roots.

## Myths and Pitfalls

| Claim | Reality |
| --- | --- |
| "Go has no GC pauses" | It has two short stop-the-world pauses per cycle, plus assists that slow allocating goroutines |
| "Java GC means long pauses" | ZGC and Shenandoah pauses are typically well under a millisecond |
| "Short pauses mean low latency" | ZGC paused under 0.1 ms above while requests stalled for up to 138 ms |
| "Go uses less memory, always" | With a small live set, yes, clearly. With 220 to 310 MB live, configurations of both sat around 580 MB |
| "Calling `System.gc()` or `runtime.GC()` helps" | It costs a full cycle and usually fights the heuristics. Leave it out of production code |
| "Setting references to `null` or `nil` helps" | Rarely needed. It matters only for long-lived containers, such as a slot in a custom array-backed stack |
| "A bigger heap is always better" | Usually for throughput; not necessarily for worst-case stalls, as the 4 GB ZGC and Shenandoah runs showed |
| "Go is not generational, so it is primitive" | It is a different trade: no permanent barrier cost and a simpler runtime, paid for by re-marking long-lived data |

One Go-specific operational note: on Linux, aggressive transparent huge page settings can inflate a Go process's memory. The [GC guide](https://go.dev/doc/gc-guide) recommends `defrag` set to `defer` or `defer+madvise`, and `max_ptes_none` set to 0. Background on pages is in [Virtual Memory Explained](/blog/virtual-memory-explained).

## A Short History

| Year | Go | Java |
| --- | --- | --- |
| 2015 | 1.5: concurrent collector | |
| 2017 | 1.8: hybrid write barrier, sub-millisecond pauses become normal | 9: G1 becomes default, `Cleaner` added |
| 2018-2019 | | 11: ZGC (experimental), Epsilon; 12: Shenandoah |
| 2020 | 1.14: asynchronous preemption | 14: CMS removed; 15: ZGC and Shenandoah production-ready |
| 2022 | 1.18: new pacer; 1.19: `GOMEMLIMIT` | 18: finalization deprecated for removal |
| 2023 | | 21: generational ZGC |
| 2025 | 1.24: `weak`, `AddCleanup`; 1.25: Green Tea experiment | 24: non-generational ZGC removed; 25: generational Shenandoah and compact headers become production features |
| 2026 | 1.26: Green Tea default; 1.27: faster small allocations, leak profile | 26: G1 second card table; 27: G1 default everywhere, compact headers on by default |

## Which Should You Care About?

Few teams should pick a language on GC alone. But if memory behaviour is a real constraint, this is a fair guide.

**Go's collector fits well when:**

- Many small services or sidecars share machines and footprint is money.
- You want low pauses with no tuning expertise.
- Your code can keep objects few and values flat.
- The live heap is modest relative to the memory available.

**Java's collectors fit well when:**

- The workload allocates heavily and throughput matters.
- You hold large long-lived data sets and churn short-lived objects, which is what generations are for.
- Heaps are very large and you need compaction and sub-millisecond pauses, with headroom to give.
- You want to choose the trade-off per application.

**Cheat sheet**

| Symptom | Go | Java |
| --- | --- | --- |
| Too much CPU in GC | Raise `GOGC`; reduce allocations | Bigger heap; check promotion rate; try Parallel for batch |
| Memory too high | Lower `GOGC`; set `GOMEMLIMIT` | Lower `-Xmx` or `SoftMaxHeapSize`; check compact headers are on |
| OOM-killed in a container | Set `GOMEMLIMIT` below the limit | Set `MaxRAMPercentage`; account for off-heap memory |
| Latency spikes | Look for assists in `gctrace`; allocate less | Look for full GCs and stalls; add headroom; consider ZGC |
| Memory grows forever | Heap and goroutine profiles | Heap dump and dominator tree |

## Conclusion

Go and Java answer the same question with different priorities. Go's runtime is deliberately small: one non-moving, non-generational, concurrent collector, two settings, values instead of objects, and short pauses out of the box. Java's is a toolbox of sophisticated moving collectors that turn spare memory into throughput, or into pauses that barely register.

The measurements bear that out. Go used the least memory with a small live set and kept its worst case modest with no tuning, at a higher CPU cost. Java's generational collectors handled heavy allocation in a fraction of the time, and ZGC and Shenandoah had the lowest worst case at a realistic load, while both could stall badly when starved of headroom.

Whichever you use, the sequence is the same: **measure, allocate less, give the collector enough room, and only then touch the settings.**

## Sources

- [A Guide to the Go Garbage Collector](https://go.dev/doc/gc-guide)
- [Go 1.26 Release Notes](https://go.dev/doc/go1.26) and [Go 1.27 Release Notes](https://go.dev/doc/go1.27)
- [The Green Tea Garbage Collector](https://go.dev/blog/greenteagc)
- [Getting to Go: The Journey of Go's Garbage Collector](https://go.dev/blog/ismmkeynote)
- [Eliminate STW stack re-scanning (design proposal)](https://github.com/golang/proposal/blob/master/design/17503-eliminate-rescan.md)
- [HotSpot GC Tuning Guide: Ergonomics](https://docs.oracle.com/en/java/javase/25/gctuning/ergonomics.html)
- [Performance Improvements in JDK 26](https://inside.java/2026/06/09/jdk-26-performance-improvements/) and [in JDK 27](https://inside.java/2026/09/28/performance-update-jdk27/)
- [JEP 522: G1 throughput](https://openjdk.org/jeps/522), [JEP 523: G1 as default everywhere](https://openjdk.org/jeps/523), [JEP 534: compact object headers by default](https://openjdk.org/jeps/534)
