---
title: StringBuilder vs StringBuffer vs String in Java - Memory Allocation, Byte Arrays, Capacity Growth and Internals
date: 2027-01-02
summary: A deep dive into how String, StringBuilder and StringBuffer allocate memory in Java, from compact-string byte arrays and capacity growth to invokedynamic concatenation, locking and measured allocation numbers.
tag: java, strings, jvm, performance, memory
draft: false
related: garbage-collection-in-go-vs-java,types-of-garbage-collectors-in-java,concurrent-vs-synchronized-collections-in-java,top-10-java-arraylist-interview-questions,java-collections-framework-explained
---

## Introduction

"Use `StringBuilder` instead of `+`" is one of the first performance tips every Java developer hears. It is good advice inside a loop, but it's often applied where it makes things worse. The reasons are all about memory: how many arrays get allocated, how big they are, and how many times the same characters get copied from one array to another.

This article looks at the three classes from the inside:

- How a `String` is stored: the `byte[]`, the coder, the cached hash, and what each object really costs in bytes.
- Why immutability makes repeated concatenation quadratic, with measured numbers.
- What `javac` and the JVM do with `+` today, and why a one-line concatenation no longer needs a `StringBuilder`.
- The internals of `AbstractStringBuilder`, the shared parent of `StringBuilder` and `StringBuffer`: its fields, initial capacities, the growth formula, Latin-1 to UTF-16 inflation, and why `toString()` always copies.
- What `StringBuffer` adds on top: a lock on every method and a cached `toString()` result.
- The JIT optimisations, related APIs (`String.join`, `StringJoiner`, `repeat`), pitfalls with fixes, and a decision guide.

The source code quoted comes from OpenJDK 22. Every complete program below was compiled and run on **JDK 22.0.1** (HotSpot, 64-bit, default flags). The allocation numbers were measured with `com.sun.management.ThreadMXBean.getCurrentThreadAllocatedBytes()`, which counts the exact bytes a thread allocates. Where a newer JDK changes the picture, the text says so: since JDK 24 the JDK compiles string concatenation differently, and in JDK 27 the object header shrinks to 8 bytes by default, which changes some of the sizes below. The programs need Java 21 or later.

## The Short Answer

| | `String` | `StringBuilder` | `StringBuffer` |
| --- | --- | --- | --- |
| Since | 1.0 | 1.5 | 1.0 |
| Mutable | No | Yes | Yes |
| Storage | `final byte[] value`, exact size | `byte[] value` with spare capacity | Same as `StringBuilder` |
| Encoding | Latin-1 (1 byte/char) or UTF-16 (2 bytes/char), fixed at creation | Starts Latin-1, switches to UTF-16 on the first wider char | Same as `StringBuilder` |
| Changing it | Allocates a new `String` and a new array every time | Writes in place; grows the array when full | Same, under a lock |
| Growth | None | `new = 2 × old + 2` chars, or what's needed if more | Same |
| Thread-safe | Yes (immutable) | No | Each method is `synchronized` |
| `toString()` | Returns itself | Copies the used part of the array | Copies, then caches the result until the next change |
| `equals` / `hashCode` | By content, hash cached | By identity | By identity |
| Use it for | Values you keep, pass around, use as keys | Building text in a loop or across methods, on one thread | Legacy APIs that require it |

Three things to remember:

1. **A `String` never changes.** Every "modification" creates a new `String` and a new `byte[]` and copies every character into it. Doing that in a loop copies the same characters over and over.
2. **A builder keeps one array with room to spare** and writes new characters into it. When the array is full it allocates one about twice as big. Growing to *n* characters costs about *n* copied characters in total, not *n*²/2.
3. **For a single expression such as `"Order " + id + " total=" + total`, plain `+` is already optimal** on Java 9 and later. It measures the result, allocates one array of the exact size and fills it. A hand-written `StringBuilder` is worse: in the measurement below, 256 bytes instead of 80 for the same 35-character message.

## Three Classes, One Shared Engine

`String` and `StringBuffer` both date from Java 1.0. `StringBuffer` was the only mutable string class for eight years, so every `+` in Java 1.0 to 1.4 compiled to `StringBuffer` calls, and every one of them took a lock.

Java 5 added `StringBuilder`, a copy of `StringBuffer` without the locking, and moved the shared code into a package-private parent, `AbstractStringBuilder`. In current JDKs that parent is a sealed class:

```java
abstract sealed class AbstractStringBuilder implements Appendable, CharSequence
    permits StringBuilder, StringBuffer {
    // all the storage and algorithms live here
}

public final class StringBuilder extends AbstractStringBuilder
    implements java.io.Serializable, Comparable<StringBuilder>, CharSequence { ... }

public final class StringBuffer extends AbstractStringBuilder
    implements java.io.Serializable, Comparable<StringBuffer>, CharSequence { ... }
```

Nearly all of the memory behaviour in this article, including capacity, growth, encoding and copying, is in `AbstractStringBuilder`, so it applies to both classes. `StringBuilder` overrides each method only to narrow the return type so calls can be chained. `StringBuffer` overrides each method to add `synchronized` and to clear its `toString()` cache.

All three implement `CharSequence`, the read-only interface (`length()`, `charAt()`, `subSequence()`, `chars()`) that many APIs accept. So you can often pass a builder to an API without calling `toString()` on it first.

## How a String Is Stored

### The fields

Here are the instance fields of `java.lang.String` in OpenJDK 22, with the comments shortened:

```java
public final class String
    implements java.io.Serializable, Comparable<String>, CharSequence,
               Constable, ConstantDesc {

    @Stable
    private final byte[] value;   // the characters, Latin-1 or UTF-16 encoded

    private final byte coder;     // LATIN1 = 0 or UTF16 = 1

    private int hash;             // cached hashCode(), 0 until first computed

    private boolean hashIsZero;   // true if the hash really is 0
}
```

Four things to notice:

- **`value` is a `byte[]`, not a `char[]`.** This is the compact strings change, covered next.
- **`value` is `final` and never exposed.** No method of `String` writes to the array after construction, and no method returns it. That is what makes a `String` immutable. (`@Stable` tells the JIT it may treat the array's contents as constants once they are set.)
- **`hash` is computed lazily and cached.** The first `hashCode()` call walks the characters, and later calls return the stored value. `hashIsZero` exists so that a string whose hash really is 0 doesn't get recomputed on every call. This is why `String` is such a cheap `HashMap` key.
- **There is no length field.** The length is `value.length >> coder`: the number of bytes, halved for UTF-16.

### From char[] to byte[]: compact strings

Up to Java 8, `String` held a `char[]`, so every character took 2 bytes even though most strings in most applications (identifiers, JSON keys, log lines, SQL, URLs) contain only characters that fit in one byte. The JEP's motivation says it plainly: data from many applications showed that strings are a major component of heap usage, and that most of them contain only Latin-1 characters. For those strings, half of every `char[]` was zero bytes.

[JEP 254: Compact Strings](https://openjdk.org/jeps/254), delivered in Java 9, changed the representation to a `byte[]` plus a `coder` flag:

- If every character of the string is in the Latin-1 range (`\u0000` to `\u00FF`), the string is stored with **one byte per character** and `coder = LATIN1`.
- Otherwise it is stored as **UTF-16, two bytes per character**, and `coder = UTF16`. Characters outside the Basic Multilingual Plane, such as most emoji, still take a surrogate pair, four bytes.

The choice is made once, when the string is created, and applies to the whole string. One `€` (U+20AC) in a 10,000-character string makes all 10,000 characters take two bytes.

Every operation on `String` checks the coder and calls either `StringLatin1` or `StringUTF16`, two internal classes with the real implementations. Many of their methods are JVM intrinsics (`@IntrinsicCandidate`): the JIT replaces them with hand-written vectorised machine code.

You can turn compact strings off with `-XX:-CompactStrings`, which makes every string and every builder UTF-16. There is rarely a reason to. If you have one, it is mostly for workloads that are almost entirely non-Latin-1 text, where the coder checks gain nothing.

### What a String really costs

A `String` is two objects: the `String` itself and its `byte[]`. Every object starts with a header. An array header also includes the length. HotSpot then rounds each object's size up to a multiple of 8 bytes. With the defaults on a 64-bit JVM (compressed references, because the heap is under 32 GB), the numbers are:

| Part | Classic header (JDK 8 to 26) | Compact header (JDK 27 default) |
| --- | --- | --- |
| Object header | 12 bytes | 8 bytes |
| `String` object: header + `value` (4) + `hash` (4) + `coder` (1) + `hashIsZero` (1) | 22 → **24 bytes** | 18 → **24 bytes** |
| `byte[]` header (including the length) | 16 bytes | 12 bytes |
| `byte[n]` | 16 + *n*, rounded up to 8 | 12 + *n*, rounded up to 8 |

So `"ORD-100042"` (10 Latin-1 characters) costs 24 + 32 = **56 bytes** with the classic header. The measurement below confirms this: `toString()` on a builder holding exactly that text allocated 56 bytes. With one non-Latin-1 character (`"ORD-10004€"`) the array holds 20 bytes and the total is 24 + 40 = **64 bytes**. Under Java 8 the same Latin-1 string was a 24-byte `String` plus a `char[10]` of 16 + 20 → 40 bytes, 64 in total.

The compact-header column is calculated from the layout rules, not measured, since the JDK used for the measurements is 22. Compact object headers were added in JDK 24 as an experiment, became a product option in JDK 25 ([JEP 519](https://openjdk.org/jeps/519)), and are on by default in JDK 27. They don't shrink the `String` object itself, because 18 bytes still rounds up to 24, but each array is 4 bytes smaller, which sometimes saves 8 bytes after rounding.

Two conclusions follow:

- **Short strings are mostly overhead.** A 10-character string spends 40 of its 56 bytes on headers, fields and padding. Avoid creating millions of short strings you don't need, and you'll save more than any encoding trick would.
- **Each intermediate string costs at least two allocations**: the `String` and its array. That's what repeated concatenation multiplies.

### What immutability buys, and what it costs

Because `value` never changes, the JDK can share it safely:

- **`new String(original)` shares the array.** The copy constructor only copies the `value` reference, the coder and the cached hash. No bytes are copied.
- **`substring`, `strip()`, `concat("")` and similar methods return `this`** when the result equals the whole string.
- **String literals are shared.** Every `"PAID"` literal in every class loaded by the JVM refers to one `String` object in the string pool.
- **Strings can be shared across threads without locks**, and the JIT can assume their contents don't change.

The cost is the other side of the same rule: you can't append to a `String`, you can only build a new one.

Before Java 7 update 6, `String` also had `offset` and `count` fields, and `substring()` returned a new `String` that shared the parent's array. That made `substring` O(1), but a 10-character substring of a 10 MB string kept all 10 MB alive. Since 7u6, `substring` copies the characters it needs, and the two fields are gone. Builders copy on `toString()` for a similar reason, as you'll see below.

## Why Repeated Concatenation Is Expensive

### One `+=`, two allocations

```java
String report = "";
for (Order order : orders) {
    report += order.toCsvLine();
}
```

Each `report += line` has to produce a new `String` because the old one can't be changed. It allocates:

1. a new `byte[]` of size `report.length() + line.length()`,
2. a new `String` object around it,

and copies **all of `report`** plus the new line into the array. The previous `report` becomes garbage immediately.

### The quadratic cost

If each line has *L* characters and there are *n* lines, iteration *k* allocates and copies about *k × L* bytes. Over the whole loop:

```
L + 2L + 3L + ... + nL  =  L × n(n+1)/2  ≈  L × n² / 2
```

For 10,000 lines of 32 characters, that is 32 × 10,000² / 2 = **1.6 billion bytes** of allocation and copying, to produce a string of 320,000 characters. The measurement in [Measuring It](#measuring-it-building-a-10000-line-report) confirms the figure almost to the byte: 1,600,559,952 bytes.

The garbage collector deals with this better than you might expect, since nearly all of those arrays die young and a young collection costs little for dead objects. The copying, though, is pure CPU work, and once the string grows past a certain size each new array is large enough that G1 allocates it as a *humongous object* straight into the old generation, which is much more expensive to reclaim. (How the collectors handle such objects is covered in [Types of Garbage Collectors in Java](/blog/types-of-garbage-collectors-in-java).)

## What javac Does With `+`

The `+` operator on strings is compiled differently depending on the target version, and this matters more than most advice acknowledges.

### Java 8 and earlier: a hidden StringBuilder

Take this method:

```java
static String describe(String orderId, int items, double total) {
    return "Order " + orderId + " has " + items + " items, total=" + total;
}
```

Compiled for Java 8 (or with `-XDstringConcat=inline` on a newer `javac`), it becomes a `StringBuilder` chain. This is the real `javap -c` output:

```
 0: new           #7    // class java/lang/StringBuilder
 3: dup
 4: invokespecial #9    // Method java/lang/StringBuilder."<init>":()V
 7: ldc           #10   // String Order
 9: invokevirtual #12   // Method java/lang/StringBuilder.append:(Ljava/lang/String;)Ljava/lang/StringBuilder;
12: aload_0
13: invokevirtual #12   // Method java/lang/StringBuilder.append:(Ljava/lang/String;)Ljava/lang/StringBuilder;
16: ldc           #16   // String  has
18: invokevirtual #12   // Method java/lang/StringBuilder.append:(Ljava/lang/String;)Ljava/lang/StringBuilder;
21: iload_1
22: invokevirtual #18   // Method java/lang/StringBuilder.append:(I)Ljava/lang/StringBuilder;
25: ldc           #21   // String  items, total=
27: invokevirtual #12   // Method java/lang/StringBuilder.append:(Ljava/lang/String;)Ljava/lang/StringBuilder;
30: dload_2
31: invokevirtual #23   // Method java/lang/StringBuilder.append:(D)Ljava/lang/StringBuilder;
34: invokevirtual #26   // Method java/lang/StringBuilder.toString:()Ljava/lang/String;
37: areturn
```

The builder starts with the default capacity of 16 characters, which is too small for almost any real message. So the chain typically grows the array once or twice and then copies everything again in `toString()`. For a 35-character result, that adds up to four arrays: 16, 34 and 70 bytes inside the builder, then 35 for the final string.

### Java 9 and later: invokedynamic

[JEP 280: Indify String Concatenation](https://openjdk.org/jeps/280) changed what `javac` emits. The same method compiled by JDK 22 is a single instruction:

```
0: aload_0
1: iload_1
2: dload_2
3: invokedynamic #7,  0   // InvokeDynamic #0:makeConcatWithConstants:(Ljava/lang/String;ID)Ljava/lang/String;
8: areturn
```

The constant parts are stored in the class file as a *recipe*, with `\u0001` marking each argument (`javap -v` output, abridged):

```
BootstrapMethods:
  StringConcatFactory.makeConcatWithConstants
    Method arguments:
      Order \u0001 has \u0001 items, total=\u0001
```

The first time the instruction runs, the JVM calls the bootstrap method `java.lang.invoke.StringConcatFactory.makeConcatWithConstants`, which builds code specialised for this recipe and these argument types and links it to the call site. Later calls go straight to that code. The main benefit of the design is that the *strategy* now lives in the JDK and not in your class files: code compiled in 2017 gets every later JDK improvement without recompiling.

### How the exact-size strategy works

JDK 9 shipped several strategies and used an exact-sizing one by default. Later JDKs removed the others, and from then until JDK 23 the default was built by a method called `generateMHInlineCopy`. Its comment explains the idea: "it builds the byte[] array on its own and passes that byte[] array to String constructor ... without copying." In outline, for the recipe above it does the following:

1. **Measure.** For each argument it computes the length it will have as text, and whether it needs UTF-16. `int` and `long` values are measured with `Integer.stringSize`/`Long.stringSize`, without creating a string. Length and coder are packed into one `long` (`StringConcatHelper.mix`).
2. **Allocate once.** It allocates a `byte[]` of exactly the final size (`StringConcatHelper.newArray`).
3. **Fill from the end.** It writes each argument and constant into the array, last one first (`StringConcatHelper.prepend`). Numbers are written as digits directly into the array.
4. **Wrap without copying.** It creates the `String` with the package-private constructor `String(byte[] value, byte coder)`, which takes ownership of the array.

You can see the same four steps in `StringConcatHelper.simpleConcat`, which handles two-part concatenations and `String.concat()`:

```java
static String simpleConcat(Object first, Object second) {
    String s1 = stringOf(first);
    String s2 = stringOf(second);
    if (s1.isEmpty()) {
        // newly created string required, see JLS 15.18.1
        return new String(s2);
    }
    if (s2.isEmpty()) {
        // newly created string required, see JLS 15.18.1
        return new String(s1);
    }
    // start "mixing" in length and coder or arguments, order is not
    // important
    long indexCoder = mix(initialCoder(), s1);
    indexCoder = mix(indexCoder, s2);
    byte[] buf = newArray(indexCoder);
    // prepend each argument in reverse order, since we prepending
    // from the end of the byte array
    indexCoder = prepend(indexCoder, buf, s2);
    indexCoder = prepend(indexCoder, buf, s1);
    return newString(buf, indexCoder);
}
```

Result: **one array of exactly the right size plus one `String` object**. There is no spare capacity, no growth and no final copy. A builder can't match this, because a builder has to copy its array in `toString()`.

Strings, `boolean`, `char`, `int` and `long` arguments are handled directly. `float`, `double` and objects are converted with `String.valueOf` first, which allocates one temporary string per argument. `null` becomes `"null"`.

### Since JDK 24: a hidden class instead of method handles

In JDK 24 the default strategy was replaced by one that generates a small **hidden class** for each concatenation shape, using the ClassFile API ([JDK-8336856](https://bugs.openjdk.org/browse/JDK-8336856)). The old method-handle tree could be slow to bootstrap and expensive for the JIT to compile when a concatenation had many arguments. The generated code does the same measure, allocate, fill and wrap steps, so the memory profile is unchanged: one exact-size array and one `String`.

### Measured: `+` against a hand-written builder

This program compares the two ways of writing the message. The numbers need the JIT to have compiled both methods, so the program warms them up and then averages over a million calls.

```java
import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.util.function.Supplier;

public class OrderMessageCost {

    private static final ThreadMXBean THREADS =
            (ThreadMXBean) ManagementFactory.getThreadMXBean();
    private static final String[] SINK = new String[1024];

    static String withPlus(String orderId, int items, long totalCents) {
        return "Order " + orderId + " has " + items + " items, total=" + totalCents;
    }

    static String withBuilder(String orderId, int items, long totalCents) {
        return new StringBuilder()
                .append("Order ").append(orderId)
                .append(" has ").append(items)
                .append(" items, total=").append(totalCents)
                .toString();
    }

    static long bytesPerCall(Supplier<String> call) {
        for (int i = 0; i < 2_000_000; i++) {
            SINK[i & 1023] = call.get(); // warm up so the JIT compiles the method
        }
        int calls = 1_000_000;
        long before = THREADS.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < calls; i++) {
            SINK[i & 1023] = call.get();
        }
        return (THREADS.getCurrentThreadAllocatedBytes() - before) / calls;
    }

    public static void main(String[] args) {
        System.out.println(withPlus("ORD-7", 5, 5997)); // Order ORD-7 has 5 items, total=5997
        System.out.println("+             : " + bytesPerCall(() -> withPlus("ORD-7", 5, 5997)) + " bytes");
        System.out.println("StringBuilder : " + bytesPerCall(() -> withBuilder("ORD-7", 5, 5997)) + " bytes");
    }
}
```

Output on JDK 22:

```
Order ORD-7 has 5 items, total=5997
+             : 80 bytes
StringBuilder : 256 bytes
```

The 80 bytes are exactly a 24-byte `String` plus a `byte[35]` (16 + 35 → 56). The builder version allocates a `byte[16]`, grows it to 34 and then 70 bytes, and copies 35 bytes into the final string: 32 + 56 + 88 + 56 = 232 bytes of arrays, plus the 24-byte `String`. That is 256, more than three times as much. (In the interpreter it is 280, because the 24-byte builder object itself is allocated too. Once compiled, escape analysis removes that object.)

HotSpot's C2 compiler has an optimisation called `OptimizeStringConcat`, on by default, that tries to recognise `new StringBuilder().append(...)...toString()` chains and fuse them into one exact-size allocation. It only matches certain shapes, and it didn't help here. Don't count on it.

**Rule: for a single concatenation expression, write `+`.** It's clearer and, on Java 9 or later, it allocates less than anything you can write by hand.

### What invokedynamic can't fix: loops

Each `+` expression is optimised on its own. In this loop:

```java
for (Order order : orders) {
    report = report + order.toCsvLine();
}
```

every iteration is still a separate concatenation that creates a new exact-size copy of the whole report. Exact sizing doesn't change the quadratic total. This is where a builder belongs: one array that lives across all the iterations.

## Inside AbstractStringBuilder

### The four fields

```java
abstract sealed class AbstractStringBuilder implements Appendable, CharSequence
    permits StringBuilder, StringBuffer {

    byte[] value;          // the storage; NOT final, it is replaced when the builder grows
    byte coder;            // LATIN1 or UTF16, for the whole array
    boolean maybeLatin1;   // set after deletes/replaces: a UTF-16 builder may now fit Latin-1
    int count;             // number of chars in use
}
```

Compared with `String`:

- **`value` is not final.** Growing the builder means allocating a larger array and pointing `value` at it.
- **`count` is separate from the array length.** The array is usually larger than the content. The slack between `count` and the array length is the builder's *capacity* to grow without allocating. `capacity()` returns `value.length >> coder`, in characters.
- **`coder` applies to the whole buffer**, as in `String`.
- **`maybeLatin1`** is a hint set when characters are deleted or replaced. It tells `toString()` that a UTF-16 buffer might now contain only Latin-1 characters, so the string it creates may be compressed.

On a 64-bit JVM with compressed references, the `StringBuilder` object itself is 12 + 4 + 1 + 1 + 4 = 22 → **24 bytes**. `StringBuffer` adds one more reference field (the `toString()` cache), which makes it 26 → **32 bytes**.

### Constructors and the initial capacity

| Constructor | Initial array | Capacity (chars) |
| --- | --- | --- |
| `new StringBuilder()` | `byte[16]` | 16 |
| `new StringBuilder(int capacity)` | `byte[capacity]` | `capacity` |
| `new StringBuilder(String s)` | `s.length() + 16`, with the coder of `s` | `s.length() + 16` |
| `new StringBuilder(CharSequence cs)` | `cs.length() + 16` | `cs.length() + 16` |

The constructors are short:

```java
AbstractStringBuilder(int capacity) {
    if (COMPACT_STRINGS) {
        value = new byte[capacity];
        coder = LATIN1;
    } else {
        value = StringUTF16.newBytesFor(capacity);
        coder = UTF16;
    }
}

AbstractStringBuilder(String str) {
    int length = str.length();
    int capacity = (length < Integer.MAX_VALUE - 16)
            ? length + 16 : Integer.MAX_VALUE;
    final byte initCoder = str.coder();
    coder = initCoder;
    value = (initCoder == LATIN1)
            ? new byte[capacity] : StringUTF16.newBytesFor(capacity);
    append(str);
}
```

So `new StringBuilder(64)` allocates a 24-byte builder plus a `byte[64]` (16 + 64 = 80 bytes), 104 bytes in total. The capacity is counted in characters: the builder holds 64 characters whether they turn out to be Latin-1 or not, because switching to UTF-16 allocates a new array twice as large for the same capacity. More on that below.

A plain `new StringBuilder()` is 24 + 32 = **56 bytes** before you append anything. I measured these sizes:

| Expression | Bytes allocated (JDK 22) |
| --- | --- |
| `new StringBuilder()` | 56 |
| `new StringBuilder(64)` | 104 |
| `new StringBuffer()` | 64 |
| `builder.toString()` with 10 Latin-1 chars | 56 |
| `builder.toString()` with 10 chars, one of them `€` | 64 |

### The append path

Every `append` follows the same three steps: make sure there is room, write the characters, increase `count`. Here is `append(String)`:

```java
public AbstractStringBuilder append(String str) {
    if (str == null) {
        return appendNull();
    }
    int len = str.length();
    ensureCapacityInternal(count + len);
    putStringAt(count, str);
    count += len;
    return this;
}
```

`putStringAt` switches the builder to UTF-16 if the incoming string needs it, then copies the string's bytes into `value` at position `count` with `System.arraycopy` (Latin-1 into Latin-1 or UTF-16 into UTF-16) or an intrinsic widening loop (Latin-1 into UTF-16). When there is room, **appending allocates nothing**: it's an array copy into memory that already exists.

The primitive overloads don't create an intermediate `String` either. `append(int)` asks `Integer.stringSize(i)` how many digits it needs, reserves that room and writes the digits straight into the array:

```java
public AbstractStringBuilder append(int i) {
    int count = this.count;
    int spaceNeeded = count + Integer.stringSize(i);
    ensureCapacityInternal(spaceNeeded);
    if (isLatin1()) {
        StringLatin1.getChars(i, spaceNeeded, value);
    } else {
        StringUTF16.getChars(i, count, spaceNeeded, value);
    }
    this.count = spaceNeeded;
    return this;
}
```

`append(long)`, `append(boolean)` (the letters `t`,`r`,`u`,`e` are stored one by one) and `append(char)` work the same way. `append(float)` and `append(double)` hand the builder to the JDK's internal `FloatToDecimal`/`DoubleToDecimal` formatters (the shortest-decimal algorithm behind `Double.toString` since JDK 19), which append the digits without going through a `String`. `append(Object)` calls `String.valueOf(obj)`, which calls your `toString()`, so it creates a temporary string.

`append(CharSequence)` checks for `String` and for another builder and takes the fast path for each. Any other `CharSequence` is copied one character at a time.

### The growth formula

When the array is full, `ensureCapacityInternal` allocates a bigger one and copies the contents over:

```java
private void ensureCapacityInternal(int minimumCapacity) {
    // overflow-conscious code
    int oldCapacity = value.length >> coder;
    if (minimumCapacity - oldCapacity > 0) {
        value = Arrays.copyOf(value,
                newCapacity(minimumCapacity) << coder);
    }
}

private int newCapacity(int minCapacity) {
    int oldLength = value.length;
    int newLength = minCapacity << coder;
    int growth = newLength - oldLength;
    int length = ArraysSupport.newLength(oldLength, growth, oldLength + (2 << coder));
    if (length == Integer.MAX_VALUE) {
        throw new OutOfMemoryError("Required length exceeds implementation limit");
    }
    return length >> coder;
}
```

`ArraysSupport.newLength(oldLength, minGrowth, prefGrowth)` returns `oldLength + max(minGrowth, prefGrowth)`, capped as described in [Limits](#limits). The preferred growth here is `oldLength + 2` characters, so:

- **Normally the capacity becomes `2 × old + 2`**: 16 → 34 → 70 → 142 → 286 → 574 → 1150 → ...
- **If a single append needs more than that, the builder grows to exactly the size needed.** Appending 100 characters to an empty `new StringBuilder()` gives a capacity of 100, not 34.

The `+ 2` handles a capacity of 0: `new StringBuilder(0)` still grows, to 2. The `<< coder` in both places keeps the calculation in bytes, so a UTF-16 builder doubles in characters too.

This program shows the sequence:

```java
public class BuilderGrowth {
    public static void main(String[] args) {
        StringBuilder receipt = new StringBuilder();
        int capacity = receipt.capacity();
        System.out.println("initial capacity = " + capacity); // initial capacity = 16

        for (int i = 0; i < 300; i++) {
            receipt.append('#');
            if (receipt.capacity() != capacity) {
                System.out.println("grew at length " + receipt.length()
                        + ": " + capacity + " -> " + receipt.capacity());
                capacity = receipt.capacity();
            }
        }
        // grew at length 17: 16 -> 34
        // grew at length 35: 34 -> 70
        // grew at length 71: 70 -> 142
        // grew at length 143: 142 -> 286
        // grew at length 287: 286 -> 574

        StringBuilder bulk = new StringBuilder();
        bulk.append("x".repeat(100));
        System.out.println(bulk.capacity()); // 100: the needed size beats 2 * 16 + 2

        StringBuilder small = new StringBuilder(10);
        small.append("PAYMENT-REFERENCE-0000042"); // 25 chars
        System.out.println(small.capacity()); // 25: 2 * 10 + 2 = 22 would not be enough
    }
}
```

### Why doubling makes appends cheap

Each growth copies the characters written so far. With capacities *c*, 2*c*, 4*c*, ... up to the final capacity *C*, the total number of characters copied during growth is less than *C*, because each step copies half as much as the next. Since *C* is less than twice the final length *n*, growing to *n* characters copies fewer than 2*n* characters and allocates arrays that add up to less than 4*n*. **Each append is O(1) on average** (*amortised*), and the total work is linear, where `+=` in a loop is quadratic.

The garbage is also bounded. At any moment only the current array is alive, and all the earlier ones are unreachable as soon as the copy finishes.

`ArrayList` uses the same idea with a factor of 1.5 instead of 2 (see [Top 10 Java ArrayList Interview Questions](/blog/top-10-java-arraylist-interview-questions)). A smaller factor wastes less spare capacity but grows more often. For strings, which are usually built and then thrown away, doubling is the better trade.

### Presizing

If you know, or can estimate, the final length, pass it to the constructor or call `ensureCapacity(n)` before the loop. Then the builder allocates one array and never grows:

```java
int expectedLength = lines.size() * 40; // roughly 40 chars per CSV line
StringBuilder csv = new StringBuilder(expectedLength);
```

A rough overestimate is fine: the spare capacity isn't copied into the final `String`, because `toString()` copies only `count` characters. What an overestimate does cost is memory while the builder is alive. `new StringBuilder(1_000_000)` allocates a megabyte even if you only write ten characters. If it's a long-lived builder, `trimToSize()` shrinks the array to `count`, which is itself one more allocation and copy.

### Latin-1 to UTF-16 inflation

A new builder is Latin-1 (unless it is created from a UTF-16 string or compact strings are turned off). The first time you append a character above `\u00FF`, it has to switch the whole buffer to UTF-16:

```java
private void inflate() {
    if (!isLatin1()) {
        return;
    }
    byte[] buf = StringUTF16.newBytesFor(value.length);
    StringLatin1.inflate(value, 0, buf, 0, count);
    this.value = buf;
    this.coder = UTF16;
}
```

`newBytesFor(value.length)` allocates **twice as many bytes for the same capacity in characters**, and `StringLatin1.inflate` widens each byte into two. The capacity reported by `capacity()` doesn't change, but the memory behind it doubles:

```java
import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;

public class InvoiceInflation {

    private static final ThreadMXBean THREADS =
            (ThreadMXBean) ManagementFactory.getThreadMXBean();

    public static void main(String[] args) {
        StringBuilder invoice = new StringBuilder(1_000);
        invoice.append("Invoice INV-2027-0001, amount 100.00 ");
        System.out.println("capacity before = " + invoice.capacity()); // capacity before = 1000

        long before = THREADS.getCurrentThreadAllocatedBytes();
        invoice.append('€'); // the first character outside Latin-1
        long inflation = THREADS.getCurrentThreadAllocatedBytes() - before;

        System.out.println("capacity after  = " + invoice.capacity()); // capacity after  = 1000
        System.out.println("bytes allocated by one append = " + inflation); // 2016

        before = THREADS.getCurrentThreadAllocatedBytes();
        invoice.append('!');
        System.out.println("bytes allocated by next append = "
                + (THREADS.getCurrentThreadAllocatedBytes() - before)); // 0
    }
}
```

A single `append('€')` allocated a `byte[2000]` plus its 16-byte header. After that, appends are free again.

The switch only goes one way. Once a builder is UTF-16, it stays UTF-16 until it's discarded, even if you delete the `€` again. Because of `maybeLatin1`, though, the *string* it produces can still be compact. `delete`, `deleteCharAt`, `replace`, `setCharAt` and `setLength` (when shortening) set `maybeLatin1 = true`, and `toString()` then tries to compress:

```java
String(AbstractStringBuilder asb, Void sig) {
    byte[] val = asb.getValue();
    int length = asb.length();
    if (asb.isLatin1()) {
        this.coder = LATIN1;
        this.value = Arrays.copyOfRange(val, 0, length);
    } else {
        // only try to compress val if some characters were deleted.
        if (COMPACT_STRINGS && asb.maybeLatin1) {
            this.value = StringUTF16.compress(val, 0, length);
            this.coder = StringUTF16.coderFromArrayLen(this.value, length);
            return;
        }
        this.coder = UTF16;
        this.value = Arrays.copyOfRange(val, 0, length << 1);
    }
}
```

This is the constructor that `StringBuffer.toString()` calls directly. `StringBuilder.toString()` reaches it through the public `String(StringBuilder)` constructor. A UTF-16 builder that never had anything removed skips the compression attempt, since it's certain to contain a wide character.

### insert, delete and replace

A builder is a flat array, not a rope or a gap buffer, so edits in the middle move everything after them:

```java
public AbstractStringBuilder insert(int offset, String str) {
    checkOffset(offset, count);
    if (str == null) {
        str = "null";
    }
    int len = str.length();
    ensureCapacityInternal(count + len);
    shift(offset, len);          // System.arraycopy of everything after offset
    count += len;
    putStringAt(offset, str);
    return this;
}
```

`insert(0, ...)`, `deleteCharAt(0)` and `replace` near the start are O(*n*) each. `sb.insert(0, line)` in a loop is quadratic, just like `+=`. If you need to build text back to front, append in forward order and `reverse()` once, or collect the pieces in an `ArrayDeque` and join them at the end.

`delete` and `setLength` never shrink the array. The capacity stays where it was.

`reverse()` works in place, and it keeps surrogate pairs in the right order, so `"café 😀"` reverses to `"😀 éfac"` with the emoji intact.

### toString always copies

```java
@Override
public String toString() {
    // Create a copy, don't share the array
    return new String(this);
}
```

The copy is unavoidable. A `String` must never change, but the builder is still writable after `toString()` returns. If they shared the array, the next `append` or `setCharAt` would change the string. The copy is also sized to `count`, so the string doesn't carry the builder's spare capacity.

Java 1.4's `StringBuffer` avoided the copy: `toString()` shared the array and set a `shared` flag, and the next change copied the array first (copy-on-write). That saved a copy for the common "build, convert, discard" pattern, but it meant a string kept the buffer's full capacity alive: a 5-character string could pin a 1,000-character array. Java 5 dropped the trick when it introduced `AbstractStringBuilder`.

This means that building a string with a builder always costs at least two copies of the final text: one in the builder's array and one in the `String`. That's why a single `+` expression (one copy) beats a hand-written builder, and why `String.join` beats a presized builder in the measurement below.

You can sometimes skip the `toString()` entirely. Some APIs that accept a `CharSequence` read the builder in place: `Pattern.matcher(CharSequence)`, `String.contentEquals(CharSequence)`, `CharSequence.compare`. Not all of them do, though: `Writer.append(CharSequence)` simply calls `toString()` on its argument.

### The utility methods

| Method | What it does to memory |
| --- | --- |
| `capacity()` | Returns `value.length >> coder`. No allocation. |
| `ensureCapacity(n)` | Grows now, using the same formula as an append. |
| `trimToSize()` | Replaces the array with one of exactly `count` chars, if smaller. |
| `setLength(n)` | Shrinking: moves `count` only, the array stays. Growing: may grow the array and fills the new chars with `'\0'`. |
| `setLength(0)` | Empties the builder but keeps the array, which makes it reusable, and also keeps a large array alive. |
| `chars()`, `codePoints()` | Stream over the current content without copying it into a `String`. |
| `repeat(cs, n)` (Java 21) | Reserves `count + n × cs.length()` once, then fills. |

### Limits

Java arrays are indexed by `int`, and HotSpot can't allocate an array quite as large as `Integer.MAX_VALUE`. `ArraysSupport` uses a soft limit of `Integer.MAX_VALUE - 8` for growth: the builder tries to double, and if that would pass the soft limit it grows only as far as it needs to. If even that doesn't fit in an `int`, you get `OutOfMemoryError: Required length exceeds implementation limit` before any allocation is attempted.

The limit is in **bytes**, so a UTF-16 builder can hold only about 1 billion characters, against about 2 billion for a Latin-1 one. In practice the heap runs out long before either. A builder doubling from a 512 MB array to a 1 GB one needs both alive during the copy, 1.5 GB in total, and `toString()` then needs room for one more copy of the content.

## StringBuffer: Same Engine, Plus a Lock

### A synchronized wrapper around the parent

Every public method of `StringBuffer` that reads or writes the content is `synchronized`, and every method that changes the content clears a cache:

```java
public final class StringBuffer extends AbstractStringBuilder
    implements java.io.Serializable, Comparable<StringBuffer>, CharSequence {

    private transient String toStringCache;

    @Override
    public synchronized StringBuffer append(String str) {
        toStringCache = null;
        super.append(str);
        return this;
    }

    @Override
    public synchronized String toString() {
        if (toStringCache == null) {
            return toStringCache = new String(this, null);
        }
        return new String(toStringCache);
    }
}
```

The storage, the capacity, the growth formula and the inflation are all inherited, so the memory behaviour is the same as `StringBuilder`'s, apart from the extra 8 bytes for the cache field.

### The toString cache

`toStringCache` is how `StringBuffer` recovers part of what Java 1.4's sharing gave: calling `toString()` again without a change in between doesn't copy the characters again. The first call creates a `String` (copying the array) and keeps it. The next call returns `new String(toStringCache)`, and as shown earlier, that constructor shares the cached string's array, so the only allocation is a 24-byte `String` object:

```java
import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;

public class BufferToStringCache {

    private static final ThreadMXBean THREADS =
            (ThreadMXBean) ManagementFactory.getThreadMXBean();

    public static void main(String[] args) {
        StringBuffer status = new StringBuffer("PAYMENT-SETTLED");

        long before = THREADS.getCurrentThreadAllocatedBytes();
        String first = status.toString();
        long afterFirst = THREADS.getCurrentThreadAllocatedBytes();
        String second = status.toString();
        long afterSecond = THREADS.getCurrentThreadAllocatedBytes();

        System.out.println("first toString  : " + (afterFirst - before) + " bytes");       // 56 bytes
        System.out.println("second toString : " + (afterSecond - afterFirst) + " bytes");  // 24 bytes
        System.out.println("same object?    : " + (first == second));                      // false
        System.out.println("equal?          : " + first.equals(second));                   // true
    }
}
```

The cache returns a new `String` object each time, not the cached one. The Javadoc says `toString()` returns a new string, and code that compares results with `==` or synchronises on them relies on that.

### What the lock costs today

An uncontended `synchronized` call is cheap on a modern JVM, but not free:

- **Biased locking is gone.** It made repeated locking by the same thread nearly free, and it was the classic argument that `StringBuffer` costs little on one thread. It was disabled by default in JDK 15 ([JEP 374](https://openjdk.org/jeps/374)) and later removed. Each `synchronized` call now does at least one atomic compare-and-swap on entry and some work on exit.
- **Lock elision can remove it.** If escape analysis proves the `StringBuffer` never leaves the method, C2 removes the locks entirely (`-XX:+EliminateLocks`, on by default). This only works for local buffers in code that has been JIT-compiled and inlined.
- **Locks block inlining and other optimisations.** The JIT is more conservative around monitor enter and exit, so a chain of `StringBuffer` appends generally compiles to slower code than the same `StringBuilder` chain, even without contention.
- **Contention serialises the threads.** Several threads appending to one `StringBuffer` take turns. The program stays correct, but it doesn't scale.

For memory, the lock adds nothing per call: HotSpot's lightweight locking works with the object header and per-thread data, not heap allocations. A full monitor, allocated outside the Java heap, is only needed in less common cases such as contention or `wait()`.

### What the lock doesn't give you

`synchronized` on each method makes each call atomic. It doesn't make a sequence of calls atomic. This check-then-act is broken even on a `StringBuffer`:

```java
// Two threads can both see length() < MAX_LOG and both append.
if (auditLog.length() < MAX_LOG) {
    auditLog.append(entry).append('\n');
}
```

The `append(entry)` and `append('\n')` of two threads can also interleave, giving `entryA entryB \n \n`. The fix is to hold the buffer's lock for the whole sequence. With that, a `StringBuilder` is enough:

```java
synchronized (auditLog) {
    if (auditLog.length() < MAX_LOG) {
        auditLog.append(entry).append('\n');
    }
}
```

The same reasoning applies to the synchronized collection wrappers, as [Concurrent vs Synchronized Collections in Java Explained](/blog/concurrent-vs-synchronized-collections-in-java) describes.

### StringBuilder across threads: a demonstration

`StringBuilder` is not safe to share. `count += len` is a read-modify-write, and two threads that both see room in the array can write to the same position. This program appends 400,000 characters from four threads:

```java
import java.util.ArrayList;
import java.util.List;

public class SharedAuditLog {

    static final int THREADS = 4;
    static final int EVENTS_PER_THREAD = 100_000;

    public static void main(String[] args) throws InterruptedException {
        StringBuilder unsafeLog = new StringBuilder();
        StringBuffer safeLog = new StringBuffer();

        List<Thread> workers = new ArrayList<>();
        for (int t = 0; t < THREADS; t++) {
            workers.add(Thread.ofPlatform().start(() -> {
                for (int i = 0; i < EVENTS_PER_THREAD; i++) {
                    try {
                        unsafeLog.append('E');
                    } catch (RuntimeException e) {
                        // StringBuilder can throw ArrayIndexOutOfBoundsException under races
                    }
                    safeLog.append('E');
                }
            }));
        }
        for (Thread w : workers) {
            w.join();
        }

        int expected = THREADS * EVENTS_PER_THREAD;
        System.out.println("expected      = " + expected);             // 400000
        System.out.println("StringBuilder = " + unsafeLog.length());   // varies, usually less than 400000
        System.out.println("StringBuffer  = " + safeLog.length());     // always 400000
    }
}
```

Three runs on my machine reported 397,558, 397,786 and 397,551 characters for the `StringBuilder`. A race can also let one thread write past the end of an array another thread has just replaced, which throws `ArrayIndexOutOfBoundsException`.

In practice, the right fix is rarely "share a `StringBuffer`". Let each thread build its own string with a `StringBuilder` and combine the results, or send the pieces to a queue or a logger that handles concurrency itself.

### StringBuffer and virtual threads

Before JDK 24, a virtual thread that blocked inside a `synchronized` block pinned its carrier thread. `StringBuffer` methods never block inside the lock, so they don't cause that problem, and since JDK 24 ([JEP 491](https://openjdk.org/jeps/491)) `synchronized` no longer pins anyway. Contention is the only real issue. [How Java Virtual Threads Work](/blog/java-virtual-threads-internals) covers pinning in detail.

## Measuring It: Building a 10,000-Line Report

This program builds the same 320,000-character CSV report in five ways and measures how many bytes each one allocates:

```java
import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.util.Locale;
import java.util.function.IntFunction;
import java.util.stream.IntStream;

public class ReportAllocation {

    private static final ThreadMXBean THREADS =
            (ThreadMXBean) ManagementFactory.getThreadMXBean();

    // Each line looks like "ORD-000123,CUSTOMER-0123,123.99\n" (32 chars).
    static String line(int i) {
        return String.format(Locale.ROOT, "ORD-%06d,CUSTOMER-%04d,%6.2f\n", i, i % 10_000, 100.99 + (i % 50));
    }

    static String withPlusEquals(String[] lines) {
        String report = "";
        for (String l : lines) {
            report += l;
        }
        return report;
    }

    static String withDefaultBuilder(String[] lines) {
        StringBuilder sb = new StringBuilder();
        for (String l : lines) {
            sb.append(l);
        }
        return sb.toString();
    }

    static String withPresizedBuilder(String[] lines) {
        int total = 0;
        for (String l : lines) {
            total += l.length();
        }
        StringBuilder sb = new StringBuilder(total);
        for (String l : lines) {
            sb.append(l);
        }
        return sb.toString();
    }

    static String withStringBuffer(String[] lines) {
        StringBuffer sb = new StringBuffer();
        for (String l : lines) {
            sb.append(l);
        }
        return sb.toString();
    }

    static String withStringJoin(String[] lines) {
        return String.join("", lines);
    }

    static long measure(IntFunction<String> build, int n) {
        build.apply(n); // warm up
        long before = THREADS.getCurrentThreadAllocatedBytes();
        String result = build.apply(n);
        long after = THREADS.getCurrentThreadAllocatedBytes();
        if (result.length() != n * 32) throw new AssertionError(result.length());
        return after - before;
    }

    public static void main(String[] args) {
        int n = 10_000;
        String[] lines = IntStream.range(0, n).mapToObj(ReportAllocation::line).toArray(String[]::new);
        System.out.printf("Report: %,d lines, %,d chars%n", n, n * 32);
        print("String +=", measure(k -> withPlusEquals(lines), n));
        print("StringBuilder()", measure(k -> withDefaultBuilder(lines), n));
        print("StringBuilder(total)", measure(k -> withPresizedBuilder(lines), n));
        print("StringBuffer()", measure(k -> withStringBuffer(lines), n));
        print("String.join", measure(k -> withStringJoin(lines), n));
    }

    static void print(String label, long bytes) {
        System.out.printf("%-22s %,15d bytes allocated%n", label, bytes);
    }
}
```

Output on JDK 22, identical across runs:

```
Report: 10,000 lines, 320,000 chars
String +=                1,600,559,952 bytes allocated
StringBuilder()              1,499,952 bytes allocated
StringBuilder(total)           640,080 bytes allocated
StringBuffer()               1,499,960 bytes allocated
String.join                    360,056 bytes allocated
```

Every number can be explained from the internals above:

| Approach | Bytes | Where they go |
| --- | --- | --- |
| `+=` | 1.6 GB | 10,000 intermediate strings averaging 160 KB: 32 × 10,000² / 2. **Over 5,000 times the size of the result.** |
| `StringBuilder()` | 1.50 MB | 15 growths, 16 → 34 → ... → 589,822 chars: the arrays add up to about 1.18 MB. Plus the 320 KB copy in `toString()`. |
| `StringBuilder(total)` | 640 KB | One 320 KB array in the builder and one 320 KB copy in `toString()`. Exactly 2× the result. |
| `StringBuffer()` | 1.50 MB | Same as `StringBuilder()`, plus 8 bytes for the larger object. The lock doesn't allocate. |
| `String.join` | 360 KB | One exact 320 KB array wrapped without copying, plus a 40 KB copy of the 10,000-element reference array. |

Four lessons:

1. **`+=` in a loop is in a different league.** The builders are about 1,000 times better. Everything else is fine-tuning.
2. **Presizing halves the allocation**: from about 4.7× the result size to 2×.
3. **`StringBuffer` and `StringBuilder` allocate the same.** The difference between them is CPU time, not memory.
4. **When all the pieces are already in hand, `String.join` beats any builder**, because it measures first and then wraps the array without copying, like `invokedynamic` concatenation.

This measures allocation, not speed. Allocation is deterministic, which makes it a good proxy, but if you want timings, use [JMH](https://github.com/openjdk/jmh): a hand-written timing loop is at the mercy of the JIT and the GC.

## Other Ways to Build Strings

Several APIs use the builder's trick (one growing buffer) or the concatenation trick (measure, then allocate once):

| API | Since | How it allocates |
| --- | --- | --- |
| `String.join(delim, elements...)` | 8 | Copies the references into a `String[]`, measures, allocates one exact array, wraps it without copying. |
| `String.join(delim, Iterable)` | 8 | Same, with a `String[]` that starts at 8 and doubles. |
| `StringJoiner` | 8 | Stores the added strings in a `String[]`; `toString()` measures and allocates once. |
| `Collectors.joining(delim)` | 8 | Uses a `StringJoiner`. |
| `Collectors.joining()` (no delimiter) | 8 | Uses a default `StringBuilder`: it grows, then copies in `toString()`. |
| `String.repeat(n)` | 11 | Allocates the exact array and fills it by doubling copies. |
| `StringBuilder.repeat(cs, n)` | 21 | Reserves the space once, then fills it. |
| `String.concat(s)` | 1.0 | Exact size, one copy (`simpleConcat`). Returns `this` if `s` is empty. |
| `String.format`, `formatted` | 5, 15 | Parses the pattern and uses a `Formatter` over a `StringBuilder`. Much slower and more allocation-heavy than `+`. |
| Text blocks | 15 | Compile-time constants, in the string pool like any literal: no run-time cost. |

A `StringJoiner` holds references to the strings you added, not copies, until `toString()`. If the pieces are large and you add them one at a time, a `StringBuilder` with a good capacity estimate may use less peak memory. If the pieces already exist anyway, `StringJoiner` copies each character once.

## What the JIT Adds

The measured numbers above are with the JIT's help. It contributes:

- **Intrinsics.** The `StringBuilder()`, `StringBuilder(int)`, `StringBuilder(String)` and `toString()` methods, and many `StringLatin1`/`StringUTF16` helpers, are marked `@IntrinsicCandidate`. C2 can replace them with its own code, including vectorised copying, compression and inflation.
- **Escape analysis and scalar replacement.** If a builder never leaves the method, C2 can avoid allocating the builder object itself. It saved 24 bytes per call in the `OrderMessageCost` measurement. The arrays it grows into are usually still allocated.
- **`OptimizeStringConcat`.** A C2 pass that recognises `new StringBuilder().append(a).append(b).toString()` and computes the exact size up front. It only handles some shapes, as the 256-byte measurement showed.
- **Lock elision** for `StringBuffer`, as described above.

None of this applies in the interpreter or in C1-compiled code, which is where code runs at startup, in rarely called methods, and in short-lived processes.

## Memory Beyond the Builder

The builder question is about *temporary* memory. A few other features affect how much memory *kept* strings use:

- **The string pool.** Literals and compile-time constants are interned: each distinct literal exists once. `String.intern()` adds a run-time string to the pool. Since JDK 7 the pool is in the normal heap and is collected like everything else. Intern only strings that are truly repeated and long-lived, such as a few thousand currency or country codes parsed from input. The pool is a hash table, and interning every string slows things down without saving anything.
- **String deduplication.** `-XX:+UseStringDeduplication` makes the GC find live `String` objects with equal contents and point them at one shared `byte[]` ([JEP 192](https://openjdk.org/jeps/192), G1 since 8u20; JDK 18 added Serial, Parallel and ZGC). It shares only the arrays, not the `String` objects, and it doesn't change `==`. It's useful for heaps full of repeated values, for example deserialised JSON with the same field values.
- **Compact strings**, described above, are on by default. If your text is mostly outside Latin-1, expect strings and builders to use two bytes per character.
- **Compact object headers** (on by default in JDK 27) save 4 bytes per array header, which after rounding makes about half of all strings 8 bytes smaller.

For how the GC handles the short-lived garbage that string building produces, and how Java's allocation compares with Go's, see [Garbage Collection in Go vs Java](/blog/garbage-collection-in-go-vs-java).

## Pitfalls

### 1. `+=` in a loop

The most expensive mistake, and it hides in plain code:

```java
// Mistake: copies the whole report on every iteration
String report = "";
for (Payment p : payments) {
    report += p.id() + "," + p.amount() + "\n";
}

// Fix: one builder for the whole loop
StringBuilder report = new StringBuilder(payments.size() * 32);
for (Payment p : payments) {
    report.append(p.id()).append(',').append(p.amount()).append('\n');
}
String result = report.toString();
```

The same applies to `report = report.concat(line)`, and to building strings in recursion, which is often a loop in disguise.

### 2. A hand-written builder for one expression

```java
// Mistake: slower and allocates more than + on Java 9+
String key = new StringBuilder().append(tenantId).append(':').append(userId).toString();

// Fix
String key = tenantId + ":" + userId;
```

### 3. Concatenating inside `append`

```java
// Mistake: creates a temporary String, then copies it into the builder
sb.append(customer.firstName() + " " + customer.lastName());
sb.append(String.format("%s=%d", key, value));

// Fix: append the parts
sb.append(customer.firstName()).append(' ').append(customer.lastName());
sb.append(key).append('=').append(value);
```

### 4. `new StringBuilder(char)`

There is no `StringBuilder(char)` constructor, and Java silently widens a `char` to `int`:

```java
public class BuilderEquality {
    public static void main(String[] args) {
        StringBuilder status = new StringBuilder('P'); // 'P' is 80: an empty builder with capacity 80
        status.append("AID");
        System.out.println(status);            // AID
        System.out.println(status.capacity()); // 80

        StringBuilder a = new StringBuilder("INV-42");
        StringBuilder b = new StringBuilder("INV-42");
        System.out.println(a.equals(b));                  // false: identity comparison
        System.out.println(a.compareTo(b) == 0);          // true (Java 11+)
        System.out.println("INV-42".contentEquals(a));    // true
        System.out.println(CharSequence.compare(a, b));   // 0 (Java 11+)
    }
}
```

Write `new StringBuilder().append('P')` or `new StringBuilder("P")`.

### 5. Comparing builders, or using them as keys

As the program above shows, `StringBuilder` and `StringBuffer` don't override `equals` or `hashCode`. Two builders with the same content aren't equal, and a builder in a `HashSet` is found only by identity. Even if they did compare by content, a mutable key breaks a hash map the moment you change it. Compare builders with `compareTo` (Java 11+), `CharSequence.compare` or `String.contentEquals`, and use `toString()` for keys.

### 6. Reusing a builder that once got big

`setLength(0)` empties a builder without shrinking its array. That's the point of reusing it, and also a trap:

```java
// A builder kept in a field or a ThreadLocal for reuse
private final StringBuilder scratch = new StringBuilder(256);

String render(Document doc) {
    scratch.setLength(0); // keeps whatever capacity the largest document needed
    ...
}
```

One 50 MB document, and every instance, or every thread for a `ThreadLocal`, keeps a 50 MB array alive (100 MB if it went UTF-16). If you reuse builders, cap them:

```java
if (scratch.capacity() > 64 * 1024) {
    scratch.setLength(0);
    scratch.trimToSize();  // shrink back to an empty array
} else {
    scratch.setLength(0);
}
```

Usually, though, just allocate a new builder. A young-generation allocation is a pointer bump in a thread-local buffer, and dead builders cost a young collection almost nothing. Reuse pays off only in very hot paths, and you should measure before adding it.

### 7. One wide character doubles the buffer

A report with a single `€`, `—` (em dash), curly quote or emoji inflates the whole builder and the final string to UTF-16. If the output is large, that can double the memory of a job that seemed fine in testing with plain ASCII data. It isn't a bug, but you should know it's there when you size heaps or estimate capacity: **capacity is in characters, memory is in bytes**.

### 8. Sharing a StringBuilder between threads

A `StringBuilder` in a field of a singleton service, a static `StringBuilder`, or one shared by parallel stream lambdas:

```java
// Mistake: lost updates, garbled text or ArrayIndexOutOfBoundsException
StringBuilder out = new StringBuilder();
orders.parallelStream().forEach(o -> out.append(o.id()).append('\n'));

// Fix: let the stream do the combining
String out = orders.parallelStream()
        .map(Order::id)
        .collect(Collectors.joining("\n", "", "\n"));
```

`Collectors.joining` gives each parallel segment its own `StringJoiner` and merges them at the end, and it preserves the encounter order.

### 9. Thinking StringBuffer makes compound operations safe

See [What the lock doesn't give you](#what-the-lock-doesnt-give-you). Per-method locking makes the individual calls safe. A sequence of calls still needs an external lock.

### 10. Building log messages that are never logged

```java
// Mistake: builds the string even when DEBUG is off
log.debug("Cart " + cart.id() + " contains " + cart.items());

// Fix: SLF4J placeholders format only when the level is enabled
log.debug("Cart {} contains {}", cart.id(), cart.items());
```

Note that `cart.items()` is still called in the second form. Only the formatting is deferred. If computing the argument is expensive, guard it with `if (log.isDebugEnabled())` or use the supplier-based APIs.

### 11. `insert(0, ...)` in a loop

Each insert at the front shifts the whole array (see [insert, delete and replace](#insert-delete-and-replace)). Append in order and `reverse()` once, or collect the parts in an `ArrayDeque` with `addFirst` and join them at the end.

### 12. Calling toString() just to read the content

```java
// Mistake: a full copy of the builder, only to search it or compare it
boolean hasCard = CARD_NUMBER.matcher(payload.toString()).find();
boolean unchanged = payload.toString().equals(previous);

// Fix: these APIs read a CharSequence in place
boolean hasCard = CARD_NUMBER.matcher(payload).find();
boolean unchanged = previous.contentEquals(payload);
```

Check before relying on it: an API that takes a `CharSequence` may still call `toString()` inside. `Writer.append(CharSequence)` does.

## Decision Guide

| Situation | Use |
| --- | --- |
| A single expression: `a + ":" + b` | `+` |
| A loop, or text assembled across several methods, on one thread | `StringBuilder` |
| ...and you can estimate the final size | `new StringBuilder(estimate)` |
| All the parts are already in an array or collection | `String.join` or `Collectors.joining(delim)` |
| Parts with a delimiter, prefix and suffix, added over time | `StringJoiner` |
| The same text repeated | `String.repeat` or `StringBuilder.repeat` (Java 21) |
| Several threads contribute to one text | Each builds its own string, then combine; or a synchronized block around a `StringBuilder` |
| An API requires a `StringBuffer` (`Matcher.appendReplacement` before Java 9, old libraries) | `StringBuffer` |
| Log messages | The logger's placeholders |
| Very large output (files, HTTP responses) | Write directly to a `Writer` or `OutputStream` instead of building one huge string |

The last row deserves attention. A builder of 200 MB, its grown copies and the final `String` can add up to half a gigabyte or more. If the text is going to a file or a socket anyway, stream it.

`StringBuffer` still has uses in legacy code, but in new code it's almost never the right choice. If only one thread uses it, `StringBuilder` does the same with less overhead. If several threads share it, a lock per call is usually too fine-grained to keep the text consistent.

## Cheat Sheet

```
String          byte[] value (final, exact size) + byte coder + int hash + boolean hashIsZero
                Latin-1: 1 byte/char, UTF-16: 2 bytes/char (JEP 254, Java 9)
                "ORD-100042" = 24 (String) + 32 (byte[10]) = 56 bytes on a 64-bit JVM, classic headers

StringBuilder   byte[] value (grows) + byte coder + boolean maybeLatin1 + int count
                capacity()  = value.length >> coder   (in chars)
                new SB()    = 16 chars     new SB(n) = n     new SB(str) = str.length() + 16
                growth      = max(2 * old + 2, needed)
                inflate     = first char > \u00FF: new byte[2 * length], never shrinks back
                toString()  = always copies count chars (compresses if maybeLatin1)

StringBuffer    = StringBuilder + synchronized on every method
                + toStringCache: repeated toString() shares the cached array (24 bytes per call)

a + b + c       Java 9+: invokedynamic -> measure, allocate once, fill, wrap without copying
                Java 24+: same idea, generated as a hidden class
                Still quadratic when used in a loop

Cost of building n chars
  += in a loop        ~ n² / 2 bytes copied
  new StringBuilder()  < 4n bytes of arrays + n for toString
  presized builder     n + n
  String.join          n (+ the reference array)
```

## Conclusion

The difference between `String`, `StringBuilder` and `StringBuffer` comes down to what they do with the `byte[]` underneath.

A `String` has one array of exactly the right size that never changes. That makes strings safe to share, cheap to hash and easy to reason about, but every change means a new array and a full copy. A builder keeps a larger array with room to spare, writes into it in place, and doubles it when it fills up, which turns the quadratic cost of `+=` into a linear one. It pays for that with spare capacity while it's alive and one final copy when it becomes a `String`. `StringBuffer` is the same machine with a lock on every method: it allocates the same, runs somewhat slower, and gives less thread safety than its reputation suggests.

Modern Java has also moved the line where you need a builder. Since Java 9, `+` in a single expression measures the result and allocates it once, which a builder can't match, and `String.join` does the same for collections. Use a builder where the text grows step by step, in loops or across methods. Presize it when you can, watch out for the one non-Latin-1 character that doubles it, and leave the rest to `+`.

## Sources

- [JEP 254: Compact Strings](https://openjdk.org/jeps/254)
- [JEP 280: Indify String Concatenation](https://openjdk.org/jeps/280)
- [JDK-8336856: Efficient hidden class-based string concatenation strategy](https://bugs.openjdk.org/browse/JDK-8336856)
- [JEP 192: String Deduplication in G1](https://openjdk.org/jeps/192)
- [JEP 374: Deprecate and Disable Biased Locking](https://openjdk.org/jeps/374)
- [JEP 491: Synchronize Virtual Threads without Pinning](https://openjdk.org/jeps/491)
- [JEP 450: Compact Object Headers (Experimental)](https://openjdk.org/jeps/450) and [JEP 519: Compact Object Headers](https://openjdk.org/jeps/519)
- [`java.lang.StringBuilder` API documentation](https://docs.oracle.com/en/java/javase/22/docs/api/java.base/java/lang/StringBuilder.html)
- [`java.lang.StringBuffer` API documentation](https://docs.oracle.com/en/java/javase/22/docs/api/java.base/java/lang/StringBuffer.html)
- [`java.lang.invoke.StringConcatFactory` API documentation](https://docs.oracle.com/en/java/javase/22/docs/api/java.base/java/lang/invoke/StringConcatFactory.html)
- OpenJDK source: [`AbstractStringBuilder.java`](https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/lang/AbstractStringBuilder.java), [`String.java`](https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/lang/String.java), [`StringConcatHelper.java`](https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/lang/StringConcatHelper.java)
- [JMH: Java Microbenchmark Harness](https://github.com/openjdk/jmh)
