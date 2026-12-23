---
title: Java Collections Framework Explained - Every Collection Class and When to Use It
date: 2026-12-19
summary: A guide to Java's collection classes, from ArrayList and HashMap to EnumSet, DelayQueue and ConcurrentSkipListMap, with internals, use cases, code examples and pitfalls.
tag: java, collections, data-structures, concurrency, java-collections-framework
draft: false
related: concurrent-collections-in-java,concurrent-vs-synchronized-collections-in-java,hashtable-vs-hashmap-in-java,top-10-java-hashmap-interview-questions,top-10-java-arraylist-interview-questions,always-override-hashcode-and-equals-together
---

## Introduction

Nearly every Java program uses collections. A REST endpoint returns a `List` of DTOs, a service caches lookups in a `Map`, a scheduler pulls work from a `Queue`, and a validator checks membership in a `Set`. Picking a collection class takes one line of code, but that choice decides how fast the program runs, how much memory it uses, whether it is thread-safe and whether iteration order is stable.

The Java Collections Framework (JCF) has grown since it shipped in JDK 1.2. Java 5 added generics and `java.util.concurrent`, Java 8 added streams and default methods such as `computeIfAbsent`, Java 9 added immutable factories such as `List.of`, and Java 21 added sequenced collections. The result is a large set of interfaces and classes that look alike on the surface but behave very differently.

This article covers every major collection class in `java.util` and `java.util.concurrent`. For each one you will see:

- **What it is**: the data structure underneath.
- **How it behaves**: ordering, nulls, complexity and thread safety.
- **When to use it**: realistic use cases.
- **Code**: runnable examples of typical usage.
- **Gotchas**: the mistakes that cause bugs in production.

The end of the article has a performance cheat sheet, a list of common pitfalls and a decision guide.

## The Big Picture: How the Framework Is Organized

The framework has two separate hierarchies. One is rooted at `Collection`, which holds individual elements. The other is rooted at `Map`, which holds key-value pairs. `Map` does **not** extend `Collection`.

```
Iterable<E>
└── Collection<E>
    ├── SequencedCollection<E>            (Java 21)
    │   ├── List<E>
    │   │   ├── ArrayList
    │   │   ├── LinkedList                (also a Deque)
    │   │   ├── Vector  →  Stack          (legacy)
    │   │   └── CopyOnWriteArrayList      (concurrent)
    │   ├── Deque<E>                      (also extends Queue)
    │   │   ├── ArrayDeque
    │   │   ├── LinkedList
    │   │   ├── ConcurrentLinkedDeque     (concurrent)
    │   │   └── BlockingDeque → LinkedBlockingDeque
    │   └── SequencedSet<E>
    │       ├── LinkedHashSet
    │       └── SortedSet → NavigableSet
    │           ├── TreeSet
    │           └── ConcurrentSkipListSet (concurrent)
    ├── Set<E>
    │   ├── HashSet  →  LinkedHashSet
    │   ├── EnumSet
    │   └── CopyOnWriteArraySet           (concurrent)
    └── Queue<E>
        ├── PriorityQueue
        ├── ConcurrentLinkedQueue         (concurrent)
        └── BlockingQueue<E>              (concurrent)
            ├── ArrayBlockingQueue
            ├── LinkedBlockingQueue
            ├── PriorityBlockingQueue
            ├── DelayQueue
            ├── SynchronousQueue
            └── TransferQueue → LinkedTransferQueue

Map<K,V>
├── HashMap  →  LinkedHashMap
├── SequencedMap<K,V>                     (Java 21)
│   ├── LinkedHashMap
│   └── SortedMap → NavigableMap
│       ├── TreeMap
│       └── ConcurrentNavigableMap → ConcurrentSkipListMap
├── EnumMap
├── WeakHashMap
├── IdentityHashMap
├── Hashtable  →  Properties              (legacy)
└── ConcurrentMap → ConcurrentHashMap
```

### The core interfaces

| Interface | What it promises |
|---|---|
| `Collection<E>` | A group of elements: `add`, `remove`, `contains`, `size`, `iterator`, `stream`. |
| `List<E>` | An ordered sequence with positional (index) access. Duplicates are allowed. |
| `Set<E>` | No duplicate elements, as defined by `equals`. |
| `SortedSet<E>` / `NavigableSet<E>` | A set kept in sorted order, with range and nearest-match queries. |
| `Queue<E>` | Elements held for processing, usually FIFO, removed from the head. |
| `Deque<E>` | A double-ended queue. You can insert and remove at both ends, so it works as a queue or a stack. |
| `Map<K,V>` | Maps unique keys to values. |
| `SortedMap<K,V>` / `NavigableMap<K,V>` | A map whose keys are kept sorted, with range queries. |
| `SequencedCollection<E>` / `SequencedSet<E>` / `SequencedMap<K,V>` | Java 21: a defined encounter order, with first/last access and a reversed view. |

### Program to interfaces

Declare variables, fields, parameters and return types with the interface type and choose the implementation only where you create the object:

```java
// Good: callers depend on the contract, not the implementation
List<Order> orders = new ArrayList<>();
Map<String, Customer> customersById = new HashMap<>();
Deque<Task> stack = new ArrayDeque<>();

// Avoid: you are tied to an implementation for no benefit
ArrayList<Order> orders2 = new ArrayList<>();
```

If profiling later shows that a `TreeMap` or `LinkedHashMap` fits better, you change one line.

## Lists

A `List` is an ordered collection, also called a sequence. Elements have zero-based indexes, duplicates are allowed, and most implementations allow `null`. Use a list when order matters, when you need positional access, or when the same value can legitimately appear more than once.

### ArrayList

**What it is:** A resizable array. Internally it keeps an `Object[] elementData` and an `int size`. When the array fills up, a new array about 1.5 times larger is allocated (`newCapacity = old + (old >> 1)`) and the elements are copied across.

**Characteristics:**

- `get(i)` and `set(i, e)` are **O(1)**. It implements the `RandomAccess` marker interface.
- `add(e)` at the end is **amortized O(1)**.
- `add(i, e)` and `remove(i)` in the middle are **O(n)**, because every element after `i` shifts with `System.arraycopy`.
- `contains` and `indexOf` are **O(n)** linear scans.
- It allows `null` and duplicates.
- It is **not thread-safe**.
- The no-arg constructor does not allocate a 10-element array immediately. It shares an empty array and allocates the default capacity of 10 on the first `add`.

**When to use it:** It should be your default `List`, and it is the right choice in about 95% of cases. Contiguous memory means it works well with CPU caches, so iterating an `ArrayList` is much faster than walking linked nodes, even for operations where Big-O suggests otherwise.

**Typical use cases:**

- Holding the results of a database query or an API call.
- Building a response payload.
- Collecting items so you can sort them, page through them or display them.
- Any read-heavy list that you append to.

```java
import java.util.*;

record Product(String sku, String name, double price, int stock) {}

public class ArrayListDemo {
    public static void main(String[] args) {
        // Pre-size when you know roughly how many elements are coming
        List<Product> catalog = new ArrayList<>(1_000);

        catalog.add(new Product("A-100", "Keyboard", 49.99, 12));
        catalog.add(new Product("A-200", "Mouse", 19.99, 0));
        catalog.add(new Product("A-300", "Monitor", 199.00, 4));
        catalog.add(new Product("A-400", "Headset", 89.50, 7));

        // O(1) random access
        Product first = catalog.get(0);

        // Remove out-of-stock items in one pass (better than removing inside a loop)
        catalog.removeIf(p -> p.stock() == 0);

        // Sort in place by price, then name
        catalog.sort(Comparator.comparingDouble(Product::price)
                               .thenComparing(Product::name));

        // Pagination using subList (a view, not a copy)
        int pageSize = 2, page = 0;
        int from = page * pageSize;
        int to = Math.min(from + pageSize, catalog.size());
        List<Product> pageItems = new ArrayList<>(catalog.subList(from, to));

        // Transform every element in place
        List<String> names = new ArrayList<>(catalog.stream().map(Product::name).toList());
        names.replaceAll(String::toUpperCase);

        System.out.println(pageItems);
        System.out.println(names); // [KEYBOARD, HEADSET, MONITOR]
    }
}
```

**Capacity management:**

```java
ArrayList<String> list = new ArrayList<>();
list.ensureCapacity(50_000); // grow once instead of many times before a bulk load
// ... load data ...
list.trimToSize();           // release unused slack if the list is long-lived and read-only
```

**Gotchas:**

1. **`remove(int)` vs `remove(Object)` on `List<Integer>`.**

   ```java
   List<Integer> ids = new ArrayList<>(List.of(10, 20, 30));
   ids.remove(1);                   // removes INDEX 1 → [10, 30]
   ids.remove(Integer.valueOf(10)); // removes the VALUE 10 → [30]
   ```

2. **`subList` is a view.** Writes go through to the parent list. If the parent is structurally modified (elements added or removed) through any other path, the sublist throws `ConcurrentModificationException`. Copy it (`new ArrayList<>(list.subList(a, b))`) if you plan to keep it.

3. **Removing from the front in a loop is O(n²).** Each `remove(0)` shifts every remaining element. If you consume from the front, use an `ArrayDeque`.

### LinkedList

**What it is:** A doubly linked list. Every element is wrapped in a `Node` object that holds `item`, `prev` and `next` references. `LinkedList` implements both `List` and `Deque`.

**Characteristics:**

- `addFirst`, `addLast`, `removeFirst` and `removeLast` are **O(1)**.
- `get(i)` is **O(n)**. It walks from whichever end is closer.
- Inserting or removing *at a position you have already reached with an iterator* is **O(1)**.
- Memory overhead is high, because every element needs an extra node object with two extra pointers.
- Locality is poor, since nodes are spread across the heap and each step can miss the CPU cache.
- It allows `null`. It is not thread-safe.

**When to use it:** Less often than you might think. Benchmarks almost always favour `ArrayList` for list workloads and `ArrayDeque` for queue and stack workloads. `LinkedList` has a narrow niche:

- You do many insertions and removals **in the middle of a list while iterating** with a `ListIterator`.
- You need one object that is both a `List` and a `Deque` and you need to store `null` in it (`ArrayDeque` rejects `null`).

```java
import java.util.*;

public class LinkedListDemo {
    public static void main(String[] args) {
        // Insert a separator after every "section" marker during a single pass
        List<String> lines = new LinkedList<>(List.of(
                "# Intro", "text", "# Details", "more text", "# End"));

        ListIterator<String> it = lines.listIterator();
        while (it.hasNext()) {
            String line = it.next();
            if (line.startsWith("#")) {
                it.add("----");                 // O(1) insertion at the cursor
            } else if (line.isBlank()) {
                it.remove();                    // O(1) removal at the cursor
            }
        }
        System.out.println(lines);
        // [# Intro, ----, text, # Details, ----, more text, # End, ----]

        // Used as a Deque
        LinkedList<String> history = new LinkedList<>();
        history.addFirst("page1");
        history.addFirst("page2");
        history.removeLast();  // drop the oldest
    }
}
```

**Gotcha:** Never index into a `LinkedList` inside a loop:

```java
// O(n²): each get(i) walks the list from one end
for (int i = 0; i < linkedList.size(); i++) {
    process(linkedList.get(i));
}

// O(n): use the iterator (for-each does this)
for (String s : linkedList) {
    process(s);
}
```

### Vector and Stack (Legacy)

**`Vector`** is the JDK 1.0 ancestor of `ArrayList`. It is also a growable array, but every public method is `synchronized` and it doubles its capacity when it grows. **`Stack`** extends `Vector` and adds `push`, `pop` and `peek`.

**Why to avoid them:**

- Synchronizing each method separately doesn't make compound operations thread-safe. `if (!v.isEmpty()) v.remove(0)` can still race between the check and the removal.
- You pay for lock acquisition on every call, even in single-threaded code.
- Because `Stack` extends `Vector`, it exposes `get(i)`, `add(i, e)` and `remove(i)`, which let callers break the LIFO discipline.
- `Stack` iterates from **bottom to top**, which surprises most people.

**Use instead:**

| Need | Replacement |
|---|---|
| Single-threaded list | `ArrayList` |
| Thread-safe list (read-mostly) | `CopyOnWriteArrayList` |
| Thread-safe list (general) | `Collections.synchronizedList(new ArrayList<>())` or rethink the design |
| Stack | `ArrayDeque` (through the `Deque` interface) |

```java
// Legacy
Stack<Integer> legacy = new Stack<>();
legacy.push(1); legacy.push(2); legacy.push(3);
System.out.println(legacy);        // [1, 2, 3]  bottom → top

// Modern
Deque<Integer> stack = new ArrayDeque<>();
stack.push(1); stack.push(2); stack.push(3);
System.out.println(stack);         // [3, 2, 1]  top → bottom
System.out.println(stack.pop());   // 3
System.out.println(stack.peek());  // 2
```

You will still see `Vector` and `Stack` in old code and in a few older APIs. Don't use them in new code.

### CopyOnWriteArrayList

**What it is:** A thread-safe `List` in which every mutation (`add`, `set`, `remove`) copies the whole underlying array, changes the copy and then publishes it with a volatile write. Reads take no lock at all.

**Characteristics:**

- Reads and iteration are lock-free and very fast.
- Writes are **O(n)** and allocate a new array each time.
- Iterators work on a **snapshot**. They never throw `ConcurrentModificationException`, and they don't see changes made after they were created.
- Iterator `remove`, `set` and `add` throw `UnsupportedOperationException`.

**When to use it:** Reads vastly outnumber writes and the list is small to medium-sized. The classic case is a **listener or observer registry**: listeners are registered rarely, while events are dispatched to them all the time, often from several threads.

```java
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

interface OrderListener { void onOrderPlaced(String orderId); }

class OrderEventBus {
    private final List<OrderListener> listeners = new CopyOnWriteArrayList<>();

    public void register(OrderListener l)   { listeners.add(l); }
    public void unregister(OrderListener l) { listeners.remove(l); }

    public void publish(String orderId) {
        // Safe even if another thread registers or unregisters during iteration,
        // and even if a listener unregisters itself inside the callback.
        for (OrderListener l : listeners) {
            l.onOrderPlaced(orderId);
        }
    }
}
```

**Gotcha:** Don't use it for lists that change often or grow large. Adding 100,000 elements one at a time copies the array 100,000 times, which is O(n²) work. If you must bulk load, use `addAll` once.

## Sets

A `Set` contains no duplicates. Two elements count as duplicates if `a.equals(b)`, or, for sorted sets, if `compare(a, b) == 0`. Use a set for **membership tests**, **de-duplication** and **set algebra** (union, intersection, difference).

### HashSet

**What it is:** A hash table. Internally a `HashSet` *is* a `HashMap` whose keys are your elements and whose values are a shared dummy object (`PRESENT`). Everything said about `HashMap` below applies here too.

**Characteristics:**

- `add`, `remove` and `contains` take **O(1)** average time.
- There is **no ordering guarantee**. Iteration order can change as the set grows.
- It allows one `null`. It is not thread-safe.
- Elements **must** implement `equals` and `hashCode` consistently.

**When to use it:** It is the default `Set`. Use it when you need fast "have I seen this?" checks and don't care about order.

**Typical use cases:** De-duplicating IDs, tracking visited nodes in a graph traversal, blocklists and allowlists, and finding common or missing elements between two data sets.

```java
import java.util.*;

public class HashSetDemo {
    public static void main(String[] args) {
        // 1. De-duplication
        List<String> rawEmails = List.of("a@x.com", "b@x.com", "a@x.com", "c@x.com");
        Set<String> unique = new HashSet<>(rawEmails);
        System.out.println(unique.size()); // 3

        // 2. O(1) membership checks
        Set<String> blockedIps = new HashSet<>(Set.of("10.0.0.5", "10.0.0.9"));
        String clientIp = "10.0.0.9";
        if (blockedIps.contains(clientIp)) {
            System.out.println("Rejected " + clientIp);
        }

        // 3. add() returns false when the element already exists (handy for "first time seen" logic)
        Set<String> processedEventIds = new HashSet<>();
        for (String eventId : List.of("e1", "e2", "e1", "e3")) {
            if (!processedEventIds.add(eventId)) {
                System.out.println("Duplicate event skipped: " + eventId);
                continue;
            }
            // process the event...
        }

        // 4. Set algebra (HashSet iteration order is unspecified, so printed order may differ)
        Set<String> javaDevs   = new HashSet<>(Set.of("ana", "ben", "chen", "dev"));
        Set<String> pythonDevs = new HashSet<>(Set.of("ben", "dev", "eli"));

        Set<String> both = new HashSet<>(javaDevs);
        both.retainAll(pythonDevs);          // intersection → [ben, dev]

        Set<String> either = new HashSet<>(javaDevs);
        either.addAll(pythonDevs);           // union → [ana, ben, chen, dev, eli]

        Set<String> javaOnly = new HashSet<>(javaDevs);
        javaOnly.removeAll(pythonDevs);      // difference → [ana, chen]

        System.out.println(both + " " + either + " " + javaOnly);
    }
}
```

**Custom elements need `equals` and `hashCode`.** Records generate both from their components, which makes them a good fit for set elements and map keys:

```java
record Coordinate(int x, int y) {}

Set<Coordinate> visited = new HashSet<>();
visited.add(new Coordinate(1, 2));
System.out.println(visited.contains(new Coordinate(1, 2))); // true, thanks to the record's equals/hashCode
```

With a plain class that overrides `equals` but not `hashCode`, the `contains` check above would almost always return `false`.

### LinkedHashSet

**What it is:** A `HashSet` that also threads a doubly linked list through its entries. It is backed by a `LinkedHashMap`.

**Characteristics:**

- `add`, `remove` and `contains` are **O(1)**, with slightly more overhead than `HashSet`.
- **Iteration follows insertion order.** Re-inserting an element that is already present doesn't change its position.
- Iteration is O(size) and doesn't depend on capacity, which makes it a little faster to iterate than a sparse `HashSet`.
- Since Java 21 it implements `SequencedSet`, so it has `getFirst()`, `getLast()`, `addFirst()`, `addLast()` and `reversed()`.

**When to use it:** You need set semantics **and** a predictable order: de-duplicating while keeping the order of first appearance, producing deterministic output for tests and logs, or keeping a "recently used, unique" list.

```java
import java.util.*;

public class LinkedHashSetDemo {
    public static void main(String[] args) {
        // Remove duplicate tags but keep the order the user typed them in
        List<String> userTags = List.of("java", "spring", "java", "kafka", "spring", "redis");
        Set<String> tags = new LinkedHashSet<>(userTags);
        System.out.println(tags); // [java, spring, kafka, redis]

        // "Recently viewed" list with no duplicates, most recent first (Java 21)
        LinkedHashSet<String> recentlyViewed = new LinkedHashSet<>();
        for (String productId : List.of("p1", "p2", "p3", "p1")) {
            recentlyViewed.addFirst(productId); // moves an existing element to the front
            if (recentlyViewed.size() > 3) {
                recentlyViewed.removeLast();
            }
        }
        System.out.println(recentlyViewed);          // [p1, p3, p2]
        System.out.println(recentlyViewed.getFirst()); // p1
    }
}
```

### TreeSet

**What it is:** A `NavigableSet` backed by a `TreeMap`, which is a **red-black tree** (a self-balancing binary search tree).

**Characteristics:**

- `add`, `remove` and `contains` are **O(log n)**.
- Elements are **always sorted**, either by natural ordering (`Comparable`) or by a `Comparator` you pass in.
- It has rich navigation methods: `first`, `last`, `floor`, `ceiling`, `lower`, `higher`, `headSet`, `tailSet`, `subSet`, `pollFirst`, `pollLast` and `descendingSet`.
- It does not allow `null` with natural ordering (`NullPointerException`). It is not thread-safe.
- **Uniqueness is decided by `compareTo` or `compare`, not by `equals`.**

**When to use it:** You need elements kept in sorted order at all times, or you need **range and nearest-neighbour queries** such as "the next scheduled time after now", "all values between A and B" or "the closest available slot".

```java
import java.time.LocalTime;
import java.util.*;

public class TreeSetDemo {
    public static void main(String[] args) {
        // Available appointment slots, kept sorted automatically
        NavigableSet<LocalTime> slots = new TreeSet<>(List.of(
                LocalTime.of(9, 0), LocalTime.of(10, 30), LocalTime.of(13, 0),
                LocalTime.of(15, 30), LocalTime.of(17, 0)));

        LocalTime requested = LocalTime.of(11, 0);

        // Nearest-neighbour queries in O(log n)
        System.out.println(slots.ceiling(requested)); // 13:00  first slot >= 11:00
        System.out.println(slots.floor(requested));   // 10:30  last slot <= 11:00
        System.out.println(slots.higher(LocalTime.of(13, 0))); // 15:30  strictly greater

        // Range views (live views backed by the set)
        SortedSet<LocalTime> afternoon = slots.tailSet(LocalTime.NOON);       // [13:00, 15:30, 17:00]
        NavigableSet<LocalTime> morning = slots.headSet(LocalTime.NOON, false); // [09:00, 10:30]

        // Book the earliest slot
        LocalTime booked = slots.pollFirst(); // removes and returns 09:00

        // Reverse order
        System.out.println(slots.descendingSet()); // [17:00, 15:30, 13:00, 10:30]

        // Custom comparator: case-insensitive, sorted, unique words
        Set<String> words = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
        words.addAll(List.of("banana", "Apple", "cherry", "apple"));
        System.out.println(words); // [Apple, banana, cherry]  ("apple" counted as a duplicate)
    }
}
```

**Gotcha: a comparator inconsistent with `equals` silently drops elements.**

```java
// Sort by length only: "pear" and "kiwi" compare as equal, so one is dropped!
Set<String> byLength = new TreeSet<>(Comparator.comparingInt(String::length));
byLength.addAll(List.of("fig", "pear", "kiwi", "banana"));
System.out.println(byLength); // [fig, pear, banana]  "kiwi" is gone

// Fix: add a tie-breaker so only truly equal elements compare as 0
Set<String> fixed = new TreeSet<>(Comparator.comparingInt(String::length)
                                            .thenComparing(Comparator.naturalOrder()));
```

### EnumSet

**What it is:** A specialized `Set` for enum constants, implemented as a **bit vector**. For enums with up to 64 constants (`RegularEnumSet`), the whole set is a single `long`, where bit *i* means "the constant with ordinal *i* is present". Larger enums use a `long[]` (`JumboEnumSet`).

**Characteristics:**

- Every basic operation is **O(1)** and extremely fast. `containsAll`, `addAll` and `retainAll` become bitwise AND and OR operations.
- Iteration follows the enum's **declaration order**.
- It doesn't allow `null`. It is not thread-safe.
- It is created through static factories (`of`, `noneOf`, `allOf`, `range`, `complementOf`, `copyOf`) rather than constructors.

**When to use it:** Whenever the elements of a set are enum constants. It replaces the old C-style "bit flags" idiom (`int flags = READ | WRITE`) with type-safe, readable code.

```java
import java.time.DayOfWeek;
import java.util.*;

enum Permission { READ, WRITE, DELETE, SHARE, ADMIN }

public class EnumSetDemo {
    public static void main(String[] args) {
        // Type-safe flags instead of int bitmasks
        Set<Permission> viewer = EnumSet.of(Permission.READ);
        Set<Permission> editor = EnumSet.of(Permission.READ, Permission.WRITE, Permission.SHARE);
        Set<Permission> admin  = EnumSet.allOf(Permission.class);

        boolean canDelete = editor.contains(Permission.DELETE); // false, one bit check

        // Everything an admin has that an editor lacks
        Set<Permission> missing = EnumSet.complementOf(EnumSet.copyOf(editor));
        System.out.println(missing); // [DELETE, ADMIN]

        // Ranges follow declaration order
        Set<DayOfWeek> weekdays = EnumSet.range(DayOfWeek.MONDAY, DayOfWeek.FRIDAY);
        Set<DayOfWeek> weekend  = EnumSet.complementOf(EnumSet.copyOf(weekdays));
        System.out.println(weekend); // [SATURDAY, SUNDAY]

        // Build incrementally
        Set<Permission> granted = EnumSet.noneOf(Permission.class);
        granted.add(Permission.READ);
        granted.add(Permission.WRITE);
        System.out.println(granted.containsAll(viewer)); // true
    }
}
```

> Effective Java (Item 36) recommends using `EnumSet` instead of bit fields. You get the performance of bit fields with the safety and readability of objects.

### Concurrent sets: CopyOnWriteArraySet and ConcurrentSkipListSet

- **`CopyOnWriteArraySet`** is backed by a `CopyOnWriteArrayList`. `contains` is O(n), so it only suits **small**, read-mostly sets, for example a set of active feature flags or registered handlers.
- **`ConcurrentSkipListSet`** is a thread-safe, **sorted** `NavigableSet` backed by a `ConcurrentSkipListMap`. Operations are O(log n). It is the concurrent counterpart of `TreeSet`.
- For a general-purpose **concurrent hash set**, there is no `ConcurrentHashSet` class. Use `ConcurrentHashMap.newKeySet()`.

```java
import java.util.*;
import java.util.concurrent.*;

// Thread-safe hash set with O(1) operations
Set<String> activeSessions = ConcurrentHashMap.newKeySet();
activeSessions.add("session-42");

// Thread-safe sorted set: e.g. a deduplicated, ordered stream of timestamps from many threads
NavigableSet<Long> eventTimes = new ConcurrentSkipListSet<>();
eventTimes.add(System.currentTimeMillis());
Long latest = eventTimes.isEmpty() ? null : eventTimes.last();

// Any Map can be turned into a Set
Set<Object> weakSet = Collections.newSetFromMap(new WeakHashMap<>());
```

## Queues and Deques

A `Queue` holds elements before they are processed. Most queues are FIFO. Priority queues order elements by priority instead. Every `Queue` operation comes in two forms: one throws an exception on failure, the other returns a special value.

| Operation | Throws exception | Returns special value |
|---|---|---|
| Insert | `add(e)` → `IllegalStateException` if full | `offer(e)` → `false` if full |
| Remove head | `remove()` → `NoSuchElementException` if empty | `poll()` → `null` if empty |
| Examine head | `element()` → `NoSuchElementException` if empty | `peek()` → `null` if empty |

A `Deque` (pronounced "deck") supports both ends: `offerFirst/offerLast`, `pollFirst/pollLast`, `peekFirst/peekLast`, plus the stack methods `push`, `pop` and `peek`, which work on the head.

### ArrayDeque

**What it is:** A resizable **circular array** with `head` and `tail` indexes. Adding or removing at either end only moves an index, and no elements shift.

**Characteristics:**

- Operations at both ends are **amortized O(1)**.
- It is faster than `Stack` when used as a stack and faster than `LinkedList` when used as a queue. The Javadoc says so explicitly.
- It does **not allow `null`**. `null` is reserved as the "empty" signal for `poll` and `peek`.
- It has no capacity limit and grows as needed. It is not thread-safe.
- `contains` and `remove(Object)` are O(n), and it has no index access.

**When to use it:** It is the default choice for **any stack or FIFO queue** in single-threaded code: breadth-first search, depth-first search without recursion, undo/redo history, expression parsing, sliding-window algorithms and work lists.

```java
import java.util.*;

public class ArrayDequeDemo {

    // 1. As a STACK: validate balanced brackets
    static boolean isBalanced(String expr) {
        Deque<Character> stack = new ArrayDeque<>();
        Map<Character, Character> pairs = Map.of(')', '(', ']', '[', '}', '{');
        for (char c : expr.toCharArray()) {
            if (c == '(' || c == '[' || c == '{') {
                stack.push(c);
            } else if (pairs.containsKey(c)) {
                if (stack.isEmpty() || !stack.pop().equals(pairs.get(c))) return false;
            }
        }
        return stack.isEmpty();
    }

    // 2. As a QUEUE: breadth-first search for the shortest path in an unweighted graph
    static int shortestHops(Map<String, List<String>> graph, String start, String goal) {
        Deque<String> queue = new ArrayDeque<>();
        Map<String, Integer> dist = new HashMap<>();
        queue.offer(start);
        dist.put(start, 0);
        while (!queue.isEmpty()) {
            String node = queue.poll();
            if (node.equals(goal)) return dist.get(node);
            for (String next : graph.getOrDefault(node, List.of())) {
                if (!dist.containsKey(next)) {
                    dist.put(next, dist.get(node) + 1);
                    queue.offer(next);
                }
            }
        }
        return -1;
    }

    // 3. As a DOUBLE-ENDED queue: sliding-window maximum with a monotonic deque, O(n)
    static int[] slidingMax(int[] nums, int k) {
        int[] result = new int[nums.length - k + 1];
        Deque<Integer> window = new ArrayDeque<>(); // indexes, values decreasing
        for (int i = 0; i < nums.length; i++) {
            if (!window.isEmpty() && window.peekFirst() <= i - k) window.pollFirst();
            while (!window.isEmpty() && nums[window.peekLast()] < nums[i]) window.pollLast();
            window.offerLast(i);
            if (i >= k - 1) result[i - k + 1] = nums[window.peekFirst()];
        }
        return result;
    }

    public static void main(String[] args) {
        System.out.println(isBalanced("{[()()]}")); // true
        System.out.println(isBalanced("([)]"));     // false

        Map<String, List<String>> graph = Map.of(
                "A", List.of("B", "C"), "B", List.of("D"), "C", List.of("D"), "D", List.of("E"));
        System.out.println(shortestHops(graph, "A", "E")); // 3

        System.out.println(Arrays.toString(slidingMax(new int[]{1, 3, -1, -3, 5, 3, 6, 7}, 3)));
        // [3, 3, 5, 5, 6, 7]
    }
}
```

**Undo/redo editor history:**

```java
class Editor {
    private final Deque<String> undo = new ArrayDeque<>();
    private final Deque<String> redo = new ArrayDeque<>();
    private String text = "";

    void type(String s)  { undo.push(text); redo.clear(); text += s; }
    void undo()          { if (!undo.isEmpty()) { redo.push(text); text = undo.pop(); } }
    void redo()          { if (!redo.isEmpty()) { undo.push(text); text = redo.pop(); } }
    String text()        { return text; }
}
```

### PriorityQueue

**What it is:** An unbounded queue backed by a **binary min-heap** stored in an array. The head is always the *smallest* element according to natural ordering or the supplied `Comparator`.

**Characteristics:**

- `offer` and `poll` are **O(log n)**. `peek` is **O(1)**.
- `contains` and `remove(Object)` are **O(n)**.
- Building one from an existing collection takes O(n) (heapify).
- It does not allow `null`. It is not thread-safe.
- **The iterator does NOT return elements in priority order.** Only repeated `poll()` calls do.

**When to use it:** You repeatedly need the "next most important" item: task schedulers, event simulation, Dijkstra's and A* algorithms, merging k sorted streams, and top-K or bottom-K problems.

```java
import java.time.Instant;
import java.util.*;

record Job(String name, int priority, Instant submittedAt) {}

public class PriorityQueueDemo {
    public static void main(String[] args) {
        // 1. Job scheduler: lower number = higher priority, ties broken by submission time (FIFO)
        Queue<Job> jobs = new PriorityQueue<>(
                Comparator.comparingInt(Job::priority).thenComparing(Job::submittedAt));

        Instant now = Instant.now();
        jobs.offer(new Job("send-newsletter", 5, now));
        jobs.offer(new Job("charge-card",     1, now.plusMillis(10)));
        jobs.offer(new Job("resize-image",    3, now.plusMillis(20)));
        jobs.offer(new Job("refund",          1, now.plusMillis(30)));

        while (!jobs.isEmpty()) {
            System.out.println(jobs.poll().name());
        }
        // charge-card, refund, resize-image, send-newsletter

        // 2. Max-heap: reverse the comparator
        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Comparator.reverseOrder());
        maxHeap.addAll(List.of(4, 9, 1, 7));
        System.out.println(maxHeap.peek()); // 9

        // 3. Top-K largest in O(n log k): keep a MIN-heap of size k
        System.out.println(topK(new int[]{5, 12, 3, 19, 8, 21, 7}, 3)); // [12, 19, 21]
    }

    static List<Integer> topK(int[] nums, int k) {
        PriorityQueue<Integer> minHeap = new PriorityQueue<>(k);
        for (int n : nums) {
            minHeap.offer(n);
            if (minHeap.size() > k) minHeap.poll(); // evict the smallest
        }
        List<Integer> result = new ArrayList<>(minHeap);
        Collections.sort(result);
        return result;
    }
}
```

**Merge k sorted lists:**

```java
static List<Integer> mergeSorted(List<List<Integer>> lists) {
    // Heap entries: {value, listIndex, elementIndex}
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[0]));
    for (int i = 0; i < lists.size(); i++) {
        if (!lists.get(i).isEmpty()) heap.offer(new int[]{lists.get(i).get(0), i, 0});
    }
    List<Integer> merged = new ArrayList<>();
    while (!heap.isEmpty()) {
        int[] top = heap.poll();
        merged.add(top[0]);
        int next = top[2] + 1;
        if (next < lists.get(top[1]).size()) {
            heap.offer(new int[]{lists.get(top[1]).get(next), top[1], next});
        }
    }
    return merged;
}
```

**Gotchas:**

```java
PriorityQueue<Integer> pq = new PriorityQueue<>(List.of(5, 1, 4, 2, 3));
System.out.println(pq);  // e.g. [1, 2, 4, 5, 3]  heap order, NOT sorted!
// To see the elements in sorted order, poll them, or copy and sort.
```

Don't mutate a field used by the comparator while the element is inside the queue. The heap won't re-order itself and its invariants break. Remove the element, change it, then re-insert it.

### LinkedList as a Queue

`LinkedList` implements `Deque`, so it works as a queue. It is slower than `ArrayDeque` and uses more memory. Its only real advantage is that it accepts `null` elements, which you generally shouldn't put in a queue anyway. You will see `Queue<T> q = new LinkedList<>()` in a lot of older code and tutorials. Prefer `ArrayDeque`.

### Blocking Queues (java.util.concurrent)

A `BlockingQueue` adds operations that **wait**. They are the backbone of producer-consumer designs and thread pools.

| Operation | Throws | Special value | Blocks | Times out |
|---|---|---|---|---|
| Insert | `add(e)` | `offer(e)` | `put(e)` | `offer(e, time, unit)` |
| Remove | `remove()` | `poll()` | `take()` | `poll(time, unit)` |
| Examine | `element()` | `peek()` | n/a | n/a |

None of the blocking queues allow `null`. All of them are thread-safe.

#### ArrayBlockingQueue

A **bounded** FIFO queue backed by a fixed-size array that is allocated up front. Producers and consumers share **one lock** (with two conditions, `notEmpty` and `notFull`). You can request a **fair** lock so that waiting threads are served in FIFO order.

**Use it when:** you want a hard limit on queued work, which gives you **backpressure**. When consumers fall behind, producers block instead of filling the heap. Memory use is predictable.

```java
import java.util.concurrent.*;

public class ProducerConsumer {
    private static final String POISON_PILL = "__STOP__";

    public static void main(String[] args) throws InterruptedException {
        BlockingQueue<String> queue = new ArrayBlockingQueue<>(100); // at most 100 pending items

        Thread producer = Thread.ofPlatform().start(() -> {
            try {
                for (int i = 1; i <= 1_000; i++) {
                    queue.put("order-" + i);   // blocks while the queue is full
                }
                queue.put(POISON_PILL);        // signal the end of the stream
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        Thread consumer = Thread.ofPlatform().start(() -> {
            try {
                while (true) {
                    String item = queue.take(); // blocks while the queue is empty
                    if (item.equals(POISON_PILL)) break;
                    // process(item);
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        producer.join();
        consumer.join();
    }
}
```

#### LinkedBlockingQueue

An **optionally bounded** FIFO queue made of linked nodes. If you don't pass a capacity it defaults to `Integer.MAX_VALUE`, which is effectively unbounded. It uses **two locks**, one for `put` and one for `take`, so producers and consumers don't contend with each other. That usually means higher throughput than `ArrayBlockingQueue` under load, at the cost of allocating a node per element.

**Use it when:** you need a high-throughput producer-consumer queue. `Executors.newFixedThreadPool` uses one as its work queue.

**Gotcha:** An unbounded `LinkedBlockingQueue` can absorb an unlimited backlog and eventually cause an `OutOfMemoryError`. In production, always pass a capacity:

```java
BlockingQueue<Runnable> work = new LinkedBlockingQueue<>(10_000);

ExecutorService pool = new ThreadPoolExecutor(
        8, 8, 0L, TimeUnit.MILLISECONDS,
        work,
        new ThreadPoolExecutor.CallerRunsPolicy()); // backpressure when the queue is full
```

#### PriorityBlockingQueue

The thread-safe, **unbounded**, blocking version of `PriorityQueue`. `take()` blocks while the queue is empty. `put()` never blocks, because there is no capacity limit.

**Use it when:** several worker threads must process tasks in priority order, for example a support-ticket processor that always handles `CRITICAL` tickets before `LOW` ones.

```java
record Ticket(String id, int severity) {} // 1 = most severe

BlockingQueue<Ticket> tickets =
        new PriorityBlockingQueue<>(64, Comparator.comparingInt(Ticket::severity));

tickets.put(new Ticket("T-1", 3));
tickets.put(new Ticket("T-2", 1));
Ticket next = tickets.take(); // T-2
```

#### DelayQueue

An unbounded blocking queue of elements that implement `Delayed`. An element can be taken **only after its delay has expired**. The head is the element whose delay expired furthest in the past.

**Use it when:** you need to schedule things for later: retry with backoff, cache entry expiry, session timeouts, or delayed order cancellation such as "cancel if unpaid after 15 minutes".

```java
import java.util.concurrent.*;

record RetryTask(String paymentId, int attempt, long runAtNanos) implements Delayed {
    static RetryTask in(String paymentId, int attempt, long delay, TimeUnit unit) {
        return new RetryTask(paymentId, attempt, System.nanoTime() + unit.toNanos(delay));
    }

    @Override
    public long getDelay(TimeUnit unit) {
        return unit.convert(runAtNanos - System.nanoTime(), TimeUnit.NANOSECONDS);
    }

    @Override
    public int compareTo(Delayed other) {
        return Long.compare(getDelay(TimeUnit.NANOSECONDS), other.getDelay(TimeUnit.NANOSECONDS));
    }
}

public class RetryScheduler {
    public static void main(String[] args) throws InterruptedException {
        DelayQueue<RetryTask> retries = new DelayQueue<>();

        // Exponential backoff: 1s, 2s, 4s
        for (int attempt = 0; attempt < 3; attempt++) {
            retries.put(RetryTask.in("pay-77", attempt, 1L << attempt, TimeUnit.SECONDS));
        }

        for (int i = 0; i < 3; i++) {
            RetryTask task = retries.take(); // blocks until the earliest task is due
            System.out.println("Retrying " + task.paymentId() + " attempt " + task.attempt());
        }
    }
}
```

For general-purpose scheduling, `ScheduledExecutorService` is usually more convenient. Use `DelayQueue` when you want direct control over the queue, for example to inspect, remove or re-prioritize pending items.

#### SynchronousQueue

A queue with **zero capacity**. Every `put` must wait for a matching `take`, and the reverse. It is a rendezvous or **hand-off** point: `size()` is always 0, `peek()` always returns `null`, and `offer(e)` succeeds only if a consumer is already waiting.

**Use it when:** you want a producer to hand work **directly** to a consumer thread without buffering. `Executors.newCachedThreadPool()` uses a `SynchronousQueue`. If no idle thread is waiting to take a task, the pool's `offer` fails, so the pool creates a new thread instead of queueing the task.

```java
SynchronousQueue<String> handoff = new SynchronousQueue<>();

Thread.ofPlatform().start(() -> {
    try {
        String msg = handoff.take();   // waits for the producer
        System.out.println("Got " + msg);
    } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
});

handoff.put("payload");               // blocks until the consumer has taken it
System.out.println(handoff.offer("x")); // false: no consumer is waiting right now
```

#### LinkedTransferQueue

An unbounded `TransferQueue`. It behaves like a regular queue, and it also has `transfer(e)`, which **blocks until a consumer has received the element**, and `tryTransfer(e, timeout, unit)`. It combines buffering with optional synchronous hand-off.

**Use it when:** a producer sometimes needs confirmation that a message was actually picked up, for example in messaging or acknowledgement patterns, and at other times just wants to enqueue and move on.

```java
TransferQueue<String> tq = new LinkedTransferQueue<>();
tq.offer("fire-and-forget");                         // never blocks
boolean delivered = tq.tryTransfer("urgent", 2, TimeUnit.SECONDS); // waits up to 2s for a consumer
```

#### LinkedBlockingDeque

An optionally bounded, blocking **double-ended** queue. It adds `putFirst`, `putLast`, `takeFirst` and `takeLast`.

**Use it when:** you need blocking semantics at both ends. Typical cases are **work stealing**, where workers take from their own deque's head and steal from other deques' tails, and re-queueing a failed item at the *front* so it is retried next.

```java
BlockingDeque<String> deque = new LinkedBlockingDeque<>(1_000);
deque.putLast("job-1");
deque.putLast("job-2");
String job = deque.takeFirst();
// processing failed: put it back at the front for an immediate retry
deque.putFirst(job);
```

### Non-Blocking Concurrent Queues: ConcurrentLinkedQueue and ConcurrentLinkedDeque

These are unbounded, **lock-free** queues based on the Michael-Scott algorithm, which uses CAS operations. They never block. `poll()` simply returns `null` when the queue is empty.

**Use them when:** many threads enqueue and dequeue at high rates, and consumers have other work to do instead of waiting, for example in event loops, metrics buffers or object pools.

**Gotchas:**

- `size()` is **O(n)** and only approximate under concurrent modification. Use `isEmpty()` instead.
- They provide no backpressure. If producers outrun consumers, memory grows without limit.

```java
Queue<String> metrics = new ConcurrentLinkedQueue<>();

// Many request threads:
metrics.offer("latency_ms=12");

// A flusher thread drains periodically:
String m;
List<String> batch = new ArrayList<>();
while ((m = metrics.poll()) != null) {
    batch.add(m);
}
```

## Maps

A `Map` associates unique keys with values. It is not a `Collection`, but it offers three collection **views**: `keySet()`, `values()` and `entrySet()`. Removing elements through a view removes them from the map.

Since Java 8, every map has powerful default methods. Learn them, because they replace a lot of error-prone boilerplate:

| Method | Purpose |
|---|---|
| `getOrDefault(k, def)` | Get the value, or a fallback if the key is absent. |
| `putIfAbsent(k, v)` | Insert only if the key is absent (or mapped to `null`). |
| `computeIfAbsent(k, fn)` | Lazily create a value: ideal for caches and multimaps. |
| `computeIfPresent(k, fn)` | Update a value only if present. Returning `null` removes the entry. |
| `compute(k, fn)` | Insert, update or remove based on the current value. |
| `merge(k, v, fn)` | Insert `v`, or combine it with the existing value: ideal for counters. |
| `replaceAll(fn)` | Transform every value. |
| `forEach((k, v) -> ...)` | Iterate over the entries. |
| `remove(k, v)` / `replace(k, old, new)` | Conditional updates. |

### HashMap

**What it is:** A hash table made of an array of **buckets**. To find a key's bucket, `HashMap`:

1. Calls `key.hashCode()`.
2. Spreads the bits with `h ^ (h >>> 16)`, so that the high bits affect the bucket choice.
3. Computes the index as `(table.length - 1) & hash`. The table length is always a power of two.

Colliding entries form a **linked list** in the bucket. Since Java 8, a bucket with **8 or more entries** is converted into a **red-black tree** once the table has at least 64 slots. This limits worst-case lookups to O(log n) and protects against hash-flooding attacks. A tree bin turns back into a list when it becomes small again (the threshold is 6 entries).

When `size > capacity × loadFactor` (the defaults are 16 and 0.75), the table **doubles** and every entry is redistributed.

**Characteristics:**

- `get`, `put`, `remove` and `containsKey` are **O(1)** on average.
- There is **no ordering guarantee**.
- It allows one `null` key and any number of `null` values.
- It is **not thread-safe**. Concurrent modification can corrupt it or lose updates.
- Keys must have correct, stable `equals` and `hashCode`.

**When to use it:** It is the default `Map`, for lookups by key, indexing, caching, counting and grouping.

```java
import java.util.*;

record Order(String id, String customerId, String status, double amount) {}

public class HashMapDemo {
    public static void main(String[] args) {
        List<Order> orders = List.of(
                new Order("o1", "c1", "PAID", 120.0),
                new Order("o2", "c2", "PENDING", 35.5),
                new Order("o3", "c1", "PAID", 60.0),
                new Order("o4", "c3", "CANCELLED", 15.0),
                new Order("o5", "c2", "PAID", 99.9));

        // 1. Index by ID for O(1) lookups
        Map<String, Order> byId = new HashMap<>();
        for (Order o : orders) byId.put(o.id(), o);
        Order o3 = byId.get("o3");

        // 2. Counting with merge()
        Map<String, Integer> countByStatus = new HashMap<>();
        for (Order o : orders) countByStatus.merge(o.status(), 1, Integer::sum);
        System.out.println(countByStatus); // {PAID=3, PENDING=1, CANCELLED=1} (order not guaranteed)

        // 3. Grouping (a "multimap") with computeIfAbsent()
        Map<String, List<Order>> byCustomer = new HashMap<>();
        for (Order o : orders) {
            byCustomer.computeIfAbsent(o.customerId(), k -> new ArrayList<>()).add(o);
        }

        // 4. Summing
        Map<String, Double> revenueByCustomer = new HashMap<>();
        for (Order o : orders) revenueByCustomer.merge(o.customerId(), o.amount(), Double::sum);

        // 5. Safe defaults
        int refunded = countByStatus.getOrDefault("REFUNDED", 0);

        // 6. Iterate over entries (not keySet + get, which does two lookups per key)
        for (Map.Entry<String, Double> e : revenueByCustomer.entrySet()) {
            System.out.printf("%s spent %.2f%n", e.getKey(), e.getValue());
        }

        // 7. Remove entries matching a condition through a view
        countByStatus.values().removeIf(count -> count < 2);
        System.out.println(countByStatus); // {PAID=3}
    }
}
```

**Sizing a HashMap correctly.** `new HashMap<>(1000)` does *not* mean "holds 1000 entries without resizing". It means capacity 1000 (rounded up to 1024), which resizes after 768 entries. Since Java 19, use the factory methods:

```java
Map<String, User> users = HashMap.newHashMap(1_000);      // sized for 1000 mappings
Set<String> ids = HashSet.newHashSet(1_000);
Map<String, User> ordered = LinkedHashMap.newLinkedHashMap(1_000);
```

**Gotcha: never mutate a key after inserting it.**

```java
class MutableKey {
    String name;
    MutableKey(String n) { name = n; }
    @Override public boolean equals(Object o) { return o instanceof MutableKey m && m.name.equals(name); }
    @Override public int hashCode() { return name.hashCode(); }
}

Map<MutableKey, String> map = new HashMap<>();
MutableKey key = new MutableKey("alice");
map.put(key, "admin");
key.name = "bob";                         // the hash changes, but the entry stays in alice's bucket
System.out.println(map.get(key));         // null: looks in bob's bucket
System.out.println(map.size());           // 1: the entry is now unreachable (a memory leak)
```

Use immutable keys: `String`, boxed primitives, records with immutable components, or enums.

### LinkedHashMap

**What it is:** A `HashMap` whose entries are also linked in a doubly linked list. The list can follow either:

- **Insertion order** (the default): re-putting an existing key doesn't move it.
- **Access order** (`new LinkedHashMap<>(cap, lf, true)`): every `get`, `put` or `getOrDefault` call moves the entry to the end.

It also has a protected hook, `removeEldestEntry(Map.Entry)`, which is called after each insertion. Since Java 21 it implements `SequencedMap`, with `firstEntry`, `lastEntry`, `pollFirstEntry`, `putFirst`, `putLast` and `reversed`.

**Characteristics:** It has the same O(1) operations as `HashMap`, slightly more memory per entry, and predictable iteration.

**When to use it:**

- You need **predictable iteration order**: JSON or CSV output with stable column order, configuration that should keep the order it was declared in, or deterministic tests.
- You need an **LRU cache** using access order plus `removeEldestEntry`.

```java
import java.util.*;

// A complete, bounded LRU cache in a few lines
class LruCache<K, V> extends LinkedHashMap<K, V> {
    private final int maxEntries;

    LruCache(int maxEntries) {
        super(16, 0.75f, true);   // true = access order
        this.maxEntries = maxEntries;
    }

    @Override
    protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
        return size() > maxEntries; // evict the least recently used entry
    }
}

public class LinkedHashMapDemo {
    public static void main(String[] args) {
        LruCache<String, String> cache = new LruCache<>(3);
        cache.put("a", "A");
        cache.put("b", "B");
        cache.put("c", "C");
        cache.get("a");          // "a" becomes the most recently used
        cache.put("d", "D");     // evicts "b", the least recently used
        System.out.println(cache.keySet()); // [c, a, d]

        // Insertion-ordered map for predictable output
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("id", 42);
        row.put("name", "Ada");
        row.put("email", "ada@example.com");
        System.out.println(row); // {id=42, name=Ada, email=ada@example.com}, always in this order

        // Java 21 sequenced operations
        LinkedHashMap<String, Integer> scores = new LinkedHashMap<>();
        scores.put("round1", 10);
        scores.put("round2", 15);
        scores.putFirst("warmup", 2);            // insert (or move) at the front
        System.out.println(scores.firstEntry()); // warmup=2
        System.out.println(scores.lastEntry());  // round2=15
        System.out.println(scores.reversed());   // {round2=15, round1=10, warmup=2}
    }
}
```

**Gotchas:**

- In an access-ordered map, `get` is a *structural modification*. Calling `get` while iterating over the map throws `ConcurrentModificationException`.
- The LRU cache above is not thread-safe. Wrapping it with `Collections.synchronizedMap` works but serializes all access. For serious caching, use a library such as Caffeine.

### TreeMap

**What it is:** A `NavigableMap` implemented as a **red-black tree** whose keys are sorted by natural ordering or a `Comparator`.

**Characteristics:**

- `get`, `put`, `remove` and `containsKey` are **O(log n)**.
- Keys are always sorted.
- It has rich navigation: `firstKey`, `lastKey`, `floorKey`, `ceilingKey`, `lowerKey`, `higherKey`, the matching `*Entry` methods, `headMap`, `tailMap`, `subMap`, `descendingMap`, `pollFirstEntry` and `pollLastEntry`.
- It does not allow a `null` key with natural ordering. `null` values are fine. It is not thread-safe.
- Key equality is decided by the comparator.

**When to use it:**

- You need keys in sorted order, for reports, leaderboards or ordered output.
- You need **range queries**, such as "all events between 10:00 and 11:00".
- You need **"floor" and "ceiling" lookups**: tiered pricing, tax brackets, rate limits by plan, version resolution, or consistent hashing rings.

```java
import java.time.LocalDate;
import java.util.*;

public class TreeMapDemo {
    public static void main(String[] args) {
        // 1. Tiered lookup: find the bracket that applies to an income
        NavigableMap<Integer, Double> taxRate = new TreeMap<>();
        taxRate.put(0,       0.00);
        taxRate.put(10_000,  0.10);
        taxRate.put(40_000,  0.20);
        taxRate.put(90_000,  0.30);

        System.out.println(taxRate.floorEntry(55_000).getValue()); // 0.2
        System.out.println(taxRate.floorEntry(9_999).getValue());  // 0.0

        // 2. Range queries on time-series data
        NavigableMap<LocalDate, Double> dailyRevenue = new TreeMap<>();
        dailyRevenue.put(LocalDate.of(2026, 12, 1), 1200.0);
        dailyRevenue.put(LocalDate.of(2026, 12, 5), 980.0);
        dailyRevenue.put(LocalDate.of(2026, 12, 10), 1530.0);
        dailyRevenue.put(LocalDate.of(2026, 12, 15), 870.0);

        SortedMap<LocalDate, Double> firstWeek =
                dailyRevenue.subMap(LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 8));
        double total = firstWeek.values().stream().mapToDouble(Double::doubleValue).sum();
        System.out.println(total); // 2180.0

        // Latest data point on or before a date
        System.out.println(dailyRevenue.floorKey(LocalDate.of(2026, 12, 12))); // 2026-12-10

        // 3. Leaderboard: score → players, highest first
        NavigableMap<Integer, List<String>> leaderboard = new TreeMap<>(Comparator.reverseOrder());
        leaderboard.computeIfAbsent(980, k -> new ArrayList<>()).add("neo");
        leaderboard.computeIfAbsent(1200, k -> new ArrayList<>()).add("trinity");
        leaderboard.computeIfAbsent(980, k -> new ArrayList<>()).add("morpheus");
        System.out.println(leaderboard.firstEntry()); // 1200=[trinity]
        System.out.println(leaderboard);              // {1200=[trinity], 980=[neo, morpheus]}
    }
}
```

**Consistent hashing ring:** a classic use of `ceilingEntry`. The pattern below underpins distributed caches and sharded databases:

```java
class ConsistentHashRing {
    private final NavigableMap<Integer, String> ring = new TreeMap<>();
    private final int virtualNodes;

    ConsistentHashRing(int virtualNodes) { this.virtualNodes = virtualNodes; }

    void addServer(String server) {
        for (int i = 0; i < virtualNodes; i++) ring.put(hash(server + "#" + i), server);
    }

    void removeServer(String server) {
        for (int i = 0; i < virtualNodes; i++) ring.remove(hash(server + "#" + i));
    }

    String serverFor(String key) {
        if (ring.isEmpty()) throw new IllegalStateException("no servers");
        Map.Entry<Integer, String> e = ring.ceilingEntry(hash(key));
        return (e != null ? e : ring.firstEntry()).getValue(); // wrap around the ring
    }

    private static int hash(String s) {
        int h = s.hashCode();
        return h ^ (h >>> 16); // in production use a stronger hash (e.g. Murmur3)
    }
}
```

### EnumMap

**What it is:** A `Map` whose keys are constants of a single enum type. Internally it is just an **array indexed by `ordinal()`**, with no hashing at all.

**Characteristics:**

- All operations are **O(1)** and faster than `HashMap`.
- It is very compact.
- Iteration follows enum **declaration order**.
- It does not allow `null` keys. `null` values are allowed. It is not thread-safe.

**When to use it:** Whenever your keys are enum constants. Typical cases are per-status counters, per-day schedules, state machine transition tables and per-level configuration.

```java
import java.util.*;

enum OrderStatus { NEW, PAID, SHIPPED, DELIVERED, CANCELLED }

public class EnumMapDemo {
    public static void main(String[] args) {
        // 1. Counters keyed by an enum
        Map<OrderStatus, Integer> counts = new EnumMap<>(OrderStatus.class);
        for (OrderStatus s : List.of(OrderStatus.PAID, OrderStatus.NEW, OrderStatus.PAID)) {
            counts.merge(s, 1, Integer::sum);
        }
        System.out.println(counts); // {NEW=1, PAID=2}  declaration order, always

        // 2. State machine: allowed transitions (EnumMap + EnumSet is a natural pairing)
        Map<OrderStatus, Set<OrderStatus>> transitions = new EnumMap<>(OrderStatus.class);
        transitions.put(OrderStatus.NEW,       EnumSet.of(OrderStatus.PAID, OrderStatus.CANCELLED));
        transitions.put(OrderStatus.PAID,      EnumSet.of(OrderStatus.SHIPPED, OrderStatus.CANCELLED));
        transitions.put(OrderStatus.SHIPPED,   EnumSet.of(OrderStatus.DELIVERED));
        transitions.put(OrderStatus.DELIVERED, EnumSet.noneOf(OrderStatus.class));
        transitions.put(OrderStatus.CANCELLED, EnumSet.noneOf(OrderStatus.class));

        System.out.println(canMove(transitions, OrderStatus.PAID, OrderStatus.SHIPPED));   // true
        System.out.println(canMove(transitions, OrderStatus.DELIVERED, OrderStatus.NEW));  // false
    }

    static boolean canMove(Map<OrderStatus, Set<OrderStatus>> t, OrderStatus from, OrderStatus to) {
        return t.getOrDefault(from, Set.of()).contains(to);
    }
}
```

With streams, collect into an `EnumMap` explicitly, because `groupingBy` uses `HashMap` by default:

```java
Map<OrderStatus, Long> byStatus = orders.stream()
        .collect(Collectors.groupingBy(Order::status,
                () -> new EnumMap<>(OrderStatus.class),
                Collectors.counting()));
```

### WeakHashMap

**What it is:** A hash map that holds its **keys through weak references**. When a key is no longer strongly reachable anywhere else in the program, the garbage collector may reclaim it, and the map then removes the entry automatically. Stale entries are purged on later map operations, using a `ReferenceQueue`.

**Characteristics:** It is a `HashMap`-like structure with O(1) operations. Its size can shrink "by itself" between calls. It is not thread-safe.

**When to use it:** You need to attach **extra data to objects whose lifecycle you don't control**, and you don't want your map to keep those objects alive. Examples are per-classloader or per-thread metadata, caches of computed information about objects (such as reflection metadata), and listener registries where forgotten listeners should disappear.

```java
import java.util.*;

class ImageMetadataRegistry {
    // When an Image is no longer used anywhere else, its metadata can be collected too
    private final Map<Object, String> metadata = new WeakHashMap<>();

    void attach(Object image, String info) { metadata.put(image, info); }
    String lookup(Object image)            { return metadata.get(image); }
    int size()                             { return metadata.size(); }
}

public class WeakHashMapDemo {
    public static void main(String[] args) throws InterruptedException {
        ImageMetadataRegistry registry = new ImageMetadataRegistry();
        Object image = new Object();
        registry.attach(image, "1920x1080, PNG");

        image = null;          // drop the only strong reference
        System.gc();           // only a hint: collection is not guaranteed
        Thread.sleep(100);

        System.out.println(registry.size()); // most likely 0
    }
}
```

**Gotchas:**

- **A value that references its key keeps the entry alive forever.** The map holds values strongly, and the value strongly reaches the key, so the key is never collected.
- **String literals and small boxed integers are effectively never collected.** Literals are interned and `Integer.valueOf(-128..127)` is cached. Don't use them as weak keys.
- **It is not a good general-purpose cache.** Entries disappear based on *key* reachability, not on memory pressure or recency. For memory-sensitive caching, use Caffeine (with `softValues()` or size-based eviction).

### IdentityHashMap

**What it is:** A map that compares keys by **reference equality (`==`)** and hashes them with `System.identityHashCode()`, ignoring `equals` and `hashCode`. Internally it uses **linear probing** in a single flat array that alternates keys and values.

It **deliberately violates** the general `Map` contract, which requires `equals`.

**When to use it:**

- **Graph algorithms over object graphs**: tracking visited objects during deep copying, serialization or cycle detection, where two distinct but `equals` objects must be treated separately.
- **Proxy and decorator bookkeeping**, mapping each object instance to its wrapper.
- Keys whose `equals` or `hashCode` is expensive, broken or mutable.

```java
import java.util.*;

class Node {
    String value;
    List<Node> children = new ArrayList<>();
    Node(String v) { value = v; }

    @Override public boolean equals(Object o) { return o instanceof Node n && n.value.equals(value); }
    @Override public int hashCode() { return value.hashCode(); }
}

public class IdentityHashMapDemo {
    // Deep copy a graph that may contain cycles and distinct-but-equal nodes
    static Node deepCopy(Node node, Map<Node, Node> copies) {
        Node existing = copies.get(node);
        if (existing != null) return existing;     // already copied (handles cycles)
        Node copy = new Node(node.value);
        copies.put(node, copy);
        for (Node child : node.children) copy.children.add(deepCopy(child, copies));
        return copy;
    }

    public static void main(String[] args) {
        Node a = new Node("x");
        Node b = new Node("x");   // equals(a) but a different object
        Node root = new Node("root");
        root.children.add(a);
        root.children.add(b);
        a.children.add(root);     // cycle

        Map<Node, Node> copies = new IdentityHashMap<>();
        Node copiedRoot = deepCopy(root, copies);
        System.out.println(copies.size()); // 3: a and b are tracked separately

        // A HashMap would have merged a and b because they are equal
        Map<Node, Node> wrong = new HashMap<>();
        deepCopy(root, wrong);
        System.out.println(wrong.size());  // 2: the graph structure is lost
    }
}
```

### Hashtable and Properties (Legacy)

**`Hashtable`** is the JDK 1.0 hash map. Every method is `synchronized`, it accepts **no `null` keys or values**, and it predates the Collections Framework, so it still has odd methods such as `elements()` and `keys()` that return `Enumeration`. There is a separate article, *[Hashtable vs HashMap in Java](/blog/hashtable-vs-hashmap-in-java)*, that compares the two in detail. In short:

- In single-threaded code, use `HashMap`.
- In multi-threaded code, use `ConcurrentHashMap`, which allows concurrent reads and fine-grained updates instead of one lock for everything.

**`Properties`** extends `Hashtable<Object, Object>` and represents string key-value configuration that can be loaded from and stored to `.properties` files or XML. It is still widely used for configuration and system properties.

```java
import java.io.*;
import java.util.Properties;

public class PropertiesDemo {
    public static void main(String[] args) throws IOException {
        Properties defaults = new Properties();
        defaults.setProperty("db.pool.size", "10");
        defaults.setProperty("db.timeout.ms", "5000");

        Properties config = new Properties(defaults);  // falls back to defaults
        try (Reader in = new StringReader("db.url=jdbc:postgresql://localhost/app\ndb.pool.size=20")) {
            config.load(in);   // normally new FileReader("app.properties")
        }

        System.out.println(config.getProperty("db.url"));                  // from the file
        System.out.println(config.getProperty("db.pool.size"));            // 20: overrides the default
        System.out.println(config.getProperty("db.timeout.ms"));           // 5000: from defaults
        System.out.println(config.getProperty("db.ssl", "false"));         // inline default

        // JVM system properties are also a Properties object
        System.out.println(System.getProperties().getProperty("java.version"));
    }
}
```

**Gotcha:** Use `getProperty` and `setProperty`, not the inherited `get` and `put`. `put` accepts non-`String` keys and values. `getProperty` treats such entries as missing, and `store` fails with a `ClassCastException` when it reaches them. The inherited `get` also ignores the defaults table.

### ConcurrentHashMap

**What it is:** A high-concurrency, thread-safe hash map. Since the Java 8 rewrite, it works like this:

- Reads (`get`) take **no locks**. They rely on volatile reads.
- Inserting into an empty bucket uses a lock-free **CAS**.
- Updating a non-empty bucket locks **only that bucket's first node**, so different buckets can be updated in parallel.
- Resizing is done cooperatively by the threads that write during the resize.
- The size is tracked with striped counters, the same idea as `LongAdder`.

**Characteristics:**

- Operations are **O(1)** on average. It scales well with many threads.
- It allows **no `null` keys or values**. A `null` from `get` must unambiguously mean "absent", because there is no lock under which you could follow up with `containsKey` to tell the two cases apart.
- Iterators are **weakly consistent**. They never throw `ConcurrentModificationException` and may or may not reflect updates made after they were created.
- **`compute`, `computeIfAbsent`, `merge`, `putIfAbsent` and `replace` are atomic.**
- It has parallel bulk operations: `forEach`, `search` and `reduce`, each with a parallelism threshold.

**When to use it:** Whenever several threads read and write a shared map: in-memory caches, request counters, session registries, deduplication of concurrent requests, and memoization.

```java
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.LongAdder;

public class ConcurrentHashMapDemo {
    public static void main(String[] args) throws Exception {
        ConcurrentHashMap<String, LongAdder> hitsByEndpoint = new ConcurrentHashMap<>();

        try (ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor()) {
            List<String> requests = List.of("/users", "/orders", "/users", "/health", "/users");
            for (int i = 0; i < 1_000; i++) {
                String endpoint = requests.get(i % requests.size());
                pool.submit(() ->
                        // Atomic "get or create", then a contention-friendly increment
                        hitsByEndpoint.computeIfAbsent(endpoint, k -> new LongAdder()).increment());
            }
        } // close() waits for all tasks to finish

        hitsByEndpoint.forEach((k, v) -> System.out.println(k + " → " + v.sum()));
        // /users → 600, /orders → 200, /health → 200

        // Simple counter with merge() (atomic)
        ConcurrentMap<String, Integer> wordCounts = new ConcurrentHashMap<>();
        for (String w : "to be or not to be".split(" ")) {
            wordCounts.merge(w, 1, Integer::sum);
        }

        // Parallel bulk operations (parallelism threshold = 1 → use the common pool when worthwhile)
        long totalHits = hitsByEndpoint.reduceValuesToLong(1, LongAdder::sum, 0L, Long::sum);
        String hot = hitsByEndpoint.search(1, (k, v) -> v.sum() > 500 ? k : null);
        System.out.println(totalHits + " total, hot endpoint = " + hot);
    }
}
```

**Memoization / cache-aside:**

```java
class PriceService {
    private final ConcurrentMap<String, Double> cache = new ConcurrentHashMap<>();

    double priceFor(String sku) {
        // The loader runs at most once per key, even under heavy concurrency
        return cache.computeIfAbsent(sku, this::loadPriceFromDatabase);
    }

    private double loadPriceFromDatabase(String sku) { /* slow call */ return 9.99; }
}
```

**Gotchas:**

1. **Check-then-act is still a race**, even though each call is thread-safe on its own:

   ```java
   // WRONG: two threads can both see "absent" and both put
   if (!map.containsKey(key)) {
       map.put(key, createExpensiveValue());
   }

   // RIGHT: one atomic operation
   map.computeIfAbsent(key, k -> createExpensiveValue());
   ```

2. **Keep `compute*` functions short and side-effect free.** They run while holding a bucket lock. Never modify the *same map* from inside the function. Doing so can deadlock or throw `IllegalStateException("Recursive update")`. Avoid slow I/O inside them on hot keys.

3. **`size()` is an estimate under concurrency.** Use `mappingCount()` (it returns a `long`) and don't rely on either for coordination.

4. **`Collections.synchronizedMap` is not equivalent.** It uses one lock for everything, and you must manually lock the map while iterating.

### ConcurrentSkipListMap

**What it is:** A thread-safe `ConcurrentNavigableMap` built on a **skip list**: layered linked lists with probabilistic "express lanes" that give tree-like search without the complex locking a concurrent tree would need. It is lock-free and uses CAS.

**Characteristics:**

- Operations take **O(log n)** expected time.
- Keys are **sorted**, and all the `NavigableMap` navigation and range methods are available.
- It has no `null` keys or values. Iterators are weakly consistent.

**When to use it:** You need a **sorted map shared between threads**. It is the concurrent counterpart of `TreeMap`. Examples are order books (price level to orders), real-time leaderboards, time-indexed event buffers and expiring session indexes.

```java
import java.util.*;
import java.util.concurrent.*;

public class OrderBook {
    // Bids: highest price first. Asks: lowest price first.
    private final ConcurrentNavigableMap<Double, Integer> bids =
            new ConcurrentSkipListMap<>(Comparator.reverseOrder());
    private final ConcurrentNavigableMap<Double, Integer> asks = new ConcurrentSkipListMap<>();

    void addBid(double price, int qty) { bids.merge(price, qty, Integer::sum); }
    void addAsk(double price, int qty) { asks.merge(price, qty, Integer::sum); }

    Double bestBid() { Map.Entry<Double, Integer> e = bids.firstEntry(); return e == null ? null : e.getKey(); }
    Double bestAsk() { Map.Entry<Double, Integer> e = asks.firstEntry(); return e == null ? null : e.getKey(); }

    // All asks at or below a limit price, in price order, for matching a buy order
    NavigableMap<Double, Integer> asksUpTo(double limit) { return asks.headMap(limit, true); }

    public static void main(String[] args) {
        OrderBook book = new OrderBook();
        book.addBid(99.5, 100); book.addBid(100.0, 50); book.addBid(99.0, 200);
        book.addAsk(100.5, 80); book.addAsk(101.0, 40); book.addAsk(100.5, 20);

        System.out.println(book.bestBid() + " / " + book.bestAsk()); // 100.0 / 100.5
        System.out.println(book.asksUpTo(100.75));                    // {100.5=100}
    }
}
```

A time-based expiry index:

```java
// expiryTimeMillis → sessionId, sorted, safe for concurrent writers and a reaper thread
ConcurrentSkipListMap<Long, String> expiries = new ConcurrentSkipListMap<>();
// Reaper: remove everything that expired before now
expiries.headMap(System.currentTimeMillis()).clear();
```

(If two sessions can share the same expiry timestamp, use a composite key or map to a set of IDs.)

## Sequenced Collections (Java 21)

Before Java 21, getting the last element of a collection depended on its type: `list.get(list.size() - 1)`, `deque.getLast()`, `sortedSet.last()`, or iterating all the way through a `LinkedHashSet`. [JEP 431](https://openjdk.org/jeps/431) unified this with three new interfaces:

```java
interface SequencedCollection<E> extends Collection<E> {
    SequencedCollection<E> reversed();
    void addFirst(E e);
    void addLast(E e);
    E getFirst();
    E getLast();
    E removeFirst();
    E removeLast();
}

interface SequencedSet<E> extends Set<E>, SequencedCollection<E> {
    SequencedSet<E> reversed();
}

interface SequencedMap<K, V> extends Map<K, V> {
    SequencedMap<K, V> reversed();
    SequencedSet<K> sequencedKeySet();
    SequencedCollection<V> sequencedValues();
    SequencedSet<Map.Entry<K, V>> sequencedEntrySet();
    V putFirst(K k, V v);
    V putLast(K k, V v);
    Map.Entry<K, V> firstEntry();
    Map.Entry<K, V> lastEntry();
    Map.Entry<K, V> pollFirstEntry();
    Map.Entry<K, V> pollLastEntry();
}
```

`List`, `Deque`, `LinkedHashSet`, `SortedSet`, `LinkedHashMap` and `SortedMap` all fit into this hierarchy.

```java
List<String> steps = new ArrayList<>(List.of("validate", "charge", "ship"));
System.out.println(steps.getFirst());   // validate
System.out.println(steps.getLast());    // ship
for (String s : steps.reversed()) { }   // a reverse-order VIEW, with no copying

Deque<Integer> dq = new ArrayDeque<>(List.of(1, 2, 3));
SequencedCollection<Integer> any = dq;  // write code that works for any ordered collection
System.out.println(any.getLast());      // 3

NavigableMap<Integer, String> tm = new TreeMap<>(Map.of(1, "a", 2, "b"));
System.out.println(tm.pollLastEntry()); // 2=b
```

**Notes:**

- `getFirst()` and `getLast()` throw `NoSuchElementException` on an empty collection.
- `reversed()` returns a **live view**. Changes go through in both directions.
- Sorted collections throw `UnsupportedOperationException` for `addFirst` and `addLast`, because their order is defined by comparison, not by position.
- `ArrayList.addFirst` and `removeFirst` work but are O(n). If you use them often, switch to `ArrayDeque`.
- `Collections` gained `unmodifiableSequencedCollection`, `unmodifiableSequencedSet` and `unmodifiableSequencedMap`.

## Immutable and Unmodifiable Collections

Immutable collections are simpler to reason about, safe to share between threads without synchronization, and safe to return from methods without defensive copies. Java offers several ways to create them, and they differ in subtle ways.

### Factory methods (Java 9+)

[JEP 269](https://openjdk.org/jeps/269) added compact, truly immutable collections:

```java
List<String> roles = List.of("USER", "ADMIN");
Set<String> currencies = Set.of("USD", "EUR", "INR");
Map<String, Integer> httpCodes = Map.of("OK", 200, "NOT_FOUND", 404);

// More than 10 pairs: use ofEntries
Map<String, String> countryCodes = Map.ofEntries(
        Map.entry("IN", "India"),
        Map.entry("US", "United States"),
        Map.entry("DE", "Germany"));
```

Their properties:

- Any mutator (`add`, `put`, `remove`, `set`, `clear`, `sort`) throws `UnsupportedOperationException`.
- **No `null` elements, keys or values** are allowed. `null` throws `NullPointerException`, and so does `list.contains(null)`.
- `Set.of` and `Map.of` **reject duplicates** with `IllegalArgumentException`.
- The iteration order of `Set.of` and `Map.of` is **deliberately randomized between JVM runs**, so code can't come to depend on it.
- They use memory-efficient, specialized implementations, and they are serializable.

### Copies (Java 10+)

```java
List<String> mutable = new ArrayList<>(List.of("a", "b"));
List<String> snapshot = List.copyOf(mutable);  // independent, immutable copy
mutable.add("c");
System.out.println(snapshot);                  // [a, b]: unaffected
// Set.copyOf and Map.copyOf work the same way (duplicates are collapsed in Set.copyOf)
```

`copyOf` on a collection that is already immutable usually returns the same instance, so it is cheap to call defensively.

### Unmodifiable views

```java
List<String> backing = new ArrayList<>(List.of("x", "y"));
List<String> view = Collections.unmodifiableList(backing);
// view.add("z");             // UnsupportedOperationException
backing.add("z");
System.out.println(view);    // [x, y, z]: a VIEW sees changes to the backing list!
```

Use views to expose internal state *read-only* without copying, when callers are allowed to observe changes.

### Streams

```java
List<String> a = stream.toList();                          // Java 16+: unmodifiable, allows nulls
List<String> b = stream.collect(Collectors.toList());      // currently ArrayList, but no guarantees
List<String> c = stream.collect(Collectors.toUnmodifiableList()); // unmodifiable, rejects nulls
```

### Arrays.asList

```java
String[] arr = {"a", "b", "c"};
List<String> fixed = Arrays.asList(arr);
fixed.set(0, "z");          // allowed, and writes through to arr
System.out.println(arr[0]); // z
// fixed.add("d");          // UnsupportedOperationException: fixed size!

int[] primitives = {1, 2, 3};
List<int[]> oops = Arrays.asList(primitives); // a List with ONE element (the array itself)
List<Integer> ok = Arrays.stream(primitives).boxed().toList();
```

### Comparison

| Creation method | Modifiable? | Nulls? | Reflects source changes? |
|---|---|---|---|
| `List.of(...)` / `Set.of` / `Map.of` | No | No | n/a |
| `List.copyOf(c)` | No | No | No |
| `Collections.unmodifiableList(l)` | No (view) | Yes | **Yes** |
| `stream.toList()` | No | Yes | No |
| `Collectors.toUnmodifiableList()` | No | No | No |
| `Arrays.asList(arr)` | `set` only (fixed size) | Yes | **Yes (both ways)** |
| `new ArrayList<>(c)` | Yes | Yes | No |

> "Unmodifiable" means you can't change the collection's structure through this reference. It does **not** make the *elements* immutable. `List.of(new StringBuilder())` still lets you mutate the `StringBuilder`.

## The Collections Utility Class

`java.util.Collections` is a toolbox of static methods that work on collections:

```java
import java.util.*;

List<Integer> nums = new ArrayList<>(List.of(5, 3, 9, 1, 7));

// Ordering
Collections.sort(nums);                                  // [1, 3, 5, 7, 9]
Collections.sort(nums, Collections.reverseOrder());      // [9, 7, 5, 3, 1]
Collections.reverse(nums);                               // [1, 3, 5, 7, 9]
Collections.shuffle(nums, new Random(42));               // reproducible shuffle
Collections.swap(nums, 0, 1);
Collections.rotate(nums, 2);                             // shift right by 2

// Searching (binarySearch requires a sorted list!)
Collections.sort(nums);
int idx = Collections.binarySearch(nums, 7);             // index of 7, or (-(insertion point) - 1)
Integer max = Collections.max(nums);
Integer min = Collections.min(nums, Comparator.naturalOrder());

// Analysis
int freq = Collections.frequency(List.of("a", "b", "a"), "a");    // 2
boolean noOverlap = Collections.disjoint(Set.of(1, 2), Set.of(3)); // true

// Construction
List<String> blanks = new ArrayList<>(Collections.nCopies(5, "")); // 5 empty strings
Collections.addAll(nums, 11, 13, 17);
Collections.fill(blanks, "-");

// Special-purpose immutable instances
List<String> none = Collections.emptyList();
Set<String> one = Collections.singleton("only");
Map<String, Integer> single = Collections.singletonMap("k", 1);

// Wrappers
List<String> syncList = Collections.synchronizedList(new ArrayList<>());
List<String> readOnly = Collections.unmodifiableList(syncList);
List<String> typeSafe = Collections.checkedList(new ArrayList<>(), String.class); // fails fast on heap pollution
Queue<Integer> lifo = Collections.asLifoQueue(new ArrayDeque<>());                // adapt a Deque to a LIFO Queue
```

**Synchronized wrappers need manual locking when you iterate:**

```java
List<String> sync = Collections.synchronizedList(new ArrayList<>());
// Individual calls are thread-safe, but iteration is not:
synchronized (sync) {
    for (String s : sync) {
        // ...
    }
}
```

This is one reason to prefer the `java.util.concurrent` collections in multi-threaded code.

## Iteration, Fail-Fast Behavior and ConcurrentModificationException

The non-concurrent collections (`ArrayList`, `HashMap` and friends) have **fail-fast** iterators. Each collection keeps a `modCount` that increases on every structural change. The iterator remembers the value it saw at creation and throws `ConcurrentModificationException` if the count has changed by the time `next()` is called.

The most common way to hit this exception is single-threaded code that removes elements during a for-each loop:

```java
List<String> names = new ArrayList<>(List.of("ann", "bob", "cid", "dan"));

// WRONG: throws ConcurrentModificationException
for (String n : names) {
    if (n.startsWith("b")) names.remove(n);
}

// RIGHT #1: Iterator.remove()
Iterator<String> it = names.iterator();
while (it.hasNext()) {
    if (it.next().startsWith("b")) it.remove();
}

// RIGHT #2: removeIf (clearest, and optimized for ArrayList)
names.removeIf(n -> n.startsWith("b"));

// For maps: remove through the views
Map<String, Integer> stock = new HashMap<>(Map.of("a", 0, "b", 5, "c", 0));
stock.entrySet().removeIf(e -> e.getValue() == 0);
stock.values().removeIf(v -> v == 0);
```

Fail-fast behaviour is a **best-effort bug detector, not a concurrency control**. Don't write code that relies on catching the exception.

The iteration semantics of each family:

| Family | Iterator behaviour |
|---|---|
| `ArrayList`, `HashMap`, `TreeMap`, and others | **Fail-fast**: throws `ConcurrentModificationException` on concurrent structural modification. |
| `ConcurrentHashMap`, `ConcurrentSkipListMap`, `ConcurrentLinkedQueue`, blocking queues | **Weakly consistent**: never throws, traverses elements as they existed at some point, may or may not reflect later changes. |
| `CopyOnWriteArrayList`, `CopyOnWriteArraySet` | **Snapshot**: iterates a frozen copy and never sees later changes. |

## Performance Cheat Sheet

### Time complexity

| Class | Add | Remove | Get / Lookup | Contains | Notes |
|---|---|---|---|---|---|
| `ArrayList` | O(1)* end, O(n) middle | O(n) | O(1) by index | O(n) | *amortized |
| `LinkedList` | O(1) ends | O(1) ends / at iterator, O(n) by index | O(n) by index | O(n) | High memory per element |
| `CopyOnWriteArrayList` | O(n) | O(n) | O(1) | O(n) | Lock-free reads |
| `HashSet` / `HashMap` | O(1) avg | O(1) avg | O(1) avg | O(1) avg | O(log n) worst for treeified bins |
| `LinkedHashSet` / `LinkedHashMap` | O(1) | O(1) | O(1) | O(1) | Ordered iteration |
| `TreeSet` / `TreeMap` | O(log n) | O(log n) | O(log n) | O(log n) | Sorted, navigable |
| `EnumSet` / `EnumMap` | O(1) | O(1) | O(1) | O(1) | Fastest for enum keys |
| `IdentityHashMap` | O(1) avg | O(1) avg | O(1) avg | O(1) avg | Uses `==` |
| `ArrayDeque` | O(1)* ends | O(1) ends | O(1) peek ends | O(n) | No nulls |
| `PriorityQueue` | O(log n) | O(log n) poll, O(n) arbitrary | O(1) peek | O(n) | Iterator unordered |
| `ConcurrentHashMap` | O(1) avg | O(1) avg | O(1) avg | O(1) avg | Lock-free reads |
| `ConcurrentSkipListMap` / `Set` | O(log n) | O(log n) | O(log n) | O(log n) | Sorted, concurrent |
| `ArrayBlockingQueue` / `LinkedBlockingQueue` | O(1) | O(1) head | O(1) peek | O(n) | Blocking |

### Ordering, nulls and thread safety

| Class | Ordering | Null elements / keys | Thread-safe |
|---|---|---|---|
| `ArrayList`, `LinkedList` | Insertion (index) | Yes | No |
| `Vector`, `Stack` | Insertion | Yes | Yes (coarse) |
| `CopyOnWriteArrayList` | Insertion | Yes | Yes |
| `HashSet`, `HashMap` | None | One null | No |
| `LinkedHashSet`, `LinkedHashMap` | Insertion (or access) | One null | No |
| `TreeSet`, `TreeMap` | Sorted | No (natural ordering) | No |
| `EnumSet`, `EnumMap` | Enum declaration | No | No |
| `WeakHashMap` | None | One null | No |
| `IdentityHashMap` | None | One null | No |
| `Hashtable`, `Properties` | None | No | Yes (coarse) |
| `ArrayDeque`, `PriorityQueue` | FIFO/LIFO, priority | No | No |
| `ConcurrentHashMap` | None | No | Yes |
| `ConcurrentSkipListMap` / `Set` | Sorted | No | Yes |
| All `BlockingQueue`s, `ConcurrentLinkedQueue` / `Deque` | FIFO / priority / delay | No | Yes |
| `List.of`, `Set.of`, `Map.of` | List: insertion; Set/Map: unspecified | No | Yes (immutable) |

### Beyond Big-O

- **Cache locality matters more than textbooks suggest.** Array-backed structures (`ArrayList`, `ArrayDeque`, `HashMap`'s table) usually beat node-based ones (`LinkedList`, `TreeMap`) for the same Big-O, and sometimes even for a worse one.
- **Boxing is costly.** A `List<Integer>` of a million elements holds a million `Integer` objects, each with an object header. For large numeric data, consider primitive arrays, `IntStream`, `BitSet`, or primitive collection libraries such as fastutil, Eclipse Collections or HPPC.
- **Pre-size large collections** (`new ArrayList<>(n)`, `HashMap.newHashMap(n)`) to avoid repeated resizing and copying.
- **A good `hashCode` is essential.** A `hashCode` that returns a constant turns a `HashMap` into a slow tree, or a linked list if the keys aren't `Comparable`.

## Common Pitfalls

1. **Overriding `equals` without `hashCode`.** Hash-based collections will fail to find "equal" objects. Use records, or generate both methods together.

2. **Mutating hash keys or sorted elements after insertion.** The entry ends up in the wrong bucket or the wrong tree position and becomes unreachable.

3. **Defaulting to `LinkedList`.** Prefer `ArrayList` for lists and `ArrayDeque` for queues and stacks.

4. **Removing elements inside a for-each loop.** Use `removeIf` or `Iterator.remove()`.

5. **Assuming `HashMap` or `HashSet` iteration order.** It can change between runs, JDK versions or after a resize. Use `LinkedHashMap` or `TreeMap` when order matters.

6. **Expecting `PriorityQueue` iteration to be sorted.** Only `poll()` gives priority order.

7. **Writing a comparator that is inconsistent with `equals` for a `TreeSet` or `TreeMap`.** Elements the comparator treats as equal get de-duplicated silently. Add tie-breakers.

8. **Treating unmodifiable views as immutable.** `Collections.unmodifiableList` reflects changes made to the backing list. Use `List.copyOf` for a true snapshot.

9. **Calling `add` on `Arrays.asList(...)`.** It is fixed-size. Wrap it: `new ArrayList<>(Arrays.asList(...))`.

10. **Putting `null` into `List.of`, `ConcurrentHashMap`, `ArrayDeque` or `TreeMap`.** You get a `NullPointerException`. Model absence explicitly instead, for example with `Optional` or by leaving the key out.

11. **Check-then-act on concurrent maps.** Use `putIfAbsent`, `computeIfAbsent` and `merge`.

12. **Iterating over a synchronized wrapper without locking it.** Synchronize on the wrapper for the whole iteration, or use a concurrent collection.

13. **Using unbounded queues in production pipelines.** An unbounded `LinkedBlockingQueue` or `ConcurrentLinkedQueue` just moves an overload problem into an `OutOfMemoryError`. Bound your queues and decide what happens when they are full.

14. **Sizing a `HashMap` with `new HashMap<>(n)` and expecting no resizing.** Use `HashMap.newHashMap(n)`.

15. **Calling `list.remove(i)` on a `List<Integer>` when you meant to remove a value.** Use `remove(Integer.valueOf(x))`.

## How to Choose: A Decision Guide

Start from **what you need to do** with the data:

**Do you need key → value lookups?**

- Keys are enum constants → **`EnumMap`**
- Shared between threads:
  - Keys must be sorted → **`ConcurrentSkipListMap`**
  - Otherwise → **`ConcurrentHashMap`**
- Keys must stay sorted, or you need range and floor/ceiling queries → **`TreeMap`**
- You need insertion order or LRU eviction → **`LinkedHashMap`**
- Keys must be compared by identity → **`IdentityHashMap`**
- Entries should disappear when the keys are garbage collected → **`WeakHashMap`**
- Fixed and known at compile time → **`Map.of` / `Map.ofEntries`**
- Otherwise → **`HashMap`**

**Do you need unique elements?**

- Elements are enum constants → **`EnumSet`**
- Shared between threads:
  - Must be sorted → **`ConcurrentSkipListSet`**
  - Small and read-mostly → **`CopyOnWriteArraySet`**
  - Otherwise → **`ConcurrentHashMap.newKeySet()`**
- Must stay sorted, or you need nearest-match queries → **`TreeSet`**
- Must preserve insertion order → **`LinkedHashSet`**
- Fixed → **`Set.of`**
- Otherwise → **`HashSet`**

**Do you need to process elements in some order (a queue or stack)?**

- Single-threaded:
  - Process by priority → **`PriorityQueue`**
  - FIFO, LIFO or both ends → **`ArrayDeque`**
- Multi-threaded, consumers should *wait* for work:
  - Bounded with backpressure → **`ArrayBlockingQueue`** or bounded **`LinkedBlockingQueue`**
  - Priority order → **`PriorityBlockingQueue`**
  - Run after a delay → **`DelayQueue`**
  - Direct hand-off, no buffering → **`SynchronousQueue`**
  - Optional "wait until consumed" → **`LinkedTransferQueue`**
  - Both ends, for work stealing or re-queueing at the front → **`LinkedBlockingDeque`**
- Multi-threaded, non-blocking → **`ConcurrentLinkedQueue`** / **`ConcurrentLinkedDeque`**

**Do you need an ordered sequence with positions?**

- Shared between threads, read-mostly (listeners) → **`CopyOnWriteArrayList`**
- Heavy insertions and removals at an iterator's cursor → **`LinkedList`** (rarely)
- Fixed → **`List.of`**
- Otherwise → **`ArrayList`**

## Conclusion

The Java Collections Framework provides a specialized class for most data-handling problems. Each one comes with its own trade-offs:

- **`ArrayList`, `HashMap`, `HashSet` and `ArrayDeque`** are your defaults. They cover most code paths and are hard to beat.
- **`LinkedHashMap`, `LinkedHashSet`, `TreeMap` and `TreeSet`** add ordering. Use the linked variants for insertion order (and LRU caches), and the tree variants for sorting and range queries.
- **`EnumSet` and `EnumMap`** are the fastest and most readable option whenever enums are involved.
- **`PriorityQueue`** is the tool for anything that means "next most important".
- **`WeakHashMap` and `IdentityHashMap`** are specialist tools. They are invaluable in the right place and a source of bugs anywhere else.
- **The `java.util.concurrent` collections** (`ConcurrentHashMap`, `ConcurrentSkipListMap`, `CopyOnWriteArrayList` and the blocking queues) are the right foundation for shared mutable state. They are almost always a better choice than `Vector`, `Hashtable` or `synchronized*` wrappers.
- **Immutable collections** (`List.of`, `copyOf`, `stream.toList()`) should be the default for data that doesn't need to change after it is built.

Choose based on access patterns, ordering requirements and concurrency needs, write your code against interfaces, and let measurements, not assumptions, guide performance-driven changes.

## Sources

- [java.util package summary (Java SE 21 API)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/package-summary.html)
- [java.util.concurrent package summary (Java SE 21 API)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html)
- [JEP 431: Sequenced Collections](https://openjdk.org/jeps/431)
- [JEP 269: Convenience Factory Methods for Collections](https://openjdk.org/jeps/269)
- Joshua Bloch, *Effective Java*, 3rd Edition (Items 36, 37, 54, 58)
