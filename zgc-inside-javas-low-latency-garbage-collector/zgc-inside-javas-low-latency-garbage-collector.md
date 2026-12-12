---
title: "ZGC: Inside Java's Low-Latency Garbage Collector"
date: 2026-12-12
summary: How ZGC keeps Java pauses under a millisecond on any heap size, covering colored pointers, load barriers, generational ZGC, tuning and trade-offs.
tag: java, garbage-collection, zgc, jvm, performance
draft: false
related: types-of-garbage-collectors-in-java,shenandoah-gc,want-a-faster-java-program-meet-epsilon-gc-and-its-dangerous-tradeoffs,latency-percentiles-explained,virtual-memory-explained
---

## Introduction

ZGC (the Z Garbage Collector) is HotSpot's low-latency collector: it keeps application pauses under a millisecond whether the heap is 8 MB or 16 TB. It gets there by doing almost all of its work, including moving objects to defragment the heap, while application threads keep running.

Most garbage collectors stop the application at some point to do work that grows with the heap or the number of live objects. On a large heap those stop-the-world pauses can stretch to hundreds of milliseconds or seconds, which shows up directly as tail latency in a service. ZGC's pauses do only a fixed, small amount of work (mostly scanning thread stacks), so pause time stays flat as the heap grows.

The price is paid elsewhere: some throughput to the barriers that make concurrent work safe, extra CPU for concurrent GC threads, and the need for heap headroom so the application can keep allocating while a collection runs. The rest of this article explains how ZGC works, how it has evolved, and when that trade is worth making.

Enable it with one flag:

```
java -XX:+UseZGC -Xmx16g -jar app.jar
```

## History: from experiment to the only ZGC there is

ZGC shipped as an experiment in JDK 11 (2018), became production-ready in JDK 15 (2020), and was rebuilt as a generational collector in JDK 21 (2023). Since JDK 24 the generational design is the only one: the original single-generation mode has been deleted. G1 is still HotSpot's default collector (JDK 27 made it the default in every environment), so ZGC remains an opt-in choice.

| JDK | Released | What changed for ZGC |
| --- | --- | --- |
| 28 | GA planned March 2027 | [JEP 545](https://infoq.com/news/2026/11/jep-545-jdk-28): heap memory is acquired and pre-touched by concurrent worker threads instead of on the startup path; on Linux 6.1+ small OS pages are upgraded to 2 MB pages in the background |
| 26 | March 2026 | [NUMA-aware relocation](https://inside.java/2025/10/24/zgc-numa-aware-relocation/): objects are moved to memory on the same NUMA node; expired ZGC options removed |
| 25 (LTS) | September 2025 | [Page allocation overhaul](https://bugs.openjdk.org/browse/JDK-8350441): a mapped cache replaces the page cache to fight fragmentation, and allocation prefers the local NUMA node |
| 24 | March 2025 | [JEP 490](https://openjdk.org/jeps/490): non-generational mode removed; `-XX:-ZGenerational` is ignored with a warning |
| 23 | September 2024 | [JEP 474](https://openjdk.org/jeps/474): generational mode becomes the default; non-generational deprecated |
| 21 (LTS) | September 2023 | [JEP 439](https://openjdk.org/jeps/439): Generational ZGC added behind `-XX:+ZGenerational` |
| 18 | March 2022 | String deduplication; Linux/PowerPC port |
| 17 (LTS) | September 2021 | GC thread count scales dynamically; macOS/AArch64 |
| 16 | March 2021 | Concurrent thread-stack scanning ([JEP 376](https://openjdk.org/jeps/376)); in-place relocation; Windows/AArch64 |
| 15 | September 2020 | Production-ready ([JEP 377](https://openjdk.org/jeps/377)); better NUMA awareness; compressed class pointers |
| 14 | March 2020 | macOS and Windows ports; heaps as small as 8 MB |
| 13 | September 2019 | Max heap raised from 4 TB to 16 TB; returning unused memory to the OS; `SoftMaxHeapSize` |
| 12 | March 2019 | Concurrent class unloading |
| 11 (LTS) | September 2018 | First release, experimental, Linux/x64 only ([JEP 333](https://openjdk.org/jeps/333)) |

The per-release details for JDK 11 to 23 come from the [ZGC project wiki](https://wiki.openjdk.org/display/zgc/Main). Two themes run through the list. Early releases moved every remaining piece of pause-time work (class unloading, then thread stacks) into concurrent phases. Later releases went after ZGC's costs: CPU and memory overhead through generations, and startup time through JEP 545.

## Core design: colored pointers and barriers

ZGC can move objects while the application is using them because every reference carries a little state about itself, and every load of a reference from the heap checks that state. The two mechanisms are colored pointers and load barriers, and since JDK 21 they are joined by store barriers.

### Concurrent, region-based, compacting

The heap is divided into regions (ZGC calls them pages), and each collection picks the most fragmented ones, copies their live objects elsewhere and frees the whole region. Compaction keeps the heap free of holes, so allocation stays a simple pointer bump inside a thread-local buffer. The catch is that compaction normally needs the world stopped, because application threads may hold references to an object at the moment it moves.

ZGC does marking, relocation, reference processing, class unloading and thread-stack scanning concurrently. Its pauses only synchronize phase changes, so their length depends on neither heap size nor live-set size.

### Colored pointers

A 64-bit reference has far more bits than any real heap address needs. ZGC uses some of the spare bits as metadata (the pointer's color) that records how far that reference has been processed in the current GC cycle: whether it has been marked, and whether it is known to point at an object's current location.

At each phase change the GC declares which color is "good". A reference whose color is not good might point to a stale copy or to an object that has not been marked yet, so it must be fixed before use. Recoloring is how ZGC invalidates every reference in the heap at once without touching any of them: it simply changes the definition of good.

The original design placed four metadata bits (two mark bits, a remapped bit and a finalizable bit) above the address. To make any color dereferenceable, it mapped the same physical heap at three virtual addresses. That trick had costs: tools such as `ps` reported about three times the real memory use, and the address-bit budget capped the heap at 16 TB. Generational ZGC moved the metadata to the low-order bits and dropped multi-mapping, which removed both problems ([JEP 439](https://openjdk.org/jeps/439)).

### Load barriers

A load barrier is a short sequence the JIT compiler inserts wherever a reference is loaded from a heap field. It is not needed when a reference is copied between local variables or used to call a method; only the read out of the heap is guarded.

```java
Object o = holder.field;   // load barrier inserted here
Object p = o;              // no barrier
o.hashCode();              // no barrier
```

The fast path checks the loaded pointer's color. On x64 a single shift can both test whether the pointer needs work and strip the metadata bits, so a good pointer costs only a few instructions. A bad pointer takes the slow path: the barrier marks the object, relocates it, or looks up its new address, depending on the phase.

The slow path then self-heals: it writes the corrected, good-colored pointer back into the field it was loaded from. The next load of that field takes the fast path, so the cost of fixing a reference is paid once per reference per cycle, not once per access.

### Forwarding tables

When ZGC moves an object, it records the old-to-new address mapping in a forwarding table kept outside the heap, one per relocated region. Because the mapping lives off-heap, a region can be reused as soon as its live objects are copied out, even though stale references to it still exist. Those references are fixed lazily by load barriers or eagerly during the next marking.

### Store barriers (generational ZGC)

Generational ZGC adds a barrier on reference stores. The store barrier records old-to-young pointers in the remembered set and performs snapshot-at-the-beginning marking of the overwritten value. Moving marking work from loads to stores keeps the load barrier's fast path small, and the store barrier has a fast path inlined in compiled code plus a buffered medium path, so the expensive C++ slow path runs only when a buffer fills.

References held in thread stacks and registers are "colorless" in generational ZGC: they are plain addresses. Barriers add color when a reference is stored into the heap and strip it when one is loaded.

## A collection cycle, step by step

Each ZGC collection stops the application three times, and each stop only switches the collector from one phase to the next. Everything whose cost grows with heap size or live objects happens in the concurrent phases between them.

![ZGC Collection Cycle - 3 Pauses, 3 Concurrent Phases](/images/posts/zgc-inside-javas-low-latency-garbage-collector/zgc-inside-javas-low-latency-garbage-collector.png)

1. **Pause Mark Start.** The GC declares a new good color for marking and starts the cycle. Since JDK 16, thread stacks are processed concurrently ([JEP 376](https://openjdk.org/jeps/376)), so this pause no longer walks every stack.
2. **Concurrent mark.** GC threads trace the object graph from the roots and mark every reachable object. The same traversal fixes pointers left stale by the previous cycle's relocation, so ZGC needs no separate remap phase.
3. **Pause Mark End.** A short synchronization confirms that marking is complete. If threads still hold unfinished mark work, marking resumes concurrently and the pause is retried.
4. **Concurrent prepare.** The GC clears dead soft, weak and phantom references, unloads classes that are no longer reachable, and picks the relocation set: the pages with the least live data, where copying frees the most memory per byte moved.
5. **Pause Relocate Start.** The good color flips to mark the start of relocation, which makes every pointer into the relocation set "bad" at once.
6. **Concurrent relocate.** GC threads copy live objects out of the relocation set and record each move in a forwarding table. If an application thread loads a pointer to an object that has not moved yet, its load barrier copies the object itself; if two threads race, an atomic update of the forwarding entry decides which copy wins.

After relocation, stale pointers to old copies may remain in the heap. Load barriers fix any the application touches, and the next cycle's marking fixes the rest. The three pauses appear in `-Xlog:gc*` output by these names, so their durations are easy to check.

## Generational ZGC

Generational ZGC keeps the sub-millisecond pauses and cuts the cost of getting them. In the Cassandra benchmark reported in [JEP 439](https://openjdk.org/jeps/439), it delivered four times the throughput of non-generational ZGC with a quarter of the heap.

### Why generations matter for a concurrent collector

Non-generational ZGC marked the entire live set on every cycle, even when nearly all reclaimable garbage was short-lived. With a large live set and a high allocation rate, each cycle took long enough that the application could run out of headroom before it finished. When that happens the allocating thread must wait for the GC, an allocation stall, which is ZGC's equivalent of a long pause.

The weak generational hypothesis says most objects die young. Collecting the young generation often and the old generation rarely reclaims most garbage while touching only a small part of the heap, so each cycle finishes faster and needs less headroom and CPU.

### Young and old collections

The heap is split logically into a young and an old generation, and each is collected independently. Regions are not fixed to a generation: a region becomes young or old when it is allocated, so the generations grow and shrink with the workload rather than being sized up front.

- **Young (minor) collection:** marks from the thread stacks and other roots plus every old-to-young pointer in the remembered set. It then relocates surviving objects to fresh young regions, or promotes them to the old generation once they have survived enough cycles.
- **Old (major) collection:** marks the old generation using snapshot-at-the-beginning. It always runs alongside a young collection, which discovers old-generation references held by young objects and hands them to the old marking.
- **Dense regions:** a young region where most objects are still alive is expensive to evacuate. ZGC can age it in place, keeping it as a survivor region or promoting the whole region to old, without copying anything.
- **Large objects:** these can be allocated in the young generation too. Short-lived ones die there cheaply; long-lived ones are promoted by relabelling the region.

An explicit `System.gc()` first runs a young collection that promotes all survivors, then collects the old generation, so the result is a full collection of both.

### Remembered set

A young collection must find old objects that point into the young generation without scanning the old generation. ZGC's store barrier records the address of every field that receives such a pointer in per-region bitmaps. G1 and most generational collectors instead use card tables, where one byte covers a 512-byte chunk of heap; ZGC's bitmaps record exact field addresses.

Each region keeps two bitmaps. At the start of a young collection they are swapped atomically: the GC processes the old set while application threads write to a clean one, so nobody waits for clearing.

### Visible differences

Monitoring tools see two memory pools, "ZGC Young Generation" and "ZGC Old Generation". Collections are reported through four memory managers: "ZGC Minor Cycles", "ZGC Minor Pauses", "ZGC Major Cycles" and "ZGC Major Pauses" ([CSR for JEP 490](https://bugs.openjdk.org/browse/JDK-8341693)). Dashboards built on the older single-pool names need updating.

## Memory layout: pages, address space and uncommit

ZGC manages the heap as pages in three size classes, built from 2 MB granules, and it returns unused memory to the operating system by default.

| Page class | Page size | Objects it holds |
| --- | --- | --- |
| Small | 2 MB | Up to 256 KB |
| Medium | Typically 32 MB on larger heaps | Over 256 KB, up to 4 MB |
| Large | A multiple of 2 MB, sized to the object | One object over 4 MB |

Small and medium pages are filled by bump-pointer allocation, and each relocation cycle picks the sparsest pages to evacuate. A large page holds exactly one object and is never copied: when the object dies, the page is freed, and generational ZGC promotes a surviving one by relabelling the page.

### Virtual address space

At startup ZGC reserves a contiguous virtual address range 16 times the maximum heap size ([JEP 545 draft](https://openjdk.org/jeps/8329758)). Reserving address space is nearly free; only committed pages use physical memory. The spare virtual space lets ZGC place pages wherever it likes, which keeps large allocations possible even when committed memory is fragmented.

JDK 25 reworked page allocation around a [mapped cache](https://bugs.openjdk.org/browse/JDK-8350441) that holds ranges of mapped memory rather than whole pages. Adjacent free ranges merge, so medium and large allocations succeed more often without unmapping and remapping memory, which costs TLB shootdowns. The same change keeps one cache per NUMA node, so allocations stay on the node local to the allocating thread instead of being interleaved every 2 MB.

### Returning memory to the OS

ZGC uncommits memory that has gone unused for `ZUncommitDelay` seconds (default 300) and never shrinks the heap below `-Xms`. Setting `-Xms` equal to `-Xmx` disables uncommit implicitly; `-XX:-ZUncommit` disables it explicitly. On Linux, uncommit needs hole-punching support in the kernel: 3.5 or later for tmpfs and 4.3 or later for hugetlbfs.

### Heap size limits

ZGC runs on heaps from 8 MB (since JDK 14) up to the documented maximum of 16 TB. That ceiling came from the old multi-mapped pointer layout; generational ZGC's design no longer imposes it ([JEP 439](https://openjdk.org/jeps/439)). ZGC does not use compressed object pointers, so references take 8 bytes each, though compressed class pointers have been supported since JDK 15.

## Tuning and observability

ZGC is designed to need little tuning, and the one setting that matters most is the maximum heap size. The heap must hold the live set plus enough headroom to absorb allocations while a collection runs; more headroom means fewer collections and less risk of allocation stalls.

A sensible starting point:

```
java -XX:+UseZGC -Xmx16g \
     -Xlog:gc*:file=gc.log:time,uptime:filecount=5,filesize=20m \
     -jar app.jar
```

### The flags that matter

| Flag | Default | What it does |
| --- | --- | --- |
| `-XX:+UseZGC` | Off (G1 is default) | Selects ZGC; generational is the only mode since JDK 24 |
| `-Xmx` | Ergonomic | Hard heap limit and the main tuning knob |
| `-XX:SoftMaxHeapSize` | Equal to `-Xmx` | Soft limit ZGC aims to stay under; it may grow up to `-Xmx` rather than stall the application |
| `-Xms` | Ergonomic | Initial and minimum committed heap |
| `-XX:+AlwaysPreTouch` | Off | Touches all heap memory at startup: slower start, no page-fault cost later |
| `-XX:ConcGCThreads` | Dynamic since JDK 17 | Caps concurrent GC threads; usually best left alone |
| `-XX:-ZUncommit` | Uncommit on | Stops ZGC returning unused memory to the OS |
| `-XX:ZUncommitDelay` | 300 seconds | How long memory must be idle before it is uncommitted |
| `-XX:+UseLargePages` | Off | Backs the heap with explicit 2 MB huge pages (hugetlbfs on Linux) |
| `-XX:+UseTransparentHugePages` | Off | Uses transparent huge pages; Linux kernel 4.7 or later |

For example, `-Xmx5g -XX:SoftMaxHeapSize=4g` tells ZGC to plan around a 4 GB heap but allows it to use up to 5 GB temporarily when it cannot keep up ([Oracle GC tuning guide](https://docs.oracle.com/en/java/javase/24/gctuning/z-garbage-collector.html)). This is a useful way to keep memory use modest while leaving an emergency buffer against stalls.

### Configurations for the lowest latency

For the most predictable latency, set `-Xms` equal to `-Xmx`, add `-XX:+AlwaysPreTouch`, and back the heap with large pages. Large pages need setup by root: on x86 Linux each is 2 MB, so a 16 GB heap needs 8192 of them, and Oracle's example reserves 9216 to leave room for other JVM memory.

```
echo 9216 > /sys/kernel/mm/hugepages/hugepages-2048kB/nr_hugepages
java -XX:+UseZGC -Xms16g -Xmx16g -XX:+AlwaysPreTouch -XX:+UseLargePages -jar app.jar
```

Transparent huge pages need no reservation, but they require `enabled` set to `madvise` and `shmem_enabled` set to `advise` under `/sys/kernel/mm/transparent_hugepage/`. Oracle's guide notes they are usually not recommended for latency-sensitive applications.

### CPU headroom

ZGC's concurrent threads compete with the application for CPU. If the machine or container is saturated, collections slow down, garbage piles up, and allocation stalls follow. The ZGC project wiki suggests keeping CPU utilization under about 70% when latency matters ([ZGC wiki](https://wiki.openjdk.org/display/zgc/Main)).

### What to watch

- **GC logs:** `-Xlog:gc` gives one line per collection; `-Xlog:gc*` adds phase timings, heap occupancy and page statistics. Minor and major collections are logged separately.
- **Allocation stalls:** the most important signal. A stall means a thread waited for memory because the GC fell behind; the fix is more heap, more CPU, or less allocation.
- **JMX:** pauses and cycles are separate memory managers, so `GarbageCollectorMXBean` for "ZGC Minor Pauses" reports pause time while "ZGC Minor Cycles" reports the concurrent work.
- **JFR:** ZGC emits its own events for allocation stalls, page allocation and uncommit. The `jdk.OldObjectSample` leak-profiling event is disabled under generational ZGC ([JDK 26 release notes](https://www.oracle.com/java/technologies/javase/26all-relnotes.html)).

### Coming in JDK 28: faster startup

Until now, ZGC users chose between a small `-Xms` (fast startup, slow warmup) and a large `-Xms` with pre-touch (fast warmup, slow startup). JEP 545 moves memory preparation onto background worker threads, limited to a quarter of available CPU, and upgrades small OS pages to 2 MB pages on Linux 6.1 and later ([InfoQ](https://infoq.com/news/2026/11/jep-545-jdk-28)). Its headline result, startup 38% faster and Spring PetClinic warmup cut from 80 to 10 seconds on a 32 GB machine, also depends on a companion adaptive heap sizing flag, `-XX:+ZAdaptiveHeapSizing` (JEP 546), which is off by default.

## Trade-offs and when to choose ZGC

Choose ZGC when tail latency matters more than raw throughput or minimum memory footprint. It removes GC pauses as a source of latency, and pays for that with barrier overhead, concurrent CPU use and a need for heap headroom.

### How HotSpot's collectors compare

| Collector | Pause model | Compacts while app runs | Strength | Main cost |
| --- | --- | --- | --- | --- |
| ZGC | Sub-millisecond pauses, independent of heap size | Yes | Flat tail latency on any heap size | Barrier overhead; needs CPU and heap headroom; no compressed object pointers |
| Shenandoah | Short pauses, independent of heap size | Yes | Similar latency goal to ZGC; generational mode a product feature since JDK 25 ([JEP 521](https://openjdk.org/jeps/521)) | Single-generation by default; not in every vendor's JDK build |
| G1 (default) | Pauses aimed at a target, 200 ms by default | No; copies during pauses | Good balance of throughput, latency and footprint | Pauses grow with the work in each collection |
| Parallel | Stop-the-world, scales with live set | No | Highest throughput for batch work | Long pauses on large heaps |
| Serial | Stop-the-world, single-threaded | No | Smallest footprint for tiny heaps and single-CPU containers | Pauses grow with heap; no parallelism |

### What ZGC costs

- **Throughput:** every heap reference load runs a barrier, and generational ZGC adds store barriers. The fast paths are a few instructions, but they run on every access, so throughput-bound batch jobs usually do better on Parallel or G1.
- **CPU:** concurrent marking and relocation run on extra threads. On a host or container with one or two CPUs, those threads compete directly with the application.
- **Memory:** the heap needs headroom for allocation during a cycle. ZGC also cannot use compressed object pointers, so on heaps under 32 GB each reference takes 8 bytes where G1 would use 4.
- **Allocation stalls:** if allocation outruns the collector, threads wait. This is rare with adequate headroom, but it is the failure mode to monitor.
- **Startup:** before JDK 28, fast warmup required pre-touching the whole heap at startup.

### A practical decision guide

- **Pick ZGC** for latency-sensitive services with p99 or p99.9 targets, for heaps of tens of gigabytes or more where G1 pauses grow long, and for interactive applications where a 100 ms stall is visible.
- **Stay on G1** when current pauses already meet your latency targets, or when CPU and memory are tightly budgeted.
- **Pick Parallel** for batch jobs, ETL and offline computation where only total runtime matters.

The cheapest way to decide is empirical: run the real workload under both G1 and ZGC with GC logging on, and compare tail latency, CPU use and resident memory, not just average throughput.

## Conclusion

ZGC turned concurrent compaction from a research idea into a production default for latency-sensitive Java. Colored pointers and self-healing load barriers let it move objects under a running application, and generations since JDK 21 cut the CPU and memory needed to do so. Recent work has shifted from pause times, which are already sub-millisecond, to the remaining costs: fragmentation and NUMA locality in JDK 25 and 26, and startup and warmup in JDK 28.

For most teams the practical advice is short. Turn it on with `-XX:+UseZGC`, give it a generous `-Xmx` and enough CPU, log with `-Xlog:gc*`, and watch for allocation stalls.

## Sources

- [JEP 439: Generational ZGC](https://openjdk.org/jeps/439)
- [JEP 474: ZGC: Generational Mode by Default](https://openjdk.org/jeps/474)
- [JEP 490: ZGC: Remove the Non-Generational Mode](https://openjdk.org/jeps/490)
- [JEP draft: Faster Startup and Warmup with ZGC](https://openjdk.org/jeps/8329758)
- [JEP 545 Moves ZGC Memory Preparation off the Startup Path in JDK 28 (InfoQ)](https://infoq.com/news/2026/11/jep-545-jdk-28)
- [ZGC project wiki](https://wiki.openjdk.org/display/zgc/Main)
- [The Z Garbage Collector, Oracle GC Tuning Guide (JDK 24)](https://docs.oracle.com/en/java/javase/24/gctuning/z-garbage-collector.html)
- [JDK-8350441: ZGC: Overhaul Page Allocation](https://bugs.openjdk.org/browse/JDK-8350441)
- [ZGC NUMA-aware relocation (Inside Java)](https://inside.java/2025/10/24/zgc-numa-aware-relocation/)
- [CSR: Implement JEP 490](https://bugs.openjdk.org/browse/JDK-8341693)
- [Consolidated JDK 26 Release Notes](https://www.oracle.com/java/technologies/javase/26all-relnotes.html)
- [JEP 521: Generational Shenandoah](https://openjdk.org/jeps/521)
