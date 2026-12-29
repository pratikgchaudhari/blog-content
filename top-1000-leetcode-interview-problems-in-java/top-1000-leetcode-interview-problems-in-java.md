---
title: Top 1000 LeetCode Interview Problems in Java - Solutions Grouped by Pattern with Time and Space Complexity
date: 2026-12-29
summary: One thousand LeetCode-style coding interview problems solved in Java and grouped into 29 solution patterns, each with a template, signals for spotting it, and an explanation of why every solution has the time and space complexity it does.
tag: java, algorithms, data-structures, leetcode, coding-interview
draft: false
related: java-collections-framework-explained,top-10-java-hashmap-interview-questions,top-10-java-arraylist-interview-questions,hashtable-vs-hashmap-in-java,b-trees-explained,bloom-filters-explained
---

## Introduction

Coding interviews keep returning to a few dozen ideas. The problems themselves change: a hotel booking system, a stream of stock prices, a grid of rotting oranges. Underneath them, the same small set of techniques does the work: a hash map that remembers what you've seen, two pointers closing in from both ends, a sliding window, a binary search on the answer, a monotonic stack, a BFS queue, a union-find forest, a DP table. If you can name the pattern within the first minute, the rest of the interview is execution.

This article collects 1000 LeetCode-style problems that show up again and again in interview preparation, and groups them by the pattern that solves them rather than by topic or difficulty. There is no official "top 1000" list. The selection starts from the problems most interview prep lists share and adds the variations interviewers build from them: the "II" and "III" follow-ups, the same idea on a tree instead of an array, the design question that wraps a familiar data structure.

Every one of the 1000 solutions is written in Java, and every one comes with its time and space complexity and the reason it has that complexity: which loop runs how many times, what the heap or map holds, how deep the recursion goes. The reasoning is the part interviewers ask about.

### How to Use This Article

Each pattern section has the same shape:

- **How the Pattern Works**: what the technique does, the signals in a problem statement that point to it, why its complexity is what it is, and a short template written for a realistic scenario.
- **Problems**: numbered problems, each with a one-line statement, a Java solution and its complexity with the reasoning.

Read the pattern introduction first, then try a few problems yourself before you read the solutions. Coming back to a pattern after a week does more than reading ten of its problems in a row.

The problem names follow LeetCode's titles, so you can look any of them up and submit the solution. The one-line statements are summaries; the full problem pages have the constraints and examples.

### How the Solutions Are Written

- Each solution is the method (or class, for design problems) you would paste into LeetCode's editor. Imports from `java.util` are assumed.
- The code needs **Java 17 or newer**: a few solutions use records and arrow-form `switch`, and some design classes declare static members inside nested classes.
- Every solution compiles, and every one was run against the examples from its problem statement (about 2,000 example cases in total).
- Linked list and tree problems use LeetCode's standard node classes:

```java
public class ListNode {
    int val;
    ListNode next;
    ListNode() {}
    ListNode(int val) { this.val = val; }
    ListNode(int val, ListNode next) { this.val = val; this.next = next; }
}

public class TreeNode {
    int val;
    TreeNode left, right;
    TreeNode() {}
    TreeNode(int val) { this.val = val; }
    TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; }
}
```

- A few problems hand you an interface whose implementation LeetCode supplies (`NestedInteger`, `MountainArray`, `isBadVersion`, `read4` and similar). Those interfaces are used as given and not repeated here.

### Reading the Complexity Notes

- **n** is the input size (array length, string length, number of nodes). Other letters are defined where they appear: **m** for a second dimension or second input, **k** for a parameter such as window size, **h** for tree height, **V** and **E** for the vertices and edges of a graph, **L** for word length.
- **Time** counts the work in the worst case, except for hash-based structures. `HashMap` and `HashSet` operations are O(1) on average, and the notes use that average, as interviewers do.
- **Space** counts the extra memory the algorithm uses: maps, heaps, queues, DP tables and the recursion stack. The input itself isn't counted. When the output can be large (all subsets, all permutations), the note says so.
- **Recursion costs space.** A DFS on a tree uses O(h) stack: O(log n) on a balanced tree, O(n) on a degenerate one shaped like a linked list.
- **Sorting costs time and sometimes space.** `Arrays.sort` on a primitive array uses a dual-pivot quicksort: O(n log n) time on average and O(log n) stack. On objects (and in `Collections.sort`) it uses TimSort: O(n log n) time and up to O(n) extra space. Notes that sort say which applies when it matters.

Most complexities in Java come down to the cost of a few library operations:

| Operation | Cost | Why |
|---|---|---|
| `HashMap.get` / `put` / `containsKey` | O(1) average | Hash to a bucket; buckets that grow too large become red-black trees, capping the worst case at O(log n) |
| `TreeMap.get` / `put` / `floorKey` / `ceilingKey` | O(log n) | Red-black tree, height stays O(log n) |
| `PriorityQueue.offer` / `poll` | O(log n) | Sift up or down a binary heap |
| `PriorityQueue.peek` | O(1) | The root of the heap is the minimum |
| `PriorityQueue.remove(Object)` | O(n) | Linear search, then a sift |
| `ArrayDeque.push` / `pop` / `offer` / `poll` | O(1) amortized | Circular array that grows when full |
| `ArrayList.add` (at end) | O(1) amortized | Array that grows by half when full |
| `ArrayList.add(0, x)` / `remove(0)` | O(n) | Shifts every element |
| `StringBuilder.append` | O(1) amortized per char | Growable char array |
| `s1 + s2` inside a loop | O(n²) in total | Each concatenation copies the whole string |
| `String.substring` | O(k) for length k | Copies the characters (since Java 7u6) |
| `Arrays.sort(int[])` | O(n log n), O(log n) space | Dual-pivot quicksort |
| `Collections.sort` / `Arrays.sort(T[])` | O(n log n), O(n) space | TimSort |

For more on how these collections behave inside, see *[Java Collections Framework Explained](/blog/java-collections-framework-explained)* and *[Top 10 Java HashMap Interview Questions](/blog/top-10-java-hashmap-interview-questions)*.

### Spotting the Pattern

The fastest route to a solution is matching the wording of the problem to a technique. This table lists the strongest signals:

| If the problem says or implies... | Reach for |
|---|---|
| "find a pair / duplicate / group", "count occurrences" | Arrays and Hashing |
| "sum of a subarray", "number of subarrays with sum k", many range updates | Prefix Sums and Difference Arrays |
| sorted array, "pair with sum", "remove in place", palindrome | Two Pointers |
| "longest / shortest substring or subarray such that..." | Sliding Window |
| sorted or rotated input, "minimum value that works", "maximize the minimum" | Binary Search |
| meetings, bookings, ranges, overlapping intervals | Intervals, Sorting and Line Sweep |
| numbers in the range 1..n, "find the missing / duplicate" | Cyclic Sort |
| linked list, cycle, "middle", "reverse in groups" | Linked Lists and Fast-Slow Pointers |
| nested brackets, expression evaluation, "undo" | Stacks |
| "next greater / smaller element", maximum of every window | Monotonic Stack and Monotonic Queue |
| tree paths, heights, subtrees, LCA | Binary Trees: DFS |
| tree levels, "right side view", "minimum depth" | Binary Trees: BFS |
| sorted order in a tree, "kth smallest", validation | Binary Search Trees |
| prefixes, autocomplete, word dictionaries, max XOR | Tries |
| "k largest / smallest / most frequent", merge k sorted things, scheduling | Heaps, Top-K and K-Way Merge |
| "all combinations / permutations / subsets", "place n queens" | Backtracking |
| grids, islands, "minimum steps", word ladders | Graphs: BFS and DFS |
| prerequisites, build order, dependency graphs | Graphs: Topological Sort |
| "connected components", "are these in the same group", redundant edges | Graphs: Union-Find |
| weighted edges, "cheapest", "minimum effort", connect all points | Shortest Paths and MST |
| "number of ways", "minimum cost to reach", choices at each step | Dynamic Programming: One-Dimensional |
| two strings, a grid, a range [i, j], a state you carry (holding a stock) | Dynamic Programming: Grids, Strings, Intervals, State Machines |
| a locally best choice that never needs undoing | Greedy |
| "single number", powers of two, subsets of a small set | Bit Manipulation |
| primes, GCD, modular arithmetic, geometry | Math and Number Theory |
| pattern matching, parsing, string hashing | Strings: Parsing, Matching and Hashing |
| rotate, spiral, simulate a board | Matrix and Simulation |
| "design a class that supports..." with time limits per operation | Design: Data Structures from Scratch |
| range queries mixed with point updates, "count smaller after self" | Segment Trees, Fenwick Trees and Merge-Sort Counting |

### Contents

| # | Pattern | Problems | Count |
|---|---|---|---|
| 1 | Arrays and Hashing | 1–70 | 70 |
| 2 | Prefix Sums and Difference Arrays | 71–107 | 37 |
| 3 | Two Pointers | 108–153 | 46 |
| 4 | Sliding Window | 154–199 | 46 |
| 5 | Binary Search | 200–258 | 59 |
| 6 | Intervals, Sorting and Line Sweep | 259–294 | 36 |
| 7 | Cyclic Sort | 295–301 | 7 |
| 8 | Linked Lists and Fast-Slow Pointers | 302–345 | 44 |
| 9 | Stacks | 346–375 | 30 |
| 10 | Monotonic Stack and Monotonic Queue | 376–402 | 27 |
| 11 | Binary Trees: Depth-First Search | 403–457 | 55 |
| 12 | Binary Trees: Breadth-First Search | 458–479 | 22 |
| 13 | Binary Search Trees | 480–506 | 27 |
| 14 | Tries | 507–520 | 14 |
| 15 | Heaps, Top-K and K-Way Merge | 521–562 | 42 |
| 16 | Backtracking | 563–609 | 47 |
| 17 | Graphs: BFS and DFS | 610–659 | 50 |
| 18 | Graphs: Topological Sort | 660–673 | 14 |
| 19 | Graphs: Union-Find (Disjoint Set Union) | 674–692 | 19 |
| 20 | Graphs: Shortest Paths, Minimum Spanning Trees and Special Algorithms | 693–712 | 20 |
| 21 | Dynamic Programming: One-Dimensional | 713–774 | 62 |
| 22 | Dynamic Programming: Grids, Strings, Intervals and State Machines | 775–830 | 56 |
| 23 | Greedy | 831–869 | 39 |
| 24 | Bit Manipulation | 870–892 | 23 |
| 25 | Math and Number Theory | 893–919 | 27 |
| 26 | Strings: Parsing, Matching and Hashing | 920–939 | 20 |
| 27 | Matrix and Simulation | 940–954 | 15 |
| 28 | Design: Data Structures from Scratch | 955–984 | 30 |
| 29 | Segment Trees, Fenwick Trees and Merge-Sort Counting | 985–1000 | 16 |

## Arrays and Hashing

### How the Pattern Works

Most array problems ask you to find something: a pair, a duplicate, a group, a count. The brute-force answer compares every element with every other element, which costs O(n²). Hashing removes the inner loop: you remember what you've seen in a `HashMap` or `HashSet`, so the question "have I seen the value I need?" takes O(1) on average instead of O(n).

**Signals:** "find a pair that…", "count occurrences", "group by", "is there a duplicate", "first unique", anything where you'd otherwise search the array again for each element.

**Why the complexity is what it is:** a `HashMap` hashes the key to a bucket, so `get`, `put` and `containsKey` are O(1) on average. Since Java 8 a bucket that collects too many keys (8 or more, once the table has at least 64 buckets) turns into a red-black tree, so even a bad hash distribution costs O(log n) per operation rather than O(n). One pass over n elements with O(1) work each is O(n) time; storing up to n keys is O(n) space. When the keys are limited to a small alphabet (26 lowercase letters, 128 ASCII characters), an `int[26]` or `int[128]` replaces the map: faster in practice, and the space counts as O(1) because it doesn't grow with the input.

```java
// Template: one pass, remember what you've seen
public int[] findPairWithSum(int[] prices, int budget) {
    Map<Integer, Integer> seenAt = new HashMap<>();   // value -> index
    for (int i = 0; i < prices.length; i++) {
        Integer j = seenAt.get(budget - prices[i]);  // the partner we need
        if (j != null) return new int[]{j, i};
        seenAt.put(prices[i], i);
    }
    return new int[0];
}
```

### Problems

**1. Two Sum**  
Return the indices of the two numbers in `nums` that add up to `target`.

```java
public int[] twoSum(int[] nums, int target) {
    Map<Integer, Integer> index = new HashMap<>();
    for (int i = 0; i < nums.length; i++) {
        Integer j = index.get(target - nums[i]);
        if (j != null) return new int[]{j, i};
        index.put(nums[i], i);
    }
    return new int[0];
}
```

*Time O(n), space O(n).* Each element is visited once, and the lookup for its complement is an O(1) average HashMap operation, so the nested loop of the brute force disappears. The map can hold up to n entries before the pair is found.

**2. Contains Duplicate**  
Return true if any value appears at least twice.

```java
public boolean containsDuplicate(int[] nums) {
    Set<Integer> seen = new HashSet<>();
    for (int x : nums) if (!seen.add(x)) return true;
    return false;
}
```

*Time O(n), space O(n).* `add` returns false when the value is already present, so one O(1) operation per element answers the question. In the worst case (no duplicates) all n values are stored. Sorting first would give O(n log n) time and O(1) extra space, the usual trade-off.

**3. Valid Anagram**  
Decide whether `t` is a rearrangement of `s` (lowercase letters).

```java
public boolean isAnagram(String s, String t) {
    if (s.length() != t.length()) return false;
    int[] count = new int[26];
    for (int i = 0; i < s.length(); i++) {
        count[s.charAt(i) - 'a']++;
        count[t.charAt(i) - 'a']--;
    }
    for (int c : count) if (c != 0) return false;
    return true;
}
```

*Time O(n), space O(1).* One pass adds for `s` and subtracts for `t`; every counter ends at zero only if the letter multisets match. The array has 26 slots whatever the input size, so the extra space is constant.

**4. Group Anagrams**  
Group words that are anagrams of each other.

```java
public List<List<String>> groupAnagrams(String[] words) {
    Map<String, List<String>> groups = new HashMap<>();
    for (String w : words) {
        int[] count = new int[26];
        for (char c : w.toCharArray()) count[c - 'a']++;
        String key = Arrays.toString(count);
        groups.computeIfAbsent(key, k -> new ArrayList<>()).add(w);
    }
    return new ArrayList<>(groups.values());
}
```

*Time O(n·k), space O(n·k)* for n words of length up to k. Building the count signature is O(k) per word (the 26-slot key is constant size), which beats sorting each word at O(k log k). The map stores every word once.

**5. Longest Consecutive Sequence**  
Find the length of the longest run of consecutive integers, in O(n).

```java
public int longestConsecutive(int[] nums) {
    Set<Integer> set = new HashSet<>();
    for (int x : nums) set.add(x);
    int best = 0;
    for (int x : set) {
        if (set.contains(x - 1)) continue;        // only start at the beginning of a run
        int len = 1;
        while (set.contains(x + len)) len++;
        best = Math.max(best, len);
    }
    return best;
}
```

*Time O(n), space O(n).* The inner `while` only runs from the first number of each run, so each number is visited by it at most once across the whole loop: the total work is O(n), not O(n²). The set holds all distinct values.

**6. Valid Sudoku**  
Check that a partially filled 9×9 board breaks no row, column or box rule.

```java
public boolean isValidSudoku(char[][] board) {
    boolean[][] row = new boolean[9][9], col = new boolean[9][9], box = new boolean[9][9];
    for (int r = 0; r < 9; r++)
        for (int c = 0; c < 9; c++) {
            if (board[r][c] == '.') continue;
            int d = board[r][c] - '1', b = (r / 3) * 3 + c / 3;
            if (row[r][d] || col[c][d] || box[b][d]) return false;
            row[r][d] = col[c][d] = box[b][d] = true;
        }
    return true;
}
```

*Time O(1), space O(1).* The board is always 81 cells and the three tables are always 9×9, so nothing grows. Stated for a general n×n board, it's O(n²) time and space.

**7. Encode and Decode Strings**  
Turn a list of strings into one string and back, for any characters.

```java
public String encode(List<String> items) {
    StringBuilder sb = new StringBuilder();
    for (String s : items) sb.append(s.length()).append('#').append(s);
    return sb.toString();
}

public List<String> decode(String data) {
    List<String> out = new ArrayList<>();
    int i = 0;
    while (i < data.length()) {
        int hash = data.indexOf('#', i);
        int len = Integer.parseInt(data.substring(i, hash));
        out.add(data.substring(hash + 1, hash + 1 + len));
        i = hash + 1 + len;
    }
    return out;
}
```

*Time O(L), space O(L)* for L total characters. The length prefix tells the decoder exactly how far to jump, so a `#` inside a string is never mistaken for a separator, and each character is read once.

**8. Majority Element**  
Return the element that appears more than n/2 times.

```java
public int majorityElement(int[] nums) {
    int candidate = 0, votes = 0;
    for (int x : nums) {
        if (votes == 0) candidate = x;
        votes += (x == candidate) ? 1 : -1;
    }
    return candidate;
}
```

*Time O(n), space O(1).* Boyer-Moore voting: every non-majority element can cancel at most one majority vote, and the majority has more votes than everyone else combined, so it survives. Only two variables are kept.

**9. Majority Element II**  
Return all elements that appear more than n/3 times.

```java
public List<Integer> majorityElement2(int[] nums) {
    int c1 = 0, c2 = 1, v1 = 0, v2 = 0;
    for (int x : nums) {
        if (x == c1) v1++;
        else if (x == c2) v2++;
        else if (v1 == 0) { c1 = x; v1 = 1; }
        else if (v2 == 0) { c2 = x; v2 = 1; }
        else { v1--; v2--; }
    }
    v1 = v2 = 0;
    for (int x : nums) { if (x == c1) v1++; else if (x == c2) v2++; }
    List<Integer> res = new ArrayList<>();
    if (v1 > nums.length / 3) res.add(c1);
    if (v2 > nums.length / 3) res.add(c2);
    return res;
}
```

*Time O(n), space O(1).* At most two values can exceed n/3, so two candidate slots are enough; the second pass confirms them because voting only guarantees that real answers survive, not that survivors are answers.

**10. Ransom Note**  
Can `note` be built from the letters of `magazine`, each letter used once?

```java
public boolean canConstruct(String note, String magazine) {
    int[] count = new int[26];
    for (char c : magazine.toCharArray()) count[c - 'a']++;
    for (char c : note.toCharArray()) if (--count[c - 'a'] < 0) return false;
    return true;
}
```

*Time O(m + n), space O(1).* Each string is scanned once; the 26-slot counter is fixed size.

**11. Isomorphic Strings**  
Can the characters of `s` be replaced one-to-one to get `t`?

```java
public boolean isIsomorphic(String s, String t) {
    int[] lastS = new int[256], lastT = new int[256];
    for (int i = 0; i < s.length(); i++) {
        char a = s.charAt(i), b = t.charAt(i);
        if (lastS[a] != lastT[b]) return false;
        lastS[a] = lastT[b] = i + 1;
    }
    return true;
}
```

*Time O(n), space O(1).* Two characters map to each other exactly when they were last seen at the same position in both strings, so comparing "last seen" indices checks the mapping both ways in one pass. The tables are a fixed 256 slots.

**12. Word Pattern**  
Does the sentence `s` follow the letter pattern (bijection between letters and words)?

```java
public boolean wordPattern(String pattern, String s) {
    String[] words = s.split(" ");
    if (words.length != pattern.length()) return false;
    Map<Character, String> p2w = new HashMap<>();
    Map<String, Character> w2p = new HashMap<>();
    for (int i = 0; i < words.length; i++) {
        char c = pattern.charAt(i);
        String w = words[i];
        if (!w.equals(p2w.getOrDefault(c, w)) || c != w2p.getOrDefault(w, c)) return false;
        p2w.put(c, w);
        w2p.put(w, c);
    }
    return true;
}
```

*Time O(n), space O(n)* where n is the length of `s`. Two maps enforce the mapping in both directions; each word is hashed in time proportional to its length, so the total is linear in the input.

**13. Contains Duplicate II**  
Is there a repeated value whose two indices are at most `k` apart?

```java
public boolean containsNearbyDuplicate(int[] nums, int k) {
    Set<Integer> window = new HashSet<>();
    for (int i = 0; i < nums.length; i++) {
        if (!window.add(nums[i])) return true;
        if (window.size() > k) window.remove(nums[i - k]);
    }
    return false;
}
```

*Time O(n), space O(min(n, k)).* The set holds only the last k values, a sliding window, so each element is added and removed once.

**14. Contains Duplicate III**  
Are there indices at most `indexDiff` apart whose values differ by at most `valueDiff`?

```java
public boolean containsNearbyAlmostDuplicate(int[] nums, int indexDiff, int valueDiff) {
    long w = (long) valueDiff + 1;
    Map<Long, Long> buckets = new HashMap<>();
    for (int i = 0; i < nums.length; i++) {
        long id = Math.floorDiv((long) nums[i], w);
        if (buckets.containsKey(id)) return true;
        if (buckets.containsKey(id - 1) && nums[i] - buckets.get(id - 1) < w) return true;
        if (buckets.containsKey(id + 1) && buckets.get(id + 1) - nums[i] < w) return true;
        buckets.put(id, (long) nums[i]);
        if (i >= indexDiff) buckets.remove(Math.floorDiv((long) nums[i - indexDiff], w));
    }
    return false;
}
```

*Time O(n), space O(min(n, indexDiff)).* Buckets of width `valueDiff + 1` guarantee that two values in the same bucket are close enough, and a close pair can otherwise only sit in a neighbouring bucket, so each element checks three buckets. A `TreeSet` version is O(n log k).

**15. Intersection of Two Arrays**  
Return the distinct values present in both arrays.

```java
public int[] intersection(int[] a, int[] b) {
    Set<Integer> setA = new HashSet<>();
    for (int x : a) setA.add(x);
    Set<Integer> both = new HashSet<>();
    for (int x : b) if (setA.contains(x)) both.add(x);
    return both.stream().mapToInt(Integer::intValue).toArray();
}
```

*Time O(m + n), space O(m).* Build a set from one array, probe it with the other; each operation is O(1) on average.

**16. Intersection of Two Arrays II**  
Return the intersection including duplicates (each value as many times as it appears in both).

```java
public int[] intersect(int[] a, int[] b) {
    Map<Integer, Integer> count = new HashMap<>();
    for (int x : a) count.merge(x, 1, Integer::sum);
    List<Integer> out = new ArrayList<>();
    for (int x : b) {
        int c = count.getOrDefault(x, 0);
        if (c > 0) { out.add(x); count.put(x, c - 1); }
    }
    return out.stream().mapToInt(Integer::intValue).toArray();
}
```

*Time O(m + n), space O(min(m, n))* if you count the smaller array. Counts are consumed as matches are found, so duplicates are handled exactly.

**17. First Unique Character in a String**  
Return the index of the first character that occurs once, or -1.

```java
public int firstUniqChar(String s) {
    int[] count = new int[26];
    for (char c : s.toCharArray()) count[c - 'a']++;
    for (int i = 0; i < s.length(); i++) if (count[s.charAt(i) - 'a'] == 1) return i;
    return -1;
}
```

*Time O(n), space O(1).* Two linear passes: count, then find the first count of 1. The counter is fixed at 26 entries.

**18. Jewels and Stones**  
Count how many stones are jewels.

```java
public int numJewelsInStones(String jewels, String stones) {
    boolean[] isJewel = new boolean[128];
    for (char c : jewels.toCharArray()) isJewel[c] = true;
    int n = 0;
    for (char c : stones.toCharArray()) if (isJewel[c]) n++;
    return n;
}
```

*Time O(j + s), space O(1).* A 128-entry lookup table replaces a set because the input is ASCII letters.

**19. Unique Number of Occurrences**  
Are all occurrence counts distinct?

```java
public boolean uniqueOccurrences(int[] arr) {
    Map<Integer, Integer> freq = new HashMap<>();
    for (int x : arr) freq.merge(x, 1, Integer::sum);
    return new HashSet<>(freq.values()).size() == freq.size();
}
```

*Time O(n), space O(n).* Count once, then put the counts in a set: if two values share a count the set is smaller than the map.

**20. Longest Palindrome**  
Length of the longest palindrome you can build from the letters of `s`.

```java
public int longestPalindrome(String s) {
    int[] count = new int[128];
    for (char c : s.toCharArray()) count[c]++;
    int len = 0;
    boolean odd = false;
    for (int c : count) { len += c / 2 * 2; if (c % 2 == 1) odd = true; }
    return odd ? len + 1 : len;
}
```

*Time O(n), space O(1).* Every pair of a letter can go on both sides; one leftover odd letter can sit in the middle.

**21. Sort Characters By Frequency**  
Reorder a string so the most frequent characters come first.

```java
public String frequencySort(String s) {
    int[] count = new int[128];
    for (char c : s.toCharArray()) count[c]++;
    List<List<Character>> buckets = new ArrayList<>();
    for (int i = 0; i <= s.length(); i++) buckets.add(new ArrayList<>());
    for (int c = 0; c < 128; c++) if (count[c] > 0) buckets.get(count[c]).add((char) c);
    StringBuilder sb = new StringBuilder();
    for (int f = s.length(); f > 0; f--)
        for (char c : buckets.get(f)) sb.append(String.valueOf(c).repeat(f));
    return sb.toString();
}
```

*Time O(n), space O(n).* A frequency is at most n, so bucket sort by frequency avoids an O(k log k) sort; building the output writes n characters.

**22. Find Common Characters**  
Return the characters (with duplicates) that appear in every word.

```java
public List<String> commonChars(String[] words) {
    int[] min = new int[26];
    Arrays.fill(min, Integer.MAX_VALUE);
    for (String w : words) {
        int[] c = new int[26];
        for (char ch : w.toCharArray()) c[ch - 'a']++;
        for (int i = 0; i < 26; i++) min[i] = Math.min(min[i], c[i]);
    }
    List<String> res = new ArrayList<>();
    for (int i = 0; i < 26; i++) for (int k = 0; k < min[i]; k++) res.add(String.valueOf((char) ('a' + i)));
    return res;
}
```

*Time O(total characters), space O(1).* Keep the minimum count of each letter across words; the per-word work beyond reading the word is a fixed 26 steps.

**23. Destination City**  
Given direct routes `[from, to]` forming a line, return the city with no outgoing route.

```java
public String destCity(List<List<String>> paths) {
    Set<String> hasOutgoing = new HashSet<>();
    for (List<String> p : paths) hasOutgoing.add(p.get(0));
    for (List<String> p : paths) if (!hasOutgoing.contains(p.get(1))) return p.get(1);
    return "";
}
```

*Time O(n), space O(n).* Record every source city, then the destination that is never a source is the answer.

**24. 4Sum II**  
Count tuples `(i, j, k, l)` with `a[i] + b[j] + c[k] + d[l] == 0`.

```java
public int fourSumCount(int[] a, int[] b, int[] c, int[] d) {
    Map<Integer, Integer> sums = new HashMap<>();
    for (int x : a) for (int y : b) sums.merge(x + y, 1, Integer::sum);
    int count = 0;
    for (int x : c) for (int y : d) count += sums.getOrDefault(-(x + y), 0);
    return count;
}
```

*Time O(n²), space O(n²).* Meet in the middle: store all n² sums of the first two arrays, then each of the n² sums of the last two looks up its negation in O(1). That cuts O(n⁴) to O(n²).

**25. Brick Wall**  
Draw a vertical line that crosses the fewest bricks; return that number.

```java
public int leastBricks(List<List<Integer>> wall) {
    Map<Integer, Integer> edges = new HashMap<>();
    int best = 0;
    for (List<Integer> row : wall) {
        int pos = 0;
        for (int i = 0; i < row.size() - 1; i++) {        // skip the wall's right edge
            pos += row.get(i);
            best = Math.max(best, edges.merge(pos, 1, Integer::sum));
        }
    }
    return wall.size() - best;
}
```

*Time O(total bricks), space O(distinct edge positions).* The line should go where most rows have a gap; counting the prefix-sum positions of brick edges finds that spot in one pass.

**26. Rotate Array**  
Rotate an array right by `k` steps in place.

```java
public void rotate(int[] nums, int k) {
    k %= nums.length;
    reverse(nums, 0, nums.length - 1);
    reverse(nums, 0, k - 1);
    reverse(nums, k, nums.length - 1);
}

private void reverse(int[] a, int i, int j) {
    while (i < j) { int t = a[i]; a[i++] = a[j]; a[j--] = t; }
}
```

*Time O(n), space O(1).* Reversing the whole array puts the last k elements in front but backwards; reversing each part fixes the order. Each element is swapped a constant number of times.

**27. Best Time to Buy and Sell Stock**  
Maximum profit from one buy followed by one sell.

```java
public int maxProfit(int[] prices) {
    int minPrice = Integer.MAX_VALUE, best = 0;
    for (int p : prices) {
        minPrice = Math.min(minPrice, p);
        best = Math.max(best, p - minPrice);
    }
    return best;
}
```

*Time O(n), space O(1).* For each day the best buy is the cheapest earlier day, which a running minimum tracks; no pairs need to be compared.

**28. Plus One**  
Add one to a number stored as an array of digits.

```java
public int[] plusOne(int[] digits) {
    for (int i = digits.length - 1; i >= 0; i--) {
        if (digits[i] < 9) { digits[i]++; return digits; }
        digits[i] = 0;
    }
    int[] res = new int[digits.length + 1];
    res[0] = 1;                                   // 999 + 1 = 1000
    return res;
}
```

*Time O(n), space O(1)* except the all-nines case, which needs a new array of n + 1 digits.

**29. Degree of an Array**  
Smallest subarray length with the same degree (max frequency) as the whole array.

```java
public int findShortestSubArray(int[] nums) {
    Map<Integer, int[]> info = new HashMap<>();   // value -> {count, first, last}
    for (int i = 0; i < nums.length; i++) {
        int[] f = info.computeIfAbsent(nums[i], k -> new int[]{0, -1, -1});
        if (f[0]++ == 0) f[1] = i;
        f[2] = i;
    }
    int degree = 0, best = nums.length;
    for (int[] f : info.values()) {
        int len = f[2] - f[1] + 1;
        if (f[0] > degree) { degree = f[0]; best = len; }
        else if (f[0] == degree) best = Math.min(best, len);
    }
    return best;
}
```

*Time O(n), space O(n).* The shortest subarray for a most-frequent value spans its first to last occurrence; one pass records count, first and last index for every value.

**30. Number of Good Pairs**  
Count pairs `i < j` with `nums[i] == nums[j]`.

```java
public int numIdenticalPairs(int[] nums) {
    Map<Integer, Integer> seen = new HashMap<>();
    int pairs = 0;
    for (int x : nums) {
        int c = seen.getOrDefault(x, 0);
        pairs += c;                     // x pairs with every earlier copy
        seen.put(x, c + 1);
    }
    return pairs;
}
```

*Time O(n), space O(n).* Each new element forms a pair with every earlier equal element, and the count of those is a map lookup.

**31. Check if Array Is Sorted and Rotated**  
Was the array a non-decreasing array rotated by some amount?

```java
public boolean check(int[] nums) {
    int drops = 0, n = nums.length;
    for (int i = 0; i < n; i++) if (nums[i] > nums[(i + 1) % n]) drops++;
    return drops <= 1;
}
```

*Time O(n), space O(1).* A rotated sorted array, read circularly, decreases at most once (at the rotation point).

**32. Next Permutation**  
Rearrange numbers into the next lexicographically greater permutation, in place.

```java
public void nextPermutation(int[] nums) {
    int i = nums.length - 2;
    while (i >= 0 && nums[i] >= nums[i + 1]) i--;       // find the first dip from the right
    if (i >= 0) {
        int j = nums.length - 1;
        while (nums[j] <= nums[i]) j--;                  // smallest larger element to the right
        swap(nums, i, j);
    }
    for (int l = i + 1, r = nums.length - 1; l < r; l++, r--) swap(nums, l, r);
}

private void swap(int[] a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }
```

*Time O(n), space O(1).* The suffix after the dip is non-increasing, i.e. it is already the largest arrangement of those numbers. Swapping in the next larger value and reversing the suffix (making it the smallest arrangement) gives the next permutation. Each step is a single scan.

**33. Longest Harmonious Subsequence**  
Longest subsequence whose max and min differ by exactly 1.

```java
public int findLHS(int[] nums) {
    Map<Integer, Integer> freq = new HashMap<>();
    for (int x : nums) freq.merge(x, 1, Integer::sum);
    int best = 0;
    for (int x : freq.keySet())
        if (freq.containsKey(x + 1)) best = Math.max(best, freq.get(x) + freq.get(x + 1));
    return best;
}
```

*Time O(n), space O(n).* A subsequence keeps any order, so only counts matter: the answer is the best `count(x) + count(x+1)`.

**34. Minimum Index Sum of Two Lists**  
Common restaurants with the smallest sum of list indices.

```java
public String[] findRestaurant(String[] list1, String[] list2) {
    Map<String, Integer> pos = new HashMap<>();
    for (int i = 0; i < list1.length; i++) pos.put(list1[i], i);
    List<String> res = new ArrayList<>();
    int best = Integer.MAX_VALUE;
    for (int j = 0; j < list2.length; j++) {
        Integer i = pos.get(list2[j]);
        if (i == null) continue;
        if (i + j < best) { best = i + j; res.clear(); }
        if (i + j == best) res.add(list2[j]);
    }
    return res.toArray(new String[0]);
}
```

*Time O(m + n), space O(m)* (treating string hashing as constant). Index one list, scan the other.

**35. Repeated DNA Sequences**  
Return every 10-letter substring that occurs more than once.

```java
public List<String> findRepeatedDnaSequences(String s) {
    Set<String> seen = new HashSet<>(), repeated = new HashSet<>();
    for (int i = 0; i + 10 <= s.length(); i++) {
        String sub = s.substring(i, i + 10);
        if (!seen.add(sub)) repeated.add(sub);
    }
    return new ArrayList<>(repeated);
}
```

*Time O(n), space O(n).* Each substring has fixed length 10, so creating and hashing it is constant work; n − 9 windows are checked. (A 2-bit-per-letter rolling hash avoids the substring objects.)

**36. Bulls and Cows**  
Give the hint "xAyB" for a guess against a secret.

```java
public String getHint(String secret, String guess) {
    int bulls = 0, cows = 0;
    int[] count = new int[10];
    for (int i = 0; i < secret.length(); i++) {
        int s = secret.charAt(i) - '0', g = guess.charAt(i) - '0';
        if (s == g) bulls++;
        else {
            if (count[s]++ < 0) cows++;     // guess had this digit earlier
            if (count[g]-- > 0) cows++;     // secret had this digit earlier
        }
    }
    return bulls + "A" + cows + "B";
}
```

*Time O(n), space O(1).* One counter per digit: positive means unmatched secret digits, negative means unmatched guess digits, so each mismatch is paired in O(1).

**37. Distribute Candies**  
A sister gets half the candies; maximise the number of distinct types she gets.

```java
public int distributeCandies(int[] candyType) {
    Set<Integer> types = new HashSet<>();
    for (int c : candyType) types.add(c);
    return Math.min(types.size(), candyType.length / 2);
}
```

*Time O(n), space O(n).* She can't get more types than exist or more candies than half.

**38. Find Lucky Integer in an Array**  
Largest value whose frequency equals the value itself.

```java
public int findLucky(int[] arr) {
    int[] freq = new int[501];
    for (int x : arr) freq[x]++;
    for (int v = 500; v >= 1; v--) if (freq[v] == v) return v;
    return -1;
}
```

*Time O(n), space O(1).* The problem bounds values to 500, so a fixed array counts them.

**39. Count Number of Pairs With Absolute Difference K**  
Count pairs `i < j` with `|nums[i] - nums[j]| == k`.

```java
public int countKDifference(int[] nums, int k) {
    Map<Integer, Integer> seen = new HashMap<>();
    int pairs = 0;
    for (int x : nums) {
        pairs += seen.getOrDefault(x - k, 0) + seen.getOrDefault(x + k, 0);
        seen.merge(x, 1, Integer::sum);
    }
    return pairs;
}
```

*Time O(n), space O(n).* Each element looks up its two possible partners among earlier elements.

**40. Determine if Two Strings Are Close**  
Can one string become the other by swapping characters and swapping all occurrences of two letters?

```java
public boolean closeStrings(String a, String b) {
    if (a.length() != b.length()) return false;
    int[] ca = new int[26], cb = new int[26];
    for (char c : a.toCharArray()) ca[c - 'a']++;
    for (char c : b.toCharArray()) cb[c - 'a']++;
    for (int i = 0; i < 26; i++) if ((ca[i] == 0) != (cb[i] == 0)) return false;
    Arrays.sort(ca);
    Arrays.sort(cb);
    return Arrays.equals(ca, cb);
}
```

*Time O(n), space O(1).* The operations keep the set of letters and the multiset of counts; sorting 26 counts is constant work.

**41. Equal Row and Column Pairs**  
Count (row, column) pairs that contain the same sequence.

```java
public int equalPairs(int[][] grid) {
    Map<String, Integer> rows = new HashMap<>();
    for (int[] r : grid) rows.merge(Arrays.toString(r), 1, Integer::sum);
    int n = grid.length, pairs = 0;
    for (int c = 0; c < n; c++) {
        int[] col = new int[n];
        for (int r = 0; r < n; r++) col[r] = grid[r][c];
        pairs += rows.getOrDefault(Arrays.toString(col), 0);
    }
    return pairs;
}
```

*Time O(n²), space O(n²).* Each row and column is turned into a key of length n once; comparing every row with every column directly would be O(n³).

**42. Find the Difference of Two Arrays**  
Return the distinct values only in `a`, and those only in `b`.

```java
public List<List<Integer>> findDifference(int[] a, int[] b) {
    Set<Integer> sa = new HashSet<>(), sb = new HashSet<>();
    for (int x : a) sa.add(x);
    for (int x : b) sb.add(x);
    List<Integer> onlyA = new ArrayList<>(), onlyB = new ArrayList<>();
    for (int x : sa) if (!sb.contains(x)) onlyA.add(x);
    for (int x : sb) if (!sa.contains(x)) onlyB.add(x);
    return List.of(onlyA, onlyB);
}
```

*Time O(m + n), space O(m + n).* Two sets, two membership scans.

**43. Maximum Number of Balloons**  
How many times can you spell "balloon" with the letters of `text`?

```java
public int maxNumberOfBalloons(String text) {
    int[] c = new int[26];
    for (char ch : text.toCharArray()) c[ch - 'a']++;
    return Math.min(Math.min(c['b' - 'a'], c['a' - 'a']),
           Math.min(Math.min(c['l' - 'a'] / 2, c['o' - 'a'] / 2), c['n' - 'a']));
}
```

*Time O(n), space O(1).* The scarcest letter (adjusted for 'l' and 'o' appearing twice) limits the count.

**44. Uncommon Words from Two Sentences**  
Words that appear exactly once across both sentences.

```java
public String[] uncommonFromSentences(String s1, String s2) {
    Map<String, Integer> count = new HashMap<>();
    for (String w : (s1 + " " + s2).split(" ")) count.merge(w, 1, Integer::sum);
    return count.entrySet().stream().filter(e -> e.getValue() == 1)
                .map(Map.Entry::getKey).toArray(String[]::new);
}
```

*Time O(n), space O(n).* A word that appears once overall is in exactly one sentence, exactly once.

**45. Custom Sort String**  
Reorder `s` so its characters follow the order given in `order`.

```java
public String customSortString(String order, String s) {
    int[] count = new int[26];
    for (char c : s.toCharArray()) count[c - 'a']++;
    StringBuilder sb = new StringBuilder();
    for (char c : order.toCharArray()) while (count[c - 'a']-- > 0) sb.append(c);
    for (int i = 0; i < 26; i++) while (count[i]-- > 0) sb.append((char) ('a' + i));
    return sb.toString();
}
```

*Time O(n), space O(1)* beyond the output. Counting sort keyed by the custom order; no comparison sort needed.

**46. Pairs of Songs With Total Durations Divisible by 60**  
Count pairs whose total duration is a multiple of 60.

```java
public int numPairsDivisibleBy60(int[] time) {
    int[] rem = new int[60];
    int pairs = 0;
    for (int t : time) {
        int r = t % 60;
        pairs += rem[(60 - r) % 60];
        rem[r]++;
    }
    return pairs;
}
```

*Time O(n), space O(1).* Only remainders matter, and there are 60 of them; each song pairs with earlier songs whose remainder complements its own.

**47. Tuple with Same Product**  
Count tuples `(a, b, c, d)` of distinct elements with `a*b == c*d`.

```java
public int tupleSameProduct(int[] nums) {
    Map<Integer, Integer> products = new HashMap<>();
    int res = 0;
    for (int i = 0; i < nums.length; i++)
        for (int j = i + 1; j < nums.length; j++) {
            int p = nums[i] * nums[j];
            res += 8 * products.getOrDefault(p, 0);    // each pair of pairs gives 8 orderings
            products.merge(p, 1, Integer::sum);
        }
    return res;
}
```

*Time O(n²), space O(n²).* Every pair's product is hashed once; two pairs with equal products produce 8 ordered tuples.

**48. Count Nice Pairs in an Array**  
Count pairs with `nums[i] + rev(nums[j]) == nums[j] + rev(nums[i])`, modulo 1e9+7.

```java
public int countNicePairs(int[] nums) {
    Map<Integer, Integer> seen = new HashMap<>();
    long res = 0;
    for (int x : nums) {
        int rev = 0;
        for (int y = x; y > 0; y /= 10) rev = rev * 10 + y % 10;
        int key = x - rev;                         // rearranged: x - rev(x) must match
        int c = seen.getOrDefault(key, 0);
        res += c;
        seen.put(key, c + 1);
    }
    return (int) (res % 1_000_000_007);
}
```

*Time O(n · d), space O(n)* for d digits per number. Rearranging the equation turns it into "equal keys", which is the Good Pairs counting trick.

**49. Number of Boomerangs**  
Count tuples `(i, j, k)` where `j` and `k` are the same distance from `i`.

```java
public int numberOfBoomerangs(int[][] points) {
    int res = 0;
    for (int[] p : points) {
        Map<Integer, Integer> dist = new HashMap<>();
        for (int[] q : points) {
            int dx = p[0] - q[0], dy = p[1] - q[1];
            int c = dist.merge(dx * dx + dy * dy, 1, Integer::sum);
            res += 2 * (c - 1);       // new point forms ordered pairs with each earlier one
        }
    }
    return res;
}
```

*Time O(n²), space O(n).* For each anchor, group the other points by squared distance; the map is rebuilt per anchor so it never holds more than n entries.

**50. Divide Array Into Equal Pairs**  
Can the array be split into pairs of equal values?

```java
public boolean divideArray(int[] nums) {
    Set<Integer> odd = new HashSet<>();
    for (int x : nums) if (!odd.remove(x)) odd.add(x);
    return odd.isEmpty();
}
```

*Time O(n), space O(n).* The set holds values seen an odd number of times; it must be empty at the end.

**51. Find Players With Zero or One Losses**  
Return sorted players who never lost and those who lost exactly once.

```java
public List<List<Integer>> findWinners(int[][] matches) {
    Map<Integer, Integer> losses = new TreeMap<>();
    for (int[] m : matches) {
        losses.putIfAbsent(m[0], 0);
        losses.merge(m[1], 1, Integer::sum);
    }
    List<Integer> zero = new ArrayList<>(), one = new ArrayList<>();
    for (var e : losses.entrySet()) {
        if (e.getValue() == 0) zero.add(e.getKey());
        else if (e.getValue() == 1) one.add(e.getKey());
    }
    return List.of(zero, one);
}
```

*Time O(n log n), space O(n).* A `TreeMap` keeps players sorted, so each update costs O(log n); a HashMap plus a final sort gives the same bound.

**52. Minimum Number of Steps to Make Two Strings Anagram**  
Minimum characters of `t` to replace so it becomes an anagram of `s`.

```java
public int minSteps(String s, String t) {
    int[] count = new int[26];
    for (int i = 0; i < s.length(); i++) { count[s.charAt(i) - 'a']++; count[t.charAt(i) - 'a']--; }
    int steps = 0;
    for (int c : count) if (c > 0) steps += c;
    return steps;
}
```

*Time O(n), space O(1).* Positive counts are letters `t` is missing; each needs one replacement.

**53. Rank Transform of an Array**  
Replace each element with its rank (1 for the smallest, equal values share a rank).

```java
public int[] arrayRankTransform(int[] arr) {
    int[] sorted = arr.clone();
    Arrays.sort(sorted);
    Map<Integer, Integer> rank = new HashMap<>();
    for (int x : sorted) rank.putIfAbsent(x, rank.size() + 1);
    int[] res = new int[arr.length];
    for (int i = 0; i < arr.length; i++) res[i] = rank.get(arr[i]);
    return res;
}
```

*Time O(n log n), space O(n).* Sorting dominates; after that the map assigns ranks in one pass.

**54. How Many Numbers Are Smaller Than the Current Number**  
For each element, count elements strictly smaller (values 0..100).

```java
public int[] smallerNumbersThanCurrent(int[] nums) {
    int[] count = new int[102];
    for (int x : nums) count[x + 1]++;
    for (int i = 1; i < 102; i++) count[i] += count[i - 1];   // prefix: how many are < i
    int[] res = new int[nums.length];
    for (int i = 0; i < nums.length; i++) res[i] = count[nums[i]];
    return res;
}
```

*Time O(n + V), space O(V)* for value range V = 101. Counting plus prefix sums answers every query in O(1).

**55. Array of Doubled Pairs**  
Can the array be reordered so every `arr[2i+1] == 2 * arr[2i]`?

```java
public boolean canReorderDoubled(int[] arr) {
    Map<Integer, Integer> count = new HashMap<>();
    for (int x : arr) count.merge(x, 1, Integer::sum);
    Integer[] keys = count.keySet().toArray(new Integer[0]);
    Arrays.sort(keys, Comparator.comparingInt(Math::abs));
    for (int x : keys) {
        int c = count.get(x);
        if (c == 0) continue;
        if (x == 0) { if (c % 2 != 0) return false; continue; }   // zeros pair with zeros
        int need = count.getOrDefault(2 * x, 0);
        if (need < c) return false;
        count.put(2 * x, need - c);
    }
    return true;
}
```

*Time O(n log n), space O(n).* Processing values in order of absolute value means the current `x` can only be the smaller half of a pair (its half, `x/2`, was already matched), so pairing it with `2x` greedily is safe. Zero is its own double, so it needs an even count.

**56. Minimum Consecutive Cards to Pick Up**  
Shortest subarray containing a pair of equal values.

```java
public int minimumCardPickup(int[] cards) {
    Map<Integer, Integer> last = new HashMap<>();
    int best = Integer.MAX_VALUE;
    for (int i = 0; i < cards.length; i++) {
        Integer j = last.put(cards[i], i);
        if (j != null) best = Math.min(best, i - j + 1);
    }
    return best == Integer.MAX_VALUE ? -1 : best;
}
```

*Time O(n), space O(n).* The shortest window for a value is between consecutive occurrences, so only its last index matters.

**57. Replace Elements with Greatest Element on Right Side**  
Replace each element with the largest element to its right (last becomes -1).

```java
public int[] replaceElements(int[] arr) {
    int maxRight = -1;
    for (int i = arr.length - 1; i >= 0; i--) {
        int cur = arr[i];
        arr[i] = maxRight;
        maxRight = Math.max(maxRight, cur);
    }
    return arr;
}
```

*Time O(n), space O(1).* Walking from the right keeps a running maximum, so each answer is ready when you reach it.

**58. Kids With the Greatest Number of Candies**  
Which kids would have the most candies if given all the extra candies?

```java
public List<Boolean> kidsWithCandies(int[] candies, int extra) {
    int max = Arrays.stream(candies).max().orElse(0);
    List<Boolean> res = new ArrayList<>();
    for (int c : candies) res.add(c + extra >= max);
    return res;
}
```

*Time O(n), space O(1)* beyond the output. One pass for the max, one for the answers.

**59. Third Maximum Number**  
Return the third distinct maximum, or the maximum if it doesn't exist.

```java
public int thirdMax(int[] nums) {
    Long a = null, b = null, c = null;
    for (int v : nums) {
        long x = v;
        if ((a != null && x == a) || (b != null && x == b) || (c != null && x == c)) continue;
        if (a == null || x > a) { c = b; b = a; a = x; }
        else if (b == null || x > b) { c = b; b = x; }
        else if (c == null || x > c) c = x;
    }
    return (int) (c == null ? (long) a : (long) c);
}
```

*Time O(n), space O(1).* Three slots kept in order, skipping duplicates; `null` means "not seen yet", which avoids a sentinel that collides with `Integer.MIN_VALUE`.

**60. Maximum Product of Three Numbers**  
Largest product of any three numbers.

```java
public int maximumProduct(int[] nums) {
    int max1 = Integer.MIN_VALUE, max2 = max1, max3 = max1, min1 = Integer.MAX_VALUE, min2 = min1;
    for (int x : nums) {
        if (x > max1) { max3 = max2; max2 = max1; max1 = x; }
        else if (x > max2) { max3 = max2; max2 = x; }
        else if (x > max3) max3 = x;
        if (x < min1) { min2 = min1; min1 = x; }
        else if (x < min2) min2 = x;
    }
    return Math.max(max1 * max2 * max3, max1 * min1 * min2);
}
```

*Time O(n), space O(1).* The answer is either the three largest, or the largest times the two most negative; tracking five values in one pass avoids sorting.

**61. Largest Number At Least Twice of Others**  
Index of the largest element if it is at least twice every other element, else -1.

```java
public int dominantIndex(int[] nums) {
    int maxIdx = 0, second = -1;
    for (int i = 1; i < nums.length; i++) {
        if (nums[i] > nums[maxIdx]) { second = nums[maxIdx]; maxIdx = i; }
        else second = Math.max(second, nums[i]);
    }
    return nums[maxIdx] >= 2 * second ? maxIdx : -1;
}
```

*Time O(n), space O(1).* Only the second largest needs checking: if the max beats it twice over, it beats everything.

**62. Number of Equivalent Domino Pairs**  
Count pairs of dominoes that are equal up to rotation.

```java
public int numEquivDominoPairs(int[][] dominoes) {
    int[] count = new int[100];
    int pairs = 0;
    for (int[] d : dominoes) {
        int key = Math.min(d[0], d[1]) * 10 + Math.max(d[0], d[1]);
        pairs += count[key]++;
    }
    return pairs;
}
```

*Time O(n), space O(1).* Normalising each domino to (small, large) makes rotations equal keys; values are 1..9, so 100 slots suffice.

**63. Count Elements With Maximum Frequency**  
Total occurrences of the elements that have the maximum frequency.

```java
public int maxFrequencyElements(int[] nums) {
    int[] freq = new int[101];
    int max = 0, total = 0;
    for (int x : nums) {
        int f = ++freq[x];
        if (f > max) { max = f; total = f; }
        else if (f == max) total += f;
    }
    return total;
}
```

*Time O(n), space O(1).* Updating the running maximum as counts grow gives the answer in one pass (values are bounded by 100).

**64. Shortest Completing Word**  
Shortest word that contains all letters of a licence plate (ignoring digits, spaces and case).

```java
public String shortestCompletingWord(String plate, String[] words) {
    int[] need = new int[26];
    for (char c : plate.toLowerCase().toCharArray()) if (Character.isLetter(c)) need[c - 'a']++;
    String best = null;
    for (String w : words) {
        int[] have = new int[26];
        for (char c : w.toCharArray()) have[c - 'a']++;
        boolean ok = true;
        for (int i = 0; i < 26 && ok; i++) ok = have[i] >= need[i];
        if (ok && (best == null || w.length() < best.length())) best = w;
    }
    return best;
}
```

*Time O(total characters), space O(1).* Each word is counted once and compared over a fixed 26 letters.

**65. Sum of Unique Elements**  
Sum of the elements that appear exactly once.

```java
public int sumOfUnique(int[] nums) {
    int[] count = new int[101];
    for (int x : nums) count[x]++;
    int sum = 0;
    for (int v = 1; v <= 100; v++) if (count[v] == 1) sum += v;
    return sum;
}
```

*Time O(n), space O(1).* Bounded values allow a fixed-size counter.

**66. Check if the Sentence Is Pangram**  
Does the sentence contain every letter a–z?

```java
public boolean checkIfPangram(String sentence) {
    int mask = 0;
    for (char c : sentence.toCharArray()) mask |= 1 << (c - 'a');
    return mask == (1 << 26) - 1;
}
```

*Time O(n), space O(1).* A 26-bit mask records which letters were seen.

**67. Maximum Number of Pairs in Array**  
Repeatedly remove pairs of equal numbers; return `[pairs, leftovers]`.

```java
public int[] numberOfPairs(int[] nums) {
    int[] count = new int[101];
    int pairs = 0;
    for (int x : nums) if (++count[x] % 2 == 0) pairs++;
    return new int[]{pairs, nums.length - 2 * pairs};
}
```

*Time O(n), space O(1).* Each second occurrence completes a pair.

**68. Find Original Array From Doubled Array**  
Given an array made by appending `2*x` for every `x` and shuffling, recover the original.

```java
public int[] findOriginalArray(int[] changed) {
    if (changed.length % 2 == 1) return new int[0];
    int[] count = new int[100_001];
    for (int x : changed) count[x]++;
    int[] res = new int[changed.length / 2];
    int k = 0;
    for (int x = 0; x < count.length; x++) {
        while (count[x] > 0) {
            count[x]--;
            if (2 * x >= count.length || count[2 * x] == 0) return new int[0];
            count[2 * x]--;
            res[k++] = x;
        }
    }
    return res;
}
```

*Time O(n + V), space O(V)* for value range V. Scanning values in increasing order means the smallest remaining value must be an original, and its double must exist. Counting sort replaces the O(n log n) sort.

**69. Find All Lonely Numbers in the Array**  
Numbers that appear once and whose neighbours `x-1`, `x+1` don't appear.

```java
public List<Integer> findLonely(int[] nums) {
    Map<Integer, Integer> count = new HashMap<>();
    for (int x : nums) count.merge(x, 1, Integer::sum);
    List<Integer> res = new ArrayList<>();
    for (int x : nums)
        if (count.get(x) == 1 && !count.containsKey(x - 1) && !count.containsKey(x + 1)) res.add(x);
    return res;
}
```

*Time O(n), space O(n).* Three O(1) lookups per element.

**70. Longest Subsequence With Limited Sum**  
For each query, the largest subsequence size whose sum is at most the query.

```java
public int[] answerQueries(int[] nums, int[] queries) {
    Arrays.sort(nums);
    for (int i = 1; i < nums.length; i++) nums[i] += nums[i - 1];
    int[] res = new int[queries.length];
    for (int q = 0; q < queries.length; q++) {
        int lo = 0, hi = nums.length;           // first prefix sum > query
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (nums[mid] <= queries[q]) lo = mid + 1; else hi = mid; }
        res[q] = lo;
    }
    return res;
}
```

*Time O((n + m) log n), space O(1)* extra. Taking the smallest elements is always best, so prefix sums of the sorted array are monotonic and each query is a binary search.

## Prefix Sums and Difference Arrays

### How the Pattern Works

A prefix sum array stores `prefix[i] = a[0] + … + a[i-1]`. The sum of any range `a[l..r]` is then `prefix[r+1] - prefix[l]`, one subtraction instead of a loop. Combine that with a HashMap of "prefix values seen so far" and you can count subarrays with a target sum in one pass: a subarray ending at `i` sums to `k` exactly when some earlier prefix equals `prefix[i] - k`.

A difference array is the reverse trick. To add `v` to every element of `a[l..r]`, do `diff[l] += v; diff[r+1] -= v`, and take the prefix sum of `diff` once at the end. Many range updates become O(1) each.

**Signals:** "sum of subarray", "number of subarrays with sum/count equal to k", "range queries on a static array", "many range updates then read", "equal number of 0s and 1s", "divisible by k".

**Why the complexity is what it is:** building the prefix array is one O(n) pass, after which each range query is O(1). The hashing variant is O(n) time because each index does one lookup and one insert, and O(n) space because up to n distinct prefix values are stored. Problems that only care about prefix values modulo k need at most k slots, so their space is O(min(n, k)).

```java
// Template: count subarrays whose sum is k
public int countSubarraysWithSum(int[] dailySales, int k) {
    Map<Integer, Integer> prefixCount = new HashMap<>();
    prefixCount.put(0, 1);              // the empty prefix
    int sum = 0, count = 0;
    for (int x : dailySales) {
        sum += x;
        count += prefixCount.getOrDefault(sum - k, 0);
        prefixCount.merge(sum, 1, Integer::sum);
    }
    return count;
}
```

### Problems

**71. Range Sum Query - Immutable**  
Answer many `sumRange(l, r)` queries on a fixed array.

```java
class NumArray {
    private final int[] prefix;
    public NumArray(int[] nums) {
        prefix = new int[nums.length + 1];
        for (int i = 0; i < nums.length; i++) prefix[i + 1] = prefix[i] + nums[i];
    }
    public int sumRange(int left, int right) { return prefix[right + 1] - prefix[left]; }
}
```

*Construction O(n), query O(1), space O(n).* All the summing happens once up front; each query is one subtraction.

**72. Range Sum Query 2D - Immutable**  
Answer sums of sub-rectangles of a fixed matrix.

```java
class NumMatrix {
    private final int[][] p;
    public NumMatrix(int[][] m) {
        p = new int[m.length + 1][m[0].length + 1];
        for (int r = 0; r < m.length; r++)
            for (int c = 0; c < m[0].length; c++)
                p[r + 1][c + 1] = m[r][c] + p[r][c + 1] + p[r + 1][c] - p[r][c];
    }
    public int sumRegion(int r1, int c1, int r2, int c2) {
        return p[r2 + 1][c2 + 1] - p[r1][c2 + 1] - p[r2 + 1][c1] + p[r1][c1];
    }
}
```

*Construction O(m·n), query O(1), space O(m·n).* `p[r][c]` is the sum of the rectangle from the origin; inclusion-exclusion over four corners gives any rectangle.

**73. Product of Array Except Self**  
For each index, the product of all other elements, without division.

```java
public int[] productExceptSelf(int[] nums) {
    int n = nums.length;
    int[] res = new int[n];
    res[0] = 1;
    for (int i = 1; i < n; i++) res[i] = res[i - 1] * nums[i - 1];   // product to the left
    int right = 1;
    for (int i = n - 1; i >= 0; i--) { res[i] *= right; right *= nums[i]; }
    return res;
}
```

*Time O(n), space O(1)* besides the output. A prefix product (left) and a suffix product (right) multiply to "everything except me"; the suffix is kept in a single variable.

**74. Subarray Sum Equals K**  
Count contiguous subarrays that sum to `k` (values may be negative).

```java
public int subarraySum(int[] nums, int k) {
    Map<Integer, Integer> seen = new HashMap<>(Map.of(0, 1));
    int sum = 0, count = 0;
    for (int x : nums) {
        sum += x;
        count += seen.getOrDefault(sum - k, 0);
        seen.merge(sum, 1, Integer::sum);
    }
    return count;
}
```

*Time O(n), space O(n).* `sum(i..j) = prefix[j] - prefix[i-1]`, so counting earlier prefixes equal to `prefix[j] - k` counts subarrays ending at `j`. Negative values rule out a sliding window, which is why the map is needed.

**75. Continuous Subarray Sum**  
Is there a subarray of length at least 2 whose sum is a multiple of `k`?

```java
public boolean checkSubarraySum(int[] nums, int k) {
    Map<Integer, Integer> firstIndex = new HashMap<>(Map.of(0, -1));
    int sum = 0;
    for (int i = 0; i < nums.length; i++) {
        sum = (sum + nums[i]) % k;
        Integer j = firstIndex.putIfAbsent(sum, i);
        if (j != null && i - j >= 2) return true;
    }
    return false;
}
```

*Time O(n), space O(min(n, k)).* Two prefixes with the same remainder bound a subarray divisible by k. Keeping the first index of each remainder maximises the length.

**76. Subarray Sums Divisible by K**  
Count subarrays whose sum is divisible by `k`.

```java
public int subarraysDivByK(int[] nums, int k) {
    int[] count = new int[k];
    count[0] = 1;
    int sum = 0, res = 0;
    for (int x : nums) {
        sum = ((sum + x) % k + k) % k;      // keep the remainder non-negative
        res += count[sum]++;
    }
    return res;
}
```

*Time O(n), space O(k).* Same remainder idea; the remainder is normalised because Java's `%` can return a negative value for negative sums.

**77. Contiguous Array**  
Longest subarray with an equal number of 0s and 1s.

```java
public int findMaxLength(int[] nums) {
    Map<Integer, Integer> first = new HashMap<>(Map.of(0, -1));
    int balance = 0, best = 0;
    for (int i = 0; i < nums.length; i++) {
        balance += nums[i] == 1 ? 1 : -1;
        Integer j = first.putIfAbsent(balance, i);
        if (j != null) best = Math.max(best, i - j);
    }
    return best;
}
```

*Time O(n), space O(n).* Treat 0 as −1; an equal count means a zero-sum subarray, i.e. two equal prefix balances.

**78. Find Pivot Index**  
Leftmost index where the sum to the left equals the sum to the right.

```java
public int pivotIndex(int[] nums) {
    int total = 0, left = 0;
    for (int x : nums) total += x;
    for (int i = 0; i < nums.length; i++) {
        if (left == total - left - nums[i]) return i;
        left += nums[i];
    }
    return -1;
}
```

*Time O(n), space O(1).* The right sum is the total minus the left sum minus the pivot, so one running sum suffices.

**79. Running Sum of 1d Array**  
Return the running prefix sums.

```java
public int[] runningSum(int[] nums) {
    for (int i = 1; i < nums.length; i++) nums[i] += nums[i - 1];
    return nums;
}
```

*Time O(n), space O(1).* Built in place.

**80. Maximum Size Subarray Sum Equals k**  
Length of the longest subarray summing to `k`.

```java
public int maxSubArrayLen(int[] nums, int k) {
    Map<Long, Integer> first = new HashMap<>(Map.of(0L, -1));
    long sum = 0;
    int best = 0;
    for (int i = 0; i < nums.length; i++) {
        sum += nums[i];
        Integer j = first.get(sum - k);
        if (j != null) best = Math.max(best, i - j);
        first.putIfAbsent(sum, i);
    }
    return best;
}
```

*Time O(n), space O(n).* For the longest subarray you want the earliest matching prefix, so only the first index of each prefix is stored.

**81. Count Number of Nice Subarrays**  
Count subarrays containing exactly `k` odd numbers.

```java
public int numberOfSubarrays(int[] nums, int k) {
    int[] count = new int[nums.length + 1];
    count[0] = 1;
    int odds = 0, res = 0;
    for (int x : nums) {
        odds += x & 1;
        if (odds >= k) res += count[odds - k];
        count[odds]++;
    }
    return res;
}
```

*Time O(n), space O(n).* The prefix here is "odd numbers so far", which is at most n, so an array replaces the map.

**82. Binary Subarrays With Sum**  
Count subarrays of a binary array that sum to `goal`.

```java
public int numSubarraysWithSum(int[] nums, int goal) {
    int[] count = new int[nums.length + 1];
    count[0] = 1;
    int sum = 0, res = 0;
    for (int x : nums) {
        sum += x;
        if (sum >= goal) res += count[sum - goal];
        count[sum]++;
    }
    return res;
}
```

*Time O(n), space O(n).* Same counting trick; the prefix sum of a binary array is bounded by n.

**83. Number of Submatrices That Sum to Target**  
Count non-empty submatrices whose sum is `target`.

```java
public int numSubmatrixSumTarget(int[][] m, int target) {
    int rows = m.length, cols = m[0].length, res = 0;
    for (int top = 0; top < rows; top++) {
        int[] colSum = new int[cols];
        for (int bottom = top; bottom < rows; bottom++) {
            for (int c = 0; c < cols; c++) colSum[c] += m[bottom][c];
            Map<Integer, Integer> seen = new HashMap<>(Map.of(0, 1));
            int sum = 0;
            for (int c = 0; c < cols; c++) {
                sum += colSum[c];
                res += seen.getOrDefault(sum - target, 0);
                seen.merge(sum, 1, Integer::sum);
            }
        }
    }
    return res;
}
```

*Time O(r²·c), space O(c).* Fixing a top and bottom row squashes the band into a 1D array of column sums, and the 1D "subarray sum equals k" runs on it. There are O(r²) bands, each costing O(c).

**84. Minimum Value to Get Positive Step by Step Sum**  
Smallest positive start value so the running sum never drops below 1.

```java
public int minStartValue(int[] nums) {
    int sum = 0, min = 0;
    for (int x : nums) { sum += x; min = Math.min(min, sum); }
    return 1 - min;
}
```

*Time O(n), space O(1).* The start value must lift the lowest prefix sum to 1.

**85. Find the Highest Altitude**  
Given altitude gains, return the highest altitude reached (starting at 0).

```java
public int largestAltitude(int[] gain) {
    int alt = 0, best = 0;
    for (int g : gain) best = Math.max(best, alt += g);
    return best;
}
```

*Time O(n), space O(1).* Altitudes are prefix sums of the gains.

**86. Corporate Flight Bookings**  
Bookings `[first, last, seats]` on flights 1..n; return seats per flight.

```java
public int[] corpFlightBookings(int[][] bookings, int n) {
    int[] diff = new int[n + 1];
    for (int[] b : bookings) {
        diff[b[0] - 1] += b[2];
        diff[b[1]] -= b[2];
    }
    int[] res = new int[n];
    for (int i = 0, run = 0; i < n; i++) res[i] = run += diff[i];
    return res;
}
```

*Time O(n + b), space O(n).* Each booking touches two cells of the difference array instead of up to n flights; one prefix pass resolves all of them.

**87. Car Pooling**  
Trips `[passengers, from, to]`; can a car with `capacity` seats do them all?

```java
public boolean carPooling(int[][] trips, int capacity) {
    int[] diff = new int[1001];
    for (int[] t : trips) { diff[t[1]] += t[0]; diff[t[2]] -= t[0]; }
    int load = 0;
    for (int d : diff) if ((load += d) > capacity) return false;
    return true;
}
```

*Time O(n + L), space O(L)* for road length L = 1000. Passengers board at `from` and leave at `to`; the running load is a prefix sum of the changes.

**88. Range Addition**  
Apply `[start, end, inc]` updates to an array of zeros of length n.

```java
public int[] getModifiedArray(int length, int[][] updates) {
    int[] diff = new int[length + 1];
    for (int[] u : updates) { diff[u[0]] += u[2]; diff[u[1] + 1] -= u[2]; }
    int[] res = new int[length];
    for (int i = 0, run = 0; i < length; i++) res[i] = run += diff[i];
    return res;
}
```

*Time O(n + u), space O(n).* The textbook difference array.

**89. Make Sum Divisible by P**  
Remove the shortest subarray so the remaining sum is divisible by `p`.

```java
public int minSubarray(int[] nums, int p) {
    long total = 0;
    for (int x : nums) total += x;
    int need = (int) (total % p);
    if (need == 0) return 0;
    Map<Integer, Integer> last = new HashMap<>(Map.of(0, -1));
    int sum = 0, best = nums.length;
    for (int i = 0; i < nums.length; i++) {
        sum = (sum + nums[i]) % p;
        Integer j = last.get(((sum - need) % p + p) % p);
        if (j != null) best = Math.min(best, i - j);
        last.put(sum, i);
    }
    return best == nums.length ? -1 : best;
}
```

*Time O(n), space O(min(n, p)).* The removed subarray must have remainder `total % p`; storing the latest index of each prefix remainder gives the shortest such subarray ending at `i`.

**90. Maximum Sum of Two Non-Overlapping Subarrays**  
Max total of two non-overlapping subarrays of lengths `a` and `b`.

```java
public int maxSumTwoNoOverlap(int[] nums, int a, int b) {
    int n = nums.length;
    int[] p = new int[n + 1];
    for (int i = 0; i < n; i++) p[i + 1] = p[i] + nums[i];
    return Math.max(best(p, a, b), best(p, b, a));
}

private int best(int[] p, int first, int second) {    // "first" window lies left of "second"
    int bestFirst = 0, res = 0;
    for (int i = first + second; i < p.length; i++) {
        bestFirst = Math.max(bestFirst, p[i - second] - p[i - second - first]);
        res = Math.max(res, bestFirst + p[i] - p[i - second]);
    }
    return res;
}
```

*Time O(n), space O(n).* Prefix sums give each window's sum in O(1); while sliding the right window, a running max remembers the best left window that ends before it. Both orders are tried.

**91. Ways to Make a Fair Array**  
Count indices whose removal makes the sum of even-indexed and odd-indexed elements equal.

```java
public int waysToMakeFair(int[] nums) {
    int evenRight = 0, oddRight = 0, evenLeft = 0, oddLeft = 0, res = 0;
    for (int i = 0; i < nums.length; i++) { if (i % 2 == 0) evenRight += nums[i]; else oddRight += nums[i]; }
    for (int i = 0; i < nums.length; i++) {
        if (i % 2 == 0) evenRight -= nums[i]; else oddRight -= nums[i];
        if (evenLeft + oddRight == oddLeft + evenRight) res++;   // right side swaps parity
        if (i % 2 == 0) evenLeft += nums[i]; else oddLeft += nums[i];
    }
    return res;
}
```

*Time O(n), space O(1).* Removing index `i` shifts everything to its right by one, swapping their parity. Running left sums and remaining right sums check each index in O(1).

**92. Left and Right Sum Differences**  
For each index, `|leftSum - rightSum|`.

```java
public int[] leftRightDifference(int[] nums) {
    int total = Arrays.stream(nums).sum(), left = 0;
    int[] res = new int[nums.length];
    for (int i = 0; i < nums.length; i++) {
        res[i] = Math.abs(left - (total - left - nums[i]));
        left += nums[i];
    }
    return res;
}
```

*Time O(n), space O(1)* beyond the output.

**93. Count Vowel Strings in Ranges**  
For each query `[l, r]`, count words that start and end with a vowel.

```java
public int[] vowelStrings(String[] words, int[][] queries) {
    int[] p = new int[words.length + 1];
    for (int i = 0; i < words.length; i++) {
        String w = words[i];
        boolean ok = "aeiou".indexOf(w.charAt(0)) >= 0 && "aeiou".indexOf(w.charAt(w.length() - 1)) >= 0;
        p[i + 1] = p[i] + (ok ? 1 : 0);
    }
    int[] res = new int[queries.length];
    for (int q = 0; q < queries.length; q++) res[q] = p[queries[q][1] + 1] - p[queries[q][0]];
    return res;
}
```

*Time O(n + q), space O(n).* Prefix counts turn each query into a subtraction.

**94. Number of Ways to Split Array**  
Count split points where the left part's sum is at least the right part's.

```java
public int waysToSplitArray(int[] nums) {
    long total = 0, left = 0;
    for (int x : nums) total += x;
    int res = 0;
    for (int i = 0; i < nums.length - 1; i++) if ((left += nums[i]) >= total - left) res++;
    return res;
}
```

*Time O(n), space O(1).* `long` because sums of 10⁵ values up to 10⁵ overflow `int`.

**95. Longest Well-Performing Interval**  
Longest interval with more "tiring" days (hours > 8) than non-tiring days.

```java
public int longestWPI(int[] hours) {
    Map<Integer, Integer> first = new HashMap<>();
    int score = 0, best = 0;
    for (int i = 0; i < hours.length; i++) {
        score += hours[i] > 8 ? 1 : -1;
        if (score > 0) best = i + 1;
        else {
            first.putIfAbsent(score, i);
            Integer j = first.get(score - 1);
            if (j != null) best = Math.max(best, i - j);
        }
    }
    return best;
}
```

*Time O(n), space O(n).* With ±1 steps, the earliest prefix smaller than the current one is the first time the score hit `score - 1`, because any lower value was reached only after passing `score - 1`.

**96. Count Triplets That Can Form Two Arrays of Equal XOR**  
Count `(i, j, k)` with `xor(arr[i..j-1]) == xor(arr[j..k])`.

```java
public int countTriplets(int[] arr) {
    Map<Integer, Integer> count = new HashMap<>(Map.of(0, 1)), indexSum = new HashMap<>(Map.of(0, 0));
    int x = 0, res = 0;
    for (int k = 0; k < arr.length; k++) {
        x ^= arr[k];
        int c = count.getOrDefault(x, 0), s = indexSum.getOrDefault(x, 0);
        res += c * k - s;                    // every earlier i with equal prefix gives (k - i) choices of j
        count.put(x, c + 1);
        indexSum.put(x, s + k + 1);
    }
    return res;
}
```

*Time O(n), space O(n).* Equal halves means `xor(arr[i..k]) == 0`, i.e. equal prefix XORs at `i` and `k+1`; any `j` in between works. Summing `(k - i)` over matches is done with a running count and index sum per prefix value.

**97. XOR Queries of a Subarray**  
Answer `xor(arr[l..r])` for many queries.

```java
public int[] xorQueries(int[] arr, int[][] queries) {
    int[] p = new int[arr.length + 1];
    for (int i = 0; i < arr.length; i++) p[i + 1] = p[i] ^ arr[i];
    int[] res = new int[queries.length];
    for (int q = 0; q < queries.length; q++) res[q] = p[queries[q][1] + 1] ^ p[queries[q][0]];
    return res;
}
```

*Time O(n + q), space O(n).* XOR is its own inverse, so prefix XORs work exactly like prefix sums.

**98. Grid Game**  
Two robots cross a 2×n grid (right/down); the first minimises the second's best score.

```java
public long gridGame(int[][] grid) {
    long top = 0, bottom = 0, best = Long.MAX_VALUE;
    for (int v : grid[0]) top += v;
    for (int c = 0; c < grid[0].length; c++) {
        top -= grid[0][c];                         // first robot drops down at column c
        best = Math.min(best, Math.max(top, bottom));
        bottom += grid[1][c];
    }
    return best;
}
```

*Time O(n), space O(1).* After the first robot turns down at column `c`, the second can only collect the top suffix or the bottom prefix; running sums evaluate each turn point in O(1).

**99. Plates Between Candles**  
For each query range, count plates `*` between the outermost candles `|`.

```java
public int[] platesBetweenCandles(String s, int[][] queries) {
    int n = s.length();
    int[] plates = new int[n + 1], left = new int[n], right = new int[n];
    for (int i = 0, last = -1; i < n; i++) {
        plates[i + 1] = plates[i] + (s.charAt(i) == '*' ? 1 : 0);
        if (s.charAt(i) == '|') last = i;
        left[i] = last;                             // nearest candle at or before i
    }
    for (int i = n - 1, next = n; i >= 0; i--) {
        if (s.charAt(i) == '|') next = i;
        right[i] = next;                            // nearest candle at or after i
    }
    int[] res = new int[queries.length];
    for (int q = 0; q < queries.length; q++) {
        int a = right[queries[q][0]], b = left[queries[q][1]];
        res[q] = a < b ? plates[b] - plates[a] : 0;
    }
    return res;
}
```

*Time O(n + q), space O(n).* Precompute the nearest candle on each side and prefix plate counts; every query is then three lookups.

**100. Sum of All Odd Length Subarrays**  
Sum of all odd-length subarrays.

```java
public int sumOddLengthSubarrays(int[] arr) {
    int n = arr.length, sum = 0;
    for (int i = 0; i < n; i++) {
        int total = (i + 1) * (n - i);             // subarrays containing i
        sum += (total + 1) / 2 * arr[i];          // about half of them have odd length
    }
    return sum;
}
```

*Time O(n), space O(1).* Count each element's contribution instead of enumerating subarrays: `(i+1)(n-i)` subarrays contain index `i`, and `ceil(total/2)` of those have odd length.

**101. Minimum Penalty for a Shop**  
Pick the closing hour minimising: open hours without customers + closed hours with customers.

```java
public int bestClosingTime(String customers) {
    int score = 0, best = 0, bestHour = 0;
    for (int i = 0; i < customers.length(); i++) {
        score += customers.charAt(i) == 'Y' ? -1 : 1;      // penalty change if we close after hour i
        if (score < best) { best = score; bestHour = i + 1; }
    }
    return bestHour;
}
```

*Time O(n), space O(1).* Moving the closing time one hour later changes the penalty by −1 for a 'Y' and +1 for an 'N', so the best hour is where this running difference is lowest.

**102. Matrix Block Sum**  
Each cell becomes the sum of all cells within distance `k` (a square block).

```java
public int[][] matrixBlockSum(int[][] mat, int k) {
    int m = mat.length, n = mat[0].length;
    int[][] p = new int[m + 1][n + 1];
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++) p[r + 1][c + 1] = mat[r][c] + p[r][c + 1] + p[r + 1][c] - p[r][c];
    int[][] res = new int[m][n];
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++) {
            int r1 = Math.max(0, r - k), c1 = Math.max(0, c - k);
            int r2 = Math.min(m, r + k + 1), c2 = Math.min(n, c + k + 1);
            res[r][c] = p[r2][c2] - p[r1][c2] - p[r2][c1] + p[r1][c1];
        }
    return res;
}
```

*Time O(m·n), space O(m·n).* A 2D prefix sum makes each block O(1) regardless of `k`.

**103. Number of Wonderful Substrings**  
Count substrings (letters a–j) where at most one letter has an odd count.

```java
public long wonderfulSubstrings(String word) {
    long[] count = new long[1 << 10];
    count[0] = 1;
    int mask = 0;
    long res = 0;
    for (char ch : word.toCharArray()) {
        mask ^= 1 << (ch - 'a');
        res += count[mask];                               // all even
        for (int b = 0; b < 10; b++) res += count[mask ^ (1 << b)];   // exactly one odd
        count[mask]++;
    }
    return res;
}
```

*Time O(10·n), space O(2¹⁰).* The prefix "parity mask" flips a bit per letter; a substring's parities are the XOR of two masks, so we count masks equal to the current one or differing in one bit.

**104. Find the Longest Substring Containing Vowels in Even Counts**  
Longest substring where each vowel appears an even number of times.

```java
public int findTheLongestSubstring(String s) {
    int[] first = new int[32];
    Arrays.fill(first, -2);
    first[0] = -1;
    int mask = 0, best = 0;
    for (int i = 0; i < s.length(); i++) {
        int v = "aeiou".indexOf(s.charAt(i));
        if (v >= 0) mask ^= 1 << v;
        if (first[mask] == -2) first[mask] = i;
        else best = Math.max(best, i - first[mask]);
    }
    return best;
}
```

*Time O(n), space O(1).* Five vowels give 32 parity masks; equal masks at two positions bound an all-even substring, and the first occurrence maximises the length.

**105. Shifting Letters II**  
Apply range shifts `[start, end, direction]` to a string.

```java
public String shiftingLetters(String s, int[][] shifts) {
    int[] diff = new int[s.length() + 1];
    for (int[] sh : shifts) {
        int d = sh[2] == 1 ? 1 : -1;
        diff[sh[0]] += d;
        diff[sh[1] + 1] -= d;
    }
    char[] out = s.toCharArray();
    for (int i = 0, run = 0; i < out.length; i++) {
        run += diff[i];
        out[i] = (char) ('a' + ((out[i] - 'a' + run) % 26 + 26) % 26);
    }
    return new String(out);
}
```

*Time O(n + q), space O(n).* Difference array for the net shift per position; one pass applies it.

**106. Zero Array Transformation I**  
Each query `[l, r]` lets you decrement any subset of indices in range by 1. Can the array reach all zeros?

```java
public boolean isZeroArray(int[] nums, int[][] queries) {
    int[] diff = new int[nums.length + 1];
    for (int[] q : queries) { diff[q[0]]++; diff[q[1] + 1]--; }
    for (int i = 0, cover = 0; i < nums.length; i++)
        if ((cover += diff[i]) < nums[i]) return false;
    return true;
}
```

*Time O(n + q), space O(n).* Each index can be decremented once per query covering it, so it works if coverage ≥ value everywhere; the difference array counts coverage.

**107. Count Submatrices with Top-Left Element and Sum Less Than k**  
Count submatrices that contain the top-left cell and sum to at most `k`.

```java
public int countSubmatrices(int[][] grid, int k) {
    int m = grid.length, n = grid[0].length, res = 0;
    int[][] p = new int[m + 1][n + 1];
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++) {
            p[r + 1][c + 1] = grid[r][c] + p[r][c + 1] + p[r + 1][c] - p[r][c];
            if (p[r + 1][c + 1] <= k) res++;
        }
    return res;
}
```

*Time O(m·n), space O(m·n).* A submatrix anchored at the top-left is exactly one 2D prefix sum.

## Two Pointers

### How the Pattern Works

Two indices move through the data in a coordinated way, so a pair search that would take O(n²) becomes one O(n) sweep. There are three common shapes:

1. **Opposite ends** on sorted data: `l = 0`, `r = n - 1`. If the pair's sum is too small, only moving `l` right can help; if it's too large, only moving `r` left can. Each step discards one candidate for good.
2. **Read/write (fast/slow) pointers** in one array: `read` scans everything, `write` marks where the next kept element goes. Used for in-place filtering.
3. **Two sequences**: one pointer in each, advanced like the merge step of merge sort.

**Signals:** sorted input, "pair/triplet with sum", "in place with O(1) extra space", "palindrome", "merge two sorted", "remove duplicates".

**Why the complexity is what it is:** each pointer only moves forward (or only inward), and each can move at most n times, so the sweep is O(n) total even though it looks like a loop with conditions. Space is O(1) because only the indices are stored. When the input isn't sorted, the O(n log n) sort dominates; k-Sum problems add one outer loop per extra element, giving O(n^(k-1)).

```java
// Template: opposite ends on a sorted array
public boolean hasPairWithSum(int[] sortedAmounts, int target) {
    int l = 0, r = sortedAmounts.length - 1;
    while (l < r) {
        int sum = sortedAmounts[l] + sortedAmounts[r];
        if (sum == target) return true;
        if (sum < target) l++; else r--;
    }
    return false;
}
```

### Problems

**108. Valid Palindrome**  
Is the string a palindrome, considering only letters and digits, ignoring case?

```java
public boolean isPalindrome(String s) {
    int l = 0, r = s.length() - 1;
    while (l < r) {
        char a = s.charAt(l), b = s.charAt(r);
        if (!Character.isLetterOrDigit(a)) l++;
        else if (!Character.isLetterOrDigit(b)) r--;
        else if (Character.toLowerCase(a) != Character.toLowerCase(b)) return false;
        else { l++; r--; }
    }
    return true;
}
```

*Time O(n), space O(1).* Each iteration moves at least one pointer inward; no cleaned copy of the string is built.

**109. Valid Palindrome II**  
Can the string become a palindrome after deleting at most one character?

```java
public boolean validPalindrome(String s) {
    for (int l = 0, r = s.length() - 1; l < r; l++, r--)
        if (s.charAt(l) != s.charAt(r)) return isPal(s, l + 1, r) || isPal(s, l, r - 1);
    return true;
}

private boolean isPal(String s, int l, int r) {
    while (l < r) if (s.charAt(l++) != s.charAt(r--)) return false;
    return true;
}
```

*Time O(n), space O(1).* At the first mismatch, one of the two characters must go; each of the two checks is linear and happens only once.

**110. Two Sum II - Input Array Is Sorted**  
Return 1-based indices of two numbers summing to `target` in a sorted array.

```java
public int[] twoSumSorted(int[] numbers, int target) {
    int l = 0, r = numbers.length - 1;
    while (l < r) {
        int sum = numbers[l] + numbers[r];
        if (sum == target) return new int[]{l + 1, r + 1};
        if (sum < target) l++; else r--;
    }
    return new int[0];
}
```

*Time O(n), space O(1).* If `numbers[l] + numbers[r]` is too small, `numbers[l]` can't pair with anything (r is already the largest), so it's safe to discard; symmetrically for `r`.

**111. 3Sum**  
Return all unique triplets summing to zero.

```java
public List<List<Integer>> threeSum(int[] nums) {
    Arrays.sort(nums);
    List<List<Integer>> res = new ArrayList<>();
    for (int i = 0; i < nums.length - 2 && nums[i] <= 0; i++) {
        if (i > 0 && nums[i] == nums[i - 1]) continue;          // skip duplicate anchors
        int l = i + 1, r = nums.length - 1;
        while (l < r) {
            int sum = nums[i] + nums[l] + nums[r];
            if (sum < 0) l++;
            else if (sum > 0) r--;
            else {
                res.add(List.of(nums[i], nums[l], nums[r]));
                while (l < r && nums[l] == nums[l + 1]) l++;
                while (l < r && nums[r] == nums[r - 1]) r--;
                l++; r--;
            }
        }
    }
    return res;
}
```

*Time O(n²), space O(1)* extra (ignoring the sort's internal space and the output). Sorting is O(n log n); then each anchor runs an O(n) two-pointer sweep. Sorting also makes duplicate-skipping a matter of comparing neighbours.

**112. 3Sum Closest**  
Triplet sum closest to `target`.

```java
public int threeSumClosest(int[] nums, int target) {
    Arrays.sort(nums);
    int best = nums[0] + nums[1] + nums[2];
    for (int i = 0; i < nums.length - 2; i++) {
        int l = i + 1, r = nums.length - 1;
        while (l < r) {
            int sum = nums[i] + nums[l] + nums[r];
            if (Math.abs(sum - target) < Math.abs(best - target)) best = sum;
            if (sum < target) l++; else if (sum > target) r--; else return sum;
        }
    }
    return best;
}
```

*Time O(n²), space O(1).* Same structure as 3Sum; the pointer moves toward the target.

**113. 4Sum**  
All unique quadruplets summing to `target`.

```java
public List<List<Integer>> fourSum(int[] nums, int target) {
    Arrays.sort(nums);
    List<List<Integer>> res = new ArrayList<>();
    int n = nums.length;
    for (int a = 0; a < n - 3; a++) {
        if (a > 0 && nums[a] == nums[a - 1]) continue;
        for (int b = a + 1; b < n - 2; b++) {
            if (b > a + 1 && nums[b] == nums[b - 1]) continue;
            int l = b + 1, r = n - 1;
            while (l < r) {
                long sum = (long) nums[a] + nums[b] + nums[l] + nums[r];
                if (sum < target) l++;
                else if (sum > target) r--;
                else {
                    res.add(List.of(nums[a], nums[b], nums[l], nums[r]));
                    while (l < r && nums[l] == nums[l + 1]) l++;
                    while (l < r && nums[r] == nums[r - 1]) r--;
                    l++; r--;
                }
            }
        }
    }
    return res;
}
```

*Time O(n³), space O(1).* Two fixed loops plus a linear sweep; `long` guards against overflow of four 10⁹ values.

**114. Container With Most Water**  
Two lines that, with the x-axis, hold the most water.

```java
public int maxArea(int[] height) {
    int l = 0, r = height.length - 1, best = 0;
    while (l < r) {
        best = Math.max(best, Math.min(height[l], height[r]) * (r - l));
        if (height[l] < height[r]) l++; else r--;
    }
    return best;
}
```

*Time O(n), space O(1).* The shorter line limits the area. Any container using that shorter line with a closer partner is narrower and no taller, so it can be discarded: moving the shorter pointer never loses the optimum.

**115. Trapping Rain Water**  
Total water trapped between bars after rain.

```java
public int trap(int[] height) {
    int l = 0, r = height.length - 1, leftMax = 0, rightMax = 0, water = 0;
    while (l < r) {
        if (height[l] < height[r]) {
            leftMax = Math.max(leftMax, height[l]);
            water += leftMax - height[l++];
        } else {
            rightMax = Math.max(rightMax, height[r]);
            water += rightMax - height[r--];
        }
    }
    return water;
}
```

*Time O(n), space O(1).* Water above a bar is `min(maxLeft, maxRight) - height`. When `height[l] < height[r]`, the right side has a wall at least as tall as `height[r]`, so the left max is the binding one and the bar at `l` can be settled now.

**116. Remove Duplicates from Sorted Array**  
Remove duplicates in place; return the new length.

```java
public int removeDuplicates(int[] nums) {
    int write = 1;
    for (int read = 1; read < nums.length; read++)
        if (nums[read] != nums[write - 1]) nums[write++] = nums[read];
    return write;
}
```

*Time O(n), space O(1).* The read pointer scans, the write pointer marks the end of the kept prefix.

**117. Remove Duplicates from Sorted Array II**  
Keep each value at most twice.

```java
public int removeDuplicates2(int[] nums) {
    int write = 0;
    for (int x : nums) if (write < 2 || x != nums[write - 2]) nums[write++] = x;
    return write;
}
```

*Time O(n), space O(1).* Comparing with the element two slots back in the kept prefix allows exactly two copies; change 2 to k for "at most k".

**118. Remove Element**  
Remove all occurrences of `val` in place.

```java
public int removeElement(int[] nums, int val) {
    int write = 0;
    for (int x : nums) if (x != val) nums[write++] = x;
    return write;
}
```

*Time O(n), space O(1).*

**119. Move Zeroes**  
Move all zeros to the end, keeping the order of the others.

```java
public void moveZeroes(int[] nums) {
    int write = 0;
    for (int read = 0; read < nums.length; read++)
        if (nums[read] != 0) { int t = nums[write]; nums[write++] = nums[read]; nums[read] = t; }
}
```

*Time O(n), space O(1).* Swapping instead of overwriting leaves the zeros behind the write pointer automatically.

**120. Merge Sorted Array**  
Merge `nums2` into `nums1`, which has room at the end.

```java
public void merge(int[] nums1, int m, int[] nums2, int n) {
    int i = m - 1, j = n - 1, k = m + n - 1;
    while (j >= 0) nums1[k--] = (i >= 0 && nums1[i] > nums2[j]) ? nums1[i--] : nums2[j--];
}
```

*Time O(m + n), space O(1).* Filling from the back means we never overwrite an unread element of `nums1`.

**121. Squares of a Sorted Array**  
Return the squares of a sorted array, sorted.

```java
public int[] sortedSquares(int[] nums) {
    int n = nums.length, l = 0, r = n - 1;
    int[] res = new int[n];
    for (int k = n - 1; k >= 0; k--) {
        if (Math.abs(nums[l]) > Math.abs(nums[r])) res[k] = nums[l] * nums[l++];
        else res[k] = nums[r] * nums[r--];
    }
    return res;
}
```

*Time O(n), space O(n)* for the output. The largest square is always at one of the two ends, so we fill the result from the back.

**122. Sort Colors**  
Sort an array of 0s, 1s and 2s in one pass (Dutch National Flag).

```java
public void sortColors(int[] nums) {
    int low = 0, mid = 0, high = nums.length - 1;
    while (mid <= high) {
        if (nums[mid] == 0) swap(nums, low++, mid++);
        else if (nums[mid] == 1) mid++;
        else swap(nums, mid, high--);           // don't advance mid: the swapped-in value is unchecked
    }
}

private void swap(int[] a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }
```

*Time O(n), space O(1).* Every step either advances `mid` or shrinks `high`, so there are at most n steps. Invariant: `[0, low)` are 0s, `[low, mid)` are 1s, `(high, n)` are 2s.

**123. Reverse String**  
Reverse a char array in place.

```java
public void reverseString(char[] s) {
    for (int l = 0, r = s.length - 1; l < r; l++, r--) { char t = s[l]; s[l] = s[r]; s[r] = t; }
}
```

*Time O(n), space O(1).*

**124. Reverse Vowels of a String**  
Reverse only the vowels.

```java
public String reverseVowels(String s) {
    char[] c = s.toCharArray();
    String vowels = "aeiouAEIOU";
    int l = 0, r = c.length - 1;
    while (l < r) {
        while (l < r && vowels.indexOf(c[l]) < 0) l++;
        while (l < r && vowels.indexOf(c[r]) < 0) r--;
        char t = c[l]; c[l++] = c[r]; c[r--] = t;
    }
    return new String(c);
}
```

*Time O(n), space O(n)* for the char array (Java strings are immutable). The vowel check is against a fixed 10-character string, so O(1).

**125. Reverse Words in a String**  
Reverse the word order, collapsing extra spaces.

```java
public String reverseWords(String s) {
    StringBuilder sb = new StringBuilder();
    int i = s.length() - 1;
    while (i >= 0) {
        while (i >= 0 && s.charAt(i) == ' ') i--;
        if (i < 0) break;
        int end = i;
        while (i >= 0 && s.charAt(i) != ' ') i--;
        if (sb.length() > 0) sb.append(' ');
        sb.append(s, i + 1, end + 1);
    }
    return sb.toString();
}
```

*Time O(n), space O(n).* Scanning from the right finds words in reverse order; each character is visited once.

**126. Reverse Words in a String III**  
Reverse each word's characters, keeping word order.

```java
public String reverseWordsIII(String s) {
    char[] c = s.toCharArray();
    for (int start = 0, i = 0; i <= c.length; i++) {
        if (i == c.length || c[i] == ' ') {
            for (int l = start, r = i - 1; l < r; l++, r--) { char t = c[l]; c[l] = c[r]; c[r] = t; }
            start = i + 1;
        }
    }
    return new String(c);
}
```

*Time O(n), space O(n).* Each character is swapped at most once.

**127. Is Subsequence**  
Is `s` a subsequence of `t`?

```java
public boolean isSubsequence(String s, String t) {
    int i = 0;
    for (int j = 0; j < t.length() && i < s.length(); j++) if (s.charAt(i) == t.charAt(j)) i++;
    return i == s.length();
}
```

*Time O(|t|), space O(1).* Greedily matching the earliest possible character never hurts later matches.

**128. Boats to Save People**  
Boats carry at most two people and `limit` weight; minimum number of boats.

```java
public int numRescueBoats(int[] people, int limit) {
    Arrays.sort(people);
    int boats = 0;
    for (int l = 0, r = people.length - 1; l <= r; r--, boats++)
        if (people[l] + people[r] <= limit) l++;
    return boats;
}
```

*Time O(n log n), space O(1)* extra. The heaviest person always takes a boat; pairing them with the lightest is optimal because if the lightest can't fit, nobody can.

**129. Valid Triangle Number**  
Count triplets that can form a triangle.

```java
public int triangleNumber(int[] nums) {
    Arrays.sort(nums);
    int count = 0;
    for (int k = nums.length - 1; k >= 2; k--) {
        int l = 0, r = k - 1;
        while (l < r) {
            if (nums[l] + nums[r] > nums[k]) { count += r - l; r--; }  // every l..r-1 works with r
            else l++;
        }
    }
    return count;
}
```

*Time O(n²), space O(1).* With `k` as the longest side, if `nums[l] + nums[r] > nums[k]` then every index between `l` and `r` also works with `r`, so they're counted at once.

**130. 3Sum Smaller**  
Count triplets with sum less than `target`.

```java
public int threeSumSmaller(int[] nums, int target) {
    Arrays.sort(nums);
    int count = 0;
    for (int i = 0; i < nums.length - 2; i++) {
        int l = i + 1, r = nums.length - 1;
        while (l < r) {
            if (nums[i] + nums[l] + nums[r] < target) { count += r - l; l++; }
            else r--;
        }
    }
    return count;
}
```

*Time O(n²), space O(1).* When the sum with `r` is small enough, so is every sum with an index between `l` and `r`.

**131. Sort Array By Parity**  
Put all even numbers before odd numbers.

```java
public int[] sortArrayByParity(int[] nums) {
    for (int l = 0, r = nums.length - 1; l < r; ) {
        if (nums[l] % 2 == 0) l++;
        else { int t = nums[l]; nums[l] = nums[r]; nums[r--] = t; }
    }
    return nums;
}
```

*Time O(n), space O(1).* A two-way partition, like one step of quicksort.

**132. Sort Array By Parity II**  
Even values at even indices, odd values at odd indices.

```java
public int[] sortArrayByParityII(int[] nums) {
    for (int even = 0, odd = 1; even < nums.length; even += 2) {
        if (nums[even] % 2 == 1) {
            while (nums[odd] % 2 == 1) odd += 2;
            int t = nums[even]; nums[even] = nums[odd]; nums[odd] = t;
        }
    }
    return nums;
}
```

*Time O(n), space O(1).* Each pointer only moves forward, so the total work is linear.

**133. Backspace String Compare**  
Are two strings equal after applying `#` as backspace?

```java
public boolean backspaceCompare(String s, String t) {
    int i = s.length() - 1, j = t.length() - 1;
    while (i >= 0 || j >= 0) {
        i = nextValid(s, i);
        j = nextValid(t, j);
        if (i < 0 || j < 0) return i < 0 && j < 0;
        if (s.charAt(i--) != t.charAt(j--)) return false;
    }
    return true;
}

private int nextValid(String s, int i) {
    int skip = 0;
    while (i >= 0) {
        if (s.charAt(i) == '#') { skip++; i--; }
        else if (skip > 0) { skip--; i--; }
        else break;
    }
    return i;
}
```

*Time O(m + n), space O(1).* Reading from the end, a `#` tells you how many earlier characters to skip, so no stack is needed.

**134. Long Pressed Name**  
Could `typed` be `name` with some keys held down?

```java
public boolean isLongPressedName(String name, String typed) {
    int i = 0;
    for (int j = 0; j < typed.length(); j++) {
        if (i < name.length() && name.charAt(i) == typed.charAt(j)) i++;
        else if (j == 0 || typed.charAt(j) != typed.charAt(j - 1)) return false;
    }
    return i == name.length();
}
```

*Time O(n), space O(1).* An extra typed character is only allowed if it repeats the previous one.

**135. Bag of Tokens**  
Play tokens face up (spend power, +1 score) or face down (−1 score, gain power); maximise score.

```java
public int bagOfTokensScore(int[] tokens, int power) {
    Arrays.sort(tokens);
    int l = 0, r = tokens.length - 1, score = 0, best = 0;
    while (l <= r) {
        if (power >= tokens[l]) { power -= tokens[l++]; best = Math.max(best, ++score); }
        else if (score > 0) { power += tokens[r--]; score--; }
        else break;
    }
    return best;
}
```

*Time O(n log n), space O(1)* extra. Buy score with the cheapest token, sell score for the most expensive one: that's the best exchange rate in both directions.

**136. Minimum Length of String After Deleting Similar Ends**  
Repeatedly delete equal-character prefix and suffix; return the shortest length.

```java
public int minimumLength(String s) {
    int l = 0, r = s.length() - 1;
    while (l < r && s.charAt(l) == s.charAt(r)) {
        char c = s.charAt(l);
        while (l <= r && s.charAt(l) == c) l++;
        while (l <= r && s.charAt(r) == c) r--;
    }
    return r - l + 1;
}
```

*Time O(n), space O(1).*

**137. Number of Subsequences That Satisfy the Given Sum Condition**  
Count subsequences where min + max ≤ target (mod 1e9+7).

```java
public int numSubseq(int[] nums, int target) {
    final int MOD = 1_000_000_007;
    Arrays.sort(nums);
    int n = nums.length;
    int[] pow = new int[n];
    pow[0] = 1;
    for (int i = 1; i < n; i++) pow[i] = pow[i - 1] * 2 % MOD;
    int res = 0;
    for (int l = 0, r = n - 1; l <= r; ) {
        if (nums[l] + nums[r] <= target) { res = (res + pow[r - l]) % MOD; l++; }
        else r--;
    }
    return res;
}
```

*Time O(n log n), space O(n).* Once min `nums[l]` and max `nums[r]` fit, any subset of the elements between them can join, giving `2^(r-l)` subsequences with `nums[l]` as minimum.

**138. Two Sum Less Than K**  
Maximum pair sum strictly less than `k`.

```java
public int twoSumLessThanK(int[] nums, int k) {
    Arrays.sort(nums);
    int best = -1;
    for (int l = 0, r = nums.length - 1; l < r; ) {
        int sum = nums[l] + nums[r];
        if (sum < k) { best = Math.max(best, sum); l++; } else r--;
    }
    return best;
}
```

*Time O(n log n), space O(1).*

**139. Max Number of K-Sum Pairs**  
Maximum operations removing two numbers that sum to `k`.

```java
public int maxOperations(int[] nums, int k) {
    Arrays.sort(nums);
    int ops = 0;
    for (int l = 0, r = nums.length - 1; l < r; ) {
        int sum = nums[l] + nums[r];
        if (sum == k) { ops++; l++; r--; }
        else if (sum < k) l++;
        else r--;
    }
    return ops;
}
```

*Time O(n log n), space O(1).* A HashMap of counts gives O(n) time with O(n) space; the sorted version trades time for memory.

**140. Merge Strings Alternately**  
Merge two strings by alternating characters.

```java
public String mergeAlternately(String a, String b) {
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < Math.max(a.length(), b.length()); i++) {
        if (i < a.length()) sb.append(a.charAt(i));
        if (i < b.length()) sb.append(b.charAt(i));
    }
    return sb.toString();
}
```

*Time O(m + n), space O(m + n).*

**141. String Compression**  
Compress runs in place ("aabccc" → "a2bc3"); return the new length.

```java
public int compress(char[] chars) {
    int write = 0, read = 0;
    while (read < chars.length) {
        char c = chars[read];
        int start = read;
        while (read < chars.length && chars[read] == c) read++;
        chars[write++] = c;
        if (read - start > 1) for (char d : String.valueOf(read - start).toCharArray()) chars[write++] = d;
    }
    return write;
}
```

*Time O(n), space O(1)* beyond the small digit string. The compressed run is never longer than the run, so `write` never overtakes `read`.

**142. Shortest Distance to a Character**  
For each index, distance to the nearest occurrence of `c`.

```java
public int[] shortestToChar(String s, char c) {
    int n = s.length();
    int[] res = new int[n];
    for (int i = 0, last = -n; i < n; i++) { if (s.charAt(i) == c) last = i; res[i] = i - last; }
    for (int i = n - 1, next = 2 * n; i >= 0; i--) { if (s.charAt(i) == c) next = i; res[i] = Math.min(res[i], next - i); }
    return res;
}
```

*Time O(n), space O(1)* beyond the output. Two sweeps, one from each side, each tracking the nearest `c` seen.

**143. Count Pairs Whose Sum is Less than Target**  
Count pairs `i < j` with `nums[i] + nums[j] < target`.

```java
public int countPairs(List<Integer> nums, int target) {
    List<Integer> a = new ArrayList<>(nums);
    Collections.sort(a);
    int count = 0;
    for (int l = 0, r = a.size() - 1; l < r; ) {
        if (a.get(l) + a.get(r) < target) { count += r - l; l++; } else r--;
    }
    return count;
}
```

*Time O(n log n), space O(n)* for the copy.

**144. Append Characters to String to Make Subsequence**  
Minimum characters to append to `s` so `t` becomes a subsequence.

```java
public int appendCharacters(String s, String t) {
    int j = 0;
    for (int i = 0; i < s.length() && j < t.length(); i++) if (s.charAt(i) == t.charAt(j)) j++;
    return t.length() - j;
}
```

*Time O(|s|), space O(1).* Greedily match the longest prefix of `t`; the rest must be appended.

**145. Duplicate Zeros**  
Duplicate each zero in place, shifting the rest right (overflow is dropped).

```java
public void duplicateZeros(int[] arr) {
    int n = arr.length, zeros = 0;
    for (int x : arr) if (x == 0) zeros++;
    for (int i = n - 1, j = n + zeros - 1; i >= 0; i--, j--) {   // j is the virtual target index
        if (j < n) arr[j] = arr[i];
        if (arr[i] == 0 && --j < n) arr[j] = 0;
    }
}
```

*Time O(n), space O(1).* Counting zeros tells you where each element would land in a longer array; copying from the back never overwrites unread data.

**146. Rearrange Array Elements by Sign**  
Alternate positive and negative numbers (equal counts), keeping relative order.

```java
public int[] rearrangeArray(int[] nums) {
    int[] res = new int[nums.length];
    int pos = 0, neg = 1;
    for (int x : nums) {
        if (x > 0) { res[pos] = x; pos += 2; }
        else { res[neg] = x; neg += 2; }
    }
    return res;
}
```

*Time O(n), space O(n).* Two write pointers, one for even slots and one for odd slots.

**147. Apply Operations to an Array**  
If `nums[i] == nums[i+1]`, double `nums[i]` and zero `nums[i+1]`; then move zeros to the end.

```java
public int[] applyOperations(int[] nums) {
    for (int i = 0; i + 1 < nums.length; i++)
        if (nums[i] == nums[i + 1]) { nums[i] *= 2; nums[i + 1] = 0; }
    int write = 0;
    for (int x : nums) if (x != 0) nums[write++] = x;
    while (write < nums.length) nums[write++] = 0;
    return nums;
}
```

*Time O(n), space O(1).*

**148. Largest Positive Integer That Exists With Its Negative**  
Largest `k` such that `-k` is also present.

```java
public int findMaxK(int[] nums) {
    Arrays.sort(nums);
    for (int l = 0, r = nums.length - 1; l < r; ) {
        if (-nums[l] == nums[r]) return nums[r];
        if (-nums[l] > nums[r]) l++; else r--;
    }
    return -1;
}
```

*Time O(n log n), space O(1).* The candidates meet from the most negative and the most positive.

**149. Minimize Maximum Pair Sum in Array**  
Pair up elements to minimise the largest pair sum.

```java
public int minPairSum(int[] nums) {
    Arrays.sort(nums);
    int best = 0;
    for (int l = 0, r = nums.length - 1; l < r; l++, r--) best = Math.max(best, nums[l] + nums[r]);
    return best;
}
```

*Time O(n log n), space O(1).* Pairing smallest with largest balances the sums; an exchange argument shows any other pairing has a pair at least as large.

**150. Reverse Only Letters**  
Reverse the letters, leaving other characters in place.

```java
public String reverseOnlyLetters(String s) {
    char[] c = s.toCharArray();
    for (int l = 0, r = c.length - 1; l < r; ) {
        if (!Character.isLetter(c[l])) l++;
        else if (!Character.isLetter(c[r])) r--;
        else { char t = c[l]; c[l++] = c[r]; c[r--] = t; }
    }
    return new String(c);
}
```

*Time O(n), space O(n).*

**151. Push Dominoes**  
Given dominoes `L`, `R`, `.`, return the final state.

```java
public String pushDominoes(String dominoes) {
    char[] d = ("L" + dominoes + "R").toCharArray();
    StringBuilder sb = new StringBuilder();
    for (int i = 0, j = 1; j < d.length; j++) {
        if (d[j] == '.') continue;
        int gap = j - i - 1;
        if (i > 0) sb.append(d[i]);
        if (d[i] == d[j]) sb.append(String.valueOf(d[i]).repeat(gap));
        else if (d[i] == 'L' && d[j] == 'R') sb.append(".".repeat(gap));
        else sb.append("R".repeat(gap / 2)).append(gap % 2 == 1 ? "." : "").append("L".repeat(gap / 2));
        i = j;
    }
    return sb.toString();
}
```

*Time O(n), space O(n).* Only the two pushed dominoes around each run of dots decide its fate: same direction fills it, `L…R` leaves it, `R…L` meets in the middle. Sentinels at both ends remove edge cases.

**152. Sentence Similarity III**  
Can one sentence become the other by inserting one sentence (possibly empty) somewhere?

```java
public boolean areSentencesSimilar(String s1, String s2) {
    String[] a = s1.split(" "), b = s2.split(" ");
    if (a.length > b.length) { String[] t = a; a = b; b = t; }
    int l = 0, r = 0;
    while (l < a.length && a[l].equals(b[l])) l++;
    while (r < a.length - l && a[a.length - 1 - r].equals(b[b.length - 1 - r])) r++;
    return l + r == a.length;
}
```

*Time O(n), space O(n).* The shorter sentence must be a common prefix plus a common suffix of the longer one.

**153. Remove Palindromic Subsequences**  
Minimum steps to empty a string of 'a's and 'b's by removing palindromic subsequences.

```java
public int removePalindromeSub(String s) {
    if (s.isEmpty()) return 0;
    for (int l = 0, r = s.length() - 1; l < r; l++, r--) if (s.charAt(l) != s.charAt(r)) return 2;
    return 1;
}
```

*Time O(n), space O(1).* All 'a's form a palindromic subsequence and so do all 'b's, so the answer is never more than 2; it's 1 if the whole string is a palindrome.

## Sliding Window

### How the Pattern Works

A sliding window is a two-pointer technique for contiguous subarrays and substrings. The window `[left, right]` grows by moving `right`, and when it breaks a rule (too many distinct characters, sum too large), it shrinks by moving `left` until the rule holds again. The window's state (a count map, a running sum) is updated incrementally as elements enter and leave, so it's never recomputed from scratch.

- **Fixed size k:** add `a[right]`, remove `a[right - k]`.
- **Variable size, "longest valid":** expand always, shrink while invalid, record the size after shrinking.
- **Variable size, "shortest valid":** expand until valid, then shrink while still valid, recording each size.
- **"Exactly k" counts:** `exactly(k) = atMost(k) - atMost(k - 1)`, because "at most" windows are monotonic and "exactly" windows are not.

**Signals:** "longest/shortest substring or subarray", "contiguous", "at most k distinct", "window of size k", "contains all characters of".

**Why the complexity is what it is:** `right` moves n times and `left` moves at most n times in total (it never goes backwards), so the inner `while` adds O(n) across the whole run, not per step: O(n) time overall. Space is whatever the window state needs: O(1) for a sum, O(alphabet) for a character count, O(k) for a map of at most k distinct values. The pattern needs the rule to be monotonic (shrinking a valid window keeps it valid, or growing an invalid one keeps it invalid). That's why it fails with negative numbers in "sum equals k" problems, where prefix sums take over.

```java
// Template: longest window that satisfies a rule
public int longestStreakWithAtMostKDistinctProducts(int[] productIds, int k) {
    Map<Integer, Integer> inWindow = new HashMap<>();
    int best = 0;
    for (int left = 0, right = 0; right < productIds.length; right++) {
        inWindow.merge(productIds[right], 1, Integer::sum);
        while (inWindow.size() > k) {                       // shrink until valid
            if (inWindow.merge(productIds[left], -1, Integer::sum) == 0) inWindow.remove(productIds[left]);
            left++;
        }
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

### Problems

**154. Longest Substring Without Repeating Characters**  
Length of the longest substring with all distinct characters.

```java
public int lengthOfLongestSubstring(String s) {
    int[] lastSeen = new int[128];                 // index + 1 of last occurrence
    int best = 0;
    for (int left = 0, right = 0; right < s.length(); right++) {
        char c = s.charAt(right);
        left = Math.max(left, lastSeen[c]);         // jump past the previous copy
        lastSeen[c] = right + 1;
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).* Storing the last index lets `left` jump straight past the duplicate instead of stepping, and `Math.max` stops it from moving backwards. The table has 128 entries for ASCII.

**155. Longest Repeating Character Replacement**  
Longest substring you can make of one repeated letter by replacing at most `k` characters.

```java
public int characterReplacement(String s, int k) {
    int[] count = new int[26];
    int maxFreq = 0, best = 0;
    for (int left = 0, right = 0; right < s.length(); right++) {
        maxFreq = Math.max(maxFreq, ++count[s.charAt(right) - 'A']);
        while (right - left + 1 - maxFreq > k) count[s.charAt(left++) - 'A']--;
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).* A window is fixable if `length - mostFrequent ≤ k`. `maxFreq` is never decreased; a stale value can only keep the window at its current size, and the answer only grows when a new, truly higher frequency appears, so the result stays correct.

**156. Permutation in String**  
Does `s2` contain a permutation of `s1`?

```java
public boolean checkInclusion(String s1, String s2) {
    if (s1.length() > s2.length()) return false;
    int[] need = new int[26];
    for (char c : s1.toCharArray()) need[c - 'a']++;
    int missing = s1.length();
    for (int right = 0; right < s2.length(); right++) {
        if (need[s2.charAt(right) - 'a']-- > 0) missing--;
        if (right >= s1.length() && ++need[s2.charAt(right - s1.length()) - 'a'] > 0) missing++;
        if (missing == 0) return true;
    }
    return false;
}
```

*Time O(n), space O(1).* A fixed window of length `|s1|`; `missing` counts characters still needed, updated in O(1) as characters enter and leave.

**157. Minimum Window Substring**  
Smallest substring of `s` that contains all characters of `t` (with multiplicity).

```java
public String minWindow(String s, String t) {
    int[] need = new int[128];
    for (char c : t.toCharArray()) need[c]++;
    int missing = t.length(), bestStart = 0, bestLen = Integer.MAX_VALUE;
    for (int left = 0, right = 0; right < s.length(); right++) {
        if (need[s.charAt(right)]-- > 0) missing--;
        while (missing == 0) {
            if (right - left + 1 < bestLen) { bestLen = right - left + 1; bestStart = left; }
            if (++need[s.charAt(left++)] > 0) missing++;
        }
    }
    return bestLen == Integer.MAX_VALUE ? "" : s.substring(bestStart, bestStart + bestLen);
}
```

*Time O(|s| + |t|), space O(1).* Expand until every character is covered, then shrink while still covered. `need` going negative means "surplus", so the count stays correct as characters leave. Each index enters and leaves once.

**158. Find All Anagrams in a String**  
Start indices of all anagrams of `p` in `s`.

```java
public List<Integer> findAnagrams(String s, String p) {
    List<Integer> res = new ArrayList<>();
    int[] need = new int[26];
    for (char c : p.toCharArray()) need[c - 'a']++;
    int missing = p.length();
    for (int right = 0; right < s.length(); right++) {
        if (need[s.charAt(right) - 'a']-- > 0) missing--;
        if (right >= p.length() && ++need[s.charAt(right - p.length()) - 'a'] > 0) missing++;
        if (missing == 0) res.add(right - p.length() + 1);
    }
    return res;
}
```

*Time O(n), space O(1).* Same fixed window as Permutation in String, recording every match.

**159. Minimum Size Subarray Sum**  
Shortest subarray with sum ≥ `target` (positive values).

```java
public int minSubArrayLen(int target, int[] nums) {
    int sum = 0, best = Integer.MAX_VALUE;
    for (int left = 0, right = 0; right < nums.length; right++) {
        sum += nums[right];
        while (sum >= target) { best = Math.min(best, right - left + 1); sum -= nums[left++]; }
    }
    return best == Integer.MAX_VALUE ? 0 : best;
}
```

*Time O(n), space O(1).* Positive values make the sum monotonic in window size, which is what makes shrinking safe.

**160. Maximum Average Subarray I**  
Max average of a subarray of length `k`.

```java
public double findMaxAverage(int[] nums, int k) {
    int sum = 0;
    for (int i = 0; i < k; i++) sum += nums[i];
    int best = sum;
    for (int i = k; i < nums.length; i++) best = Math.max(best, sum += nums[i] - nums[i - k]);
    return (double) best / k;
}
```

*Time O(n), space O(1).* Each slide adds one element and drops one.

**161. Max Consecutive Ones**  
Longest run of 1s.

```java
public int findMaxConsecutiveOnes(int[] nums) {
    int run = 0, best = 0;
    for (int x : nums) best = Math.max(best, run = x == 1 ? run + 1 : 0);
    return best;
}
```

*Time O(n), space O(1).*

**162. Max Consecutive Ones III**  
Longest run of 1s if you may flip at most `k` zeros.

```java
public int longestOnes(int[] nums, int k) {
    int left = 0, zeros = 0, best = 0;
    for (int right = 0; right < nums.length; right++) {
        if (nums[right] == 0) zeros++;
        while (zeros > k) if (nums[left++] == 0) zeros--;
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).* "At most k zeros in the window" is the rule.

**163. Max Consecutive Ones II**  
Longest run of 1s if you may flip at most one zero.

```java
public int findMaxConsecutiveOnesII(int[] nums) {
    int best = 0, prev = -1, cur = 0;               // prev = ones before the last zero, -1 if none
    for (int x : nums) {
        if (x == 1) cur++;
        else { prev = cur; cur = 0; }
        best = Math.max(best, prev + 1 + cur);
    }
    return best;
}
```

*Time O(n), space O(1).* The best window spans two runs of 1s joined by a single flipped zero. `prev` starts at −1 so that, before any zero is seen, `prev + 1 + cur` is just the current run.

**164. Longest Subarray of 1's After Deleting One Element**  
Delete exactly one element; longest run of 1s left.

```java
public int longestSubarray(int[] nums) {
    int left = 0, zeros = 0, best = 0;
    for (int right = 0; right < nums.length; right++) {
        if (nums[right] == 0) zeros++;
        while (zeros > 1) if (nums[left++] == 0) zeros--;
        best = Math.max(best, right - left);        // minus the deleted element
    }
    return best;
}
```

*Time O(n), space O(1).* Max Consecutive Ones III with k = 1, minus one for the forced deletion.

**165. Fruit Into Baskets**  
Longest subarray with at most two distinct values.

```java
public int totalFruit(int[] fruits) {
    Map<Integer, Integer> basket = new HashMap<>();
    int best = 0;
    for (int left = 0, right = 0; right < fruits.length; right++) {
        basket.merge(fruits[right], 1, Integer::sum);
        while (basket.size() > 2) {
            if (basket.merge(fruits[left], -1, Integer::sum) == 0) basket.remove(fruits[left]);
            left++;
        }
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).* The map never holds more than three keys.

**166. Longest Substring with At Most K Distinct Characters**  
As titled.

```java
public int lengthOfLongestSubstringKDistinct(String s, int k) {
    int[] count = new int[128];
    int distinct = 0, best = 0;
    for (int left = 0, right = 0; right < s.length(); right++) {
        if (count[s.charAt(right)]++ == 0) distinct++;
        while (distinct > k) if (--count[s.charAt(left++)] == 0) distinct--;
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).* An array count with a `distinct` counter avoids map overhead. "At most two distinct" is the same code with k = 2.

**167. Subarrays with K Different Integers**  
Count subarrays with exactly `k` distinct integers.

```java
public int subarraysWithKDistinct(int[] nums, int k) {
    return atMost(nums, k) - atMost(nums, k - 1);
}

private int atMost(int[] nums, int k) {
    int[] count = new int[nums.length + 1];
    int distinct = 0, res = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        if (count[nums[right]]++ == 0) distinct++;
        while (distinct > k) if (--count[nums[left++]] == 0) distinct--;
        res += right - left + 1;                  // every window ending at right
    }
    return res;
}
```

*Time O(n), space O(n).* "Exactly k" isn't monotonic, but "at most k" is, and the subtraction recovers exactly k. Values are bounded by n, so an array works as the counter.

**168. Subarray Product Less Than K**  
Count subarrays whose product is strictly less than `k`.

```java
public int numSubarrayProductLessThanK(int[] nums, int k) {
    if (k <= 1) return 0;
    long prod = 1;
    int res = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        prod *= nums[right];
        while (prod >= k) prod /= nums[left++];
        res += right - left + 1;
    }
    return res;
}
```

*Time O(n), space O(1).* Positive values make the product monotonic; each valid window adds all subarrays that end at `right`.

**169. Maximum Number of Vowels in a Substring of Given Length**  
Max vowels in any window of length `k`.

```java
public int maxVowels(String s, int k) {
    int cur = 0, best = 0;
    for (int i = 0; i < s.length(); i++) {
        if ("aeiou".indexOf(s.charAt(i)) >= 0) cur++;
        if (i >= k && "aeiou".indexOf(s.charAt(i - k)) >= 0) cur--;
        best = Math.max(best, cur);
    }
    return best;
}
```

*Time O(n), space O(1).*

**170. Grumpy Bookstore Owner**  
Use a k-minute "not grumpy" technique once to maximise satisfied customers.

```java
public int maxSatisfied(int[] customers, int[] grumpy, int minutes) {
    int base = 0, extra = 0, bestExtra = 0;
    for (int i = 0; i < customers.length; i++) {
        if (grumpy[i] == 0) base += customers[i];
        else extra += customers[i];
        if (i >= minutes && grumpy[i - minutes] == 1) extra -= customers[i - minutes];
        bestExtra = Math.max(bestExtra, extra);
    }
    return base + bestExtra;
}
```

*Time O(n), space O(1).* Always-satisfied customers are fixed; the technique only changes the grumpy minutes inside one window, which is a fixed-size sliding sum.

**171. Minimum Operations to Reduce X to Zero**  
Remove elements from either end so they sum to `x`; minimum removals.

```java
public int minOperations(int[] nums, int x) {
    int target = -x;
    for (int v : nums) target += v;                 // the middle part must sum to total - x
    if (target < 0) return -1;
    int best = -1, sum = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        sum += nums[right];
        while (sum > target) sum -= nums[left++];
        if (sum == target) best = Math.max(best, right - left + 1);
    }
    return best == -1 ? -1 : nums.length - best;
}
```

*Time O(n), space O(1).* Removing from both ends is the same as keeping the longest middle subarray with sum `total - x`, which is a standard positive-values window.

**172. Number of Substrings Containing All Three Characters**  
Count substrings that contain at least one 'a', 'b' and 'c'.

```java
public int numberOfSubstrings(String s) {
    int[] last = {-1, -1, -1};
    int res = 0;
    for (int i = 0; i < s.length(); i++) {
        last[s.charAt(i) - 'a'] = i;
        res += Math.min(last[0], Math.min(last[1], last[2])) + 1;   // valid starts for this end
    }
    return res;
}
```

*Time O(n), space O(1).* A substring ending at `i` is valid if it starts at or before the earliest of the three last positions, so there are `min + 1` valid starts.

**173. Maximum Points You Can Obtain from Cards**  
Take exactly `k` cards from either end; maximise their sum.

```java
public int maxScore(int[] cardPoints, int k) {
    int n = cardPoints.length, sum = 0;
    for (int i = 0; i < k; i++) sum += cardPoints[i];
    int best = sum;
    for (int i = 1; i <= k; i++) {
        sum += cardPoints[n - i] - cardPoints[k - i];     // swap one left card for one right card
        best = Math.max(best, sum);
    }
    return best;
}
```

*Time O(k), space O(1).* The chosen cards are a prefix plus a suffix of total length k; sliding the split point one card at a time visits all k+1 options.

**174. Get Equal Substrings Within Budget**  
Longest substring where the cost `sum |s[i] - t[i]|` is within `maxCost`.

```java
public int equalSubstring(String s, String t, int maxCost) {
    int cost = 0, best = 0;
    for (int left = 0, right = 0; right < s.length(); right++) {
        cost += Math.abs(s.charAt(right) - t.charAt(right));
        while (cost > maxCost) { cost -= Math.abs(s.charAt(left) - t.charAt(left)); left++; }
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).*

**175. Frequency of the Most Frequent Element**  
With at most `k` increments, maximise the frequency of some value.

```java
public int maxFrequency(int[] nums, int k) {
    Arrays.sort(nums);
    long sum = 0;
    int best = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        sum += nums[right];
        while ((long) nums[right] * (right - left + 1) - sum > k) sum -= nums[left++];
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n log n), space O(1).* After sorting, the cheapest values to raise to `nums[right]` are its immediate neighbours, so the candidate set is a window; the cost of raising them all is `target * size - sum`.

**176. Longest Turbulent Subarray**  
Longest subarray where comparisons alternate between `<` and `>`.

```java
public int maxTurbulenceSize(int[] arr) {
    int best = 1, start = 0;
    for (int i = 1; i < arr.length; i++) {
        int c = Integer.compare(arr[i - 1], arr[i]);
        if (c == 0) start = i;
        else if (i == arr.length - 1 || c * Integer.compare(arr[i], arr[i + 1]) != -1) {
            best = Math.max(best, i - start + 1);
            start = i;
        }
    }
    return best;
}
```

*Time O(n), space O(1).* The window restarts where the alternation breaks; each element is checked once.

**177. Minimum Swaps to Group All 1's Together II**  
In a circular binary array, minimum swaps to group all 1s.

```java
public int minSwaps(int[] nums) {
    int ones = 0, n = nums.length;
    for (int x : nums) ones += x;
    int inWindow = 0, best = 0;
    for (int i = 0; i < n + ones; i++) {
        inWindow += nums[i % n];
        if (i >= ones) inWindow -= nums[(i - ones) % n];
        best = Math.max(best, inWindow);
    }
    return ones - best;
}
```

*Time O(n), space O(1).* The group occupies a window of length `ones`; the swaps needed are the zeros inside it. Indexing modulo n handles the wrap-around.

**178. Substring with Concatenation of All Words**  
Start indices where all words (same length) appear concatenated in any order.

```java
public List<Integer> findSubstring(String s, String[] words) {
    List<Integer> res = new ArrayList<>();
    int w = words[0].length(), total = words.length;
    Map<String, Integer> need = new HashMap<>();
    for (String word : words) need.merge(word, 1, Integer::sum);
    for (int offset = 0; offset < w; offset++) {
        Map<String, Integer> seen = new HashMap<>();
        int count = 0;
        for (int left = offset, right = offset; right + w <= s.length(); right += w) {
            String word = s.substring(right, right + w);
            if (!need.containsKey(word)) { seen.clear(); count = 0; left = right + w; continue; }
            seen.merge(word, 1, Integer::sum);
            count++;
            while (seen.get(word) > need.get(word)) {
                seen.merge(s.substring(left, left + w), -1, Integer::sum);
                left += w;
                count--;
            }
            if (count == total) res.add(left);
        }
    }
    return res;
}
```

*Time O(n·w), space O(m·w)* for m words. Running one word-sized window per offset (0..w−1) means each word-aligned position enters and leaves once; each step builds a substring of length w.

**179. Maximum Erasure Value**  
Max sum of a subarray with all distinct elements.

```java
public int maximumUniqueSubarray(int[] nums) {
    boolean[] inWindow = new boolean[10_001];
    int sum = 0, best = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        while (inWindow[nums[right]]) { inWindow[nums[left]] = false; sum -= nums[left++]; }
        inWindow[nums[right]] = true;
        best = Math.max(best, sum += nums[right]);
    }
    return best;
}
```

*Time O(n), space O(V)* for the value range.

**180. Count Subarrays Where Max Element Appears at Least K Times**  
As titled.

```java
public long countSubarrays(int[] nums, int k) {
    int max = Arrays.stream(nums).max().getAsInt(), count = 0;
    long res = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        if (nums[right] == max) count++;
        while (count >= k) if (nums[left++] == max) count--;
        res += left;                    // starts 0..left-1 all give >= k copies
    }
    return res;
}
```

*Time O(n), space O(1).* After shrinking, every start before `left` produced a valid window ending at `right`.

**181. Length of Longest Subarray With at Most K Frequency**  
Longest subarray where no value appears more than `k` times.

```java
public int maxSubarrayLength(int[] nums, int k) {
    Map<Integer, Integer> freq = new HashMap<>();
    int best = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        int f = freq.merge(nums[right], 1, Integer::sum);
        while (f > k) { if (nums[left] == nums[right]) f--; freq.merge(nums[left++], -1, Integer::sum); }
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(n).* Only the newly added value can break the rule, so we shrink until its count is back to k.

**182. Maximum Sum of Distinct Subarrays With Length K**  
Max sum of a length-k subarray with all distinct elements.

```java
public long maximumSubarraySum(int[] nums, int k) {
    Map<Integer, Integer> count = new HashMap<>();
    long sum = 0, best = 0;
    for (int i = 0; i < nums.length; i++) {
        sum += nums[i];
        count.merge(nums[i], 1, Integer::sum);
        if (i >= k) {
            sum -= nums[i - k];
            if (count.merge(nums[i - k], -1, Integer::sum) == 0) count.remove(nums[i - k]);
        }
        if (i >= k - 1 && count.size() == k) best = Math.max(best, sum);
    }
    return best;
}
```

*Time O(n), space O(k).* A full window is distinct exactly when the map has k keys.

**183. Minimum Recolors to Get K Consecutive Black Blocks**  
Min whites to recolour so there's a run of `k` blacks.

```java
public int minimumRecolors(String blocks, int k) {
    int whites = 0, best = Integer.MAX_VALUE;
    for (int i = 0; i < blocks.length(); i++) {
        if (blocks.charAt(i) == 'W') whites++;
        if (i >= k && blocks.charAt(i - k) == 'W') whites--;
        if (i >= k - 1) best = Math.min(best, whites);
    }
    return best;
}
```

*Time O(n), space O(1).*

**184. Take K of Each Character From Left and Right**  
Minimum minutes (taking from either end) to have at least `k` of each 'a', 'b', 'c'.

```java
public int takeCharacters(String s, int k) {
    int[] count = new int[3];
    for (char c : s.toCharArray()) count[c - 'a']++;
    if (count[0] < k || count[1] < k || count[2] < k) return -1;
    int keep = 0;                                    // longest middle we can leave behind
    for (int left = 0, right = 0; right < s.length(); right++) {
        count[s.charAt(right) - 'a']--;
        while (count[s.charAt(right) - 'a'] < k) count[s.charAt(left++) - 'a']++;
        keep = Math.max(keep, right - left + 1);
    }
    return s.length() - keep;
}
```

*Time O(n), space O(1).* Same "invert to the middle" trick as Reduce X to Zero: the untaken middle must leave at least k of each letter outside it.

**185. Longest Nice Subarray**  
Longest subarray where every pair has bitwise AND 0.

```java
public int longestNiceSubarray(int[] nums) {
    int used = 0, best = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        while ((used & nums[right]) != 0) used ^= nums[left++];
        used |= nums[right];
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).* Pairwise AND zero means no bit is shared, so the window's bits can be kept in one OR mask and removed with XOR.

**186. Count Complete Subarrays in an Array**  
Count subarrays with as many distinct values as the whole array.

```java
public int countCompleteSubarrays(int[] nums) {
    int total = (int) Arrays.stream(nums).distinct().count();
    Map<Integer, Integer> count = new HashMap<>();
    int res = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        count.merge(nums[right], 1, Integer::sum);
        while (count.size() == total) {
            if (count.merge(nums[left], -1, Integer::sum) == 0) count.remove(nums[left]);
            left++;
        }
        res += left;
    }
    return res;
}
```

*Time O(n), space O(n).*

**187. Maximize the Confusion of an Exam**  
Longest run of the same answer after changing at most `k` answers.

```java
public int maxConsecutiveAnswers(String key, int k) {
    return Math.max(longest(key, k, 'T'), longest(key, k, 'F'));
}

private int longest(String key, int k, char flip) {
    int left = 0, flips = 0, best = 0;
    for (int right = 0; right < key.length(); right++) {
        if (key.charAt(right) == flip) flips++;
        while (flips > k) if (key.charAt(left++) == flip) flips--;
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(1).* Max Consecutive Ones III, run once for each target letter.

**188. Defuse the Bomb**  
Replace each element of a circular array with the sum of the next `k` (or previous `|k|`) elements.

```java
public int[] decrypt(int[] code, int k) {
    int n = code.length;
    int[] res = new int[n];
    if (k == 0) return res;
    int start = k > 0 ? 1 : n + k, end = k > 0 ? k : n - 1, sum = 0;
    for (int i = start; i <= end; i++) sum += code[i % n];
    for (int i = 0; i < n; i++) {
        res[i] = sum;
        sum += code[(end + 1 + i) % n] - code[(start + i) % n];
    }
    return res;
}
```

*Time O(n), space O(n).* The window keeps the same relative position as `i` moves, so it slides by one each step.

**189. Find K-Length Substrings With No Repeated Characters**  
Count substrings of length `k` with no repeated characters.

```java
public int numKLenSubstrNoRepeats(String s, int k) {
    int[] count = new int[26];
    int res = 0;
    for (int left = 0, right = 0; right < s.length(); right++) {
        count[s.charAt(right) - 'a']++;
        while (count[s.charAt(right) - 'a'] > 1 || right - left + 1 > k) count[s.charAt(left++) - 'a']--;
        if (right - left + 1 == k) res++;
    }
    return res;
}
```

*Time O(n), space O(1).*

**190. Minimum Difference Between Highest and Lowest of K Scores**  
Pick `k` scores to minimise max − min.

```java
public int minimumDifference(int[] nums, int k) {
    Arrays.sort(nums);
    int best = Integer.MAX_VALUE;
    for (int i = k - 1; i < nums.length; i++) best = Math.min(best, nums[i] - nums[i - k + 1]);
    return best;
}
```

*Time O(n log n), space O(1).* After sorting, the best k scores are consecutive, so a window of size k slides over the sorted array.

**191. Count Subarrays With Score Less Than K**  
Score = sum × length; count subarrays with score < `k`.

```java
public long countSubarraysScore(int[] nums, long k) {
    long sum = 0, res = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        sum += nums[right];
        while (sum * (right - left + 1) >= k) sum -= nums[left++];
        res += right - left + 1;
    }
    return res;
}
```

*Time O(n), space O(1).* Both sum and length grow with the window, so the score is monotonic.

**192. Replace the Substring for Balanced String**  
Shortest substring to replace so each of 'Q','W','E','R' appears n/4 times.

```java
public int balancedString(String s) {
    int n = s.length(), target = n / 4;
    int[] count = new int[128];
    for (char c : s.toCharArray()) count[c]++;
    int best = n;
    for (int left = 0, right = 0; right < n; right++) {
        count[s.charAt(right)]--;
        while (left < n && count['Q'] <= target && count['W'] <= target && count['E'] <= target && count['R'] <= target) {
            best = Math.min(best, right - left + 1);
            count[s.charAt(left++)]++;
        }
    }
    return best;
}
```

*Time O(n), space O(1).* The replaced window can be anything, so it's valid when the characters outside it have no surplus.

**193. K Radius Subarray Averages**  
For each index, average of the window `[i-k, i+k]`, or -1.

```java
public int[] getAverages(int[] nums, int k) {
    int n = nums.length, w = 2 * k + 1;
    int[] res = new int[n];
    Arrays.fill(res, -1);
    long sum = 0;
    for (int i = 0; i < n; i++) {
        sum += nums[i];
        if (i >= w) sum -= nums[i - w];
        if (i >= w - 1) res[i - k] = (int) (sum / w);
    }
    return res;
}
```

*Time O(n), space O(1)* beyond the output.

**194. Number of Sub-arrays of Size K and Average Greater than or Equal to Threshold**  
As titled.

```java
public int numOfSubarrays(int[] arr, int k, int threshold) {
    int sum = 0, res = 0;
    for (int i = 0; i < arr.length; i++) {
        sum += arr[i];
        if (i >= k) sum -= arr[i - k];
        if (i >= k - 1 && sum >= threshold * k) res++;
    }
    return res;
}
```

*Time O(n), space O(1).* Comparing `sum >= threshold * k` avoids floating point.

**195. Count the Number of Good Subarrays**  
Count subarrays with at least `k` pairs of equal elements.

```java
public long countGood(int[] nums, int k) {
    Map<Integer, Integer> count = new HashMap<>();
    long pairs = 0, res = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        pairs += count.getOrDefault(nums[right], 0);
        count.merge(nums[right], 1, Integer::sum);
        while (pairs >= k) {
            pairs -= count.merge(nums[left++], -1, Integer::sum);
        }
        res += left;
    }
    return res;
}
```

*Time O(n), space O(n).* Adding an element creates as many pairs as copies already present; removing one destroys as many as copies remaining.

**196. Maximum Beauty of an Array After Applying Operation**  
Each element can change by at most `k`; maximise the count of equal elements.

```java
public int maximumBeauty(int[] nums, int k) {
    Arrays.sort(nums);
    int best = 0;
    for (int left = 0, right = 0; right < nums.length; right++) {
        while (nums[right] - nums[left] > 2 * k) left++;
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n log n), space O(1).* Elements can meet at a common value iff max − min ≤ 2k; sorted, those elements form a window.

**197. Minimum Number of Flips to Make the Binary String Alternating**  
You may rotate freely (type-1) and flip bits (type-2); minimise flips.

```java
public int minFlips(String s) {
    int n = s.length(), diff0 = 0, diff1 = 0, best = Integer.MAX_VALUE;
    String t = s + s;                                  // every rotation is a window of t
    for (int i = 0; i < 2 * n; i++) {
        char want0 = i % 2 == 0 ? '0' : '1';
        if (t.charAt(i) != want0) diff0++; else diff1++;
        if (i >= n) {
            char old0 = (i - n) % 2 == 0 ? '0' : '1';
            if (t.charAt(i - n) != old0) diff0--; else diff1--;
        }
        if (i >= n - 1) best = Math.min(best, Math.min(diff0, diff1));
    }
    return best;
}
```

*Time O(n), space O(n).* Doubling the string turns rotations into length-n windows. A window's mismatch against "0101…" and against "1010…" are complementary counts, kept up to date in O(1).

**198. Diet Plan Performance**  
Score −1/+1 for every k-day window below `lower` / above `upper`.

```java
public int dietPlanPerformance(int[] calories, int k, int lower, int upper) {
    int sum = 0, points = 0;
    for (int i = 0; i < calories.length; i++) {
        sum += calories[i];
        if (i >= k) sum -= calories[i - k];
        if (i >= k - 1) { if (sum < lower) points--; else if (sum > upper) points++; }
    }
    return points;
}
```

*Time O(n), space O(1).*

**199. Shortest Subarray to be Removed to Make Array Sorted**  
Remove one subarray so the rest is non-decreasing; minimum length removed.

```java
public int findLengthOfShortestSubarray(int[] arr) {
    int n = arr.length, right = n - 1;
    while (right > 0 && arr[right - 1] <= arr[right]) right--;
    if (right == 0) return 0;
    int best = right;                                  // remove the whole prefix before the sorted suffix
    for (int left = 0; left < n && (left == 0 || arr[left - 1] <= arr[left]); left++) {
        while (right < n && arr[right] < arr[left]) right++;
        best = Math.min(best, right - left - 1);
    }
    return best;
}
```

*Time O(n), space O(1).* The kept parts are a sorted prefix and a sorted suffix; for each prefix end, the suffix pointer only moves forward to the first element ≥ it.

## Binary Search

### How the Pattern Works

Binary search halves a search space whenever you can answer "is the answer on the left or the right of `mid`?". It applies far beyond "find x in a sorted array":

1. **Classic:** find a value or its insertion point in sorted data.
2. **Rotated or partially sorted data:** at least one half is sorted, and comparing with its ends tells you which half to keep.
3. **Binary search on the answer:** when the answer is a number in `[lo, hi]` and a check `feasible(x)` is monotonic (if x works, every bigger x works too), search for the smallest feasible x. "Minimum capacity", "minimum speed", "minimise the maximum" problems are almost always this.

The safest template finds the first index where a condition becomes true, on a half-open range `[lo, hi)`:

```java
// Template: first index in [lo, hi) where isEnough(i) is true (hi if none)
public int firstFeasible(int lo, int hi, IntPredicate isEnough) {
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;         // no overflow, unlike (lo + hi) / 2
        if (isEnough.test(mid)) hi = mid;     // mid might be the answer: keep it
        else lo = mid + 1;                    // mid is too small: discard it
    }
    return lo;
}
```

**Signals:** sorted input, "O(log n) required", "minimum/maximum value such that…", "minimise the largest", huge numeric ranges, monotonic yes/no checks.

**Why the complexity is what it is:** each iteration halves the range, so a range of size n is exhausted after about log₂ n iterations: O(log n). For binary search on the answer, each iteration runs the feasibility check, so the total is O(check × log(range)). With a linear check over n items and a value range up to 10⁹, that's about 30 × n operations: O(n log M). The space is O(1) for the iterative form.

### Problems

**200. Binary Search**  
Find `target` in a sorted array, or return -1.

```java
public int search(int[] nums, int target) {
    int lo = 0, hi = nums.length - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) lo = mid + 1; else hi = mid - 1;
    }
    return -1;
}
```

*Time O(log n), space O(1).* Each comparison removes half of the remaining candidates.

**201. Search Insert Position**  
Index of `target`, or where it would be inserted.

```java
public int searchInsert(int[] nums, int target) {
    int lo = 0, hi = nums.length;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (nums[mid] >= target) hi = mid; else lo = mid + 1;
    }
    return lo;
}
```

*Time O(log n), space O(1).* This is "lower bound": the first index with `nums[i] >= target`. `>>> 1` is an unsigned shift, another overflow-safe midpoint.

**202. First Bad Version**  
Versions 1..n; find the first bad one using `isBadVersion`.

```java
public int firstBadVersion(int n) {
    int lo = 1, hi = n;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (isBadVersion(mid)) hi = mid; else lo = mid + 1;
    }
    return lo;
}
```

*Time O(log n) API calls, space O(1).* Badness is monotonic (once bad, always bad), which is the property binary search needs. `(lo + hi) / 2` would overflow for n near `Integer.MAX_VALUE`.

**203. Guess Number Higher or Lower**  
Find the picked number using `guess(x)` (-1 lower, 1 higher, 0 correct).

```java
public int guessNumber(int n) {
    int lo = 1, hi = n;
    while (true) {
        int mid = lo + (hi - lo) / 2, g = guess(mid);
        if (g == 0) return mid;
        if (g < 0) hi = mid - 1; else lo = mid + 1;
    }
}
```

*Time O(log n), space O(1).*

**204. Sqrt(x)**  
Integer square root (floor).

```java
public int mySqrt(int x) {
    long lo = 0, hi = x;
    while (lo < hi) {
        long mid = (lo + hi + 1) / 2;              // round up so lo = mid makes progress
        if (mid * mid <= x) lo = mid; else hi = mid - 1;
    }
    return (int) lo;
}
```

*Time O(log x), space O(1).* This is "last index where condition holds", so the midpoint rounds up to avoid an infinite loop when `hi = lo + 1`. `long` keeps `mid * mid` from overflowing.

**205. Valid Perfect Square**  
Is `num` a perfect square?

```java
public boolean isPerfectSquare(int num) {
    long lo = 1, hi = num;
    while (lo <= hi) {
        long mid = (lo + hi) / 2, sq = mid * mid;
        if (sq == num) return true;
        if (sq < num) lo = mid + 1; else hi = mid - 1;
    }
    return false;
}
```

*Time O(log n), space O(1).*

**206. Find First and Last Position of Element in Sorted Array**  
Range `[first, last]` of `target`, or `[-1, -1]`.

```java
public int[] searchRange(int[] nums, int target) {
    int first = lowerBound(nums, target);
    if (first == nums.length || nums[first] != target) return new int[]{-1, -1};
    return new int[]{first, lowerBound(nums, target + 1) - 1};
}

private int lowerBound(int[] a, int x) {
    int lo = 0, hi = a.length;
    while (lo < hi) { int mid = (lo + hi) >>> 1; if (a[mid] >= x) hi = mid; else lo = mid + 1; }
    return lo;
}
```

*Time O(log n), space O(1).* The last position of `target` is just before the first position of anything larger. (For `target == Integer.MAX_VALUE`, `target + 1` overflows; use a separate upper-bound search there.)

**207. Search in Rotated Sorted Array**  
Find `target` in a rotated sorted array of distinct values.

```java
public int searchRotated(int[] nums, int target) {
    int lo = 0, hi = nums.length - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >>> 1;
        if (nums[mid] == target) return mid;
        if (nums[lo] <= nums[mid]) {                      // left half is sorted
            if (nums[lo] <= target && target < nums[mid]) hi = mid - 1; else lo = mid + 1;
        } else {                                          // right half is sorted
            if (nums[mid] < target && target <= nums[hi]) lo = mid + 1; else hi = mid - 1;
        }
    }
    return -1;
}
```

*Time O(log n), space O(1).* One side of `mid` is always sorted; checking whether the target lies within that sorted side's range decides which half to drop.

**208. Search in Rotated Sorted Array II**  
Same, with duplicates; return whether `target` exists.

```java
public boolean searchRotatedDup(int[] nums, int target) {
    int lo = 0, hi = nums.length - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >>> 1;
        if (nums[mid] == target) return true;
        if (nums[lo] == nums[mid] && nums[mid] == nums[hi]) { lo++; hi--; }
        else if (nums[lo] <= nums[mid]) {
            if (nums[lo] <= target && target < nums[mid]) hi = mid - 1; else lo = mid + 1;
        } else {
            if (nums[mid] < target && target <= nums[hi]) lo = mid + 1; else hi = mid - 1;
        }
    }
    return false;
}
```

*Time O(log n) average, O(n) worst case; space O(1).* When the ends and middle are equal you can't tell which half is sorted, so you shrink by one; an array like `[1,1,1,…,2,1]` forces that n times.

**209. Find Minimum in Rotated Sorted Array**  
Minimum of a rotated sorted array (distinct values).

```java
public int findMin(int[] nums) {
    int lo = 0, hi = nums.length - 1;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (nums[mid] > nums[hi]) lo = mid + 1;          // minimum is right of mid
        else hi = mid;
    }
    return nums[lo];
}
```

*Time O(log n), space O(1).* Comparing with the right end tells you whether `mid` is in the rotated (larger) part.

**210. Find Minimum in Rotated Sorted Array II**  
Same with duplicates.

```java
public int findMinDup(int[] nums) {
    int lo = 0, hi = nums.length - 1;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (nums[mid] > nums[hi]) lo = mid + 1;
        else if (nums[mid] < nums[hi]) hi = mid;
        else hi--;                                       // can't decide; nums[hi] has a copy at mid
    }
    return nums[lo];
}
```

*Time O(log n) average, O(n) worst; space O(1).* Dropping `hi` is safe on a tie because `nums[mid]` still holds the same value.

**211. Search a 2D Matrix**  
Rows sorted, and each row starts after the previous row ends. Find `target`.

```java
public boolean searchMatrix(int[][] matrix, int target) {
    int m = matrix.length, n = matrix[0].length, lo = 0, hi = m * n - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >>> 1, v = matrix[mid / n][mid % n];
        if (v == target) return true;
        if (v < target) lo = mid + 1; else hi = mid - 1;
    }
    return false;
}
```

*Time O(log(m·n)), space O(1).* The matrix is one sorted array of length m·n laid out row by row; index arithmetic maps back to a cell.

**212. Search a 2D Matrix II**  
Rows and columns each sorted. Find `target`.

```java
public boolean searchMatrixII(int[][] matrix, int target) {
    int r = 0, c = matrix[0].length - 1;
    while (r < matrix.length && c >= 0) {
        if (matrix[r][c] == target) return true;
        if (matrix[r][c] > target) c--; else r++;
    }
    return false;
}
```

*Time O(m + n), space O(1).* Starting at the top-right corner, a larger value rules out its whole column and a smaller one its whole row, so each step eliminates a row or column (a "staircase" search).

**213. Find Peak Element**  
Return any index whose value is greater than its neighbours.

```java
public int findPeakElement(int[] nums) {
    int lo = 0, hi = nums.length - 1;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (nums[mid] < nums[mid + 1]) lo = mid + 1;    // uphill to the right: a peak exists there
        else hi = mid;
    }
    return lo;
}
```

*Time O(log n), space O(1).* If the slope rises to the right, walking right must hit a peak before the array ends (the edge counts as −∞), so the right half always contains one.

**214. Peak Index in a Mountain Array**  
Index of the top of a strictly increasing-then-decreasing array.

```java
public int peakIndexInMountainArray(int[] arr) {
    int lo = 0, hi = arr.length - 1;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (arr[mid] < arr[mid + 1]) lo = mid + 1; else hi = mid;
    }
    return lo;
}
```

*Time O(log n), space O(1).* The same slope test; a mountain has exactly one peak.

**215. Find in Mountain Array**  
Minimum index of `target` in a mountain array, using few `get` calls.

```java
public int findInMountainArray(int target, MountainArray arr) {
    int n = arr.length(), lo = 0, hi = n - 1;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (arr.get(mid) < arr.get(mid + 1)) lo = mid + 1; else hi = mid;
    }
    int peak = lo;
    int left = search(arr, target, 0, peak, true);
    return left != -1 ? left : search(arr, target, peak + 1, n - 1, false);
}

private int search(MountainArray arr, int target, int lo, int hi, boolean ascending) {
    while (lo <= hi) {
        int mid = (lo + hi) >>> 1, v = arr.get(mid);
        if (v == target) return mid;
        if ((v < target) == ascending) lo = mid + 1; else hi = mid - 1;
    }
    return -1;
}
```

*Time O(log n), space O(1).* Three binary searches: the peak, then the ascending side (checked first for the minimum index), then the descending side.

**216. Koko Eating Bananas**  
Minimum eating speed to finish all piles within `h` hours.

```java
public int minEatingSpeed(int[] piles, int h) {
    int lo = 1, hi = Arrays.stream(piles).max().getAsInt();
    while (lo < hi) {
        int speed = (lo + hi) >>> 1;
        long hours = 0;
        for (int p : piles) hours += (p + speed - 1) / speed;   // ceil(p / speed)
        if (hours <= h) hi = speed; else lo = speed + 1;
    }
    return lo;
}
```

*Time O(n log M), space O(1)* for M the largest pile. A faster speed never takes more hours, so feasibility is monotonic; each check is one pass over the piles.

**217. Capacity To Ship Packages Within D Days**  
Minimum ship capacity to ship packages in order within `days`.

```java
public int shipWithinDays(int[] weights, int days) {
    int lo = 0, hi = 0;
    for (int w : weights) { lo = Math.max(lo, w); hi += w; }
    while (lo < hi) {
        int cap = (lo + hi) >>> 1, need = 1, load = 0;
        for (int w : weights) {
            if (load + w > cap) { need++; load = 0; }
            load += w;
        }
        if (need <= days) hi = cap; else lo = cap + 1;
    }
    return lo;
}
```

*Time O(n log S), space O(1)* for S the total weight. The answer is between the heaviest package and the total; the greedy check (fill each day as much as possible) is optimal for a fixed capacity.

**218. Split Array Largest Sum**  
Split into `k` subarrays minimising the largest subarray sum.

```java
public int splitArray(int[] nums, int k) {
    long lo = 0, hi = 0;
    for (int x : nums) { lo = Math.max(lo, x); hi += x; }
    while (lo < hi) {
        long cap = (lo + hi) / 2, sum = 0;
        int parts = 1;
        for (int x : nums) {
            if (sum + x > cap) { parts++; sum = 0; }
            sum += x;
        }
        if (parts <= k) hi = cap; else lo = cap + 1;
    }
    return (int) lo;
}
```

*Time O(n log S), space O(1).* Identical to shipping packages: "minimise the maximum" plus a greedy check. A DP solution exists but costs O(k·n²).

**219. Minimum Number of Days to Make m Bouquets**  
Each bouquet needs `k` adjacent bloomed flowers; earliest day to make `m` bouquets.

```java
public int minDays(int[] bloomDay, int m, int k) {
    if ((long) m * k > bloomDay.length) return -1;
    int lo = 1, hi = Arrays.stream(bloomDay).max().getAsInt();
    while (lo < hi) {
        int day = (lo + hi) >>> 1, bouquets = 0, run = 0;
        for (int b : bloomDay) {
            run = b <= day ? run + 1 : 0;
            if (run == k) { bouquets++; run = 0; }
        }
        if (bouquets >= m) hi = day; else lo = day + 1;
    }
    return lo;
}
```

*Time O(n log D), space O(1).* Waiting longer only blooms more flowers, so the check is monotonic in the day.

**220. Find the Smallest Divisor Given a Threshold**  
Smallest divisor so the sum of `ceil(x / d)` is ≤ threshold.

```java
public int smallestDivisor(int[] nums, int threshold) {
    int lo = 1, hi = Arrays.stream(nums).max().getAsInt();
    while (lo < hi) {
        int d = (lo + hi) >>> 1;
        long sum = 0;
        for (int x : nums) sum += (x + d - 1) / d;
        if (sum <= threshold) hi = d; else lo = d + 1;
    }
    return lo;
}
```

*Time O(n log M), space O(1).*

**221. Magnetic Force Between Two Balls**  
Place `m` balls in baskets to maximise the minimum distance between any two.

```java
public int maxDistance(int[] position, int m) {
    Arrays.sort(position);
    int lo = 1, hi = position[position.length - 1] - position[0];
    while (lo < hi) {
        int gap = (lo + hi + 1) >>> 1, placed = 1, last = position[0];
        for (int p : position) if (p - last >= gap) { placed++; last = p; }
        if (placed >= m) lo = gap; else hi = gap - 1;
    }
    return lo;
}
```

*Time O(n log n + n log R), space O(1).* "Maximise the minimum": the largest gap that still fits m balls, checked greedily (place each ball as early as possible). The midpoint rounds up because we search for the last feasible value.

**222. Median of Two Sorted Arrays**  
Median of two sorted arrays in O(log(min(m, n))).

```java
public double findMedianSortedArrays(int[] a, int[] b) {
    if (a.length > b.length) return findMedianSortedArrays(b, a);
    int m = a.length, n = b.length, half = (m + n + 1) / 2, lo = 0, hi = m;
    while (lo <= hi) {
        int i = (lo + hi) >>> 1, j = half - i;          // take i from a, j from b
        int aLeft = i == 0 ? Integer.MIN_VALUE : a[i - 1], aRight = i == m ? Integer.MAX_VALUE : a[i];
        int bLeft = j == 0 ? Integer.MIN_VALUE : b[j - 1], bRight = j == n ? Integer.MAX_VALUE : b[j];
        if (aLeft <= bRight && bLeft <= aRight) {
            int leftMax = Math.max(aLeft, bLeft);
            if ((m + n) % 2 == 1) return leftMax;
            return (leftMax + (double) Math.min(aRight, bRight)) / 2;
        }
        if (aLeft > bRight) hi = i - 1; else lo = i + 1;
    }
    throw new IllegalArgumentException("inputs not sorted");
}
```

*Time O(log min(m, n)), space O(1).* We binary search how many elements the left half takes from the smaller array; the rest come from the other array. A partition is correct when every left element is ≤ every right element, and the cross comparisons tell us which way to move.

**223. Time Based Key-Value Store**  
`set(key, value, timestamp)` and `get(key, timestamp)` returning the latest value at or before the timestamp.

```java
class TimeMap {
    private final Map<String, List<Integer>> times = new HashMap<>();
    private final Map<String, List<String>> values = new HashMap<>();

    public void set(String key, String value, int timestamp) {     // timestamps arrive increasing
        times.computeIfAbsent(key, k -> new ArrayList<>()).add(timestamp);
        values.computeIfAbsent(key, k -> new ArrayList<>()).add(value);
    }

    public String get(String key, int timestamp) {
        List<Integer> t = times.get(key);
        if (t == null) return "";
        int lo = 0, hi = t.size();                     // first time > timestamp
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (t.get(mid) > timestamp) hi = mid; else lo = mid + 1; }
        return lo == 0 ? "" : values.get(key).get(lo - 1);
    }
}
```

*`set` O(1), `get` O(log n), space O(n).* Timestamps are appended in increasing order, so each key's list is already sorted and needs no tree. A `TreeMap.floorEntry` version is also O(log n).

**224. Find K Closest Elements**  
The `k` elements closest to `x` in a sorted array, in sorted order.

```java
public List<Integer> findClosestElements(int[] arr, int k, int x) {
    int lo = 0, hi = arr.length - k;                    // window start
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (x - arr[mid] > arr[mid + k] - x) lo = mid + 1;   // the window should move right
        else hi = mid;
    }
    List<Integer> res = new ArrayList<>();
    for (int i = lo; i < lo + k; i++) res.add(arr[i]);
    return res;
}
```

*Time O(log(n − k) + k), space O(1)* beyond the output. Binary search on the window's start: compare the element leaving on the left with the one entering on the right.

**225. Single Element in a Sorted Array**  
Every element appears twice except one; find it in O(log n).

```java
public int singleNonDuplicate(int[] nums) {
    int lo = 0, hi = nums.length - 1;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (mid % 2 == 1) mid--;                        // look at the start of a pair
        if (nums[mid] == nums[mid + 1]) lo = mid + 2; else hi = mid;
    }
    return nums[lo];
}
```

*Time O(log n), space O(1).* Before the single element, pairs start at even indices; after it, they start at odd ones. Checking an even index tells you which side you're on.

**226. Kth Smallest Element in a Sorted Matrix**  
k-th smallest value in an n×n matrix with sorted rows and columns.

```java
public int kthSmallest(int[][] matrix, int k) {
    int n = matrix.length, lo = matrix[0][0], hi = matrix[n - 1][n - 1];
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2, count = 0;
        for (int r = n - 1, c = 0; r >= 0 && c < n; ) {   // staircase count of values <= mid
            if (matrix[r][c] <= mid) { count += r + 1; c++; } else r--;
        }
        if (count >= k) hi = mid; else lo = mid + 1;
    }
    return lo;
}
```

*Time O(n log R), space O(1)* for value range R. Binary search on the value; counting values ≤ mid takes one O(n) staircase walk. The result is always a real matrix value because it's the smallest value with count ≥ k.

**227. Find K-th Smallest Pair Distance**  
k-th smallest `|a[i] - a[j]|` over all pairs.

```java
public int smallestDistancePair(int[] nums, int k) {
    Arrays.sort(nums);
    int lo = 0, hi = nums[nums.length - 1] - nums[0];
    while (lo < hi) {
        int mid = (lo + hi) >>> 1, count = 0;
        for (int left = 0, right = 0; right < nums.length; right++) {
            while (nums[right] - nums[left] > mid) left++;
            count += right - left;                        // pairs ending at right with distance <= mid
        }
        if (count >= k) hi = mid; else lo = mid + 1;
    }
    return lo;
}
```

*Time O(n log n + n log R), space O(1).* Binary search on the distance, counting pairs within it by a sliding window.

**228. Kth Smallest Number in Multiplication Table**  
k-th smallest number in an m×n multiplication table.

```java
public int findKthNumber(int m, int n, int k) {
    int lo = 1, hi = m * n;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1, count = 0;
        for (int row = 1; row <= m; row++) count += Math.min(mid / row, n);
        if (count >= k) hi = mid; else lo = mid + 1;
    }
    return lo;
}
```

*Time O(m log(m·n)), space O(1).* Row `i` contains `i, 2i, …, ni`, so it has `min(mid / i, n)` values ≤ mid.

**229. Minimized Maximum of Products Distributed to Any Store**  
Distribute product quantities to `n` stores (one product type per store) minimising the max per store.

```java
public int minimizedMaximum(int n, int[] quantities) {
    int lo = 1, hi = Arrays.stream(quantities).max().getAsInt();
    while (lo < hi) {
        int cap = (lo + hi) >>> 1;
        long stores = 0;
        for (int q : quantities) stores += (q + cap - 1) / cap;
        if (stores <= n) hi = cap; else lo = cap + 1;
    }
    return lo;
}
```

*Time O(q log M), space O(1).*

**230. Minimum Time to Complete Trips**  
Each bus takes `time[i]` per trip; minimum time for `totalTrips` trips in total.

```java
public long minimumTime(int[] time, int totalTrips) {
    long lo = 1, hi = (long) Arrays.stream(time).min().getAsInt() * totalTrips;
    while (lo < hi) {
        long t = lo + (hi - lo) / 2, trips = 0;
        for (int x : time) trips += t / x;
        if (trips >= totalTrips) hi = t; else lo = t + 1;
    }
    return lo;
}
```

*Time O(n log(min·T)), space O(1).* The fastest bus alone gives an upper bound.

**231. Maximum Candies Allocated to K Children**  
Split piles (not merge) so `k` children each get the same amount; maximise it.

```java
public int maximumCandies(int[] candies, long k) {
    int lo = 0, hi = Arrays.stream(candies).max().getAsInt();
    while (lo < hi) {
        int each = (lo + hi + 1) >>> 1;
        long children = 0;
        for (int c : candies) children += c / each;
        if (children >= k) lo = each; else hi = each - 1;
    }
    return lo;
}
```

*Time O(n log M), space O(1).* Maximising, so the midpoint rounds up.

**232. Arranging Coins**  
Number of complete staircase rows you can build with `n` coins.

```java
public int arrangeCoins(int n) {
    long lo = 0, hi = n;
    while (lo < hi) {
        long k = (lo + hi + 1) / 2;
        if (k * (k + 1) / 2 <= n) lo = k; else hi = k - 1;
    }
    return (int) lo;
}
```

*Time O(log n), space O(1).* k complete rows need `k(k+1)/2` coins.

**233. Find Right Interval**  
For each interval, the index of the interval with the smallest start ≥ its end.

```java
public int[] findRightInterval(int[][] intervals) {
    int n = intervals.length;
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, Comparator.comparingInt(i -> intervals[i][0]));
    int[] res = new int[n];
    for (int i = 0; i < n; i++) {
        int lo = 0, hi = n;
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (intervals[order[mid]][0] >= intervals[i][1]) hi = mid; else lo = mid + 1; }
        res[i] = lo == n ? -1 : order[lo];
    }
    return res;
}
```

*Time O(n log n), space O(n).* Sort the starts once, keeping original indices, then binary search each end.

**234. Successful Pairs of Spells and Potions**  
For each spell, count potions with `spell * potion >= success`.

```java
public int[] successfulPairs(int[] spells, int[] potions, long success) {
    Arrays.sort(potions);
    int[] res = new int[spells.length];
    for (int i = 0; i < spells.length; i++) {
        int lo = 0, hi = potions.length;
        while (lo < hi) { int mid = (lo + hi) >>> 1; if ((long) potions[mid] * spells[i] >= success) hi = mid; else lo = mid + 1; }
        res[i] = potions.length - lo;
    }
    return res;
}
```

*Time O((n + m) log m), space O(1)* beyond the output.

**235. Heaters**  
Minimum radius so every house is covered by a heater.

```java
public int findRadius(int[] houses, int[] heaters) {
    Arrays.sort(heaters);
    int radius = 0;
    for (int h : houses) {
        int i = Arrays.binarySearch(heaters, h);
        if (i < 0) i = -i - 1;                              // insertion point
        int dist = Integer.MAX_VALUE;
        if (i < heaters.length) dist = heaters[i] - h;
        if (i > 0) dist = Math.min(dist, h - heaters[i - 1]);
        radius = Math.max(radius, dist);
    }
    return radius;
}
```

*Time O((n + m) log m), space O(1).* Each house only needs its nearest heater on either side. `Arrays.binarySearch` returns `-(insertionPoint) - 1` when the key is absent.

**236. H-Index II**  
h-index from citations sorted ascending, in O(log n).

```java
public int hIndex(int[] citations) {
    int n = citations.length, lo = 0, hi = n;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (citations[mid] >= n - mid) hi = mid; else lo = mid + 1;
    }
    return n - lo;
}
```

*Time O(log n), space O(1).* The first index where the paper has at least as many citations as papers from there to the end gives h = n − index.

**237. Search in a Sorted Array of Unknown Size**  
Find `target` via an `ArrayReader` that returns `Integer.MAX_VALUE` out of bounds.

```java
public int search(ArrayReader reader, int target) {
    int lo = 0, hi = 1;
    while (reader.get(hi) < target) { lo = hi; hi <<= 1; }  // exponential search for a bound
    while (lo <= hi) {
        int mid = (lo + hi) >>> 1, v = reader.get(mid);
        if (v == target) return mid;
        if (v < target) lo = mid + 1; else hi = mid - 1;
    }
    return -1;
}
```

*Time O(log p), space O(1)* where p is the target's position. Doubling finds a bound in log p steps, then the usual search runs on a range of size p.

**238. Kth Missing Positive Number**  
k-th positive integer missing from a sorted array.

```java
public int findKthPositive(int[] arr, int k) {
    int lo = 0, hi = arr.length;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1;
        if (arr[mid] - (mid + 1) >= k) hi = mid; else lo = mid + 1;   // missing count before arr[mid]
    }
    return lo + k;
}
```

*Time O(log n), space O(1).* `arr[i] - (i + 1)` numbers are missing before `arr[i]`, and that count is non-decreasing, so we search for the first index with at least k missing. The answer is `k + lo` because `lo` array values precede it.

**239. Missing Element in Sorted Array**  
k-th missing number after `nums[0]` in a sorted array of distinct values.

```java
public int missingElement(int[] nums, int k) {
    int lo = 0, hi = nums.length - 1;
    while (lo < hi) {
        int mid = (lo + hi + 1) >>> 1;
        if (nums[mid] - nums[0] - mid < k) lo = mid; else hi = mid - 1;
    }
    return nums[0] + lo + k;
}
```

*Time O(log n), space O(1).* Find the last index with fewer than k missing numbers before it; the answer is k numbers past it, adjusted for the array values passed.

**240. Count Negative Numbers in a Sorted Matrix**  
Rows and columns sorted descending; count negatives.

```java
public int countNegatives(int[][] grid) {
    int m = grid.length, n = grid[0].length, count = 0;
    for (int r = m - 1, c = 0; r >= 0 && c < n; ) {
        if (grid[r][c] < 0) { count += n - c; r--; } else c++;
    }
    return count;
}
```

*Time O(m + n), space O(1).* Staircase walk from the bottom-left: each step drops a row or a column.

**241. Minimum Speed to Arrive on Time**  
Trains run at integer speed and depart on whole hours; minimum speed to arrive within `hour`.

```java
public int minSpeedOnTime(int[] dist, double hour) {
    int lo = 1, hi = 10_000_000;
    if (hour <= dist.length - 1) return -1;
    while (lo < hi) {
        int speed = (lo + hi) >>> 1;
        double t = 0;
        for (int i = 0; i < dist.length - 1; i++) t += (dist[i] + speed - 1) / speed;   // wait for the next hour
        t += (double) dist[dist.length - 1] / speed;
        if (t <= hour) hi = speed; else lo = speed + 1;
    }
    return lo;
}
```

*Time O(n log S), space O(1).* Every leg but the last is rounded up to a whole hour; the bound 10⁷ comes from the problem's constraints.

**242. Maximum Value at a Given Index in a Bounded Array**  
Array of `n` positive ints, neighbours differ by ≤ 1, sum ≤ `maxSum`; maximise `nums[index]`.

```java
public int maxValue(int n, int index, int maxSum) {
    int lo = 1, hi = maxSum;
    while (lo < hi) {
        int peak = (lo + hi + 1) >>> 1;
        if (sideSum(peak, index) + sideSum(peak, n - index - 1) + peak <= maxSum) lo = peak; else hi = peak - 1;
    }
    return lo;
}

private long sideSum(long peak, long len) {      // peak-1, peak-2, ... down to 1, then 1s
    if (len == 0) return 0;
    if (peak - 1 >= len) return (peak - 1 + peak - len) * len / 2;
    return (peak - 1) * peak / 2 + (len - (peak - 1));
}
```

*Time O(log maxSum), space O(1).* The cheapest array for a given peak descends by one on both sides down to 1; its sum is an arithmetic series computed in O(1).

**243. Nth Magical Number**  
n-th positive integer divisible by `a` or `b`, mod 1e9+7.

```java
public int nthMagicalNumber(int n, int a, int b) {
    long lcm = (long) a / gcd(a, b) * b, lo = 1, hi = (long) n * Math.min(a, b);
    while (lo < hi) {
        long mid = lo + (hi - lo) / 2;
        if (mid / a + mid / b - mid / lcm >= n) hi = mid; else lo = mid + 1;
    }
    return (int) (lo % 1_000_000_007);
}

private int gcd(int x, int y) { return y == 0 ? x : gcd(y, x % y); }
```

*Time O(log(n·min(a, b))), space O(1).* Inclusion-exclusion counts multiples of a or b up to mid in O(1).

**244. Ugly Number III**  
n-th positive integer divisible by `a`, `b` or `c`.

```java
public int nthUglyNumber(int n, int a, int b, int c) {
    long ab = lcm(a, b), ac = lcm(a, c), bc = lcm(b, c), abc = lcm(ab, c);
    long lo = 1, hi = 2_000_000_000L;
    while (lo < hi) {
        long m = lo + (hi - lo) / 2;
        long count = m / a + m / b + m / c - m / ab - m / ac - m / bc + m / abc;
        if (count >= n) hi = m; else lo = m + 1;
    }
    return (int) lo;
}

private long lcm(long x, long y) { return x / gcd(x, y) * y; }
private long gcd(long x, long y) { return y == 0 ? x : gcd(y, x % y); }
```

*Time O(log R), space O(1).* Three-set inclusion-exclusion; the problem guarantees the answer is at most 2·10⁹.

**245. Minimize Max Distance to Gas Station**  
Add `k` stations to minimise the largest gap (real-valued answer).

```java
public double minmaxGasDist(int[] stations, int k) {
    double lo = 0, hi = stations[stations.length - 1] - stations[0];
    for (int iter = 0; iter < 100; iter++) {
        double mid = (lo + hi) / 2;
        long needed = 0;
        for (int i = 1; i < stations.length; i++) needed += (long) ((stations[i] - stations[i - 1]) / mid);
        if (needed <= k) hi = mid; else lo = mid;
    }
    return hi;
}
```

*Time O(n · iterations), space O(1).* Binary search on a real number runs a fixed number of iterations (100 halvings is far below double precision); a gap g needs `floor(g / d)` new stations to get under d.

**246. Find the Smallest Letter Greater Than Target**  
Smallest letter in a sorted circular list that is greater than `target`.

```java
public char nextGreatestLetter(char[] letters, char target) {
    int lo = 0, hi = letters.length;
    while (lo < hi) { int mid = (lo + hi) >>> 1; if (letters[mid] > target) hi = mid; else lo = mid + 1; }
    return letters[lo % letters.length];
}
```

*Time O(log n), space O(1).* Upper bound, wrapping to the first letter if none is larger.

**247. Special Array With X Elements Greater Than or Equal X**  
Find `x` such that exactly `x` elements are ≥ x.

```java
public int specialArray(int[] nums) {
    Arrays.sort(nums);
    int n = nums.length;
    for (int x = 0; x <= n; x++) {
        int lo = 0, hi = n;
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (nums[mid] >= x) hi = mid; else lo = mid + 1; }
        if (n - lo == x) return x;
    }
    return -1;
}
```

*Time O(n log n), space O(1).* x can only range over 0..n; each candidate counts elements ≥ x by a lower-bound search.

**248. Check If a Number Is Majority Element in a Sorted Array**  
Does `target` appear more than n/2 times?

```java
public boolean isMajorityElement(int[] nums, int target) {
    int lo = 0, hi = nums.length;
    while (lo < hi) { int mid = (lo + hi) >>> 1; if (nums[mid] >= target) hi = mid; else lo = mid + 1; }
    int end = lo + nums.length / 2;
    return end < nums.length && nums[end] == target;
}
```

*Time O(log n), space O(1).* If target fills more than half, it must also occupy the index `first + n/2`.

**249. Minimum Limit of Balls in a Bag**  
Split bags at most `maxOperations` times to minimise the largest bag.

```java
public int minimumSize(int[] nums, int maxOperations) {
    int lo = 1, hi = Arrays.stream(nums).max().getAsInt();
    while (lo < hi) {
        int cap = (lo + hi) >>> 1;
        long ops = 0;
        for (int x : nums) ops += (x - 1) / cap;            // splits to get pieces <= cap
        if (ops <= maxOperations) hi = cap; else lo = cap + 1;
    }
    return lo;
}
```

*Time O(n log M), space O(1).* A bag of size x needs `ceil(x / cap) - 1 = (x - 1) / cap` splits.

**250. Divide Chocolate**  
Cut a bar into `k + 1` contiguous pieces; you get the least sweet one. Maximise it.

```java
public int maximizeSweetness(int[] sweetness, int k) {
    int lo = 1, hi = Arrays.stream(sweetness).sum() / (k + 1);
    while (lo < hi) {
        int target = (lo + hi + 1) >>> 1, pieces = 0, cur = 0;
        for (int s : sweetness) if ((cur += s) >= target) { pieces++; cur = 0; }
        if (pieces >= k + 1) lo = target; else hi = target - 1;
    }
    return lo;
}
```

*Time O(n log S), space O(1).* Mirror image of Split Array Largest Sum: maximise the minimum.

**251. Maximum Number of Removable Characters**  
Remove characters of `s` in the given order; max k such that `p` is still a subsequence.

```java
public int maximumRemovals(String s, String p, int[] removable) {
    int lo = 0, hi = removable.length;
    while (lo < hi) {
        int k = (lo + hi + 1) >>> 1;
        boolean[] removed = new boolean[s.length()];
        for (int i = 0; i < k; i++) removed[removable[i]] = true;
        int j = 0;
        for (int i = 0; i < s.length() && j < p.length(); i++) if (!removed[i] && s.charAt(i) == p.charAt(j)) j++;
        if (j == p.length()) lo = k; else hi = k - 1;
    }
    return lo;
}
```

*Time O((n + r) log r), space O(n).* Removing more characters can only break the subsequence, so k is monotonic.

**252. Minimize the Maximum Difference of Pairs**  
Pick `p` disjoint pairs minimising the largest difference within a pair.

```java
public int minimizeMax(int[] nums, int p) {
    Arrays.sort(nums);
    int lo = 0, hi = nums[nums.length - 1] - nums[0];
    while (lo < hi) {
        int mid = (lo + hi) >>> 1, pairs = 0;
        for (int i = 1; i < nums.length && pairs < p; i++)
            if (nums[i] - nums[i - 1] <= mid) { pairs++; i++; }
        if (pairs >= p) hi = mid; else lo = mid + 1;
    }
    return lo;
}
```

*Time O(n log n + n log R), space O(1).* After sorting, the greedy check pairs adjacent elements as early as possible, which never does worse than skipping.

**253. Find a Peak Element II**  
Find any cell strictly greater than its four neighbours.

```java
public int[] findPeakGrid(int[][] mat) {
    int lo = 0, hi = mat[0].length - 1;
    while (lo < hi) {
        int mid = (lo + hi) >>> 1, row = 0;
        for (int r = 0; r < mat.length; r++) if (mat[r][mid] > mat[row][mid]) row = r;   // column max
        if (mat[row][mid] < mat[row][mid + 1]) lo = mid + 1; else hi = mid;
    }
    int row = 0;
    for (int r = 0; r < mat.length; r++) if (mat[r][lo] > mat[row][lo]) row = r;
    return new int[]{row, lo};
}
```

*Time O(m log n), space O(1).* Binary search on columns: the column maximum beats its vertical neighbours, and comparing it with its right neighbour tells us which half has a peak, like the 1D version.

**254. Online Election**  
Given vote times, answer "who was leading at time t?".

```java
class TopVotedCandidate {
    private final int[] times, leaders;

    public TopVotedCandidate(int[] persons, int[] times) {
        this.times = times;
        leaders = new int[persons.length];
        Map<Integer, Integer> votes = new HashMap<>();
        int leader = -1, best = 0;
        for (int i = 0; i < persons.length; i++) {
            int v = votes.merge(persons[i], 1, Integer::sum);
            if (v >= best) { best = v; leader = persons[i]; }   // ties go to the most recent vote
            leaders[i] = leader;
        }
    }

    public int q(int t) {
        int lo = 0, hi = times.length;                      // last vote time <= t
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (times[mid] > t) hi = mid; else lo = mid + 1; }
        return leaders[lo - 1];
    }
}
```

*Construction O(n), query O(log n), space O(n).* The leader only changes at vote times, so precompute it per vote and binary search the time.

**255. Snapshot Array**  
Array with `set`, `snap` (returns snap id) and `get(index, snapId)`.

```java
class SnapshotArray {
    private final List<int[]>[] history;       // per index: {snapId, value}, increasing snapId
    private int snapId = 0;

    @SuppressWarnings("unchecked")
    public SnapshotArray(int length) {
        history = new List[length];
        for (int i = 0; i < length; i++) { history[i] = new ArrayList<>(); history[i].add(new int[]{0, 0}); }
    }

    public void set(int index, int val) {
        List<int[]> h = history[index];
        if (h.get(h.size() - 1)[0] == snapId) h.get(h.size() - 1)[1] = val;
        else h.add(new int[]{snapId, val});
    }

    public int snap() { return snapId++; }

    public int get(int index, int snap) {
        List<int[]> h = history[index];
        int lo = 0, hi = h.size();
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (h.get(mid)[0] > snap) hi = mid; else lo = mid + 1; }
        return h.get(lo - 1)[1];
    }
}
```

*`set` and `snap` O(1), `get` O(log s), space O(n + sets).* Storing only changes (not full copies per snap) keeps memory proportional to the number of `set` calls.

**256. Most Beautiful Item for Each Query**  
Items `[price, beauty]`; for each query price, the max beauty among items costing at most that.

```java
public int[] maximumBeauty(int[][] items, int[] queries) {
    Arrays.sort(items, Comparator.comparingInt(a -> a[0]));
    int n = items.length;
    int[] prices = new int[n], best = new int[n];
    for (int i = 0; i < n; i++) {
        prices[i] = items[i][0];
        best[i] = Math.max(i > 0 ? best[i - 1] : 0, items[i][1]);    // prefix max of beauty
    }
    int[] res = new int[queries.length];
    for (int q = 0; q < queries.length; q++) {
        int lo = 0, hi = n;
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (prices[mid] > queries[q]) hi = mid; else lo = mid + 1; }
        res[q] = lo == 0 ? 0 : best[lo - 1];
    }
    return res;
}
```

*Time O((n + q) log n), space O(n).* Sort by price and keep a prefix maximum of beauty; a query is an upper-bound search.

**257. Random Pick with Weight**  
Pick index `i` with probability `w[i] / sum(w)`.

```java
class WeightedPicker {
    private final int[] prefix;
    private final Random random = new Random();

    public WeightedPicker(int[] w) {
        prefix = new int[w.length];
        for (int i = 0, run = 0; i < w.length; i++) prefix[i] = run += w[i];
    }

    public int pickIndex() {
        int target = random.nextInt(prefix[prefix.length - 1]) + 1;    // 1..total
        int lo = 0, hi = prefix.length - 1;
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (prefix[mid] >= target) hi = mid; else lo = mid + 1; }
        return lo;
    }
}
```

*Construction O(n), pick O(log n), space O(n).* Each index owns a slice of `[1, total]` as wide as its weight; a uniform number lands in a slice with the right probability, and the first prefix ≥ it identifies the slice. (LeetCode names this class `Solution`.)

**258. Maximum Running Time of N Computers**  
Batteries can be swapped freely; how long can `n` computers run simultaneously?

```java
public long maxRunTime(int n, int[] batteries) {
    long total = 0;
    for (int b : batteries) total += b;
    long lo = 0, hi = total / n;
    while (lo < hi) {
        long t = (lo + hi + 1) / 2, usable = 0;
        for (int b : batteries) usable += Math.min(b, t);     // a battery can't power two machines at once
        if (usable >= t * n) lo = t; else hi = t - 1;
    }
    return lo;
}
```

*Time O(m log(S/n)), space O(1).* To run for t minutes, each battery contributes at most t (it can serve only one computer at a time); if the capped total covers `n·t`, a swap schedule exists.

## Intervals, Sorting and Line Sweep

### How the Pattern Works

Interval problems get easy once the intervals are sorted, usually by start. After sorting, any interval can only overlap the ones just before it, so a single pass with "the current merged interval" or "the latest end so far" answers merge, insert and overlap questions. Sorting by **end** is the greedy choice for "keep as many non-overlapping intervals as possible": the interval that finishes first leaves the most room for the rest.

A **line sweep** turns intervals into events: `+1` at each start, `-1` at each end. Sorting the events and walking them in order gives the number of active intervals at every point, which answers "how many rooms", "maximum overlap" and "when is everyone free".

**Signals:** pairs `[start, end]`, "merge", "overlap", "meeting rooms", "minimum number of … to cover", "schedule", "calendar", or any problem where ordering the input makes neighbours the only interesting comparisons.

**Why the complexity is what it is:** sorting n intervals is O(n log n) with Java's `Arrays.sort` (a dual-pivot quicksort for primitives, TimSort for objects). The sweep after it is O(n), so sorting dominates. Space is O(n) for the output or the event list, plus O(log n) to O(n) for the sort itself. When a heap is used to track active intervals (meeting rooms), each push and pop is O(log n), keeping the total at O(n log n).

```java
// Template: merge after sorting by start
public List<int[]> mergeBookings(int[][] bookings) {
    Arrays.sort(bookings, Comparator.comparingInt(b -> b[0]));
    List<int[]> merged = new ArrayList<>();
    for (int[] b : bookings) {
        if (merged.isEmpty() || merged.get(merged.size() - 1)[1] < b[0]) merged.add(b.clone());
        else merged.get(merged.size() - 1)[1] = Math.max(merged.get(merged.size() - 1)[1], b[1]);
    }
    return merged;
}
```

### Problems

**259. Merge Intervals**  
Merge all overlapping intervals.

```java
public int[][] merge(int[][] intervals) {
    Arrays.sort(intervals, (a, b) -> Integer.compare(a[0], b[0]));
    List<int[]> res = new ArrayList<>();
    for (int[] in : intervals) {
        if (res.isEmpty() || res.get(res.size() - 1)[1] < in[0]) res.add(in);
        else res.get(res.size() - 1)[1] = Math.max(res.get(res.size() - 1)[1], in[1]);
    }
    return res.toArray(new int[0][]);
}
```

*Time O(n log n), space O(n).* Sorted by start, an interval overlaps the merged block exactly when it starts before the block ends; one pass after the sort. `Integer.compare` avoids the overflow that `a[0] - b[0]` can cause.

**260. Insert Interval**  
Insert a new interval into a sorted, non-overlapping list and merge.

```java
public int[][] insert(int[][] intervals, int[] add) {
    List<int[]> res = new ArrayList<>();
    int i = 0, n = intervals.length;
    while (i < n && intervals[i][1] < add[0]) res.add(intervals[i++]);         // entirely before
    int start = add[0], end = add[1];
    while (i < n && intervals[i][0] <= end) {                                  // overlapping
        start = Math.min(start, intervals[i][0]);
        end = Math.max(end, intervals[i++][1]);
    }
    res.add(new int[]{start, end});
    while (i < n) res.add(intervals[i++]);                                      // entirely after
    return res.toArray(new int[0][]);
}
```

*Time O(n), space O(n).* The input is already sorted, so three linear phases (before, overlapping, after) suffice.

**261. Non-overlapping Intervals**  
Minimum intervals to remove so the rest don't overlap.

```java
public int eraseOverlapIntervals(int[][] intervals) {
    Arrays.sort(intervals, (a, b) -> Integer.compare(a[1], b[1]));
    int kept = 0, end = Integer.MIN_VALUE;
    for (int[] in : intervals) if (in[0] >= end) { kept++; end = in[1]; }
    return intervals.length - kept;
}
```

*Time O(n log n), space O(1)* extra. Classic activity selection: always keep the interval that ends earliest, since it leaves the most room; an exchange argument shows that's never worse.

**262. Meeting Rooms**  
Can one person attend all meetings?

```java
public boolean canAttendMeetings(int[][] intervals) {
    Arrays.sort(intervals, (a, b) -> Integer.compare(a[0], b[0]));
    for (int i = 1; i < intervals.length; i++) if (intervals[i][0] < intervals[i - 1][1]) return false;
    return true;
}
```

*Time O(n log n), space O(1).* After sorting, only neighbours can conflict.

**263. Meeting Rooms II**  
Minimum number of rooms needed.

```java
public int minMeetingRooms(int[][] intervals) {
    int n = intervals.length;
    int[] starts = new int[n], ends = new int[n];
    for (int i = 0; i < n; i++) { starts[i] = intervals[i][0]; ends[i] = intervals[i][1]; }
    Arrays.sort(starts);
    Arrays.sort(ends);
    int rooms = 0, e = 0;
    for (int s : starts) {
        if (s >= ends[e]) e++;       // a meeting ended: reuse its room
        else rooms++;
    }
    return rooms;
}
```

*Time O(n log n), space O(n).* A line sweep with the starts and ends sorted separately: which meeting ends doesn't matter, only how many have ended. The min-heap of end times version has the same bound.

**264. Minimum Number of Arrows to Burst Balloons**  
Balloons are horizontal ranges; one vertical arrow bursts every balloon it touches. Minimum arrows.

```java
public int findMinArrowShots(int[][] points) {
    Arrays.sort(points, (a, b) -> Integer.compare(a[1], b[1]));
    int arrows = 0;
    long arrowAt = Long.MIN_VALUE;
    for (int[] p : points) if (p[0] > arrowAt) { arrows++; arrowAt = p[1]; }
    return arrows;
}
```

*Time O(n log n), space O(1).* Shoot at the earliest end: it bursts every balloon that started before it, and no later position would burst more of the balloons that end first.

**265. Interval List Intersections**  
Intersections of two sorted lists of disjoint intervals.

```java
public int[][] intervalIntersection(int[][] a, int[][] b) {
    List<int[]> res = new ArrayList<>();
    for (int i = 0, j = 0; i < a.length && j < b.length; ) {
        int lo = Math.max(a[i][0], b[j][0]), hi = Math.min(a[i][1], b[j][1]);
        if (lo <= hi) res.add(new int[]{lo, hi});
        if (a[i][1] < b[j][1]) i++; else j++;          // drop the one that ends first
    }
    return res.toArray(new int[0][]);
}
```

*Time O(m + n), space O(m + n).* Two pointers; the interval that ends first can't intersect anything further in the other list.

**266. Employee Free Time**  
Given each employee's sorted busy intervals, return the common free intervals.

```java
public List<int[]> employeeFreeTime(List<List<int[]>> schedule) {
    List<int[]> all = new ArrayList<>();
    for (List<int[]> s : schedule) all.addAll(s);
    all.sort((a, b) -> Integer.compare(a[0], b[0]));
    List<int[]> free = new ArrayList<>();
    int end = all.get(0)[1];
    for (int[] in : all) {
        if (in[0] > end) free.add(new int[]{end, in[0]});
        end = Math.max(end, in[1]);
    }
    return free;
}
```

*Time O(N log N), space O(N)* for N intervals in total. Merge everything; the gaps between merged blocks are free for everyone. (A heap over the per-employee lists gives O(N log k).)

**267. Remove Covered Intervals**  
Count intervals not covered by another interval.

```java
public int removeCoveredIntervals(int[][] intervals) {
    Arrays.sort(intervals, (a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(b[1], a[1]));
    int count = 0, end = 0;
    for (int[] in : intervals) if (in[1] > end) { count++; end = in[1]; }
    return count;
}
```

*Time O(n log n), space O(1).* Sorting by start, and by end descending on ties, means an interval is covered exactly when its end doesn't exceed the largest end seen so far.

**268. Summary Ranges**  
Summarise a sorted array of distinct ints as ranges like "0->2".

```java
public List<String> summaryRanges(int[] nums) {
    List<String> res = new ArrayList<>();
    for (int i = 0; i < nums.length; i++) {
        int start = nums[i];
        while (i + 1 < nums.length && nums[i + 1] == nums[i] + 1) i++;
        res.add(start == nums[i] ? String.valueOf(start) : start + "->" + nums[i]);
    }
    return res;
}
```

*Time O(n), space O(1)* beyond the output.

**269. Missing Ranges**  
Ranges in `[lower, upper]` not covered by the sorted array.

```java
public List<List<Integer>> findMissingRanges(int[] nums, int lower, int upper) {
    List<List<Integer>> res = new ArrayList<>();
    long prev = (long) lower - 1;
    for (int i = 0; i <= nums.length; i++) {
        long cur = i == nums.length ? (long) upper + 1 : nums[i];
        if (cur - prev >= 2) res.add(List.of((int) (prev + 1), (int) (cur - 1)));
        prev = cur;
    }
    return res;
}
```

*Time O(n), space O(1)* beyond the output. Sentinels at `lower - 1` and `upper + 1` make the edges ordinary gaps; `long` avoids overflow at the int limits.

**270. Data Stream as Disjoint Intervals**  
Add numbers from a stream; return the current disjoint intervals.

```java
class SummaryRanges {
    private final TreeMap<Integer, Integer> ranges = new TreeMap<>();   // start -> end

    public void addNum(int v) {
        Map.Entry<Integer, Integer> lo = ranges.floorEntry(v), hi = ranges.ceilingEntry(v + 1);
        if (lo != null && lo.getValue() >= v) return;                    // already covered
        boolean joinLeft = lo != null && lo.getValue() == v - 1, joinRight = hi != null && hi.getKey() == v + 1;
        if (joinLeft && joinRight) { ranges.put(lo.getKey(), hi.getValue()); ranges.remove(hi.getKey()); }
        else if (joinLeft) ranges.put(lo.getKey(), v);
        else if (joinRight) { ranges.remove(hi.getKey()); ranges.put(v, hi.getValue()); }
        else ranges.put(v, v);
    }

    public int[][] getIntervals() {
        return ranges.entrySet().stream().map(e -> new int[]{e.getKey(), e.getValue()}).toArray(int[][]::new);
    }
}
```

*`addNum` O(log k), `getIntervals` O(k), space O(k)* for k intervals. A `TreeMap` finds the neighbouring intervals in O(log k), and a new number can only extend or bridge those two.

**271. My Calendar I**  
Book `[start, end)` events, rejecting any double booking.

```java
class MyCalendar {
    private final TreeMap<Integer, Integer> booked = new TreeMap<>();

    public boolean book(int start, int end) {
        Map.Entry<Integer, Integer> prev = booked.floorEntry(start);
        Integer next = booked.ceilingKey(start);
        if ((prev != null && prev.getValue() > start) || (next != null && next < end)) return false;
        booked.put(start, end);
        return true;
    }
}
```

*O(log n) per booking, space O(n).* Only the bookings immediately before and after the new start can clash, and a `TreeMap` finds both in O(log n).

**272. My Calendar II**  
Allow double bookings but reject triple bookings.

```java
class MyCalendarTwo {
    private final TreeMap<Integer, Integer> delta = new TreeMap<>();

    public boolean book(int start, int end) {
        delta.merge(start, 1, Integer::sum);
        delta.merge(end, -1, Integer::sum);
        int active = 0;
        for (int d : delta.values()) {
            if ((active += d) >= 3) {                         // undo and reject
                delta.merge(start, -1, Integer::sum);
                delta.merge(end, 1, Integer::sum);
                return false;
            }
        }
        return true;
    }
}
```

*O(n) per booking, space O(n).* A line sweep over all start/end events counts overlap at every point; it's O(n) per call because the sweep walks the whole map. (My Calendar III, the max overlap, is the same sweep returning the maximum.)

**273. Car Fleet**  
Cars drive toward `target`; a faster car that catches up joins the slower fleet. How many fleets arrive?

```java
public int carFleet(int target, int[] position, int[] speed) {
    int n = position.length;
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, (a, b) -> Integer.compare(position[b], position[a]));    // closest to target first
    int fleets = 0;
    double slowest = 0;
    for (int i : order) {
        double time = (double) (target - position[i]) / speed[i];
        if (time > slowest) { fleets++; slowest = time; }      // can't catch the fleet ahead
    }
    return fleets;
}
```

*Time O(n log n), space O(n).* Processing from the front, a car forms a new fleet only if it would arrive later than the fleet ahead of it; otherwise it's absorbed.

**274. Largest Number**  
Arrange non-negative integers to form the largest number.

```java
public String largestNumber(int[] nums) {
    String[] s = Arrays.stream(nums).mapToObj(String::valueOf).toArray(String[]::new);
    Arrays.sort(s, (a, b) -> (b + a).compareTo(a + b));
    if (s[0].equals("0")) return "0";
    return String.join("", s);
}
```

*Time O(n log n · k), space O(n·k)* for k-digit numbers. The comparator puts `a` first when `a + b` beats `b + a`; that order is transitive, so sorting works. Each comparison builds strings of length 2k.

**275. Sort an Array**  
Sort without built-in functions in O(n log n).

```java
public int[] sortArray(int[] nums) {
    mergeSort(nums, new int[nums.length], 0, nums.length - 1);
    return nums;
}

private void mergeSort(int[] a, int[] tmp, int lo, int hi) {
    if (lo >= hi) return;
    int mid = (lo + hi) >>> 1;
    mergeSort(a, tmp, lo, mid);
    mergeSort(a, tmp, mid + 1, hi);
    int i = lo, j = mid + 1, k = lo;
    while (i <= mid || j <= hi) tmp[k++] = (j > hi || (i <= mid && a[i] <= a[j])) ? a[i++] : a[j++];
    System.arraycopy(tmp, lo, a, lo, hi - lo + 1);
}
```

*Time O(n log n), space O(n).* The array is halved log n times and each level merges n elements in total. Merge sort is guaranteed O(n log n), unlike a naive quicksort, which degrades to O(n²) on adversarial input.

**276. Maximum Gap**  
Maximum difference between successive elements in sorted order, in linear time.

```java
public int maximumGap(int[] nums) {
    int n = nums.length;
    if (n < 2) return 0;
    int min = Arrays.stream(nums).min().getAsInt(), max = Arrays.stream(nums).max().getAsInt();
    if (min == max) return 0;
    int size = Math.max(1, (max - min) / (n - 1)), count = (max - min) / size + 1;
    int[] bMin = new int[count], bMax = new int[count];
    Arrays.fill(bMin, Integer.MAX_VALUE);
    Arrays.fill(bMax, Integer.MIN_VALUE);
    for (int x : nums) {
        int b = (x - min) / size;
        bMin[b] = Math.min(bMin[b], x);
        bMax[b] = Math.max(bMax[b], x);
    }
    int gap = 0, prevMax = min;
    for (int b = 0; b < count; b++) {
        if (bMin[b] == Integer.MAX_VALUE) continue;
        gap = Math.max(gap, bMin[b] - prevMax);
        prevMax = bMax[b];
    }
    return gap;
}
```

*Time O(n), space O(n).* With buckets no wider than the average gap, the maximum gap can't fall inside a bucket (pigeonhole), so only "next bucket's min − previous bucket's max" needs checking.

**277. Meeting Scheduler**  
Earliest common slot of length `duration` between two people's free slots.

```java
public List<Integer> minAvailableDuration(int[][] slots1, int[][] slots2, int duration) {
    Arrays.sort(slots1, (a, b) -> Integer.compare(a[0], b[0]));
    Arrays.sort(slots2, (a, b) -> Integer.compare(a[0], b[0]));
    for (int i = 0, j = 0; i < slots1.length && j < slots2.length; ) {
        int lo = Math.max(slots1[i][0], slots2[j][0]), hi = Math.min(slots1[i][1], slots2[j][1]);
        if (hi - lo >= duration) return List.of(lo, lo + duration);
        if (slots1[i][1] < slots2[j][1]) i++; else j++;
    }
    return List.of();
}
```

*Time O(m log m + n log n), space O(1)* extra. Sort, then the interval-intersection two-pointer walk.

**278. Count Days Without Meetings**  
Days in `1..days` not covered by any meeting.

```java
public int countDays(int days, int[][] meetings) {
    Arrays.sort(meetings, (a, b) -> Integer.compare(a[0], b[0]));
    int free = 0, end = 0;
    for (int[] m : meetings) {
        if (m[0] > end) free += m[0] - end - 1;
        end = Math.max(end, m[1]);
    }
    return free + days - end;
}
```

*Time O(n log n), space O(1).* Merge on the fly and add up the gaps.

**279. Divide Intervals Into Minimum Number of Groups**  
Minimum groups so intervals in a group don't intersect (inclusive ends).

```java
public int minGroups(int[][] intervals) {
    int[] diff = new int[1_000_002];
    for (int[] in : intervals) { diff[in[0]]++; diff[in[1] + 1]--; }
    int active = 0, best = 0;
    for (int d : diff) best = Math.max(best, active += d);
    return best;
}
```

*Time O(n + R), space O(R)* for coordinate range R = 10⁶. The number of groups equals the maximum overlap at any point (the same fact behind Meeting Rooms II), found by a difference-array sweep.

**280. Minimum Interval to Include Each Query**  
For each query point, the size of the smallest interval containing it.

```java
public int[] minInterval(int[][] intervals, int[] queries) {
    Arrays.sort(intervals, (a, b) -> Integer.compare(a[0], b[0]));
    Integer[] order = new Integer[queries.length];
    for (int i = 0; i < order.length; i++) order[i] = i;
    Arrays.sort(order, Comparator.comparingInt(i -> queries[i]));
    PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1])); // {size, end}
    int[] res = new int[queries.length];
    int i = 0;
    for (int qi : order) {
        int q = queries[qi];
        while (i < intervals.length && intervals[i][0] <= q) {
            heap.add(new int[]{intervals[i][1] - intervals[i][0] + 1, intervals[i][1]});
            i++;
        }
        while (!heap.isEmpty() && heap.peek()[1] < q) heap.poll();     // ended before q
        res[qi] = heap.isEmpty() ? -1 : heap.peek()[0];
    }
    return res;
}
```

*Time O(n log n + q log q), space O(n + q).* Process queries in increasing order (offline). Intervals that have started go into a heap by size; ones that ended are dropped lazily, and each interval is pushed and popped at most once.

**281. The Skyline Problem**  
Output the key points of the skyline formed by buildings `[left, right, height]`.

```java
public List<List<Integer>> getSkyline(int[][] buildings) {
    List<int[]> events = new ArrayList<>();
    for (int[] b : buildings) { events.add(new int[]{b[0], -b[2]}); events.add(new int[]{b[1], b[2]}); }
    events.sort((a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
    TreeMap<Integer, Integer> heights = new TreeMap<>(Map.of(0, 1));          // height -> count
    List<List<Integer>> res = new ArrayList<>();
    int prev = 0;
    for (int[] e : events) {
        if (e[1] < 0) heights.merge(-e[1], 1, Integer::sum);
        else if (heights.merge(e[1], -1, Integer::sum) == 0) heights.remove(e[1]);
        int cur = heights.lastKey();
        if (cur != prev) { res.add(List.of(e[0], cur)); prev = cur; }
    }
    return res;
}
```

*Time O(n log n), space O(n).* Sweep building edges left to right, keeping active heights in a `TreeMap` multiset; a key point appears whenever the tallest active height changes. Starts are encoded as negative heights so that, at the same x, starts come before ends and taller starts come first, which avoids spurious points.

**282. Rectangle Area**  
Total area covered by two axis-aligned rectangles.

```java
public int computeArea(int ax1, int ay1, int ax2, int ay2, int bx1, int by1, int bx2, int by2) {
    int overlapW = Math.max(0, Math.min(ax2, bx2) - Math.max(ax1, bx1));
    int overlapH = Math.max(0, Math.min(ay2, by2) - Math.max(ay1, by1));
    return (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - overlapW * overlapH;
}
```

*Time O(1), space O(1).* Inclusion-exclusion; the overlap on each axis is an interval intersection.

**283. Number of Flowers in Full Bloom**  
For each person's arrival time, how many flowers are blooming?

```java
public int[] fullBloomFlowers(int[][] flowers, int[] people) {
    int n = flowers.length;
    int[] starts = new int[n], ends = new int[n];
    for (int i = 0; i < n; i++) { starts[i] = flowers[i][0]; ends[i] = flowers[i][1]; }
    Arrays.sort(starts);
    Arrays.sort(ends);
    int[] res = new int[people.length];
    for (int i = 0; i < people.length; i++)
        res[i] = countAtMost(starts, people[i]) - countAtMost(ends, people[i] - 1);
    return res;
}

private int countAtMost(int[] a, int x) {
    int lo = 0, hi = a.length;
    while (lo < hi) { int mid = (lo + hi) >>> 1; if (a[mid] <= x) lo = mid + 1; else hi = mid; }
    return lo;
}
```

*Time O((n + p) log n), space O(n).* Blooming = started by t minus ended before t; both counts are binary searches on sorted arrays.

**284. Maximum Population Year**  
Year with the most people alive (`[birth, death)`), earliest on ties.

```java
public int maximumPopulation(int[][] logs) {
    int[] diff = new int[101];
    for (int[] l : logs) { diff[l[0] - 1950]++; diff[l[1] - 1950]--; }
    int best = 0, year = 1950;
    for (int y = 0, alive = 0; y < 101; y++) if ((alive += diff[y]) > best) { best = alive; year = 1950 + y; }
    return year;
}
```

*Time O(n + Y), space O(Y)* for the 101-year range.

**285. Remove Interval**  
Remove `[lo, hi)` from a sorted list of disjoint intervals.

```java
public List<List<Integer>> removeInterval(int[][] intervals, int[] remove) {
    List<List<Integer>> res = new ArrayList<>();
    for (int[] in : intervals) {
        if (in[1] <= remove[0] || in[0] >= remove[1]) { res.add(List.of(in[0], in[1])); continue; }
        if (in[0] < remove[0]) res.add(List.of(in[0], remove[0]));
        if (in[1] > remove[1]) res.add(List.of(remove[1], in[1]));
    }
    return res;
}
```

*Time O(n), space O(1)* beyond the output. Each interval either survives, or keeps its left piece, right piece, or both.

**286. Partition Labels**  
Split a string into as many parts as possible so each letter appears in one part.

```java
public List<Integer> partitionLabels(String s) {
    int[] last = new int[26];
    for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
    List<Integer> res = new ArrayList<>();
    for (int i = 0, start = 0, end = 0; i < s.length(); i++) {
        end = Math.max(end, last[s.charAt(i) - 'a']);
        if (i == end) { res.add(end - start + 1); start = i + 1; }
    }
    return res;
}
```

*Time O(n), space O(1).* Each letter defines an interval from its first to last occurrence; the part must extend to the furthest last occurrence seen, which is interval merging without the sort (positions are already in order).

**287. Teemo Attacking**  
Poison lasts `duration` from each attack, resets on re-attack; total poisoned time.

```java
public int findPoisonedDuration(int[] timeSeries, int duration) {
    int total = 0;
    for (int i = 0; i < timeSeries.length; i++)
        total += i + 1 < timeSeries.length ? Math.min(duration, timeSeries[i + 1] - timeSeries[i]) : duration;
    return total;
}
```

*Time O(n), space O(1).* Each attack contributes until the next attack or until it wears off.

**288. Queue Reconstruction by Height**  
People `[h, k]`, where k people of height ≥ h stand in front; rebuild the queue.

```java
public int[][] reconstructQueue(int[][] people) {
    Arrays.sort(people, (a, b) -> a[0] != b[0] ? Integer.compare(b[0], a[0]) : Integer.compare(a[1], b[1]));
    List<int[]> queue = new ArrayList<>();
    for (int[] p : people) queue.add(p[1], p);
    return queue.toArray(new int[0][]);
}
```

*Time O(n²), space O(n).* Insert tallest first: when a person is inserted, everyone already placed is at least as tall, so index k is exactly right, and shorter people added later don't affect their count. Each `ArrayList.add(index, …)` shifts up to n elements.

**289. Relative Sort Array**  
Sort `arr1` by the order in `arr2`; the rest ascending at the end.

```java
public int[] relativeSortArray(int[] arr1, int[] arr2) {
    int[] count = new int[1001];
    for (int x : arr1) count[x]++;
    int i = 0;
    for (int x : arr2) while (count[x]-- > 0) arr1[i++] = x;
    for (int x = 0; x <= 1000; x++) while (count[x]-- > 0) arr1[i++] = x;
    return arr1;
}
```

*Time O(n + V), space O(V).* Counting sort with values bounded by 1000.

**290. H-Index**  
Largest h such that h papers have at least h citations.

```java
public int hIndexUnsorted(int[] citations) {
    int n = citations.length;
    int[] count = new int[n + 1];
    for (int c : citations) count[Math.min(c, n)]++;
    for (int h = n, atLeast = 0; h >= 0; h--) if ((atLeast += count[h]) >= h) return h;
    return 0;
}
```

*Time O(n), space O(n).* h can't exceed n, so citations above n are capped and bucket-counted; walking down accumulates "papers with at least h citations".

**291. Pancake Sorting**  
Sort using prefix reversals; return the flip sizes.

```java
public List<Integer> pancakeSort(int[] arr) {
    List<Integer> flips = new ArrayList<>();
    for (int size = arr.length; size > 1; size--) {
        int maxIdx = 0;
        for (int i = 1; i < size; i++) if (arr[i] > arr[maxIdx]) maxIdx = i;
        if (maxIdx == size - 1) continue;
        flip(arr, maxIdx); flips.add(maxIdx + 1);              // bring max to the front
        flip(arr, size - 1); flips.add(size);                  // then to its final place
    }
    return flips;
}

private void flip(int[] a, int k) { for (int i = 0; i < k; i++, k--) { int t = a[i]; a[i] = a[k]; a[k] = t; } }
```

*Time O(n²), space O(1)* beyond the output. Each round finds the max (O(n)) and places it with two flips, using at most 2n flips in total.

**292. Two Best Non-Overlapping Events**  
Pick at most two non-overlapping events (inclusive ends) to maximise total value.

```java
public int maxTwoEvents(int[][] events) {
    Arrays.sort(events, (a, b) -> Integer.compare(a[0], b[0]));
    PriorityQueue<int[]> byEnd = new PriorityQueue<>((a, b) -> Integer.compare(a[1], b[1]));
    int bestEnded = 0, best = 0;
    for (int[] e : events) {
        while (!byEnd.isEmpty() && byEnd.peek()[1] < e[0]) bestEnded = Math.max(bestEnded, byEnd.poll()[2]);
        best = Math.max(best, bestEnded + e[2]);
        byEnd.add(e);
    }
    return best;
}
```

*Time O(n log n), space O(n).* Sorting by start and popping events that ended before the current start keeps the best compatible earlier event in one variable.

**293. Count Ways to Group Overlapping Ranges**  
Split ranges into two groups so overlapping ranges share a group; count ways mod 1e9+7.

```java
public int countWays(int[][] ranges) {
    Arrays.sort(ranges, (a, b) -> Integer.compare(a[0], b[0]));
    long ways = 1;
    int end = -1;
    for (int[] r : ranges) {
        if (r[0] > end) ways = ways * 2 % 1_000_000_007;     // a new connected block
        end = Math.max(end, r[1]);
    }
    return (int) ways;
}
```

*Time O(n log n), space O(1).* Overlapping ranges merge into blocks, and each block independently picks one of two groups.

**294. Points That Intersect With Cars**  
Count integer points covered by any car's `[start, end]`.

```java
public int numberOfPoints(List<List<Integer>> nums) {
    int[] diff = new int[102];
    for (List<Integer> c : nums) { diff[c.get(0)]++; diff[c.get(1) + 1]--; }
    int covered = 0;
    for (int i = 1, active = 0; i <= 100; i++) if ((active += diff[i]) > 0) covered++;
    return covered;
}
```

*Time O(n + R), space O(R).*

## Cyclic Sort

### How the Pattern Works

When an array of length n holds values in the range `1..n` (or `0..n-1`), each value has a "home" index: value `v` belongs at index `v - 1`. Swap each element into its home until the current slot holds the right value or a duplicate. Afterwards, any index `i` that doesn't hold `i + 1` reveals a missing number, and the value sitting there is a duplicate.

**Signals:** "numbers in range 1 to n", "find the missing / duplicate / first missing positive", "O(n) time and O(1) extra space".

**Why the complexity is what it is:** every swap puts at least one value into its final home, and a value at home is never moved again, so there are at most n swaps in total. The outer loop plus all swaps is O(n), even though the inner `while` looks nested. Space is O(1) because the array itself is the hash table.

### Problems

**295. First Missing Positive**  
Smallest missing positive integer, in O(n) time and O(1) space.

```java
public int firstMissingPositive(int[] nums) {
    int n = nums.length;
    for (int i = 0; i < n; i++)
        while (nums[i] > 0 && nums[i] <= n && nums[nums[i] - 1] != nums[i]) {
            int home = nums[i] - 1;
            int t = nums[home]; nums[home] = nums[i]; nums[i] = t;
        }
    for (int i = 0; i < n; i++) if (nums[i] != i + 1) return i + 1;
    return n + 1;
}
```

*Time O(n), space O(1).* The answer is in `1..n+1`, so only values in `1..n` matter; each swap places one value at home, giving at most n swaps. Values outside the range are left wherever they land.

**296. Find All Numbers Disappeared in an Array**  
Values in `1..n`; return the ones that are missing.

```java
public List<Integer> findDisappearedNumbers(int[] nums) {
    for (int i = 0; i < nums.length; i++)
        while (nums[nums[i] - 1] != nums[i]) { int h = nums[i] - 1, t = nums[h]; nums[h] = nums[i]; nums[i] = t; }
    List<Integer> res = new ArrayList<>();
    for (int i = 0; i < nums.length; i++) if (nums[i] != i + 1) res.add(i + 1);
    return res;
}
```

*Time O(n), space O(1)* beyond the output.

**297. Find All Duplicates in an Array**  
Values in `1..n`, each appearing once or twice; return those appearing twice.

```java
public List<Integer> findDuplicates(int[] nums) {
    List<Integer> res = new ArrayList<>();
    for (int x : nums) {
        int idx = Math.abs(x) - 1;
        if (nums[idx] < 0) res.add(idx + 1);     // seen before
        else nums[idx] = -nums[idx];
    }
    return res;
}
```

*Time O(n), space O(1).* A variant of the same idea: instead of swapping, mark value v as seen by negating `nums[v-1]`. A second visit finds it already negative.

**298. Set Mismatch**  
One number in `1..n` is duplicated and one is missing; return both.

```java
public int[] findErrorNums(int[] nums) {
    for (int i = 0; i < nums.length; i++)
        while (nums[nums[i] - 1] != nums[i]) { int h = nums[i] - 1, t = nums[h]; nums[h] = nums[i]; nums[i] = t; }
    for (int i = 0; i < nums.length; i++) if (nums[i] != i + 1) return new int[]{nums[i], i + 1};
    return new int[0];
}
```

*Time O(n), space O(1).* After cyclic sort the slot of the missing number holds the duplicate.

**299. Array Nesting**  
Longest set `{nums[k], nums[nums[k]], …}` for a permutation of `0..n-1`.

```java
public int arrayNesting(int[] nums) {
    int best = 0;
    for (int i = 0; i < nums.length; i++) {
        int len = 0;
        for (int j = i; nums[j] != -1; len++) { int next = nums[j]; nums[j] = -1; j = next; }   // mark visited
        best = Math.max(best, len);
    }
    return best;
}
```

*Time O(n), space O(1).* A permutation splits into disjoint cycles; marking visited cells means each cell is walked once overall.

**300. Couples Holding Hands**  
Minimum swaps so every couple `(2k, 2k+1)` sits side by side.

```java
public int minSwapsCouples(int[] row) {
    int n = row.length, swaps = 0;
    int[] pos = new int[n];
    for (int i = 0; i < n; i++) pos[row[i]] = i;
    for (int i = 0; i < n; i += 2) {
        int partner = row[i] ^ 1;                    // 2k <-> 2k+1
        if (row[i + 1] == partner) continue;
        int j = pos[partner];
        pos[row[i + 1]] = j;
        row[j] = row[i + 1];
        row[i + 1] = partner;
        pos[partner] = i + 1;
        swaps++;
    }
    return swaps;
}
```

*Time O(n), space O(n).* Greedily fixing each couch is optimal: each swap seats at least one couple for good. A position index makes finding the partner O(1).

**301. Smallest Missing Non-negative Integer After Operations**  
You may add or subtract `value` any number of times to any element; maximise the MEX.

```java
public int findSmallestInteger(int[] nums, int value) {
    int[] count = new int[value];
    for (int x : nums) count[((x % value) + value) % value]++;
    int mex = 0;
    while (count[mex % value]-- > 0) mex++;
    return mex;
}
```

*Time O(n + value), space O(value).* Only `x mod value` matters, since adding or subtracting `value` keeps it. To reach MEX m, each of `0..m-1` needs an element with its remainder; the loop stops at the first remainder that runs out. It runs at most n + 1 times.

## Linked Lists and Fast-Slow Pointers

### How the Pattern Works

Linked list problems are mostly pointer surgery. Three habits make them manageable:

- **A dummy head node** removes the special case of changing the first node: build or edit after `dummy`, return `dummy.next`.
- **Reversal** with three pointers (`prev`, `cur`, `next`) is the core move behind palindrome checks, reorder, k-group reversal and adding numbers.
- **Fast and slow pointers** (Floyd's tortoise and hare): `slow` moves one step, `fast` moves two. When `fast` reaches the end, `slow` is at the middle. If there is a cycle, they meet inside it, and resetting one pointer to the head and moving both one step at a time makes them meet again at the cycle's entry. The same trick finds cycles in any "next" function, not only lists: the Happy Number sequence and Find the Duplicate Number are examples.

The problems in this section use LeetCode's usual `ListNode` class: an `int val` and a `ListNode next`, with constructors `ListNode()`, `ListNode(val)` and `ListNode(val, next)`.

**Signals:** "linked list", "in place", "middle", "cycle", "k-th from the end", "reverse a part", "merge sorted lists".

**Why the complexity is what it is:** a list only allows sequential access, so most solutions are a constant number of passes, O(n). Reaching the k-th node costs O(k) because there is no indexing. Fast/slow pointers use O(1) space instead of the O(n) a `HashSet` of visited nodes would need. For cycle detection, once both pointers are in the cycle the gap between them shrinks by one per step, so they meet within one lap: still O(n). Recursive solutions use O(n) stack space, which is why the iterative versions are preferred.

```java
// Template: reverse a list in place
public ListNode reverseOrders(ListNode head) {
    ListNode prev = null, cur = head;
    while (cur != null) {
        ListNode next = cur.next;   // save the rest
        cur.next = prev;            // point backwards
        prev = cur;
        cur = next;
    }
    return prev;
}
```

### Problems

**302. Reverse Linked List**  
Reverse a singly linked list.

```java
public ListNode reverseList(ListNode head) {
    ListNode prev = null;
    while (head != null) { ListNode next = head.next; head.next = prev; prev = head; head = next; }
    return prev;
}
```

*Time O(n), space O(1).* Each node's pointer is flipped once. The recursive version is also O(n) time but uses O(n) stack.

**303. Reverse Linked List II**  
Reverse the nodes from position `left` to `right` (1-indexed).

```java
public ListNode reverseBetween(ListNode head, int left, int right) {
    ListNode dummy = new ListNode(0, head), before = dummy;
    for (int i = 1; i < left; i++) before = before.next;
    ListNode cur = before.next;
    for (int i = 0; i < right - left; i++) {          // move cur.next to the front of the sublist
        ListNode move = cur.next;
        cur.next = move.next;
        move.next = before.next;
        before.next = move;
    }
    return dummy.next;
}
```

*Time O(n), space O(1).* One pass: walk to the node before `left`, then repeatedly move the next node to the front of the reversed part.

**304. Merge Two Sorted Lists**  
Merge two sorted lists into one sorted list.

```java
public ListNode mergeTwoLists(ListNode a, ListNode b) {
    ListNode dummy = new ListNode(), tail = dummy;
    while (a != null && b != null) {
        if (a.val <= b.val) { tail.next = a; a = a.next; } else { tail.next = b; b = b.next; }
        tail = tail.next;
    }
    tail.next = a != null ? a : b;
    return dummy.next;
}
```

*Time O(m + n), space O(1).* The existing nodes are relinked; none are copied.

**305. Linked List Cycle**  
Does the list have a cycle?

```java
public boolean hasCycle(ListNode head) {
    ListNode slow = head, fast = head;
    while (fast != null && fast.next != null) {
        slow = slow.next;
        fast = fast.next.next;
        if (slow == fast) return true;
    }
    return false;
}
```

*Time O(n), space O(1).* Without a cycle, `fast` hits null after n/2 steps. With one, `fast` gains one node per step on `slow` inside the cycle, so it catches up within one lap.

**306. Linked List Cycle II**  
Return the node where the cycle begins, or null.

```java
public ListNode detectCycle(ListNode head) {
    ListNode slow = head, fast = head;
    while (fast != null && fast.next != null) {
        slow = slow.next;
        fast = fast.next.next;
        if (slow == fast) {
            for (ListNode p = head; ; p = p.next, slow = slow.next) if (p == slow) return p;
        }
    }
    return null;
}
```

*Time O(n), space O(1).* If the entry is a steps from the head and they meet b steps into the cycle of length c, then `2(a + b) = a + b + kc`, so `a = kc - b`: walking a steps from the head and from the meeting point lands both at the entry.

**307. Middle of the Linked List**  
Return the middle node (the second one if there are two).

```java
public ListNode middleNode(ListNode head) {
    ListNode slow = head, fast = head;
    while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; }
    return slow;
}
```

*Time O(n), space O(1).* `fast` covers twice the distance, so `slow` is halfway when `fast` finishes.

**308. Remove Nth Node From End of List**  
Remove the n-th node from the end in one pass.

```java
public ListNode removeNthFromEnd(ListNode head, int n) {
    ListNode dummy = new ListNode(0, head), fast = dummy, slow = dummy;
    for (int i = 0; i <= n; i++) fast = fast.next;       // gap of n + 1
    while (fast != null) { fast = fast.next; slow = slow.next; }
    slow.next = slow.next.next;
    return dummy.next;
}
```

*Time O(L), space O(1).* A fixed gap between two pointers turns "from the end" into "from the start". The dummy handles removing the head.

**309. Reorder List**  
Reorder `L0→L1→…→Ln` into `L0→Ln→L1→Ln-1→…` in place.

```java
public void reorderList(ListNode head) {
    ListNode slow = head, fast = head;
    while (fast.next != null && fast.next.next != null) { slow = slow.next; fast = fast.next.next; }
    ListNode second = null, cur = slow.next;
    slow.next = null;
    while (cur != null) { ListNode next = cur.next; cur.next = second; second = cur; cur = next; }  // reverse back half
    for (ListNode first = head; second != null; ) {
        ListNode n1 = first.next, n2 = second.next;
        first.next = second;
        second.next = n1;
        first = n1;
        second = n2;
    }
}
```

*Time O(n), space O(1).* Find the middle, reverse the second half, then interleave: three linear passes and no extra list.

**310. Palindrome Linked List**  
Is the list a palindrome?

```java
public boolean isPalindrome(ListNode head) {
    ListNode slow = head, fast = head;
    while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; }
    ListNode prev = null;
    while (slow != null) { ListNode next = slow.next; slow.next = prev; prev = slow; slow = next; }
    for (ListNode a = head, b = prev; b != null; a = a.next, b = b.next) if (a.val != b.val) return false;
    return true;
}
```

*Time O(n), space O(1).* Reverse the second half and compare it with the first. (This leaves the list modified; reverse it back if the caller needs it.)

**311. Add Two Numbers**  
Digits stored in reverse order; return the sum as a list.

```java
public ListNode addTwoNumbers(ListNode a, ListNode b) {
    ListNode dummy = new ListNode(), tail = dummy;
    for (int carry = 0; a != null || b != null || carry != 0; ) {
        int sum = carry + (a != null ? a.val : 0) + (b != null ? b.val : 0);
        tail = tail.next = new ListNode(sum % 10);
        carry = sum / 10;
        if (a != null) a = a.next;
        if (b != null) b = b.next;
    }
    return dummy.next;
}
```

*Time O(max(m, n)), space O(max(m, n))* for the result. Reverse order means the least significant digits come first, exactly the order addition needs.

**312. Add Two Numbers II**  
Digits stored most significant first.

```java
public ListNode addTwoNumbersII(ListNode a, ListNode b) {
    Deque<Integer> s1 = new ArrayDeque<>(), s2 = new ArrayDeque<>();
    for (; a != null; a = a.next) s1.push(a.val);
    for (; b != null; b = b.next) s2.push(b.val);
    ListNode head = null;
    for (int carry = 0; !s1.isEmpty() || !s2.isEmpty() || carry != 0; ) {
        int sum = carry + (s1.isEmpty() ? 0 : s1.pop()) + (s2.isEmpty() ? 0 : s2.pop());
        head = new ListNode(sum % 10, head);           // prepend
        carry = sum / 10;
    }
    return head;
}
```

*Time O(m + n), space O(m + n).* Stacks give the digits least significant first without modifying the inputs; prepending builds the answer in the right order.

**313. Copy List with Random Pointer**  
Deep-copy a list whose nodes also have a `random` pointer.

```java
static class Node { int val; Node next, random; Node(int v) { val = v; } }

public Node copyRandomList(Node head) {
    for (Node cur = head; cur != null; cur = cur.next.next) {      // 1. interleave copies: A A' B B'
        Node copy = new Node(cur.val);
        copy.next = cur.next;
        cur.next = copy;
    }
    for (Node cur = head; cur != null; cur = cur.next.next)         // 2. copy.random = original.random's copy
        if (cur.random != null) cur.next.random = cur.random.next;
    Node dummy = new Node(0), tail = dummy;
    for (Node cur = head; cur != null; cur = cur.next) {            // 3. split the lists
        tail = tail.next = cur.next;
        cur.next = cur.next.next;
    }
    return dummy.next;
}
```

*Time O(n), space O(1)* besides the copy. Placing each copy right after its original means "the copy of X" is `X.next`, which replaces the usual HashMap from original to copy (O(n) extra space).

**314. Intersection of Two Linked Lists**  
Node where two lists merge, or null.

```java
public ListNode getIntersectionNode(ListNode a, ListNode b) {
    ListNode p = a, q = b;
    while (p != q) {
        p = p == null ? b : p.next;
        q = q == null ? a : q.next;
    }
    return p;
}
```

*Time O(m + n), space O(1).* Each pointer walks both lists, so both travel `m + n` nodes and reach the junction (or null together) on the same step.

**315. Remove Linked List Elements**  
Remove all nodes with value `val`.

```java
public ListNode removeElements(ListNode head, int val) {
    ListNode dummy = new ListNode(0, head);
    for (ListNode cur = dummy; cur.next != null; ) {
        if (cur.next.val == val) cur.next = cur.next.next; else cur = cur.next;
    }
    return dummy.next;
}
```

*Time O(n), space O(1).*

**316. Remove Duplicates from Sorted List**  
Keep one copy of each value.

```java
public ListNode deleteDuplicates(ListNode head) {
    for (ListNode cur = head; cur != null && cur.next != null; ) {
        if (cur.val == cur.next.val) cur.next = cur.next.next; else cur = cur.next;
    }
    return head;
}
```

*Time O(n), space O(1).*

**317. Remove Duplicates from Sorted List II**  
Remove every value that appears more than once.

```java
public ListNode deleteDuplicatesII(ListNode head) {
    ListNode dummy = new ListNode(0, head), prev = dummy;
    while (head != null) {
        if (head.next != null && head.val == head.next.val) {
            while (head.next != null && head.val == head.next.val) head = head.next;
            prev.next = head.next;                     // skip the whole run
        } else prev = prev.next;
        head = head.next;
    }
    return dummy.next;
}
```

*Time O(n), space O(1).*

**318. Rotate List**  
Rotate the list right by `k` places.

```java
public ListNode rotateRight(ListNode head, int k) {
    if (head == null) return null;
    int n = 1;
    ListNode tail = head;
    while (tail.next != null) { tail = tail.next; n++; }
    k %= n;
    if (k == 0) return head;
    tail.next = head;                                  // close the ring
    ListNode newTail = head;
    for (int i = 0; i < n - k - 1; i++) newTail = newTail.next;
    ListNode newHead = newTail.next;
    newTail.next = null;
    return newHead;
}
```

*Time O(n), space O(1).* `k % n` avoids walking around the ring many times when k is huge.

**319. Swap Nodes in Pairs**  
Swap every two adjacent nodes.

```java
public ListNode swapPairs(ListNode head) {
    ListNode dummy = new ListNode(0, head), prev = dummy;
    while (prev.next != null && prev.next.next != null) {
        ListNode a = prev.next, b = a.next;
        a.next = b.next;
        b.next = a;
        prev.next = b;
        prev = a;
    }
    return dummy.next;
}
```

*Time O(n), space O(1).*

**320. Reverse Nodes in k-Group**  
Reverse every k consecutive nodes; leave a short tail as is.

```java
public ListNode reverseKGroup(ListNode head, int k) {
    ListNode dummy = new ListNode(0, head), groupPrev = dummy;
    while (true) {
        ListNode kth = groupPrev;
        for (int i = 0; i < k && kth != null; i++) kth = kth.next;
        if (kth == null) break;
        ListNode groupNext = kth.next, prev = groupNext, cur = groupPrev.next;
        while (cur != groupNext) { ListNode next = cur.next; cur.next = prev; prev = cur; cur = next; }
        ListNode first = groupPrev.next;
        groupPrev.next = kth;
        groupPrev = first;
    }
    return dummy.next;
}
```

*Time O(n), space O(1).* Each node is visited twice: once while checking that k nodes remain, once while reversing.

**321. Partition List**  
Put nodes less than `x` before the others, keeping relative order.

```java
public ListNode partition(ListNode head, int x) {
    ListNode lessHead = new ListNode(), moreHead = new ListNode(), less = lessHead, more = moreHead;
    for (; head != null; head = head.next) {
        if (head.val < x) less = less.next = head; else more = more.next = head;
    }
    more.next = null;
    less.next = moreHead.next;
    return lessHead.next;
}
```

*Time O(n), space O(1).* Two dummy-headed lists collect the nodes, then get joined.

**322. Odd Even Linked List**  
Group odd-position nodes before even-position nodes.

```java
public ListNode oddEvenList(ListNode head) {
    if (head == null) return null;
    ListNode odd = head, even = head.next, evenHead = even;
    while (even != null && even.next != null) {
        odd = odd.next = even.next;
        even = even.next = odd.next;
    }
    odd.next = evenHead;
    return head;
}
```

*Time O(n), space O(1).*

**323. Sort List**  
Sort a linked list in O(n log n).

```java
public ListNode sortList(ListNode head) {
    if (head == null || head.next == null) return head;
    ListNode slow = head, fast = head.next;
    while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; }
    ListNode right = slow.next;
    slow.next = null;
    return mergeLists(sortList(head), sortList(right));
}

private ListNode mergeLists(ListNode a, ListNode b) {
    ListNode dummy = new ListNode(), t = dummy;
    while (a != null && b != null) {
        if (a.val <= b.val) { t.next = a; a = a.next; } else { t.next = b; b = b.next; }
        t = t.next;
    }
    t.next = a != null ? a : b;
    return dummy.next;
}
```

*Time O(n log n), space O(log n)* for the recursion. Merge sort suits lists because merging needs no random access and no extra array. A bottom-up merge sort gets the space down to O(1).

**324. Insertion Sort List**  
Sort using insertion sort.

```java
public ListNode insertionSortList(ListNode head) {
    ListNode dummy = new ListNode(Integer.MIN_VALUE);
    while (head != null) {
        ListNode next = head.next, pos = dummy;
        while (pos.next != null && pos.next.val < head.val) pos = pos.next;
        head.next = pos.next;
        pos.next = head;
        head = next;
    }
    return dummy.next;
}
```

*Time O(n²), space O(1).* Each insertion may scan the whole sorted part.

**325. Flatten a Multilevel Doubly Linked List**  
Nodes have `child` lists; flatten depth-first into one level.

```java
static class Node { int val; Node prev, next, child; Node(int v) { val = v; } }

public Node flatten(Node head) {
    for (Node cur = head; cur != null; cur = cur.next) {
        if (cur.child == null) continue;
        Node tail = cur.child;
        while (tail.next != null) tail = tail.next;      // end of the child list
        tail.next = cur.next;
        if (cur.next != null) cur.next.prev = tail;
        cur.next = cur.child;
        cur.child.prev = cur;
        cur.child = null;
    }
    return head;
}
```

*Time O(n), space O(1).* Splicing each child list in place and continuing from it flattens deeper levels later. Each node is walked at most twice (once while finding a tail, once by `cur`).

**326. Delete Node in a Linked List**  
Delete a given node (not the tail) without access to the head.

```java
public void deleteNode(ListNode node) {
    node.val = node.next.val;
    node.next = node.next.next;
}
```

*Time O(1), space O(1).* Copy the next node's value into this one and unlink the next node instead.

**327. Convert Binary Number in a Linked List to Integer**  
The list holds bits, most significant first.

```java
public int getDecimalValue(ListNode head) {
    int v = 0;
    for (; head != null; head = head.next) v = (v << 1) | head.val;
    return v;
}
```

*Time O(n), space O(1).*

**328. Split Linked List in Parts**  
Split into `k` parts with sizes differing by at most one, larger parts first.

```java
public ListNode[] splitListToParts(ListNode head, int k) {
    int n = 0;
    for (ListNode p = head; p != null; p = p.next) n++;
    ListNode[] parts = new ListNode[k];
    ListNode cur = head;
    for (int i = 0; i < k && cur != null; i++) {
        parts[i] = cur;
        int size = n / k + (i < n % k ? 1 : 0);
        for (int j = 1; j < size; j++) cur = cur.next;
        ListNode next = cur.next;
        cur.next = null;
        cur = next;
    }
    return parts;
}
```

*Time O(n + k), space O(k)* for the result array.

**329. Remove Zero Sum Consecutive Nodes from Linked List**  
Repeatedly delete consecutive runs that sum to zero.

```java
public ListNode removeZeroSumSublists(ListNode head) {
    ListNode dummy = new ListNode(0, head);
    Map<Integer, ListNode> lastWithPrefix = new HashMap<>();
    int sum = 0;
    for (ListNode p = dummy; p != null; p = p.next) lastWithPrefix.put(sum += p.val, p);
    sum = 0;
    for (ListNode p = dummy; p != null; p = p.next) p.next = lastWithPrefix.get(sum += p.val).next;
    return dummy.next;
}
```

*Time O(n), space O(n).* Equal prefix sums mean the nodes between them sum to zero. Jumping from each node to the **last** node with the same prefix skips all such runs in one pass.

**330. Delete the Middle Node of a Linked List**  
Delete node `n / 2` (0-indexed).

```java
public ListNode deleteMiddle(ListNode head) {
    if (head.next == null) return null;
    ListNode slow = head, fast = head.next.next;
    while (fast != null && fast.next != null) { slow = slow.next; fast = fast.next.next; }
    slow.next = slow.next.next;
    return head;
}
```

*Time O(n), space O(1).* Giving `fast` a head start stops `slow` one node before the middle.

**331. Maximum Twin Sum of a Linked List**  
Max of `node[i] + node[n-1-i]` for an even-length list.

```java
public int pairSum(ListNode head) {
    ListNode slow = head, fast = head, prev = null;
    while (fast != null) {                              // reverse the first half while finding the middle
        fast = fast.next.next;
        ListNode next = slow.next;
        slow.next = prev;
        prev = slow;
        slow = next;
    }
    int best = 0;
    for (; slow != null; slow = slow.next, prev = prev.next) best = Math.max(best, slow.val + prev.val);
    return best;
}
```

*Time O(n), space O(1).* Reversing the first half on the way to the middle lines up twins, which are then walked together.

**332. Swapping Nodes in a Linked List**  
Swap the values of the k-th node from the start and the k-th from the end.

```java
public ListNode swapNodes(ListNode head, int k) {
    ListNode first = head;
    for (int i = 1; i < k; i++) first = first.next;
    ListNode second = head;
    for (ListNode fast = first; fast.next != null; fast = fast.next) second = second.next;
    int t = first.val; first.val = second.val; second.val = t;
    return head;
}
```

*Time O(n), space O(1).* When the runner started at the k-th node reaches the tail, the trailing pointer is k from the end.

**333. Merge In Between Linked Lists**  
Replace nodes `a..b` of `list1` with `list2`.

```java
public ListNode mergeInBetween(ListNode list1, int a, int b, ListNode list2) {
    ListNode before = list1;
    for (int i = 1; i < a; i++) before = before.next;
    ListNode after = before;
    for (int i = a; i <= b + 1; i++) after = after.next;
    before.next = list2;
    while (list2.next != null) list2 = list2.next;
    list2.next = after;
    return list1;
}
```

*Time O(n + m), space O(1).*

**334. Linked List Components**  
Count connected runs of nodes whose values are in `nums`.

```java
public int numComponents(ListNode head, int[] nums) {
    Set<Integer> set = new HashSet<>();
    for (int x : nums) set.add(x);
    int count = 0;
    for (; head != null; head = head.next)
        if (set.contains(head.val) && (head.next == null || !set.contains(head.next.val))) count++;
    return count;
}
```

*Time O(n + m), space O(m).* Count the ends of runs.

**335. Plus One Linked List**  
Add one to a number stored most significant digit first.

```java
public ListNode plusOneList(ListNode head) {
    ListNode dummy = new ListNode(0, head), lastNotNine = dummy;
    for (ListNode p = head; p != null; p = p.next) if (p.val != 9) lastNotNine = p;
    lastNotNine.val++;
    for (ListNode p = lastNotNine.next; p != null; p = p.next) p.val = 0;
    return dummy.val == 1 ? dummy : head;
}
```

*Time O(n), space O(1).* Only the trailing 9s change to 0, and the digit before them gets the carry; the dummy absorbs an all-9s overflow.

**336. Insert into a Sorted Circular Linked List**  
Insert a value into a sorted circular list, given any node.

```java
static class Node { int val; Node next; Node(int v) { val = v; } Node(int v, Node n) { val = v; next = n; } }

public Node insert(Node head, int insertVal) {
    Node node = new Node(insertVal);
    if (head == null) { node.next = node; return node; }
    Node cur = head;
    while (true) {
        boolean inside = cur.val <= insertVal && insertVal <= cur.next.val;
        boolean atSeam = cur.val > cur.next.val && (insertVal >= cur.val || insertVal <= cur.next.val);
        if (inside || atSeam || cur.next == head) break;
        cur = cur.next;
    }
    node.next = cur.next;
    cur.next = node;
    return head;
}
```

*Time O(n), space O(1).* Either the value fits between two neighbours, or at the max-to-min seam; if neither happens in a full lap (all equal values), anywhere works.

**337. Double a Number Represented as a Linked List**  
Double the number (most significant digit first).

```java
public ListNode doubleIt(ListNode head) {
    if (head.val >= 5) head = new ListNode(0, head);       // room for the final carry
    for (ListNode p = head; p != null; p = p.next) {
        p.val = p.val * 2 % 10;
        if (p.next != null && p.next.val >= 5) p.val++;    // carry from the next digit
    }
    return head;
}
```

*Time O(n), space O(1).* A digit receives a carry exactly when the next digit is ≥ 5, so one forward pass is enough.

**338. Remove Nodes From Linked List**  
Remove every node that has a strictly greater value somewhere to its right.

```java
public ListNode removeNodes(ListNode head) {
    ListNode rev = reverseAll(head), cur = rev;
    while (cur.next != null) {
        if (cur.next.val < cur.val) cur.next = cur.next.next; else cur = cur.next;
    }
    return reverseAll(rev);
}

private ListNode reverseAll(ListNode h) {
    ListNode prev = null;
    while (h != null) { ListNode n = h.next; h.next = prev; prev = h; h = n; }
    return prev;
}
```

*Time O(n), space O(1).* Reversed, the rule becomes "remove a node smaller than the running maximum before it", which one pass handles.

**339. Merge Nodes in Between Zeros**  
The list starts and ends with 0; replace each run between zeros with one node holding its sum.

```java
public ListNode mergeNodes(ListNode head) {
    ListNode dummy = new ListNode(), tail = dummy;
    int sum = 0;
    for (ListNode p = head.next; p != null; p = p.next) {
        if (p.val == 0) { tail = tail.next = new ListNode(sum); sum = 0; }
        else sum += p.val;
    }
    return dummy.next;
}
```

*Time O(n), space O(k)* for the k output nodes. Each zero closes a run, so one pass with a running sum builds the result.

**340. Insert Greatest Common Divisors in Linked List**  
Between every pair of adjacent nodes, insert a node holding their GCD.

```java
public ListNode insertGreatestCommonDivisors(ListNode head) {
    for (ListNode p = head; p.next != null; p = p.next.next) p.next = new ListNode(gcd(p.val, p.next.val), p.next);
    return head;
}

private int gcd(int a, int b) { return b == 0 ? a : gcd(b, a % b); }
```

*Time O(n log V), space O(1)* beyond the new nodes. Euclid's algorithm takes O(log V) steps for values up to V.

**341. Delete N Nodes After M Nodes**  
Keep m nodes, delete n nodes, repeat.

```java
public ListNode deleteNodes(ListNode head, int m, int n) {
    for (ListNode cur = head; cur != null; ) {
        for (int i = 1; i < m && cur != null; i++) cur = cur.next;
        if (cur == null) break;
        ListNode skip = cur.next;
        for (int i = 0; i < n && skip != null; i++) skip = skip.next;
        cur.next = skip;
        cur = skip;
    }
    return head;
}
```

*Time O(L), space O(1).*

**342. Find the Duplicate Number**  
`n + 1` values in `1..n`, one repeated; find it without modifying the array, in O(1) space.

```java
public int findDuplicate(int[] nums) {
    int slow = nums[0], fast = nums[0];
    do { slow = nums[slow]; fast = nums[nums[fast]]; } while (slow != fast);
    for (slow = nums[0]; slow != fast; ) { slow = nums[slow]; fast = nums[fast]; }
    return slow;
}
```

*Time O(n), space O(1).* Read `i → nums[i]` as a "next" pointer. Two indices point at the duplicate value, so the walk from index 0 enters a cycle whose entry is the duplicate; Floyd's algorithm finds that entry exactly as in Linked List Cycle II.

**343. Happy Number**  
Repeatedly replace a number by the sum of the squares of its digits; does it reach 1?

```java
public boolean isHappy(int n) {
    int slow = n, fast = next(n);
    while (fast != 1 && slow != fast) { slow = next(slow); fast = next(next(fast)); }
    return fast == 1;
}

private int next(int n) {
    int s = 0;
    for (; n > 0; n /= 10) s += (n % 10) * (n % 10);
    return s;
}
```

*Time O(log n), space O(1).* After one step, any number with d digits becomes at most 81·d, so values quickly fall below a few hundred and the sequence either hits 1 or cycles there. Floyd detects the cycle without a set of seen numbers.

**344. Circular Array Loop**  
Is there a cycle of length > 1 that moves in a single direction in a circular array of jumps?

```java
public boolean circularArrayLoop(int[] nums) {
    int n = nums.length;
    for (int i = 0; i < n; i++) {
        if (nums[i] == 0) continue;
        int slow = i, fast = i;
        boolean forward = nums[i] > 0;
        while (true) {
            slow = step(nums, slow, forward);
            if (slow < 0) break;
            fast = step(nums, fast, forward);
            if (fast < 0) break;
            fast = step(nums, fast, forward);
            if (fast < 0) break;
            if (slow == fast) {
                if (step(nums, slow, forward) == slow) break;     // a self-loop of length 1
                return true;
            }
        }
        for (int j = i; nums[j] != 0 && (nums[j] > 0) == forward; ) {   // mark this path dead
            int next = ((j + nums[j]) % n + n) % n;
            nums[j] = 0;
            j = next;
        }
    }
    return false;
}

private int step(int[] nums, int i, boolean forward) {
    if (nums[i] == 0 || (nums[i] > 0) != forward) return -1;
    return ((i + nums[i]) % nums.length + nums.length) % nums.length;
}
```

*Time O(n), space O(1).* Floyd's detection per start, but every element on a failed path is zeroed so it's never explored again; each element is visited a constant number of times overall.

**345. Linked List Random Node**  
Return a uniformly random node's value from a list of unknown length.

```java
class RandomNodePicker {
    private final ListNode head;
    private final Random random = new Random();

    RandomNodePicker(ListNode head) { this.head = head; }

    public int getRandom() {
        int chosen = 0, seen = 0;
        for (ListNode p = head; p != null; p = p.next)
            if (random.nextInt(++seen) == 0) chosen = p.val;   // keep the i-th node with probability 1/i
        return chosen;
    }
}
```

*O(n) per call, O(1) space.* Reservoir sampling: node i is chosen with probability 1/i and survives each later node j with probability (j−1)/j; the product telescopes to 1/n for everyone. (LeetCode names the class `Solution`.)

## Stacks

### How the Pattern Works

A stack is the right tool whenever the most recent unfinished thing must be dealt with first: an opening bracket waiting for its match, an operator waiting for its operands, a directory you may need to leave with `..`, a nested string waiting for its repeat count. Push when something opens, pop when it closes.

In Java, use `ArrayDeque` as a stack (`push`, `pop`, `peek`). The legacy `Stack` class extends `Vector`, so every call is synchronized for no benefit. When the stack holds primitives and its size is bounded by n, a plain `int[]` with a top index is faster still.

**Signals:** matching brackets, nested structures, "evaluate an expression", "undo", "remove adjacent duplicates", "simplify path", parsing.

**Why the complexity is what it is:** each element is pushed once and popped at most once, so even when a `while` loop pops several items in a row, the total number of pops over the whole run is at most n: O(n) time. The stack can hold all n elements in the worst case (for example, all opening brackets), so space is O(n).

### Problems

**346. Valid Parentheses**  
Are the brackets `()[]{}` balanced and properly nested?

```java
public boolean isValid(String s) {
    Deque<Character> stack = new ArrayDeque<>();
    for (char c : s.toCharArray()) {
        if (c == '(') stack.push(')');
        else if (c == '[') stack.push(']');
        else if (c == '{') stack.push('}');
        else if (stack.isEmpty() || stack.pop() != c) return false;
    }
    return stack.isEmpty();
}
```

*Time O(n), space O(n).* Pushing the expected closing bracket makes the match check a single comparison.

**347. Min Stack**  
Stack with `push`, `pop`, `top` and `getMin`, all O(1).

```java
class MinStack {
    private final Deque<int[]> stack = new ArrayDeque<>();     // {value, min so far}

    public void push(int val) { stack.push(new int[]{val, stack.isEmpty() ? val : Math.min(val, stack.peek()[1])}); }
    public void pop() { stack.pop(); }
    public int top() { return stack.peek()[0]; }
    public int getMin() { return stack.peek()[1]; }
}
```

*All operations O(1), space O(n).* Each entry remembers the minimum of everything beneath it, so popping restores the previous minimum automatically.

**348. Evaluate Reverse Polish Notation**  
Evaluate a postfix expression.

```java
public int evalRPN(String[] tokens) {
    Deque<Integer> stack = new ArrayDeque<>();
    for (String t : tokens) {
        switch (t) {
            case "+" -> stack.push(stack.pop() + stack.pop());
            case "*" -> stack.push(stack.pop() * stack.pop());
            case "-" -> { int b = stack.pop(), a = stack.pop(); stack.push(a - b); }
            case "/" -> { int b = stack.pop(), a = stack.pop(); stack.push(a / b); }
            default -> stack.push(Integer.parseInt(t));
        }
    }
    return stack.pop();
}
```

*Time O(n), space O(n).* Operands are pushed; an operator pops its two operands (second operand first) and pushes the result. Java's integer division truncates toward zero, which is what the problem asks for.

**349. Decode String**  
Decode `k[encoded]` patterns, e.g. `3[a2[c]]` → `accaccacc`.

```java
public String decodeString(String s) {
    Deque<Integer> counts = new ArrayDeque<>();
    Deque<StringBuilder> outer = new ArrayDeque<>();
    StringBuilder cur = new StringBuilder();
    int k = 0;
    for (char c : s.toCharArray()) {
        if (Character.isDigit(c)) k = k * 10 + (c - '0');
        else if (c == '[') { counts.push(k); outer.push(cur); cur = new StringBuilder(); k = 0; }
        else if (c == ']') { String inner = cur.toString(); cur = outer.pop().append(inner.repeat(counts.pop())); }
        else cur.append(c);
    }
    return cur.toString();
}
```

*Time O(output length), space O(output length).* Each `[` saves the string built so far and its repeat count; each `]` restores it with the repeated inner part appended.

**350. Simplify Path**  
Canonicalise a Unix-style absolute path.

```java
public String simplifyPath(String path) {
    Deque<String> dirs = new ArrayDeque<>();
    for (String part : path.split("/")) {
        if (part.equals("..")) { if (!dirs.isEmpty()) dirs.pollLast(); }
        else if (!part.isEmpty() && !part.equals(".")) dirs.addLast(part);
    }
    return "/" + String.join("/", dirs);
}
```

*Time O(n), space O(n).* `..` pops the last directory; using the deque from its tail means the final join runs in the original order.

**351. Basic Calculator**  
Evaluate an expression with `+`, `-`, parentheses and spaces.

```java
public int calculate(String s) {
    Deque<Integer> stack = new ArrayDeque<>();
    int result = 0, sign = 1, num = 0;
    for (char c : s.toCharArray()) {
        if (Character.isDigit(c)) num = num * 10 + (c - '0');
        else if (c == '+' || c == '-') { result += sign * num; num = 0; sign = c == '+' ? 1 : -1; }
        else if (c == '(') { stack.push(result); stack.push(sign); result = 0; sign = 1; }
        else if (c == ')') {
            result += sign * num; num = 0;
            result = stack.pop() * result + stack.pop();      // sign before '(' then result before '('
        }
    }
    return result + sign * num;
}
```

*Time O(n), space O(n).* Without `*` and `/`, the only state is a running total and a sign. A parenthesis saves both and starts fresh; the closing one folds the inner result back in.

**352. Basic Calculator II**  
Evaluate `+ - * /` with precedence (no parentheses).

```java
public int calculateII(String s) {
    int result = 0, last = 0, num = 0;
    char op = '+';
    for (int i = 0; i < s.length(); i++) {
        char c = s.charAt(i);
        if (Character.isDigit(c)) num = num * 10 + (c - '0');
        if ((!Character.isDigit(c) && c != ' ') || i == s.length() - 1) {
            switch (op) {
                case '+' -> { result += last; last = num; }
                case '-' -> { result += last; last = -num; }
                case '*' -> last *= num;
                case '/' -> last /= num;
            }
            op = c;
            num = 0;
        }
    }
    return result + last;
}
```

*Time O(n), space O(1).* A stack would hold signed terms; but only the last term can still be multiplied or divided, so one variable (`last`) replaces the stack.

**353. Basic Calculator III**  
Evaluate `+ - * /` with parentheses.

```java
private int pos;

public int calculateIII(String s) { pos = 0; return eval(s); }

private int eval(String s) {
    int result = 0, last = 0, num = 0;
    char op = '+';
    while (pos < s.length()) {
        char c = s.charAt(pos++);
        if (Character.isDigit(c)) num = num * 10 + (c - '0');
        else if (c == '(') num = eval(s);                       // evaluate the group as one number
        if (c == '+' || c == '-' || c == '*' || c == '/' || c == ')' || pos == s.length()) {
            switch (op) {
                case '+' -> { result += last; last = num; }
                case '-' -> { result += last; last = -num; }
                case '*' -> last *= num;
                case '/' -> last /= num;
            }
            op = c;
            num = 0;
            if (c == ')') break;
        }
    }
    return result + last;
}
```

*Time O(n), space O(depth)* for the recursion. Each parenthesised group is evaluated recursively and treated as a number by the enclosing level; the call stack plays the role of the explicit stack.

**354. Implement Queue using Stacks**  
FIFO queue from two stacks.

```java
class MyQueue {
    private final Deque<Integer> in = new ArrayDeque<>(), out = new ArrayDeque<>();

    public void push(int x) { in.push(x); }
    public int pop() { peek(); return out.pop(); }
    public int peek() {
        if (out.isEmpty()) while (!in.isEmpty()) out.push(in.pop());
        return out.peek();
    }
    public boolean empty() { return in.isEmpty() && out.isEmpty(); }
}
```

*Amortised O(1) per operation, space O(n).* An element moves from `in` to `out` exactly once, so although one `peek` may move many elements, n operations cost O(n) in total.

**355. Implement Stack using Queues**  
LIFO stack from one queue.

```java
class MyStack {
    private final Queue<Integer> q = new ArrayDeque<>();

    public void push(int x) {
        q.add(x);
        for (int i = 1; i < q.size(); i++) q.add(q.remove());   // rotate x to the front
    }
    public int pop() { return q.remove(); }
    public int top() { return q.peek(); }
    public boolean empty() { return q.isEmpty(); }
}
```

*`push` O(n), others O(1), space O(n).* Rotating after each push keeps the newest element at the front.

**356. Longest Valid Parentheses**  
Length of the longest well-formed parentheses substring.

```java
public int longestValidParentheses(String s) {
    Deque<Integer> stack = new ArrayDeque<>();
    stack.push(-1);                                   // index before the current valid run
    int best = 0;
    for (int i = 0; i < s.length(); i++) {
        if (s.charAt(i) == '(') stack.push(i);
        else {
            stack.pop();
            if (stack.isEmpty()) stack.push(i);       // unmatched ')' becomes the new base
            else best = Math.max(best, i - stack.peek());
        }
    }
    return best;
}
```

*Time O(n), space O(n).* The stack holds indices of unmatched characters; the distance to the nearest unmatched index is the length of the valid run ending here. (A two-pass counter version needs O(1) space.)

**357. Minimum Remove to Make Valid Parentheses**  
Remove the fewest parentheses to make the string valid.

```java
public String minRemoveToMakeValid(String s) {
    StringBuilder sb = new StringBuilder(s);
    Deque<Integer> open = new ArrayDeque<>();
    for (int i = 0; i < sb.length(); i++) {
        if (sb.charAt(i) == '(') open.push(i);
        else if (sb.charAt(i) == ')') { if (open.isEmpty()) sb.setCharAt(i, '*'); else open.pop(); }
    }
    while (!open.isEmpty()) sb.setCharAt(open.pop(), '*');
    return sb.toString().replace("*", "");
}
```

*Time O(n), space O(n).* Unmatched `)` are found on the way; the `(` left on the stack are the unmatched openers. Marking then deleting in one final pass avoids repeated O(n) deletions.

**358. Minimum Add to Make Parentheses Valid**  
Minimum insertions to make the string valid.

```java
public int minAddToMakeValid(String s) {
    int open = 0, add = 0;
    for (char c : s.toCharArray()) {
        if (c == '(') open++;
        else if (open > 0) open--;
        else add++;
    }
    return open + add;
}
```

*Time O(n), space O(1).* With one bracket type the stack collapses to a counter.

**359. Score of Parentheses**  
`()` = 1, `AB` = A + B, `(A)` = 2A.

```java
public int scoreOfParentheses(String s) {
    int score = 0, depth = 0;
    for (int i = 0; i < s.length(); i++) {
        if (s.charAt(i) == '(') depth++;
        else {
            depth--;
            if (s.charAt(i - 1) == '(') score += 1 << depth;    // each "()" counts 2^depth
        }
    }
    return score;
}
```

*Time O(n), space O(1).* Expanding the rules shows every innermost `()` contributes `2^depth`.

**360. Remove All Adjacent Duplicates In String**  
Repeatedly remove adjacent equal pairs.

```java
public String removeDuplicatesAdjacent(String s) {
    StringBuilder sb = new StringBuilder();
    for (char c : s.toCharArray()) {
        if (sb.length() > 0 && sb.charAt(sb.length() - 1) == c) sb.deleteCharAt(sb.length() - 1);
        else sb.append(c);
    }
    return sb.toString();
}
```

*Time O(n), space O(n).* The `StringBuilder` is the stack; deleting the last character is O(1).

**361. Remove All Adjacent Duplicates in String II**  
Repeatedly remove `k` adjacent equal characters.

```java
public String removeDuplicatesK(String s, int k) {
    char[] chars = new char[s.length()];
    int[] counts = new int[s.length()];
    int top = 0;
    for (char c : s.toCharArray()) {
        if (top > 0 && chars[top - 1] == c) { if (++counts[top - 1] == k) top--; }
        else { chars[top] = c; counts[top++] = 1; }
    }
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < top; i++) sb.append(String.valueOf(chars[i]).repeat(counts[i]));
    return sb.toString();
}
```

*Time O(n), space O(n).* The stack stores (character, run length) so a run of k is removed in O(1).

**362. Make The String Great**  
Remove adjacent pairs like "aA" or "Bb" until none remain.

```java
public String makeGood(String s) {
    StringBuilder sb = new StringBuilder();
    for (char c : s.toCharArray()) {
        int n = sb.length();
        if (n > 0 && Math.abs(sb.charAt(n - 1) - c) == 32) sb.deleteCharAt(n - 1);   // 'a' - 'A' == 32
        else sb.append(c);
    }
    return sb.toString();
}
```

*Time O(n), space O(n).*

**363. Removing Stars From a String**  
Each `*` deletes the closest non-star character to its left.

```java
public String removeStars(String s) {
    StringBuilder sb = new StringBuilder();
    for (char c : s.toCharArray()) { if (c == '*') sb.setLength(sb.length() - 1); else sb.append(c); }
    return sb.toString();
}
```

*Time O(n), space O(n).*

**364. Asteroid Collision**  
Asteroids move right (+) or left (−); the smaller explodes on collision. Return the survivors.

```java
public int[] asteroidCollision(int[] asteroids) {
    int[] stack = new int[asteroids.length];
    int top = 0;
    for (int a : asteroids) {
        boolean alive = true;
        while (alive && a < 0 && top > 0 && stack[top - 1] > 0) {
            if (stack[top - 1] < -a) top--;                     // right-mover explodes, keep going
            else { if (stack[top - 1] == -a) top--; alive = false; }
        }
        if (alive) stack[top++] = a;
    }
    return Arrays.copyOf(stack, top);
}
```

*Time O(n), space O(n).* Only a left-mover meeting right-movers on the stack collides. Each asteroid is pushed and popped at most once.

**365. Validate Stack Sequences**  
Could `popped` result from pushing `pushed` in order and popping at some points?

```java
public boolean validateStackSequences(int[] pushed, int[] popped) {
    int top = 0, j = 0;
    for (int x : pushed) {
        pushed[top++] = x;                              // reuse pushed[] as the stack
        while (top > 0 && pushed[top - 1] == popped[j]) { top--; j++; }
    }
    return top == 0;
}
```

*Time O(n), space O(1).* Simulate greedily: pop whenever the top matches the next expected pop, which is always safe.

**366. Exclusive Time of Functions**  
From start/end logs of a single-threaded CPU, compute each function's exclusive time.

```java
public int[] exclusiveTime(int n, List<String> logs) {
    int[] res = new int[n];
    Deque<Integer> stack = new ArrayDeque<>();
    int prev = 0;
    for (String log : logs) {
        String[] p = log.split(":");
        int id = Integer.parseInt(p[0]), t = Integer.parseInt(p[2]);
        if (p[1].equals("start")) {
            if (!stack.isEmpty()) res[stack.peek()] += t - prev;
            stack.push(id);
            prev = t;
        } else {
            res[stack.pop()] += t - prev + 1;           // end timestamps are inclusive
            prev = t + 1;
        }
    }
    return res;
}
```

*Time O(L), space O(n)* for L log lines. The stack top is the running function; each event charges elapsed time to it.

**367. Baseball Game**  
Apply score operations: integer, `+`, `D`, `C`.

```java
public int calPoints(String[] operations) {
    int[] stack = new int[operations.length];
    int top = 0;
    for (String op : operations) {
        switch (op) {
            case "+" -> { stack[top] = stack[top - 1] + stack[top - 2]; top++; }
            case "D" -> { stack[top] = 2 * stack[top - 1]; top++; }
            case "C" -> top--;
            default -> stack[top++] = Integer.parseInt(op);
        }
    }
    int sum = 0;
    for (int i = 0; i < top; i++) sum += stack[i];
    return sum;
}
```

*Time O(n), space O(n).*

**368. Crawler Log Folder**  
Minimum operations to return to the main folder after a series of `cd`-like logs.

```java
public int minOperationsLogs(String[] logs) {
    int depth = 0;
    for (String l : logs) {
        if (l.equals("../")) depth = Math.max(0, depth - 1);
        else if (!l.equals("./")) depth++;
    }
    return depth;
}
```

*Time O(n), space O(1).* Only the stack's height matters, so a counter replaces it.

**369. Remove Outermost Parentheses**  
Remove the outermost parentheses of every primitive group.

```java
public String removeOuterParentheses(String s) {
    StringBuilder sb = new StringBuilder();
    int depth = 0;
    for (char c : s.toCharArray()) {
        if (c == '(' && depth++ > 0) sb.append(c);
        if (c == ')' && --depth > 0) sb.append(c);
    }
    return sb.toString();
}
```

*Time O(n), space O(n).* A character is outermost exactly when it opens at depth 0 or closes back to depth 0.

**370. Maximum Nesting Depth of the Parentheses**  
Max depth of a valid parentheses string.

```java
public int maxDepth(String s) {
    int depth = 0, best = 0;
    for (char c : s.toCharArray()) {
        if (c == '(') best = Math.max(best, ++depth);
        else if (c == ')') depth--;
    }
    return best;
}
```

*Time O(n), space O(1).*

**371. Reverse Substrings Between Each Pair of Parentheses**  
Reverse each bracketed substring, innermost first, and drop the brackets.

```java
public String reverseParentheses(String s) {
    int n = s.length();
    int[] pair = new int[n];
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i < n; i++) {
        if (s.charAt(i) == '(') stack.push(i);
        else if (s.charAt(i) == ')') { int j = stack.pop(); pair[i] = j; pair[j] = i; }
    }
    StringBuilder sb = new StringBuilder();
    for (int i = 0, dir = 1; i < n; i += dir) {
        if (s.charAt(i) == '(' || s.charAt(i) == ')') { i = pair[i]; dir = -dir; }   // teleport and turn around
        else sb.append(s.charAt(i));
    }
    return sb.toString();
}
```

*Time O(n), space O(n).* Instead of reversing repeatedly (O(n²)), walk the string: at a bracket, jump to its partner and reverse direction. Each character is read once.

**372. Check If Word Is Valid After Substitutions**  
Can the string be built by inserting "abc" repeatedly into an empty string?

```java
public boolean isValidABC(String s) {
    StringBuilder stack = new StringBuilder();
    for (char c : s.toCharArray()) {
        stack.append(c);
        int n = stack.length();
        if (n >= 3 && stack.substring(n - 3).equals("abc")) stack.setLength(n - 3);
    }
    return stack.length() == 0;
}
```

*Time O(n), space O(n).* Undo insertions as soon as an "abc" forms at the top of the stack.

**373. Minimum Insertions to Balance a Parentheses String**  
Each `(` must be closed by `))`. Minimum insertions to balance.

```java
public int minInsertions(String s) {
    int need = 0, add = 0;                       // need = ')' still required
    for (int i = 0; i < s.length(); i++) {
        if (s.charAt(i) == '(') {
            if (need % 2 == 1) { add++; need--; }  // a lone ')' must be completed before opening
            need += 2;
        } else {
            if (need == 0) { add++; need = 1; }    // insert a '(' for this ')'
            else need--;
        }
    }
    return add + need;
}
```

*Time O(n), space O(1).* A counter of pending `)` replaces the stack; an odd count before a new `(` means a `)` must be inserted to finish the previous pair.

**374. Ternary Expression Parser**  
Evaluate nested `T?a:b` expressions (right-associative).

```java
public String parseTernary(String expression) {
    Deque<Character> stack = new ArrayDeque<>();
    for (int i = expression.length() - 1; i >= 0; i--) {
        char c = expression.charAt(i);
        if (!stack.isEmpty() && stack.peek() == '?') {
            stack.pop();                                  // '?'
            char yes = stack.pop();
            stack.pop();                                  // ':'
            char no = stack.pop();
            stack.push(c == 'T' ? yes : no);
        } else stack.push(c);
    }
    return String.valueOf(stack.peek());
}
```

*Time O(n), space O(n).* Scanning from the right means both branches are already reduced when their condition arrives.

**375. Flatten Nested List Iterator**  
Iterate over integers in a nested list.

```java
class NestedIterator implements Iterator<Integer> {
    private final Deque<Iterator<NestedInteger>> stack = new ArrayDeque<>();
    private Integer next;

    public NestedIterator(List<NestedInteger> list) { stack.push(list.iterator()); }

    @Override public Integer next() { hasNext(); Integer v = next; next = null; return v; }

    @Override public boolean hasNext() {
        while (next == null && !stack.isEmpty()) {
            if (!stack.peek().hasNext()) { stack.pop(); continue; }
            NestedInteger ni = stack.peek().next();
            if (ni.isInteger()) next = ni.getInteger();
            else stack.push(ni.getList().iterator());
        }
        return next != null;
    }
}
```

*Amortised O(1) per element, space O(depth).* A stack of iterators walks the structure lazily, so memory is bounded by nesting depth rather than total size.

## Monotonic Stack and Monotonic Queue

### How the Pattern Works

A monotonic stack keeps its elements in sorted order (increasing or decreasing) by popping anything that would break the order before pushing. The pops are the useful part: when `x` pops `y` from a decreasing stack, `x` is the **next greater element** of `y`, and the element left beneath `y` is `y`'s **previous greater element**. That answers "next greater", "previous smaller", "how far can this bar extend", and "how many subarrays have this element as their minimum".

A monotonic **deque** does the same for a sliding window: the front holds the best element of the current window, the back pops dominated elements, and the front drops indices that slid out. It gives the window maximum or minimum in O(1) amortised.

**Signals:** "next greater / smaller element", "days until warmer", "largest rectangle", "span", "sum over all subarrays of the min/max", "sliding window maximum", "remove k digits to make the smallest number".

**Why the complexity is what it is:** each index is pushed once and popped at most once, so all the `while` pops together are bounded by n: O(n) time for the whole scan, even though it looks like a nested loop. Space is O(n) for the stack in the worst case (an already-sorted input never pops). Compared with checking every later element for each element, which is O(n²), this is the whole point.

```java
// Template: next greater element to the right, for every index
public int[] nextHigherPrice(int[] prices) {
    int n = prices.length;
    int[] res = new int[n];
    Arrays.fill(res, -1);
    Deque<Integer> stack = new ArrayDeque<>();            // indices, prices decreasing from bottom to top
    for (int i = 0; i < n; i++) {
        while (!stack.isEmpty() && prices[stack.peek()] < prices[i]) res[stack.pop()] = prices[i];
        stack.push(i);
    }
    return res;
}
```

### Problems

**376. Daily Temperatures**  
For each day, how many days until a warmer temperature?

```java
public int[] dailyTemperatures(int[] t) {
    int n = t.length;
    int[] res = new int[n], stack = new int[n];
    int top = 0;
    for (int i = 0; i < n; i++) {
        while (top > 0 && t[stack[top - 1]] < t[i]) { int j = stack[--top]; res[j] = i - j; }
        stack[top++] = i;
    }
    return res;
}
```

*Time O(n), space O(n).* The stack holds days still waiting for a warmer day, in decreasing temperature; today resolves every colder day on top.

**377. Next Greater Element I**  
For each value of `nums1` (a subset of `nums2`), its next greater element in `nums2`.

```java
public int[] nextGreaterElement(int[] nums1, int[] nums2) {
    Map<Integer, Integer> next = new HashMap<>();
    Deque<Integer> stack = new ArrayDeque<>();
    for (int x : nums2) {
        while (!stack.isEmpty() && stack.peek() < x) next.put(stack.pop(), x);
        stack.push(x);
    }
    int[] res = new int[nums1.length];
    for (int i = 0; i < nums1.length; i++) res[i] = next.getOrDefault(nums1[i], -1);
    return res;
}
```

*Time O(m + n), space O(n).* Values are distinct, so a map from value to next greater answers each query in O(1).

**378. Next Greater Element II**  
Next greater element in a circular array.

```java
public int[] nextGreaterElements(int[] nums) {
    int n = nums.length;
    int[] res = new int[n];
    Arrays.fill(res, -1);
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i < 2 * n; i++) {
        while (!stack.isEmpty() && nums[stack.peek()] < nums[i % n]) res[stack.pop()] = nums[i % n];
        if (i < n) stack.push(i);
    }
    return res;
}
```

*Time O(n), space O(n).* Walking the array twice lets elements near the end find a greater element at the start; indices are only pushed in the first lap.

**379. Next Greater Node In Linked List**  
For each list node, the value of the next greater node.

```java
public int[] nextLargerNodes(ListNode head) {
    List<Integer> vals = new ArrayList<>();
    for (; head != null; head = head.next) vals.add(head.val);
    int[] res = new int[vals.size()];
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i < vals.size(); i++) {
        while (!stack.isEmpty() && vals.get(stack.peek()) < vals.get(i)) res[stack.pop()] = vals.get(i);
        stack.push(i);
    }
    return res;
}
```

*Time O(n), space O(n).* Copy to a list for indexing, then the standard scan.

**380. Online Stock Span**  
For each new price, how many consecutive previous days (including today) had price ≤ today?

```java
class StockSpanner {
    private final Deque<int[]> stack = new ArrayDeque<>();     // {price, span}

    public int next(int price) {
        int span = 1;
        while (!stack.isEmpty() && stack.peek()[0] <= price) span += stack.pop()[1];
        stack.push(new int[]{price, span});
        return span;
    }
}
```

*Amortised O(1) per call, space O(n).* Popped days are absorbed into today's span, so they never need to be examined again.

**381. Largest Rectangle in Histogram**  
Largest rectangle under a histogram.

```java
public int largestRectangleArea(int[] heights) {
    int n = heights.length, best = 0;
    int[] stack = new int[n + 1];
    int top = 0;
    for (int i = 0; i <= n; i++) {
        int h = i == n ? 0 : heights[i];                     // sentinel flushes the stack
        while (top > 0 && heights[stack[top - 1]] >= h) {
            int height = heights[stack[--top]];
            int left = top == 0 ? -1 : stack[top - 1];       // previous smaller bar
            best = Math.max(best, height * (i - left - 1));  // i is the next smaller bar
        }
        stack[top++] = i;
    }
    return best;
}
```

*Time O(n), space O(n).* The rectangle using bar j at full height stretches from its previous smaller bar to its next smaller bar. A bar is popped exactly when its next smaller bar arrives, and the element beneath it is its previous smaller bar, so both boundaries come for free.

**382. Maximal Rectangle**  
Largest rectangle of 1s in a binary matrix.

```java
public int maximalRectangle(char[][] matrix) {
    int cols = matrix[0].length, best = 0;
    int[] heights = new int[cols];
    for (char[] row : matrix) {
        for (int c = 0; c < cols; c++) heights[c] = row[c] == '1' ? heights[c] + 1 : 0;
        best = Math.max(best, largestRectangleArea(heights));
    }
    return best;
}

private int largestRectangleArea(int[] heights) {
    int n = heights.length, best = 0, top = 0;
    int[] stack = new int[n + 1];
    for (int i = 0; i <= n; i++) {
        int h = i == n ? 0 : heights[i];
        while (top > 0 && heights[stack[top - 1]] >= h) {
            int height = heights[stack[--top]], left = top == 0 ? -1 : stack[top - 1];
            best = Math.max(best, height * (i - left - 1));
        }
        stack[top++] = i;
    }
    return best;
}
```

*Time O(r·c), space O(c).* Each row turns the matrix above it into a histogram of consecutive 1s, and the histogram solution runs in O(c) per row.

**383. Count Submatrices With All Ones**  
Count all submatrices made only of 1s.

```java
public int numSubmat(int[][] mat) {
    int cols = mat[0].length, total = 0;
    int[] h = new int[cols];
    for (int[] row : mat) {
        for (int c = 0; c < cols; c++) h[c] = row[c] == 1 ? h[c] + 1 : 0;
        int[] sum = new int[cols];                      // submatrices with bottom-right corner at (row, c)
        Deque<Integer> stack = new ArrayDeque<>();
        for (int c = 0; c < cols; c++) {
            while (!stack.isEmpty() && h[stack.peek()] >= h[c]) stack.pop();
            if (stack.isEmpty()) sum[c] = h[c] * (c + 1);
            else { int p = stack.peek(); sum[c] = sum[p] + h[c] * (c - p); }
            total += sum[c];
            stack.push(c);
        }
    }
    return total;
}
```

*Time O(r·c), space O(c).* With histogram heights, rectangles ending at column c use height `h[c]` back to the previous lower bar, then inherit that bar's count. The monotonic stack finds the previous lower bar.

**384. Remove K Digits**  
Remove `k` digits to make the smallest possible number.

```java
public String removeKdigits(String num, int k) {
    StringBuilder stack = new StringBuilder();
    for (char c : num.toCharArray()) {
        while (k > 0 && stack.length() > 0 && stack.charAt(stack.length() - 1) > c) { stack.setLength(stack.length() - 1); k--; }
        stack.append(c);
    }
    stack.setLength(stack.length() - k);                 // still need to remove: drop from the end
    int i = 0;
    while (i < stack.length() - 1 && stack.charAt(i) == '0') i++;
    return stack.length() == 0 ? "0" : stack.substring(i);
}
```

*Time O(n), space O(n).* A bigger digit followed by a smaller one should be removed, since it makes a more significant position smaller. An increasing stack does that greedily.

**385. Remove Duplicate Letters**  
Remove duplicates so each letter appears once and the result is lexicographically smallest.

```java
public String removeDuplicateLetters(String s) {
    int[] last = new int[26];
    for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
    boolean[] inStack = new boolean[26];
    StringBuilder stack = new StringBuilder();
    for (int i = 0; i < s.length(); i++) {
        char c = s.charAt(i);
        if (inStack[c - 'a']) continue;
        while (stack.length() > 0) {
            char top = stack.charAt(stack.length() - 1);
            if (top <= c || last[top - 'a'] < i) break;   // can't drop it if it never appears again
            inStack[top - 'a'] = false;
            stack.setLength(stack.length() - 1);
        }
        stack.append(c);
        inStack[c - 'a'] = true;
    }
    return stack.toString();
}
```

*Time O(n), space O(1)* (the stack holds at most 26 letters). Like Remove K Digits, but a larger letter is only popped if it occurs again later. "Smallest Subsequence of Distinct Characters" is the same problem.

**386. Sum of Subarray Minimums**  
Sum of `min(subarray)` over all subarrays, mod 1e9+7.

```java
public int sumSubarrayMins(int[] arr) {
    int n = arr.length;
    long res = 0;
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i <= n; i++) {
        while (!stack.isEmpty() && (i == n || arr[stack.peek()] >= arr[i])) {
            int j = stack.pop();
            int left = stack.isEmpty() ? -1 : stack.peek();
            res += (long) arr[j] * (j - left) * (i - j);       // subarrays where arr[j] is the minimum
        }
        stack.push(i);
    }
    return (int) (res % 1_000_000_007);
}
```

*Time O(n), space O(n).* Count contributions: `arr[j]` is the minimum of every subarray that starts after its previous smaller element and ends before its next smaller one, which is `(j - left) * (i - j)` subarrays. Using `>=` on one side and `>` on the other counts equal values exactly once. (For n up to 3·10⁴ the sum fits in a `long` without reducing each step.)

**387. Sum of Subarray Ranges**  
Sum of `max - min` over all subarrays.

```java
public long subArrayRanges(int[] nums) {
    return contribution(nums, true) - contribution(nums, false);
}

private long contribution(int[] a, boolean max) {
    int n = a.length;
    long total = 0;
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i <= n; i++) {
        while (!stack.isEmpty() && (i == n || (max ? a[stack.peek()] <= a[i] : a[stack.peek()] >= a[i]))) {
            int j = stack.pop(), left = stack.isEmpty() ? -1 : stack.peek();
            total += (long) a[j] * (j - left) * (i - j);
        }
        stack.push(i);
    }
    return total;
}
```

*Time O(n), space O(n).* The sum of ranges is (sum of maxima) − (sum of minima), each computed by the contribution technique above.

**388. 132 Pattern**  
Is there `i < j < k` with `nums[i] < nums[k] < nums[j]`?

```java
public boolean find132pattern(int[] nums) {
    Deque<Integer> stack = new ArrayDeque<>();
    int third = Integer.MIN_VALUE;                      // best "2" seen so far (nums[k])
    for (int i = nums.length - 1; i >= 0; i--) {
        if (nums[i] < third) return true;               // found the "1"
        while (!stack.isEmpty() && stack.peek() < nums[i]) third = stack.pop();
        stack.push(nums[i]);
    }
    return false;
}
```

*Time O(n), space O(n).* Scanning from the right, each pop means a "3" (`nums[i]`) has a smaller "2" to its right; keeping the largest such "2" maximises the chance of finding a "1" below it.

**389. Maximum Width Ramp**  
Max `j - i` with `i < j` and `nums[i] <= nums[j]`.

```java
public int maxWidthRamp(int[] nums) {
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i < nums.length; i++) if (stack.isEmpty() || nums[stack.peek()] > nums[i]) stack.push(i);
    int best = 0;
    for (int j = nums.length - 1; j >= 0; j--)
        while (!stack.isEmpty() && nums[stack.peek()] <= nums[j]) best = Math.max(best, j - stack.pop());
    return best;
}
```

*Time O(n), space O(n).* Only prefix minima can be the best left end, so they form a decreasing stack. Scanning j from the right, any start that works for j won't be improved by a smaller j, so it can be popped.

**390. Shortest Unsorted Continuous Subarray**  
Shortest subarray that, if sorted, sorts the whole array.

```java
public int findUnsortedSubarray(int[] nums) {
    int n = nums.length, end = -1, start = 0, max = Integer.MIN_VALUE, min = Integer.MAX_VALUE;
    for (int i = 0; i < n; i++) {
        max = Math.max(max, nums[i]);
        if (nums[i] < max) end = i;                     // something bigger is to its left
        min = Math.min(min, nums[n - 1 - i]);
        if (nums[n - 1 - i] > min) start = n - 1 - i;   // something smaller is to its right
    }
    return end == -1 ? 0 : end - start + 1;
}
```

*Time O(n), space O(1).* The stack version finds the same boundaries; running max/min from both sides does it without one.

**391. Number of Visible People in a Queue**  
Person i sees person j > i if everyone between is shorter than both. Count for each person.

```java
public int[] canSeePersonsCount(int[] heights) {
    int n = heights.length;
    int[] res = new int[n];
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = n - 1; i >= 0; i--) {
        while (!stack.isEmpty() && stack.peek() < heights[i]) { stack.pop(); res[i]++; }   // shorter ones they see
        if (!stack.isEmpty()) res[i]++;                                                    // the first taller one
        stack.push(heights[i]);
    }
    return res;
}
```

*Time O(n), space O(n).* From the right, the stack holds an increasing sequence of visible people; person i sees each shorter person popped and the first one taller.

**392. Buildings With an Ocean View**  
Indices of buildings with no taller-or-equal building to their right.

```java
public int[] findBuildings(int[] heights) {
    List<Integer> res = new ArrayList<>();
    int maxRight = 0;
    for (int i = heights.length - 1; i >= 0; i--) if (heights[i] > maxRight) { res.add(i); maxRight = heights[i]; }
    Collections.reverse(res);
    return res.stream().mapToInt(Integer::intValue).toArray();
}
```

*Time O(n), space O(1)* beyond the output. Scanning from the ocean side, a running maximum is all the stack would have told us.

**393. Final Prices With a Special Discount in a Shop**  
Each price is discounted by the next price at or below it.

```java
public int[] finalPrices(int[] prices) {
    Deque<Integer> stack = new ArrayDeque<>();
    int[] res = prices.clone();
    for (int i = 0; i < prices.length; i++) {
        while (!stack.isEmpty() && prices[stack.peek()] >= prices[i]) { int j = stack.pop(); res[j] -= prices[i]; }
        stack.push(i);
    }
    return res;
}
```

*Time O(n), space O(n).* The "next smaller or equal" element, found by the standard scan.

**394. Steps to Make Array Non-decreasing**  
Each step removes every element smaller than its left neighbour. Steps until none remain?

```java
public int totalSteps(int[] nums) {
    Deque<int[]> stack = new ArrayDeque<>();           // {value, steps until it is removed}
    int best = 0;
    for (int x : nums) {
        int steps = 0;
        while (!stack.isEmpty() && stack.peek()[0] <= x) steps = Math.max(steps, stack.pop()[1]);
        steps = stack.isEmpty() ? 0 : steps + 1;        // removed one step after the slowest smaller element between
        best = Math.max(best, steps);
        stack.push(new int[]{x, steps});
    }
    return best;
}
```

*Time O(n), space O(n).* An element is eaten by its previous greater element, but only after everything between them has gone; the stack carries the time each element survives.

**395. Find the Most Competitive Subsequence**  
Lexicographically smallest subsequence of length `k`.

```java
public int[] mostCompetitive(int[] nums, int k) {
    int[] stack = new int[k];
    int top = 0;
    for (int i = 0; i < nums.length; i++) {
        while (top > 0 && stack[top - 1] > nums[i] && top - 1 + nums.length - i >= k) top--;
        if (top < k) stack[top++] = nums[i];
    }
    return stack;
}
```

*Time O(n), space O(k).* Like Remove K Digits, but a pop is only allowed if enough elements remain to fill k slots.

**396. Maximum Subarray Min-Product**  
Max of `min(sub) * sum(sub)` over subarrays, mod 1e9+7.

```java
public int maxSumMinProduct(int[] nums) {
    int n = nums.length;
    long[] prefix = new long[n + 1];
    for (int i = 0; i < n; i++) prefix[i + 1] = prefix[i] + nums[i];
    long best = 0;
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i <= n; i++) {
        while (!stack.isEmpty() && (i == n || nums[stack.peek()] >= nums[i])) {
            int j = stack.pop(), left = stack.isEmpty() ? -1 : stack.peek();
            best = Math.max(best, nums[j] * (prefix[i] - prefix[left + 1]));   // widest window with nums[j] as min
        }
        stack.push(i);
    }
    return (int) (best % 1_000_000_007);
}
```

*Time O(n), space O(n).* For a fixed minimum, the widest subarray maximises the sum (values are positive). The monotonic stack gives the boundaries and prefix sums give the sum in O(1). The problem guarantees the maximum fits in a 64-bit signed integer before the modulo, so `long` is enough.

**397. Sliding Window Maximum**  
Maximum of each window of size `k`.

```java
public int[] maxSlidingWindow(int[] nums, int k) {
    int n = nums.length;
    int[] res = new int[n - k + 1];
    Deque<Integer> dq = new ArrayDeque<>();             // indices, values decreasing front to back
    for (int i = 0; i < n; i++) {
        if (!dq.isEmpty() && dq.peekFirst() <= i - k) dq.pollFirst();          // slid out
        while (!dq.isEmpty() && nums[dq.peekLast()] <= nums[i]) dq.pollLast(); // can never be the max again
        dq.addLast(i);
        if (i >= k - 1) res[i - k + 1] = nums[dq.peekFirst()];
    }
    return res;
}
```

*Time O(n), space O(k).* An element smaller than a newer one can never be a window maximum, so it's discarded; the front is the current max. Each index enters and leaves the deque once. A heap would be O(n log n).

**398. Shortest Subarray with Sum at Least K**  
Shortest subarray with sum ≥ `k` (negative values allowed).

```java
public int shortestSubarray(int[] nums, int k) {
    int n = nums.length, best = n + 1;
    long[] p = new long[n + 1];
    for (int i = 0; i < n; i++) p[i + 1] = p[i] + nums[i];
    Deque<Integer> dq = new ArrayDeque<>();             // increasing prefix sums
    for (int i = 0; i <= n; i++) {
        while (!dq.isEmpty() && p[i] - p[dq.peekFirst()] >= k) best = Math.min(best, i - dq.pollFirst());
        while (!dq.isEmpty() && p[dq.peekLast()] >= p[i]) dq.pollLast();
        dq.addLast(i);
    }
    return best <= n ? best : -1;
}
```

*Time O(n), space O(n).* Negative values break the sliding window, so work on prefix sums. A start with a larger prefix than a later start is never better (later and smaller is both shorter and gives a bigger sum), so the deque keeps increasing prefixes; once a start works it can be dropped, because later ends would only be longer.

**399. Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit**  
Longest subarray where max − min ≤ `limit`.

```java
public int longestSubarrayLimit(int[] nums, int limit) {
    Deque<Integer> maxQ = new ArrayDeque<>(), minQ = new ArrayDeque<>();
    int left = 0, best = 0;
    for (int right = 0; right < nums.length; right++) {
        while (!maxQ.isEmpty() && maxQ.peekLast() < nums[right]) maxQ.pollLast();
        while (!minQ.isEmpty() && minQ.peekLast() > nums[right]) minQ.pollLast();
        maxQ.addLast(nums[right]);
        minQ.addLast(nums[right]);
        while (maxQ.peekFirst() - minQ.peekFirst() > limit) {
            if (maxQ.peekFirst() == nums[left]) maxQ.pollFirst();
            if (minQ.peekFirst() == nums[left]) minQ.pollFirst();
            left++;
        }
        best = Math.max(best, right - left + 1);
    }
    return best;
}
```

*Time O(n), space O(n).* A sliding window whose validity needs the window max and min; two monotonic deques supply both in O(1) amortised. (Storing values with `<` / `>` keeps duplicates, so removing by value is safe.)

**400. Jump Game VI**  
From index 0 jump up to `k` steps forward; maximise the sum of visited values.

```java
public int maxResult(int[] nums, int k) {
    int n = nums.length;
    int[] dp = new int[n];
    dp[0] = nums[0];
    Deque<Integer> dq = new ArrayDeque<>(List.of(0));
    for (int i = 1; i < n; i++) {
        if (dq.peekFirst() < i - k) dq.pollFirst();
        dp[i] = nums[i] + dp[dq.peekFirst()];
        while (!dq.isEmpty() && dp[dq.peekLast()] <= dp[i]) dq.pollLast();
        dq.addLast(i);
    }
    return dp[n - 1];
}
```

*Time O(n), space O(n).* `dp[i] = nums[i] + max(dp[i-k..i-1])` is a DP whose transition is a sliding window maximum, which the deque provides in O(1) amortised instead of O(k).

**401. Constrained Subsequence Sum**  
Max sum of a non-empty subsequence where consecutive chosen indices are at most `k` apart.

```java
public int constrainedSubsetSum(int[] nums, int k) {
    int n = nums.length, best = Integer.MIN_VALUE;
    int[] dp = new int[n];
    Deque<Integer> dq = new ArrayDeque<>();
    for (int i = 0; i < n; i++) {
        if (!dq.isEmpty() && dq.peekFirst() < i - k) dq.pollFirst();
        dp[i] = nums[i] + (dq.isEmpty() ? 0 : Math.max(0, dp[dq.peekFirst()]));   // start fresh if the best is negative
        best = Math.max(best, dp[i]);
        while (!dq.isEmpty() && dp[dq.peekLast()] <= dp[i]) dq.pollLast();
        dq.addLast(i);
    }
    return best;
}
```

*Time O(n), space O(n).* Same structure as Jump Game VI, with the option of starting a new subsequence.

**402. Max Value of Equation**  
Points sorted by x; maximise `yi + yj + |xi - xj|` with `|xi - xj| <= k`.

```java
public int findMaxValueOfEquation(int[][] points, int k) {
    Deque<int[]> dq = new ArrayDeque<>();               // {y - x, x}, decreasing y - x
    int best = Integer.MIN_VALUE;
    for (int[] p : points) {
        while (!dq.isEmpty() && p[0] - dq.peekFirst()[1] > k) dq.pollFirst();
        if (!dq.isEmpty()) best = Math.max(best, dq.peekFirst()[0] + p[0] + p[1]);
        while (!dq.isEmpty() && dq.peekLast()[0] <= p[1] - p[0]) dq.pollLast();
        dq.addLast(new int[]{p[1] - p[0], p[0]});
    }
    return best;
}
```

*Time O(n), space O(n).* For `i < j` the expression is `(yi - xi) + (yj + xj)`, so for each j we need the max `yi - xi` within the last k of x: a sliding window maximum.

## Binary Trees: Depth-First Search

### How the Pattern Works

Most tree problems are solved by a recursive function that answers the question for a subtree, given the answers for its two children. Decide which of two directions information flows:

- **Bottom-up (post-order):** the function returns something about the subtree (height, sum, "is balanced", best path ending here) and the parent combines its children's results. Diameter, maximum path sum, balanced tree and LCA all work this way. When the global answer differs from what the parent needs, return one value and update a field for the other.
- **Top-down (pre-order):** pass information down as parameters (the path so far, the current depth, the max on the path) and act at each node or leaf. Path sums, good nodes, root-to-leaf numbers.

The problems in this and the next sections use LeetCode's usual `TreeNode` class: an `int val`, `TreeNode left` and `TreeNode right`, with constructors `TreeNode()`, `TreeNode(val)` and `TreeNode(val, left, right)`.

**Signals:** "binary tree", "path", "depth/height", "subtree", "ancestor", "for every node compute…".

**Why the complexity is what it is:** a DFS calls the function once per node and does O(1) work there (beyond the recursive calls), so time is O(n). Space is the recursion stack, which is as deep as the tree is tall: O(h), which is O(log n) for a balanced tree and O(n) for a skewed one (a "linked list" tree). The iterative versions use an explicit stack with the same O(h) bound. Problems that copy a path at every leaf add O(h) per leaf to the time.

```java
// Template: bottom-up DFS returning a value and updating a global answer
private int longestChain;

public int longestChainInOrgChart(TreeNode ceo) {
    longestChain = 0;
    depth(ceo);
    return longestChain;
}

private int depth(TreeNode node) {
    if (node == null) return 0;
    int left = depth(node.left), right = depth(node.right);
    longestChain = Math.max(longestChain, left + right);   // the global answer passes through node
    return 1 + Math.max(left, right);                      // what the parent needs
}
```

### Problems

**403. Maximum Depth of Binary Tree**  
Number of nodes on the longest root-to-leaf path.

```java
public int maxDepth(TreeNode root) {
    return root == null ? 0 : 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
}
```

*Time O(n), space O(h).* Each node is visited once; the recursion is as deep as the tree.

**404. Minimum Depth of Binary Tree**  
Number of nodes on the shortest root-to-leaf path.

```java
public int minDepth(TreeNode root) {
    if (root == null) return 0;
    if (root.left == null) return 1 + minDepth(root.right);    // a missing child isn't a leaf path
    if (root.right == null) return 1 + minDepth(root.left);
    return 1 + Math.min(minDepth(root.left), minDepth(root.right));
}
```

*Time O(n), space O(h).* BFS can stop at the first leaf, which is faster on wide trees with a shallow leaf; worst case is still O(n).

**405. Same Tree**  
Are two trees structurally identical with equal values?

```java
public boolean isSameTree(TreeNode p, TreeNode q) {
    if (p == null || q == null) return p == q;
    return p.val == q.val && isSameTree(p.left, q.left) && isSameTree(p.right, q.right);
}
```

*Time O(min(m, n)), space O(min(h1, h2)).* The comparison stops at the first difference.

**406. Symmetric Tree**  
Is the tree a mirror of itself?

```java
public boolean isSymmetric(TreeNode root) { return mirror(root.left, root.right); }

private boolean mirror(TreeNode a, TreeNode b) {
    if (a == null || b == null) return a == b;
    return a.val == b.val && mirror(a.left, b.right) && mirror(a.right, b.left);
}
```

*Time O(n), space O(h).* Compare the outer pair and the inner pair at each level.

**407. Invert Binary Tree**  
Mirror the tree.

```java
public TreeNode invertTree(TreeNode root) {
    if (root == null) return null;
    TreeNode left = invertTree(root.left);
    root.left = invertTree(root.right);
    root.right = left;
    return root;
}
```

*Time O(n), space O(h).*

**408. Subtree of Another Tree**  
Is `sub` a subtree of `root`?

```java
public boolean isSubtree(TreeNode root, TreeNode sub) {
    if (root == null) return false;
    return same(root, sub) || isSubtree(root.left, sub) || isSubtree(root.right, sub);
}

private boolean same(TreeNode a, TreeNode b) {
    if (a == null || b == null) return a == b;
    return a.val == b.val && same(a.left, b.left) && same(a.right, b.right);
}
```

*Time O(m·n), space O(h).* Each of the m nodes may start a comparison of up to n nodes. Serialising both trees and running KMP gives O(m + n).

**409. Balanced Binary Tree**  
Is every node's left and right height within 1?

```java
public boolean isBalanced(TreeNode root) { return height(root) != -1; }

private int height(TreeNode node) {           // -1 means "unbalanced"
    if (node == null) return 0;
    int l = height(node.left), r = height(node.right);
    if (l == -1 || r == -1 || Math.abs(l - r) > 1) return -1;
    return 1 + Math.max(l, r);
}
```

*Time O(n), space O(h).* Computing height and balance in the same pass avoids the O(n log n) to O(n²) cost of calling a separate `height` at every node.

**410. Diameter of Binary Tree**  
Longest path (in edges) between any two nodes.

```java
private int diameter;

public int diameterOfBinaryTree(TreeNode root) {
    diameter = 0;
    depthOf(root);
    return diameter;
}

private int depthOf(TreeNode node) {
    if (node == null) return 0;
    int l = depthOf(node.left), r = depthOf(node.right);
    diameter = Math.max(diameter, l + r);
    return 1 + Math.max(l, r);
}
```

*Time O(n), space O(h).* The longest path through a node is its left depth plus right depth; the parent only needs the deeper side.

**411. Binary Tree Maximum Path Sum**  
Maximum sum of any path (values can be negative).

```java
private int bestPath;

public int maxPathSum(TreeNode root) {
    bestPath = Integer.MIN_VALUE;
    gain(root);
    return bestPath;
}

private int gain(TreeNode node) {
    if (node == null) return 0;
    int l = Math.max(0, gain(node.left)), r = Math.max(0, gain(node.right));   // drop negative branches
    bestPath = Math.max(bestPath, node.val + l + r);
    return node.val + Math.max(l, r);
}
```

*Time O(n), space O(h).* Same shape as the diameter: a path can bend at one node, but what goes up to the parent must be a single branch.

**412. Path Sum**  
Is there a root-to-leaf path with the given sum?

```java
public boolean hasPathSum(TreeNode root, int target) {
    if (root == null) return false;
    if (root.left == null && root.right == null) return target == root.val;
    return hasPathSum(root.left, target - root.val) || hasPathSum(root.right, target - root.val);
}
```

*Time O(n), space O(h).* The remaining target is passed down.

**413. Path Sum II**  
All root-to-leaf paths with the given sum.

```java
public List<List<Integer>> pathSum(TreeNode root, int target) {
    List<List<Integer>> res = new ArrayList<>();
    collect(root, target, new ArrayList<>(), res);
    return res;
}

private void collect(TreeNode node, int remaining, List<Integer> path, List<List<Integer>> res) {
    if (node == null) return;
    path.add(node.val);
    if (node.left == null && node.right == null && remaining == node.val) res.add(new ArrayList<>(path));
    collect(node.left, remaining - node.val, path, res);
    collect(node.right, remaining - node.val, path, res);
    path.remove(path.size() - 1);                    // backtrack
}
```

*Time O(n·h), space O(h)* besides the output. The traversal is O(n), but each matching leaf copies a path of length up to h; in the worst case there are O(n) leaves.

**414. Path Sum III**  
Count downward paths (any start, any end) summing to `target`.

```java
public int pathSumIII(TreeNode root, int target) {
    Map<Long, Integer> prefix = new HashMap<>(Map.of(0L, 1));
    return count(root, 0, target, prefix);
}

private int count(TreeNode node, long sum, int target, Map<Long, Integer> prefix) {
    if (node == null) return 0;
    sum += node.val;
    int res = prefix.getOrDefault(sum - target, 0);
    prefix.merge(sum, 1, Integer::sum);
    res += count(node.left, sum, target, prefix) + count(node.right, sum, target, prefix);
    prefix.merge(sum, -1, Integer::sum);             // leave this branch
    return res;
}
```

*Time O(n), space O(n).* This is Subarray Sum Equals K on every root-to-node path: the map holds prefix sums of the current path only, so entries are removed when the recursion returns.

**415. Sum Root to Leaf Numbers**  
Each root-to-leaf path is a number; return their sum.

```java
public int sumNumbers(TreeNode root) { return sum(root, 0); }

private int sum(TreeNode node, int acc) {
    if (node == null) return 0;
    acc = acc * 10 + node.val;
    if (node.left == null && node.right == null) return acc;
    return sum(node.left, acc) + sum(node.right, acc);
}
```

*Time O(n), space O(h).*

**416. Binary Tree Paths**  
All root-to-leaf paths as strings like "1->2->5".

```java
public List<String> binaryTreePaths(TreeNode root) {
    List<String> res = new ArrayList<>();
    paths(root, new StringBuilder(), res);
    return res;
}

private void paths(TreeNode node, StringBuilder sb, List<String> res) {
    if (node == null) return;
    int len = sb.length();
    sb.append(len == 0 ? "" : "->").append(node.val);
    if (node.left == null && node.right == null) res.add(sb.toString());
    paths(node.left, sb, res);
    paths(node.right, sb, res);
    sb.setLength(len);
}
```

*Time O(n·h), space O(h).* One shared builder is truncated on the way back up, so only leaves pay for a copy.

**417. Lowest Common Ancestor of a Binary Tree**  
LCA of nodes `p` and `q`.

```java
public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
    if (root == null || root == p || root == q) return root;
    TreeNode l = lowestCommonAncestor(root.left, p, q), r = lowestCommonAncestor(root.right, p, q);
    if (l != null && r != null) return root;          // p and q are on different sides
    return l != null ? l : r;
}
```

*Time O(n), space O(h).* Each call returns p, q, or their LCA if found in that subtree; the first node that receives non-null from both sides is the LCA.

**418. Lowest Common Ancestor of a Binary Tree III**  
Nodes have `parent` pointers; find the LCA of `p` and `q`.

```java
static class Node { int val; Node left, right, parent; }

public Node lowestCommonAncestor(Node p, Node q) {
    Node a = p, b = q;
    while (a != b) {
        a = a == null ? q : a.parent;
        b = b == null ? p : b.parent;
    }
    return a;
}
```

*Time O(h), space O(1).* The paths to the root are two linked lists that meet at the LCA, so the Intersection of Two Linked Lists trick applies.

**419. Count Good Nodes in Binary Tree**  
A node is good if no node on the path from the root to it is greater.

```java
public int goodNodes(TreeNode root) { return good(root, Integer.MIN_VALUE); }

private int good(TreeNode node, int maxSoFar) {
    if (node == null) return 0;
    int self = node.val >= maxSoFar ? 1 : 0;
    int m = Math.max(maxSoFar, node.val);
    return self + good(node.left, m) + good(node.right, m);
}
```

*Time O(n), space O(h).* Top-down: the path maximum is passed as a parameter.

**420. Construct Binary Tree from Preorder and Inorder Traversal**  
Rebuild the tree (distinct values).

```java
private int pre;
private Map<Integer, Integer> inIndex;

public TreeNode buildTree(int[] preorder, int[] inorder) {
    pre = 0;
    inIndex = new HashMap<>();
    for (int i = 0; i < inorder.length; i++) inIndex.put(inorder[i], i);
    return build(preorder, 0, inorder.length - 1);
}

private TreeNode build(int[] preorder, int lo, int hi) {
    if (lo > hi) return null;
    TreeNode node = new TreeNode(preorder[pre++]);         // next preorder value is this subtree's root
    int mid = inIndex.get(node.val);
    node.left = build(preorder, lo, mid - 1);
    node.right = build(preorder, mid + 1, hi);
    return node;
}
```

*Time O(n), space O(n).* Preorder gives the roots in order; the root's position in the inorder array splits left and right subtrees. The index map makes each split O(1) instead of a linear search, which would make it O(n²).

**421. Construct Binary Tree from Inorder and Postorder Traversal**  
Rebuild the tree (distinct values).

```java
private int post;
private Map<Integer, Integer> idx;

public TreeNode buildTreePost(int[] inorder, int[] postorder) {
    post = postorder.length - 1;
    idx = new HashMap<>();
    for (int i = 0; i < inorder.length; i++) idx.put(inorder[i], i);
    return build(postorder, 0, inorder.length - 1);
}

private TreeNode build(int[] postorder, int lo, int hi) {
    if (lo > hi) return null;
    TreeNode node = new TreeNode(postorder[post--]);
    int mid = idx.get(node.val);
    node.right = build(postorder, mid + 1, hi);            // postorder read backwards is root, right, left
    node.left = build(postorder, lo, mid - 1);
    return node;
}
```

*Time O(n), space O(n).*

**422. Serialize and Deserialize Binary Tree**  
Encode a tree to a string and back.

```java
class Codec {
    public String serialize(TreeNode root) {
        StringBuilder sb = new StringBuilder();
        write(root, sb);
        return sb.toString();
    }

    private void write(TreeNode node, StringBuilder sb) {
        if (node == null) { sb.append("#,"); return; }
        sb.append(node.val).append(',');
        write(node.left, sb);
        write(node.right, sb);
    }

    public TreeNode deserialize(String data) {
        return read(new ArrayDeque<>(Arrays.asList(data.split(","))));
    }

    private TreeNode read(Deque<String> tokens) {
        String t = tokens.poll();
        if (t.equals("#")) return null;
        TreeNode node = new TreeNode(Integer.parseInt(t));
        node.left = read(tokens);
        node.right = read(tokens);
        return node;
    }
}
```

*Time O(n), space O(n).* Preorder with explicit null markers is unambiguous: the reader consumes tokens in the same order the writer produced them.

**423. Flatten Binary Tree to Linked List**  
Flatten in place into a right-leaning list in preorder.

```java
public void flatten(TreeNode root) {
    for (TreeNode cur = root; cur != null; cur = cur.right) {
        if (cur.left == null) continue;
        TreeNode rightmost = cur.left;
        while (rightmost.right != null) rightmost = rightmost.right;
        rightmost.right = cur.right;                    // hang the right subtree after the left one
        cur.right = cur.left;
        cur.left = null;
    }
}
```

*Time O(n), space O(1).* A Morris-style rewiring: each edge is walked a constant number of times in total, so finding rightmost nodes doesn't make it quadratic.

**424. Binary Tree Inorder Traversal**  
Inorder traversal without recursion.

```java
public List<Integer> inorderTraversal(TreeNode root) {
    List<Integer> res = new ArrayList<>();
    Deque<TreeNode> stack = new ArrayDeque<>();
    for (TreeNode cur = root; cur != null || !stack.isEmpty(); ) {
        while (cur != null) { stack.push(cur); cur = cur.left; }
        cur = stack.pop();
        res.add(cur.val);
        cur = cur.right;
    }
    return res;
}
```

*Time O(n), space O(h).* The stack holds the path of nodes whose left subtree is being explored. Morris traversal gets O(1) space by temporarily threading right pointers.

**425. Binary Tree Preorder Traversal**  
Preorder without recursion.

```java
public List<Integer> preorderTraversal(TreeNode root) {
    List<Integer> res = new ArrayList<>();
    Deque<TreeNode> stack = new ArrayDeque<>();
    if (root != null) stack.push(root);
    while (!stack.isEmpty()) {
        TreeNode n = stack.pop();
        res.add(n.val);
        if (n.right != null) stack.push(n.right);        // pushed first, popped last
        if (n.left != null) stack.push(n.left);
    }
    return res;
}
```

*Time O(n), space O(h).*

**426. Binary Tree Postorder Traversal**  
Postorder without recursion.

```java
public List<Integer> postorderTraversal(TreeNode root) {
    LinkedList<Integer> res = new LinkedList<>();
    Deque<TreeNode> stack = new ArrayDeque<>();
    if (root != null) stack.push(root);
    while (!stack.isEmpty()) {
        TreeNode n = stack.pop();
        res.addFirst(n.val);                             // root, right, left reversed = left, right, root
        if (n.left != null) stack.push(n.left);
        if (n.right != null) stack.push(n.right);
    }
    return res;
}
```

*Time O(n), space O(n).* A modified preorder (root, right, left) read in reverse is postorder.

**427. Merge Two Binary Trees**  
Overlay two trees, summing overlapping nodes.

```java
public TreeNode mergeTrees(TreeNode a, TreeNode b) {
    if (a == null) return b;
    if (b == null) return a;
    a.val += b.val;
    a.left = mergeTrees(a.left, b.left);
    a.right = mergeTrees(a.right, b.right);
    return a;
}
```

*Time O(min(m, n)), space O(min(h1, h2)).* Recursion stops wherever one tree runs out, reusing the other's subtree.

**428. Leaf-Similar Trees**  
Do two trees have the same leaf sequence?

```java
public boolean leafSimilar(TreeNode a, TreeNode b) {
    List<Integer> la = new ArrayList<>(), lb = new ArrayList<>();
    leaves(a, la);
    leaves(b, lb);
    return la.equals(lb);
}

private void leaves(TreeNode n, List<Integer> out) {
    if (n == null) return;
    if (n.left == null && n.right == null) out.add(n.val);
    leaves(n.left, out);
    leaves(n.right, out);
}
```

*Time O(m + n), space O(m + n).*

**429. Sum of Left Leaves**  
Sum of all leaves that are left children.

```java
public int sumOfLeftLeaves(TreeNode root) {
    if (root == null) return 0;
    int s = 0;
    if (root.left != null && root.left.left == null && root.left.right == null) s += root.left.val;
    else s += sumOfLeftLeaves(root.left);
    return s + sumOfLeftLeaves(root.right);
}
```

*Time O(n), space O(h).*

**430. Univalued Binary Tree**  
Do all nodes have the same value?

```java
public boolean isUnivalTree(TreeNode root) { return same(root, root.val); }

private boolean same(TreeNode n, int v) { return n == null || (n.val == v && same(n.left, v) && same(n.right, v)); }
```

*Time O(n), space O(h).*

**431. Longest Univalue Path**  
Longest path (edges) where all nodes have the same value.

```java
private int longestSame;

public int longestUnivaluePath(TreeNode root) {
    longestSame = 0;
    arm(root);
    return longestSame;
}

private int arm(TreeNode node) {                       // longest same-value downward path from node
    if (node == null) return 0;
    int l = arm(node.left), r = arm(node.right);
    l = node.left != null && node.left.val == node.val ? l + 1 : 0;
    r = node.right != null && node.right.val == node.val ? r + 1 : 0;
    longestSame = Math.max(longestSame, l + r);
    return Math.max(l, r);
}
```

*Time O(n), space O(h).* Diameter again, but an arm only extends through a child with the same value.

**432. Find Duplicate Subtrees**  
Return one root of each group of identical subtrees.

```java
public List<TreeNode> findDuplicateSubtrees(TreeNode root) {
    List<TreeNode> res = new ArrayList<>();
    assignId(root, new HashMap<>(), new HashMap<>(), res);
    return res;
}

private int assignId(TreeNode n, Map<String, Integer> ids, Map<Integer, Integer> seen, List<TreeNode> res) {
    if (n == null) return 0;
    String key = assignId(n.left, ids, seen, res) + "," + n.val + "," + assignId(n.right, ids, seen, res);
    int id = ids.computeIfAbsent(key, k -> ids.size() + 1);
    if (seen.merge(id, 1, Integer::sum) == 2) res.add(n);
    return id;
}
```

*Time O(n), space O(n).* Each subtree gets an integer id from (left id, value, right id), so keys stay constant-size. Serialising whole subtrees as strings instead costs O(n²) in the worst case.

**433. All Nodes Distance K in Binary Tree**  
Values of all nodes exactly `k` edges from `target`.

```java
public List<Integer> distanceK(TreeNode root, TreeNode target, int k) {
    Map<TreeNode, TreeNode> parent = new HashMap<>();
    Deque<TreeNode> stack = new ArrayDeque<>(List.of(root));
    while (!stack.isEmpty()) {
        TreeNode n = stack.pop();
        if (n.left != null) { parent.put(n.left, n); stack.push(n.left); }
        if (n.right != null) { parent.put(n.right, n); stack.push(n.right); }
    }
    Queue<TreeNode> q = new ArrayDeque<>(List.of(target));
    Set<TreeNode> seen = new HashSet<>(List.of(target));
    for (int d = 0; d < k && !q.isEmpty(); d++) {
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            for (TreeNode nb : new TreeNode[]{n.left, n.right, parent.get(n)})
                if (nb != null && seen.add(nb)) q.add(nb);
        }
    }
    List<Integer> res = new ArrayList<>();
    for (TreeNode n : q) res.add(n.val);
    return res;
}
```

*Time O(n), space O(n).* Adding parent links turns the tree into an undirected graph, and BFS from the target finds everything at distance k.

**434. Amount of Time for Binary Tree to Be Infected**  
Infection spreads to adjacent nodes each minute from node `start`; minutes until all are infected.

```java
private int maxTime;

public int amountOfTime(TreeNode root, int start) {
    maxTime = 0;
    spread(root, start);
    return maxTime;
}

// Returns depth of subtree if start isn't inside it, or -(distance to start) - 1 if it is.
private int spread(TreeNode n, int start) {
    if (n == null) return 0;
    int l = spread(n.left, start), r = spread(n.right, start);
    if (n.val == start) { maxTime = Math.max(l, r); return -1; }
    if (l >= 0 && r >= 0) return Math.max(l, r) + 1;
    int distToStart = -Math.min(l, r);                // the side containing start (negative)
    int otherDepth = Math.max(l, r);
    maxTime = Math.max(maxTime, distToStart + otherDepth);
    return -(distToStart + 1);
}
```

*Time O(n), space O(h).* One post-order pass: a subtree either reports its depth or, if it contains `start`, its distance to it. At each ancestor, the time to infect the other side is that distance plus the other side's depth. (Building a graph and BFS-ing is also O(n), with more memory.)

**435. Distribute Coins in Binary Tree**  
Each node has some coins, n coins in total; moves to give every node exactly one.

```java
private int moves;

public int distributeCoins(TreeNode root) {
    moves = 0;
    excess(root);
    return moves;
}

private int excess(TreeNode n) {                      // coins this subtree must send up (negative: needs)
    if (n == null) return 0;
    int l = excess(n.left), r = excess(n.right);
    moves += Math.abs(l) + Math.abs(r);               // every surplus or deficit crosses this edge
    return n.val + l + r - 1;
}
```

*Time O(n), space O(h).* Every coin crossing an edge costs one move, and the number crossing the edge above a subtree is exactly its surplus or deficit.

**436. Count Complete Tree Nodes**  
Count nodes of a complete binary tree in less than O(n).

```java
public int countNodes(TreeNode root) {
    if (root == null) return 0;
    int lh = 0, rh = 0;
    for (TreeNode n = root; n != null; n = n.left) lh++;
    for (TreeNode n = root; n != null; n = n.right) rh++;
    if (lh == rh) return (1 << lh) - 1;                 // perfect tree
    return 1 + countNodes(root.left) + countNodes(root.right);
}
```

*Time O(log² n), space O(log n).* In a complete tree at least one child subtree is perfect, so only one recursive branch goes deep; each level costs O(log n) to measure heights.

**437. Maximum Difference Between Node and Ancestor**  
Max `|a.val - b.val|` where a is an ancestor of b.

```java
public int maxAncestorDiff(TreeNode root) { return diff(root, root.val, root.val); }

private int diff(TreeNode n, int min, int max) {
    if (n == null) return max - min;
    min = Math.min(min, n.val);
    max = Math.max(max, n.val);
    return Math.max(diff(n.left, min, max), diff(n.right, min, max));
}
```

*Time O(n), space O(h).* Carry the path's min and max downward; at each leaf their difference is a candidate.

**438. Longest ZigZag Path in a Binary Tree**  
Longest path alternating left and right moves.

```java
private int zigzag;

public int longestZigZag(TreeNode root) {
    zigzag = 0;
    walk(root, 0, 0);
    return zigzag;
}

private void walk(TreeNode n, int fromLeft, int fromRight) {   // lengths if we arrived by going left / right
    if (n == null) return;
    zigzag = Math.max(zigzag, Math.max(fromLeft, fromRight));
    walk(n.left, fromRight + 1, 0);       // going left continues a path that last went right
    walk(n.right, 0, fromLeft + 1);
}
```

*Time O(n), space O(h).*

**439. Pseudo-Palindromic Paths in a Binary Tree**  
Count root-to-leaf paths (digits 1–9) whose values can be rearranged into a palindrome.

```java
public int pseudoPalindromicPaths(TreeNode root) { return paths(root, 0); }

private int paths(TreeNode n, int mask) {
    if (n == null) return 0;
    mask ^= 1 << n.val;
    if (n.left == null && n.right == null) return (mask & (mask - 1)) == 0 ? 1 : 0;   // at most one odd digit
    return paths(n.left, mask) + paths(n.right, mask);
}
```

*Time O(n), space O(h).* A bitmask of digit parities; `mask & (mask - 1)` clears the lowest set bit, so it's zero iff at most one bit is set.

**440. Delete Nodes And Return Forest**  
Delete nodes with values in `toDelete`; return the roots of the remaining trees.

```java
public List<TreeNode> delNodes(TreeNode root, int[] toDelete) {
    Set<Integer> del = new HashSet<>();
    for (int d : toDelete) del.add(d);
    List<TreeNode> res = new ArrayList<>();
    prune(root, true, del, res);
    return res;
}

private TreeNode prune(TreeNode n, boolean isRoot, Set<Integer> del, List<TreeNode> res) {
    if (n == null) return null;
    boolean deleted = del.contains(n.val);
    if (isRoot && !deleted) res.add(n);
    n.left = prune(n.left, deleted, del, res);         // children of a deleted node become roots
    n.right = prune(n.right, deleted, del, res);
    return deleted ? null : n;
}
```

*Time O(n + d), space O(h + d).*

**441. Smallest String Starting From Leaf**  
Lexicographically smallest leaf-to-root string (values 0–25 as letters).

```java
private String smallest;

public String smallestFromLeaf(TreeNode root) {
    smallest = null;
    walk(root, new StringBuilder());
    return smallest;
}

private void walk(TreeNode n, StringBuilder path) {
    if (n == null) return;
    path.append((char) ('a' + n.val));
    if (n.left == null && n.right == null) {
        String s = new StringBuilder(path).reverse().toString();
        if (smallest == null || s.compareTo(smallest) < 0) smallest = s;
    }
    walk(n.left, path);
    walk(n.right, path);
    path.setLength(path.length() - 1);
}
```

*Time O(n·h), space O(h).* Building each leaf's string costs O(h). Choosing the smaller child greedily doesn't work, because a shorter string can win at a lower depth.

**442. Maximum Product of Splitted Binary Tree**  
Remove one edge to maximise the product of the two subtree sums.

```java
private final List<Long> sums = new ArrayList<>();

public int maxProduct(TreeNode root) {
    sums.clear();
    long total = subtreeSum(root), best = 0;
    for (long s : sums) best = Math.max(best, s * (total - s));
    return (int) (best % 1_000_000_007);
}

private long subtreeSum(TreeNode n) {
    if (n == null) return 0;
    long s = n.val + subtreeSum(n.left) + subtreeSum(n.right);
    sums.add(s);
    return s;
}
```

*Time O(n), space O(n).* Cutting an edge separates one subtree (sum s) from the rest (total − s); record every subtree sum, then try them all.

**443. Cousins in Binary Tree**  
Are `x` and `y` at the same depth with different parents?

```java
public boolean isCousins(TreeNode root, int x, int y) {
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    while (!q.isEmpty()) {
        boolean foundX = false, foundY = false;
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            if (n.left != null && n.right != null) {
                int a = n.left.val, b = n.right.val;
                if ((a == x && b == y) || (a == y && b == x)) return false;   // siblings
            }
            if (n.val == x) foundX = true;
            if (n.val == y) foundY = true;
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        if (foundX || foundY) return foundX && foundY;
    }
    return false;
}
```

*Time O(n), space O(w)* for the widest level.

**444. Evaluate Boolean Binary Tree**  
Leaves are 0/1; internal nodes are 2 (OR) or 3 (AND).

```java
public boolean evaluateTree(TreeNode root) {
    if (root.left == null) return root.val == 1;
    boolean l = evaluateTree(root.left), r = evaluateTree(root.right);
    return root.val == 2 ? l || r : l && r;
}
```

*Time O(n), space O(h).*

**445. Lowest Common Ancestor of Deepest Leaves**  
LCA of all the deepest leaves.

```java
public TreeNode lcaDeepestLeaves(TreeNode root) { return deepest(root).node; }

private record Result(TreeNode node, int depth) {}

private Result deepest(TreeNode n) {
    if (n == null) return new Result(null, 0);
    Result l = deepest(n.left), r = deepest(n.right);
    if (l.depth() == r.depth()) return new Result(n, l.depth() + 1);
    return l.depth() > r.depth() ? new Result(l.node(), l.depth() + 1) : new Result(r.node(), r.depth() + 1);
}
```

*Time O(n), space O(h).* If both sides are equally deep, the deepest leaves are on both sides and this node is their LCA; otherwise the answer lies in the deeper side. (Records need Java 16+.)

**446. Binary Tree Tilt**  
Sum over nodes of `|leftSubtreeSum - rightSubtreeSum|`.

```java
private int tilt;

public int findTilt(TreeNode root) {
    tilt = 0;
    total(root);
    return tilt;
}

private int total(TreeNode n) {
    if (n == null) return 0;
    int l = total(n.left), r = total(n.right);
    tilt += Math.abs(l - r);
    return n.val + l + r;
}
```

*Time O(n), space O(h).*

**447. Second Minimum Node In a Binary Tree**  
Each node has 0 or 2 children and equals the smaller child. Find the second smallest value.

```java
public int findSecondMinimumValue(TreeNode root) {
    long res = secondMin(root, root.val);
    return res == Long.MAX_VALUE ? -1 : (int) res;
}

private long secondMin(TreeNode n, int min) {
    if (n == null) return Long.MAX_VALUE;
    if (n.val > min) return n.val;                      // no need to go deeper: children are >= n.val
    return Math.min(secondMin(n.left, min), secondMin(n.right, min));
}
```

*Time O(n), space O(h).* The property means any node bigger than the root bounds its whole subtree, so the search stops there.

**448. Construct String from Binary Tree**  
Preorder string with parentheses, omitting unnecessary empty pairs.

```java
public String tree2str(TreeNode root) {
    StringBuilder sb = new StringBuilder();
    write(root, sb);
    return sb.toString();
}

private void write(TreeNode n, StringBuilder sb) {
    sb.append(n.val);
    if (n.left == null && n.right == null) return;
    sb.append('(');
    if (n.left != null) write(n.left, sb);
    sb.append(')');                                     // "()" is kept when only the right child exists
    if (n.right != null) { sb.append('('); write(n.right, sb); sb.append(')'); }
}
```

*Time O(n), space O(h).*

**449. Add One Row to Tree**  
Insert a row of nodes with value `val` at depth `depth`.

```java
public TreeNode addOneRow(TreeNode root, int val, int depth) {
    if (depth == 1) return new TreeNode(val, root, null);
    insertRow(root, val, depth, 1);
    return root;
}

private void insertRow(TreeNode n, int val, int depth, int cur) {
    if (n == null) return;
    if (cur == depth - 1) {
        n.left = new TreeNode(val, n.left, null);
        n.right = new TreeNode(val, null, n.right);
        return;
    }
    insertRow(n.left, val, depth, cur + 1);
    insertRow(n.right, val, depth, cur + 1);
}
```

*Time O(n), space O(h).*

**450. Flip Equivalent Binary Trees**  
Can one tree become the other by swapping children at some nodes?

```java
public boolean flipEquiv(TreeNode a, TreeNode b) {
    if (a == null || b == null) return a == b;
    if (a.val != b.val) return false;
    return (flipEquiv(a.left, b.left) && flipEquiv(a.right, b.right))
        || (flipEquiv(a.left, b.right) && flipEquiv(a.right, b.left));
}
```

*Time O(n), space O(h)* with distinct values: at most one of the two pairings can match by root value, so each node pair is explored a constant number of times.

**451. Boundary of Binary Tree**  
Left boundary, leaves, then reversed right boundary.

```java
public List<Integer> boundaryOfBinaryTree(TreeNode root) {
    List<Integer> res = new ArrayList<>(List.of(root.val));
    if (root.left == null && root.right == null) return res;
    for (TreeNode n = root.left; n != null; n = n.left != null ? n.left : n.right)
        if (n.left != null || n.right != null) res.add(n.val);
    addLeaves(root, res);
    Deque<Integer> right = new ArrayDeque<>();
    for (TreeNode n = root.right; n != null; n = n.right != null ? n.right : n.left)
        if (n.left != null || n.right != null) right.push(n.val);
    res.addAll(right);
    return res;
}

private void addLeaves(TreeNode n, List<Integer> res) {
    if (n == null) return;
    if (n.left == null && n.right == null) { res.add(n.val); return; }
    addLeaves(n.left, res);
    addLeaves(n.right, res);
}
```

*Time O(n), space O(n).* Three separate walks, each excluding leaves from the boundaries so none are counted twice. The root is never added as a leaf because the single-node case returns early.

**452. Find Leaves of Binary Tree**  
Repeatedly collect and remove all leaves.

```java
public List<List<Integer>> findLeaves(TreeNode root) {
    List<List<Integer>> res = new ArrayList<>();
    heightFromBottom(root, res);
    return res;
}

private int heightFromBottom(TreeNode n, List<List<Integer>> res) {
    if (n == null) return -1;
    int h = 1 + Math.max(heightFromBottom(n.left, res), heightFromBottom(n.right, res));
    if (h == res.size()) res.add(new ArrayList<>());
    res.get(h).add(n.val);
    return h;
}
```

*Time O(n), space O(n).* A node is removed in round h, where h is its height from the bottom, so no actual removal is needed.

**453. Count Univalue Subtrees**  
Count subtrees where all nodes share one value.

```java
private int univalCount;

public int countUnivalSubtrees(TreeNode root) {
    univalCount = 0;
    isUnival(root);
    return univalCount;
}

private boolean isUnival(TreeNode n) {
    if (n == null) return true;
    boolean l = isUnival(n.left), r = isUnival(n.right);      // evaluate both: no short-circuit
    if (!l || !r) return false;
    if (n.left != null && n.left.val != n.val) return false;
    if (n.right != null && n.right.val != n.val) return false;
    univalCount++;
    return true;
}
```

*Time O(n), space O(h).* Both children must be evaluated even if one fails, or their subtrees would be missed in the count.

**454. Binary Tree Longest Consecutive Sequence**  
Longest downward path where each child is parent + 1.

```java
public int longestConsecutive(TreeNode root) { return run(root, null, 0); }

private int run(TreeNode n, TreeNode parent, int len) {
    if (n == null) return len;
    len = parent != null && n.val == parent.val + 1 ? len + 1 : 1;
    return Math.max(len, Math.max(run(n.left, n, len), run(n.right, n, len)));
}
```

*Time O(n), space O(h).*

**455. Maximum Average Subtree**  
Max average value over all subtrees.

```java
private double bestAvg;

public double maximumAverageSubtree(TreeNode root) {
    bestAvg = 0;
    sumAndCount(root);
    return bestAvg;
}

private int[] sumAndCount(TreeNode n) {
    if (n == null) return new int[]{0, 0};
    int[] l = sumAndCount(n.left), r = sumAndCount(n.right);
    int sum = n.val + l[0] + r[0], count = 1 + l[1] + r[1];
    bestAvg = Math.max(bestAvg, (double) sum / count);
    return new int[]{sum, count};
}
```

*Time O(n), space O(h).*

**456. Step-By-Step Directions From a Binary Tree Node to Another**  
Directions ('U', 'L', 'R') from node `start` to node `dest`.

```java
public String getDirections(TreeNode root, int startValue, int destValue) {
    StringBuilder toStart = new StringBuilder(), toDest = new StringBuilder();
    findPath(root, startValue, toStart);
    findPath(root, destValue, toDest);
    int common = 0;
    while (common < toStart.length() && common < toDest.length() && toStart.charAt(common) == toDest.charAt(common)) common++;
    return "U".repeat(toStart.length() - common) + toDest.substring(common);
}

private boolean findPath(TreeNode n, int target, StringBuilder path) {
    if (n == null) return false;
    if (n.val == target) return true;
    path.append('L');
    if (findPath(n.left, target, path)) return true;
    path.setCharAt(path.length() - 1, 'R');
    if (findPath(n.right, target, path)) return true;
    path.setLength(path.length() - 1);
    return false;
}
```

*Time O(n), space O(h).* Root paths to both nodes share a prefix up to their LCA; replace start's remaining steps with 'U's and follow dest's.

**457. Number of Good Leaf Nodes Pairs**  
Count leaf pairs whose shortest path length is at most `distance` (≤ 10).

```java
private int goodPairs;

public int countPairs(TreeNode root, int distance) {
    goodPairs = 0;
    leafDepths(root, distance);
    return goodPairs;
}

private int[] leafDepths(TreeNode n, int distance) {      // count[d] = leaves at distance d below n
    int[] count = new int[distance + 1];
    if (n == null) return count;
    if (n.left == null && n.right == null) { count[1] = 1; return count; }
    int[] l = leafDepths(n.left, distance), r = leafDepths(n.right, distance);
    for (int a = 1; a <= distance; a++)
        for (int b = 1; a + b <= distance; b++) goodPairs += l[a] * r[b];
    for (int d = 1; d < distance; d++) count[d + 1] = l[d] + r[d];
    return count;
}
```

*Time O(n·D²), space O(h·D)* for D = distance. Each node pairs leaves across its two sides by depth, so only depth histograms of size D need to travel up.

## Binary Trees: Breadth-First Search

### How the Pattern Works

BFS visits a tree level by level with a queue. The key trick is to read `queue.size()` at the start of each level and process exactly that many nodes; everything added during that loop belongs to the next level. That gives per-level answers (averages, right side view, zigzag order) without storing depths.

**Signals:** "level order", "each level / row", "right side view", "minimum depth", "nearest", "width of a level", "connect nodes on the same level".

**Why the complexity is what it is:** every node enters and leaves the queue once: O(n) time. The queue holds at most one level plus part of the next, so space is O(w) for the maximum width w, which is up to about n/2 in a complete tree (the last level holds half the nodes). DFS uses O(h) instead, so BFS costs more memory on bushy trees and less on deep, narrow ones.

```java
// Template: level by level
public List<Integer> busiestManagerPerLevel(TreeNode root) {
    List<Integer> res = new ArrayList<>();
    if (root == null) return res;
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    while (!q.isEmpty()) {
        int best = Integer.MIN_VALUE;
        for (int size = q.size(); size > 0; size--) {     // exactly this level
            TreeNode n = q.poll();
            best = Math.max(best, n.val);
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        res.add(best);
    }
    return res;
}
```

### Problems

**458. Binary Tree Level Order Traversal**  
Values level by level.

```java
public List<List<Integer>> levelOrder(TreeNode root) {
    List<List<Integer>> res = new ArrayList<>();
    if (root == null) return res;
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    while (!q.isEmpty()) {
        List<Integer> level = new ArrayList<>();
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            level.add(n.val);
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        res.add(level);
    }
    return res;
}
```

*Time O(n), space O(w).*

**459. Binary Tree Level Order Traversal II**  
Levels from the bottom up.

```java
public List<List<Integer>> levelOrderBottom(TreeNode root) {
    LinkedList<List<Integer>> res = new LinkedList<>();
    if (root == null) return res;
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    while (!q.isEmpty()) {
        List<Integer> level = new ArrayList<>();
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            level.add(n.val);
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        res.addFirst(level);                              // O(1) prepend
    }
    return res;
}
```

*Time O(n), space O(w).*

**460. Binary Tree Zigzag Level Order Traversal**  
Alternate left-to-right and right-to-left per level.

```java
public List<List<Integer>> zigzagLevelOrder(TreeNode root) {
    List<List<Integer>> res = new ArrayList<>();
    if (root == null) return res;
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    for (boolean leftToRight = true; !q.isEmpty(); leftToRight = !leftToRight) {
        LinkedList<Integer> level = new LinkedList<>();
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            if (leftToRight) level.addLast(n.val); else level.addFirst(n.val);
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        res.add(level);
    }
    return res;
}
```

*Time O(n), space O(w).* The traversal order stays the same; only the insertion end changes.

**461. Binary Tree Right Side View**  
The last node of every level.

```java
public List<Integer> rightSideView(TreeNode root) {
    List<Integer> res = new ArrayList<>();
    see(root, 0, res);
    return res;
}

private void see(TreeNode n, int depth, List<Integer> res) {
    if (n == null) return;
    if (depth == res.size()) res.add(n.val);       // first node reached at this depth
    see(n.right, depth + 1, res);                  // right first
    see(n.left, depth + 1, res);
}
```

*Time O(n), space O(h).* A DFS that visits right children first meets each level's rightmost node first. The BFS version keeps the last node of each level.

**462. Average of Levels in Binary Tree**  
Average value per level.

```java
public List<Double> averageOfLevels(TreeNode root) {
    List<Double> res = new ArrayList<>();
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    while (!q.isEmpty()) {
        int size = q.size();
        long sum = 0;
        for (int i = 0; i < size; i++) {
            TreeNode n = q.poll();
            sum += n.val;
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        res.add((double) sum / size);
    }
    return res;
}
```

*Time O(n), space O(w).* `long` sum because node values can reach `Integer.MAX_VALUE`.

**463. Maximum Width of Binary Tree**  
Max width of any level, counting gaps between the end nodes.

```java
public int widthOfBinaryTree(TreeNode root) {
    Deque<Object[]> q = new ArrayDeque<>();
    q.add(new Object[]{root, 0L});
    int best = 0;
    while (!q.isEmpty()) {
        int size = q.size();
        long first = (long) q.peekFirst()[1], last = first;
        for (int i = 0; i < size; i++) {
            Object[] e = q.poll();
            TreeNode n = (TreeNode) e[0];
            long idx = (long) e[1] - first;              // re-base to avoid overflow on deep trees
            last = idx;
            if (n.left != null) q.add(new Object[]{n.left, 2 * idx});
            if (n.right != null) q.add(new Object[]{n.right, 2 * idx + 1});
        }
        best = (int) Math.max(best, last + 1);
    }
    return best;
}
```

*Time O(n), space O(w).* Number positions like a heap (children `2i`, `2i+1`); width is last − first + 1. Re-basing each level at 0 keeps the numbers from doubling past 64 bits.

**464. Populating Next Right Pointers in Each Node**  
In a perfect tree, point each node's `next` to its right neighbour.

```java
static class Node { int val; Node left, right, next; }

public Node connect(Node root) {
    for (Node levelStart = root; levelStart != null && levelStart.left != null; levelStart = levelStart.left) {
        for (Node n = levelStart; n != null; n = n.next) {
            n.left.next = n.right;
            if (n.next != null) n.right.next = n.next.left;
        }
    }
    return root;
}
```

*Time O(n), space O(1).* Each level is a linked list (via `next`) by the time we wire up the level below, so no queue is needed.

**465. Populating Next Right Pointers in Each Node II**  
Same for any binary tree.

```java
static class Node { int val; Node left, right, next; }

public Node connect(Node root) {
    Node levelStart = root;
    while (levelStart != null) {
        Node dummy = new Node(), tail = dummy;
        for (Node n = levelStart; n != null; n = n.next) {
            if (n.left != null) tail = tail.next = n.left;
            if (n.right != null) tail = tail.next = n.right;
        }
        levelStart = dummy.next;
    }
    return root;
}
```

*Time O(n), space O(1).* A dummy-headed list builds the next level while walking the current one.

**466. N-ary Tree Level Order Traversal**  
Level order for an N-ary tree.

```java
static class Node { int val; List<Node> children = new ArrayList<>(); }

public List<List<Integer>> levelOrder(Node root) {
    List<List<Integer>> res = new ArrayList<>();
    if (root == null) return res;
    Queue<Node> q = new ArrayDeque<>(List.of(root));
    while (!q.isEmpty()) {
        List<Integer> level = new ArrayList<>();
        for (int size = q.size(); size > 0; size--) {
            Node n = q.poll();
            level.add(n.val);
            q.addAll(n.children);
        }
        res.add(level);
    }
    return res;
}
```

*Time O(n), space O(w).*

**467. Maximum Depth of N-ary Tree**  
Depth of an N-ary tree.

```java
static class Node { int val; List<Node> children = new ArrayList<>(); }

public int maxDepth(Node root) {
    if (root == null) return 0;
    int best = 0;
    for (Node c : root.children) best = Math.max(best, maxDepth(c));
    return best + 1;
}
```

*Time O(n), space O(h).*

**468. N-ary Tree Preorder Traversal**  
Preorder for an N-ary tree, iteratively.

```java
static class Node { int val; List<Node> children = new ArrayList<>(); }

public List<Integer> preorder(Node root) {
    List<Integer> res = new ArrayList<>();
    Deque<Node> stack = new ArrayDeque<>();
    if (root != null) stack.push(root);
    while (!stack.isEmpty()) {
        Node n = stack.pop();
        res.add(n.val);
        for (int i = n.children.size() - 1; i >= 0; i--) stack.push(n.children.get(i));
    }
    return res;
}
```

*Time O(n), space O(n).* Children pushed in reverse are popped in order.

**469. Find Largest Value in Each Tree Row**  
Max per level.

```java
public List<Integer> largestValues(TreeNode root) {
    List<Integer> res = new ArrayList<>();
    largest(root, 0, res);
    return res;
}

private void largest(TreeNode n, int depth, List<Integer> res) {
    if (n == null) return;
    if (depth == res.size()) res.add(n.val); else res.set(depth, Math.max(res.get(depth), n.val));
    largest(n.left, depth + 1, res);
    largest(n.right, depth + 1, res);
}
```

*Time O(n), space O(h).* Per-level answers can also come from DFS by indexing results with the depth.

**470. Find Bottom Left Tree Value**  
Leftmost value in the last row.

```java
public int findBottomLeftValue(TreeNode root) {
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    TreeNode n = root;
    while (!q.isEmpty()) {
        n = q.poll();
        if (n.right != null) q.add(n.right);       // right before left: the last node polled is bottom-left
        if (n.left != null) q.add(n.left);
    }
    return n.val;
}
```

*Time O(n), space O(w).*

**471. Deepest Leaves Sum**  
Sum of the values on the deepest level.

```java
public int deepestLeavesSum(TreeNode root) {
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    int sum = 0;
    while (!q.isEmpty()) {
        sum = 0;
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            sum += n.val;
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
    }
    return sum;
}
```

*Time O(n), space O(w).* The last level's sum survives.

**472. Even Odd Tree**  
Even levels: odd values strictly increasing. Odd levels: even values strictly decreasing.

```java
public boolean isEvenOddTree(TreeNode root) {
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    for (int level = 0; !q.isEmpty(); level++) {
        int prev = level % 2 == 0 ? Integer.MIN_VALUE : Integer.MAX_VALUE;
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            boolean ok = level % 2 == 0 ? (n.val % 2 == 1 && n.val > prev) : (n.val % 2 == 0 && n.val < prev);
            if (!ok) return false;
            prev = n.val;
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
    }
    return true;
}
```

*Time O(n), space O(w).*

**473. Reverse Odd Levels of Binary Tree**  
In a perfect tree, reverse the values on every odd level.

```java
public TreeNode reverseOddLevels(TreeNode root) {
    swapMirror(root.left, root.right, 1);
    return root;
}

private void swapMirror(TreeNode a, TreeNode b, int level) {
    if (a == null) return;
    if (level % 2 == 1) { int t = a.val; a.val = b.val; b.val = t; }
    swapMirror(a.left, b.right, level + 1);              // mirror pairs at the next level
    swapMirror(a.right, b.left, level + 1);
}
```

*Time O(n), space O(log n).* Reversing a level swaps mirror-image pairs, and those pairs can be walked directly, like Symmetric Tree.

**474. Check Completeness of a Binary Tree**  
Is the tree complete?

```java
public boolean isCompleteTree(TreeNode root) {
    Queue<TreeNode> q = new LinkedList<>();          // LinkedList allows null elements; ArrayDeque doesn't
    q.add(root);
    boolean seenNull = false;
    while (!q.isEmpty()) {
        TreeNode n = q.poll();
        if (n == null) seenNull = true;
        else {
            if (seenNull) return false;               // a node after a gap
            q.add(n.left);
            q.add(n.right);
        }
    }
    return true;
}
```

*Time O(n), space O(w).* In level order, a complete tree has no node after the first missing child.

**475. Maximum Level Sum of a Binary Tree**  
Smallest level (1-indexed) with the maximal sum.

```java
public int maxLevelSum(TreeNode root) {
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    int bestLevel = 1;
    long best = Long.MIN_VALUE;
    for (int level = 1; !q.isEmpty(); level++) {
        long sum = 0;
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            sum += n.val;
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        if (sum > best) { best = sum; bestLevel = level; }
    }
    return bestLevel;
}
```

*Time O(n), space O(w).*

**476. Binary Tree Vertical Order Traversal**  
Group values by column, top to bottom, left to right within a row.

```java
public List<List<Integer>> verticalOrder(TreeNode root) {
    List<List<Integer>> res = new ArrayList<>();
    if (root == null) return res;
    Map<Integer, List<Integer>> cols = new HashMap<>();
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    Queue<Integer> colQ = new ArrayDeque<>(List.of(0));
    int min = 0, max = 0;
    while (!q.isEmpty()) {
        TreeNode n = q.poll();
        int c = colQ.poll();
        cols.computeIfAbsent(c, k -> new ArrayList<>()).add(n.val);
        min = Math.min(min, c);
        max = Math.max(max, c);
        if (n.left != null) { q.add(n.left); colQ.add(c - 1); }
        if (n.right != null) { q.add(n.right); colQ.add(c + 1); }
    }
    for (int c = min; c <= max; c++) res.add(cols.get(c));
    return res;
}
```

*Time O(n), space O(n).* BFS order already gives top-to-bottom, left-to-right within each column; tracking the column range avoids sorting the keys.

**477. Vertical Order Traversal of a Binary Tree**  
Columns left to right; within a column by row, then by value.

```java
public List<List<Integer>> verticalTraversal(TreeNode root) {
    List<int[]> nodes = new ArrayList<>();                 // {col, row, val}
    collect(root, 0, 0, nodes);
    nodes.sort((a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0])
                       : a[1] != b[1] ? Integer.compare(a[1], b[1]) : Integer.compare(a[2], b[2]));
    List<List<Integer>> res = new ArrayList<>();
    for (int i = 0; i < nodes.size(); i++) {
        if (i == 0 || nodes.get(i)[0] != nodes.get(i - 1)[0]) res.add(new ArrayList<>());
        res.get(res.size() - 1).add(nodes.get(i)[2]);
    }
    return res;
}

private void collect(TreeNode n, int row, int col, List<int[]> out) {
    if (n == null) return;
    out.add(new int[]{col, row, n.val});
    collect(n.left, row + 1, col - 1, out);
    collect(n.right, row + 1, col + 1, out);
}
```

*Time O(n log n), space O(n).* The tie-break by value forces a sort; a single sort by (column, row, value) handles all the rules at once.

**478. Cousins in Binary Tree II**  
Replace each node's value with the sum of its cousins' values.

```java
public TreeNode replaceValueInTree(TreeNode root) {
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    root.val = 0;
    while (!q.isEmpty()) {
        List<TreeNode> level = new ArrayList<>(q);
        q.clear();
        long nextSum = 0;
        for (TreeNode n : level) {
            if (n.left != null) nextSum += n.left.val;
            if (n.right != null) nextSum += n.right.val;
        }
        for (TreeNode n : level) {
            int siblings = (n.left != null ? n.left.val : 0) + (n.right != null ? n.right.val : 0);
            if (n.left != null) { n.left.val = (int) (nextSum - siblings); q.add(n.left); }
            if (n.right != null) { n.right.val = (int) (nextSum - siblings); q.add(n.right); }
        }
    }
    return root;
}
```

*Time O(n), space O(w).* A node's cousins are everyone on its level except its siblings, so `levelSum − siblingPairSum` gives the answer. Parents rewrite their children before the children are processed, so the original child values are read first.

**479. Kth Largest Sum in a Binary Tree**  
k-th largest level sum.

```java
public long kthLargestLevelSum(TreeNode root, int k) {
    PriorityQueue<Long> minHeap = new PriorityQueue<>();
    Queue<TreeNode> q = new ArrayDeque<>(List.of(root));
    while (!q.isEmpty()) {
        long sum = 0;
        for (int size = q.size(); size > 0; size--) {
            TreeNode n = q.poll();
            sum += n.val;
            if (n.left != null) q.add(n.left);
            if (n.right != null) q.add(n.right);
        }
        minHeap.add(sum);
        if (minHeap.size() > k) minHeap.poll();
    }
    return minHeap.size() < k ? -1 : minHeap.peek();
}
```

*Time O(n + L log k), space O(w + k)* for L levels. A size-k min-heap keeps the k largest sums.

## Binary Search Trees

### How the Pattern Works

A binary search tree keeps every value in a node's left subtree smaller than the node and every value in its right subtree larger. Two consequences drive almost every BST problem:

1. **An inorder traversal visits values in sorted order.** Validation, k-th smallest, minimum difference, recovering swapped nodes and two-sum all become "walk the sorted sequence".
2. **At each node you know which side the answer is on**, so search, insert, delete, floor/ceiling and LCA walk a single root-to-leaf path instead of the whole tree.

**Signals:** "BST", "sorted order", "k-th smallest", "successor", "closest value", "range of values", "validate".

**Why the complexity is what it is:** single-path operations cost O(h): O(log n) for a balanced tree, O(n) for a degenerate one (insert sorted keys into a plain BST and you get a linked list). That's why `TreeMap` uses a red-black tree, which guarantees h = O(log n). Inorder-based solutions visit every node, O(n), unless they can stop early: k-th smallest stops after k nodes plus the path down, O(h + k). Recursion or an explicit stack costs O(h) space.

### Problems

**480. Validate Binary Search Tree**  
Is the tree a valid BST?

```java
public boolean isValidBST(TreeNode root) { return valid(root, Long.MIN_VALUE, Long.MAX_VALUE); }

private boolean valid(TreeNode n, long lo, long hi) {
    if (n == null) return true;
    if (n.val <= lo || n.val >= hi) return false;
    return valid(n.left, lo, n.val) && valid(n.right, n.val, hi);
}
```

*Time O(n), space O(h).* Checking only a node against its children misses violations further down; passing the allowed range catches them. `long` bounds handle nodes equal to `Integer.MIN_VALUE` or `MAX_VALUE`.

**481. Kth Smallest Element in a BST**  
k-th smallest value (1-indexed).

```java
public int kthSmallest(TreeNode root, int k) {
    Deque<TreeNode> stack = new ArrayDeque<>();
    for (TreeNode cur = root; ; cur = cur.right) {
        while (cur != null) { stack.push(cur); cur = cur.left; }
        cur = stack.pop();
        if (--k == 0) return cur.val;
    }
}
```

*Time O(h + k), space O(h).* An iterative inorder traversal stops as soon as the k-th node is popped. If the tree changes often, storing subtree sizes in nodes gives O(h) per query.

**482. Lowest Common Ancestor of a Binary Search Tree**  
LCA of `p` and `q` in a BST.

```java
public TreeNode lowestCommonAncestorBST(TreeNode root, TreeNode p, TreeNode q) {
    while (true) {
        if (p.val < root.val && q.val < root.val) root = root.left;
        else if (p.val > root.val && q.val > root.val) root = root.right;
        else return root;                               // they split here (or one of them is here)
    }
}
```

*Time O(h), space O(1).* The LCA is the first node whose value lies between p and q.

**483. Search in a Binary Search Tree**  
Return the node with value `val`.

```java
public TreeNode searchBST(TreeNode root, int val) {
    while (root != null && root.val != val) root = val < root.val ? root.left : root.right;
    return root;
}
```

*Time O(h), space O(1).*

**484. Insert into a Binary Search Tree**  
Insert a value (not already present).

```java
public TreeNode insertIntoBST(TreeNode root, int val) {
    if (root == null) return new TreeNode(val);
    for (TreeNode cur = root; ; ) {
        if (val < cur.val) { if (cur.left == null) { cur.left = new TreeNode(val); break; } cur = cur.left; }
        else { if (cur.right == null) { cur.right = new TreeNode(val); break; } cur = cur.right; }
    }
    return root;
}
```

*Time O(h), space O(1).* New values always go in as leaves.

**485. Delete Node in a BST**  
Delete the node with value `key`.

```java
public TreeNode deleteNode(TreeNode root, int key) {
    if (root == null) return null;
    if (key < root.val) root.left = deleteNode(root.left, key);
    else if (key > root.val) root.right = deleteNode(root.right, key);
    else {
        if (root.left == null) return root.right;
        if (root.right == null) return root.left;
        TreeNode succ = root.right;
        while (succ.left != null) succ = succ.left;     // smallest in the right subtree
        root.val = succ.val;
        root.right = deleteNode(root.right, succ.val);
    }
    return root;
}
```

*Time O(h), space O(h).* A node with two children is replaced by its inorder successor, which has no left child and is therefore easy to remove.

**486. Convert Sorted Array to Binary Search Tree**  
Height-balanced BST from a sorted array.

```java
public TreeNode sortedArrayToBST(int[] nums) { return build(nums, 0, nums.length - 1); }

private TreeNode build(int[] a, int lo, int hi) {
    if (lo > hi) return null;
    int mid = (lo + hi) >>> 1;
    return new TreeNode(a[mid], build(a, lo, mid - 1), build(a, mid + 1, hi));
}
```

*Time O(n), space O(log n).* Picking the middle as root splits the rest evenly, so the depth is log n.

**487. Convert Sorted List to Binary Search Tree**  
Height-balanced BST from a sorted linked list.

```java
private ListNode cur;

public TreeNode sortedListToBST(ListNode head) {
    int n = 0;
    for (ListNode p = head; p != null; p = p.next) n++;
    cur = head;
    return build(0, n - 1);
}

private TreeNode build(int lo, int hi) {            // builds in inorder, consuming the list in order
    if (lo > hi) return null;
    int mid = (lo + hi) >>> 1;
    TreeNode left = build(lo, mid - 1);
    TreeNode node = new TreeNode(cur.val);
    cur = cur.next;
    node.left = left;
    node.right = build(mid + 1, hi);
    return node;
}
```

*Time O(n), space O(log n).* Building the tree in inorder means the list is consumed exactly in order, so there's no need to find the middle repeatedly (which would cost O(n log n)).

**488. Binary Search Tree Iterator**  
Iterator over a BST in sorted order with O(h) memory.

```java
class BSTIterator {
    private final Deque<TreeNode> stack = new ArrayDeque<>();

    public BSTIterator(TreeNode root) { pushLeft(root); }

    public int next() {
        TreeNode n = stack.pop();
        pushLeft(n.right);
        return n.val;
    }

    public boolean hasNext() { return !stack.isEmpty(); }

    private void pushLeft(TreeNode n) { for (; n != null; n = n.left) stack.push(n); }
}
```

*Amortised O(1) per `next`, space O(h).* Each node is pushed and popped once over the whole iteration, so n calls cost O(n).

**489. Two Sum IV - Input is a BST**  
Are there two nodes summing to `k`?

```java
public boolean findTarget(TreeNode root, int k) { return find(root, k, new HashSet<>()); }

private boolean find(TreeNode n, int k, Set<Integer> seen) {
    if (n == null) return false;
    if (seen.contains(k - n.val)) return true;
    seen.add(n.val);
    return find(n.left, k, seen) || find(n.right, k, seen);
}
```

*Time O(n), space O(n).* A forward and a reverse BST iterator with two pointers gives O(h) space instead.

**490. Minimum Absolute Difference in BST**  
Minimum difference between any two values.

```java
private Integer prevVal;
private int minDiff;

public int getMinimumDifference(TreeNode root) {
    prevVal = null;
    minDiff = Integer.MAX_VALUE;
    inorder(root);
    return minDiff;
}

private void inorder(TreeNode n) {
    if (n == null) return;
    inorder(n.left);
    if (prevVal != null) minDiff = Math.min(minDiff, n.val - prevVal);
    prevVal = n.val;
    inorder(n.right);
}
```

*Time O(n), space O(h).* In sorted order the closest pair is always adjacent.

**491. Range Sum of BST**  
Sum of values within `[low, high]`.

```java
public int rangeSumBST(TreeNode n, int low, int high) {
    if (n == null) return 0;
    if (n.val < low) return rangeSumBST(n.right, low, high);      // left subtree is all too small
    if (n.val > high) return rangeSumBST(n.left, low, high);
    return n.val + rangeSumBST(n.left, low, high) + rangeSumBST(n.right, low, high);
}
```

*Time O(n) worst case, space O(h).* The BST property prunes whole subtrees outside the range, so only nodes in range plus the boundary paths are visited.

**492. Trim a Binary Search Tree**  
Remove nodes outside `[low, high]`.

```java
public TreeNode trimBST(TreeNode n, int low, int high) {
    if (n == null) return null;
    if (n.val < low) return trimBST(n.right, low, high);
    if (n.val > high) return trimBST(n.left, low, high);
    n.left = trimBST(n.left, low, high);
    n.right = trimBST(n.right, low, high);
    return n;
}
```

*Time O(n), space O(h).* An out-of-range node is replaced by the trimmed version of its only possibly valid side.

**493. Recover Binary Search Tree**  
Two nodes were swapped by mistake; fix the tree without changing its structure.

```java
private TreeNode first, second, prev;

public void recoverTree(TreeNode root) {
    first = second = prev = null;
    walk(root);
    int t = first.val; first.val = second.val; second.val = t;
}

private void walk(TreeNode n) {
    if (n == null) return;
    walk(n.left);
    if (prev != null && prev.val > n.val) {            // an inversion in the inorder sequence
        if (first == null) first = prev;
        second = n;
    }
    prev = n;
    walk(n.right);
}
```

*Time O(n), space O(h).* Swapping two values in a sorted sequence creates one inversion (adjacent swap) or two; the first element of the first inversion and the second of the last are the culprits. Morris traversal makes it O(1) space.

**494. Construct Binary Search Tree from Preorder Traversal**  
Rebuild a BST from its preorder.

```java
private int idx;

public TreeNode bstFromPreorder(int[] preorder) {
    idx = 0;
    return build(preorder, Integer.MAX_VALUE);
}

private TreeNode build(int[] pre, int bound) {
    if (idx == pre.length || pre[idx] > bound) return null;
    TreeNode n = new TreeNode(pre[idx++]);
    n.left = build(pre, n.val);                         // left values must be below this node
    n.right = build(pre, bound);
    return n;
}
```

*Time O(n), space O(h).* Each value is consumed once; the upper bound tells a subtree where to stop.

**495. Inorder Successor in BST**  
Node with the smallest value greater than `p`.

```java
public TreeNode inorderSuccessor(TreeNode root, TreeNode p) {
    TreeNode succ = null;
    while (root != null) {
        if (p.val < root.val) { succ = root; root = root.left; }   // candidate; look for a smaller one
        else root = root.right;
    }
    return succ;
}
```

*Time O(h), space O(1).* A ceiling search for "strictly greater than p".

**496. Closest Binary Search Tree Value**  
Value closest to a real `target` (smaller value on ties).

```java
public int closestValue(TreeNode root, double target) {
    int best = root.val;
    for (TreeNode n = root; n != null; n = target < n.val ? n.left : n.right) {
        double d = Math.abs(n.val - target), bd = Math.abs(best - target);
        if (d < bd || (d == bd && n.val < best)) best = n.val;
    }
    return best;
}
```

*Time O(h), space O(1).* The closest value is on the search path for the target.

**497. Closest Binary Search Tree Value II**  
The `k` values closest to `target`.

```java
public List<Integer> closestKValues(TreeNode root, double target, int k) {
    LinkedList<Integer> window = new LinkedList<>();
    closest(root, target, k, window);
    return window;
}

private void closest(TreeNode n, double target, int k, LinkedList<Integer> window) {
    if (n == null) return;
    closest(n.left, target, k, window);
    if (window.size() < k) window.add(n.val);
    else if (Math.abs(n.val - target) < Math.abs(window.getFirst() - target)) { window.removeFirst(); window.add(n.val); }
    else return;                                        // further values are only farther
    closest(n.right, target, k, window);
}
```

*Time O(n) worst case, space O(h + k).* Inorder gives sorted values; a sliding window of k values drops its oldest whenever a closer one arrives and stops once values start getting farther. Two stacks (predecessors and successors) give O(h + k).

**498. Unique Binary Search Trees II**  
Generate all structurally unique BSTs with values 1..n.

```java
public List<TreeNode> generateTrees(int n) { return gen(1, n); }

private List<TreeNode> gen(int lo, int hi) {
    List<TreeNode> res = new ArrayList<>();
    if (lo > hi) { res.add(null); return res; }
    for (int root = lo; root <= hi; root++)
        for (TreeNode l : gen(lo, root - 1))
            for (TreeNode r : gen(root + 1, hi)) res.add(new TreeNode(root, l, r));   // subtrees are shared
    return res;
}
```

*Time O(n·Cₙ) roughly, space the same* where Cₙ is the n-th Catalan number (≈ 4ⁿ / n^1.5), the number of trees. Output size dominates; subtrees are shared between results rather than copied.

**499. Find Mode in Binary Search Tree**  
Most frequent value(s) in a BST with duplicates.

```java
private Integer last;
private int run, bestRun;
private List<Integer> modes;

public int[] findMode(TreeNode root) {
    last = null; run = 0; bestRun = 0; modes = new ArrayList<>();
    visit(root);
    return modes.stream().mapToInt(Integer::intValue).toArray();
}

private void visit(TreeNode n) {
    if (n == null) return;
    visit(n.left);
    run = last != null && last == n.val ? run + 1 : 1;
    last = n.val;
    if (run > bestRun) { bestRun = run; modes.clear(); }
    if (run == bestRun) modes.add(n.val);
    visit(n.right);
}
```

*Time O(n), space O(h).* Inorder groups equal values together, so counting runs needs no map.

**500. Convert BST to Greater Tree**  
Each node becomes itself plus the sum of all greater values.

```java
private int running;

public TreeNode convertBST(TreeNode root) {
    running = 0;
    reverseInorder(root);
    return root;
}

private void reverseInorder(TreeNode n) {
    if (n == null) return;
    reverseInorder(n.right);
    n.val = running += n.val;
    reverseInorder(n.left);
}
```

*Time O(n), space O(h).* Reverse inorder visits values from largest to smallest, so a running sum is exactly "everything greater".

**501. Balance a Binary Search Tree**  
Return a balanced BST with the same values.

```java
public TreeNode balanceBST(TreeNode root) {
    List<TreeNode> nodes = new ArrayList<>();
    flatten(root, nodes);
    return rebuild(nodes, 0, nodes.size() - 1);
}

private void flatten(TreeNode n, List<TreeNode> out) {
    if (n == null) return;
    flatten(n.left, out);
    out.add(n);
    flatten(n.right, out);
}

private TreeNode rebuild(List<TreeNode> nodes, int lo, int hi) {
    if (lo > hi) return null;
    int mid = (lo + hi) >>> 1;
    TreeNode n = nodes.get(mid);
    n.left = rebuild(nodes, lo, mid - 1);
    n.right = rebuild(nodes, mid + 1, hi);
    return n;
}
```

*Time O(n), space O(n).* Inorder gives the sorted sequence; the sorted-array-to-BST recursion rebuilds it balanced, reusing the nodes.

**502. Increasing Order Search Tree**  
Rearrange into a right-only chain in sorted order.

```java
private TreeNode chainTail;

public TreeNode increasingBST(TreeNode root) {
    TreeNode dummy = new TreeNode();
    chainTail = dummy;
    relink(root);
    return dummy.right;
}

private void relink(TreeNode n) {
    if (n == null) return;
    relink(n.left);
    n.left = null;
    chainTail.right = n;
    chainTail = n;
    relink(n.right);
}
```

*Time O(n), space O(h).*

**503. Maximum Sum BST in Binary Tree**  
Max sum of any subtree that is a valid BST.

```java
private int bestSum;

public int maxSumBST(TreeNode root) {
    bestSum = 0;
    info(root);
    return bestSum;
}

private int[] info(TreeNode n) {          // {isBST (1/0), min, max, sum}
    if (n == null) return new int[]{1, Integer.MAX_VALUE, Integer.MIN_VALUE, 0};
    int[] l = info(n.left), r = info(n.right);
    if (l[0] == 1 && r[0] == 1 && l[2] < n.val && n.val < r[1]) {
        int sum = l[3] + r[3] + n.val;
        bestSum = Math.max(bestSum, sum);
        return new int[]{1, Math.min(l[1], n.val), Math.max(r[2], n.val), sum};
    }
    return new int[]{0, 0, 0, 0};
}
```

*Time O(n), space O(h).* Each subtree reports whether it's a BST with its min, max and sum, so the parent checks validity in O(1). The empty tree's min/max sentinels make leaf checks work without special cases.

**504. Largest BST Subtree**  
Size of the largest subtree that is a BST.

```java
public int largestBSTSubtree(TreeNode root) { return sizeInfo(root)[3]; }

private int[] sizeInfo(TreeNode n) {      // {size if BST else -1, min, max, best size below}
    if (n == null) return new int[]{0, Integer.MAX_VALUE, Integer.MIN_VALUE, 0};
    int[] l = sizeInfo(n.left), r = sizeInfo(n.right);
    if (l[0] >= 0 && r[0] >= 0 && l[2] < n.val && n.val < r[1]) {
        int size = l[0] + r[0] + 1;
        return new int[]{size, Math.min(l[1], n.val), Math.max(r[2], n.val), size};
    }
    return new int[]{-1, 0, 0, Math.max(l[3], r[3])};
}
```

*Time O(n), space O(h).* Same bottom-up summary as the previous problem.

**505. Verify Preorder Sequence in Binary Search Tree**  
Is the array a valid BST preorder?

```java
public boolean verifyPreorder(int[] preorder) {
    int low = Integer.MIN_VALUE, top = -1;
    for (int x : preorder) {
        if (x < low) return false;
        while (top >= 0 && preorder[top] < x) low = preorder[top--];   // moving to a right subtree
        preorder[++top] = x;                                            // reuse the array as the stack
    }
    return true;
}
```

*Time O(n), space O(1).* When a larger value appears we've gone right of some ancestors, and every later value must exceed the last ancestor popped.

**506. All Elements in Two Binary Search Trees**  
All values of two BSTs in sorted order.

```java
public List<Integer> getAllElements(TreeNode a, TreeNode b) {
    List<Integer> la = new ArrayList<>(), lb = new ArrayList<>(), res = new ArrayList<>();
    inorderInto(a, la);
    inorderInto(b, lb);
    for (int i = 0, j = 0; i < la.size() || j < lb.size(); )
        res.add(j == lb.size() || (i < la.size() && la.get(i) <= lb.get(j)) ? la.get(i++) : lb.get(j++));
    return res;
}

private void inorderInto(TreeNode n, List<Integer> out) {
    if (n == null) return;
    inorderInto(n.left, out);
    out.add(n.val);
    inorderInto(n.right, out);
}
```

*Time O(m + n), space O(m + n).* Two sorted lists, one merge.

## Tries

### How the Pattern Works

A trie (prefix tree) stores strings character by character along a path from the root; words that share a prefix share the nodes for it. Each node has up to 26 children (for lowercase letters) and a flag marking the end of a word. Looking up a word or a prefix walks one node per character.

Tries beat a `HashSet<String>` when you need prefix operations (starts-with, autocomplete, "search with wildcards", "find all words on a board"), and a binary trie over the bits of integers answers "maximum XOR with x" greedily.

**Signals:** "prefix", "starts with", "autocomplete", "dictionary of words", "wildcard search", "word search with many words", "maximum XOR".

**Why the complexity is what it is:** insert and search take O(L) for a word of length L, regardless of how many words are stored, because each character moves one level down and child lookup in an array is O(1). Space is O(total characters × alphabet size) in the worst case (no shared prefixes, 26 pointers per node); shared prefixes reduce it. A binary trie over 32-bit integers has depth 32, so each operation is O(32) = O(1).

### Problems

**507. Implement Trie (Prefix Tree)**  
`insert`, `search` and `startsWith`.

```java
class Trie {
    private final Trie[] next = new Trie[26];
    private boolean isWord;

    public void insert(String word) {
        Trie node = this;
        for (char c : word.toCharArray()) {
            if (node.next[c - 'a'] == null) node.next[c - 'a'] = new Trie();
            node = node.next[c - 'a'];
        }
        node.isWord = true;
    }

    public boolean search(String word) { Trie n = find(word); return n != null && n.isWord; }

    public boolean startsWith(String prefix) { return find(prefix) != null; }

    private Trie find(String s) {
        Trie node = this;
        for (int i = 0; i < s.length() && node != null; i++) node = node.next[s.charAt(i) - 'a'];
        return node;
    }
}
```

*Each operation O(L), space O(total characters × 26).* One node per character, array indexing for children.

**508. Design Add and Search Words Data Structure**  
`addWord` and `search` where `.` matches any letter.

```java
class WordDictionary {
    private final WordDictionary[] next = new WordDictionary[26];
    private boolean isWord;

    public void addWord(String word) {
        WordDictionary node = this;
        for (char c : word.toCharArray()) {
            if (node.next[c - 'a'] == null) node.next[c - 'a'] = new WordDictionary();
            node = node.next[c - 'a'];
        }
        node.isWord = true;
    }

    public boolean search(String word) { return match(word, 0, this); }

    private boolean match(String w, int i, WordDictionary node) {
        if (i == w.length()) return node.isWord;
        char c = w.charAt(i);
        if (c != '.') return node.next[c - 'a'] != null && match(w, i + 1, node.next[c - 'a']);
        for (WordDictionary child : node.next) if (child != null && match(w, i + 1, child)) return true;
        return false;
    }
}
```

*`addWord` O(L); `search` O(L) without dots, up to O(26^d · L) with d dots.* A wildcard branches into every child, so cost grows with the number of dots; in practice the trie's actual branching is much smaller than 26.

**509. Word Search II**  
Find all dictionary words that can be traced on a letter grid.

```java
static class Node { Node[] next = new Node[26]; String word; }

public List<String> findWords(char[][] board, String[] words) {
    Node root = new Node();
    for (String w : words) {
        Node n = root;
        for (char c : w.toCharArray()) n = n.next[c - 'a'] == null ? (n.next[c - 'a'] = new Node()) : n.next[c - 'a'];
        n.word = w;
    }
    List<String> res = new ArrayList<>();
    for (int r = 0; r < board.length; r++)
        for (int c = 0; c < board[0].length; c++) dfs(board, r, c, root, res);
    return res;
}

private void dfs(char[][] b, int r, int c, Node parent, List<String> res) {
    if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] == '#') return;
    char ch = b[r][c];
    Node node = parent.next[ch - 'a'];
    if (node == null) return;                              // no word continues this way
    if (node.word != null) { res.add(node.word); node.word = null; }   // report once
    b[r][c] = '#';
    dfs(b, r + 1, c, node, res); dfs(b, r - 1, c, node, res);
    dfs(b, r, c + 1, node, res); dfs(b, r, c - 1, node, res);
    b[r][c] = ch;
}
```

*Time O(m·n·4·3^(L−1)) worst case, space O(total word length).* Each cell starts a DFS of depth at most L (the longest word), with 4 choices first and 3 afterwards (you can't step back). The trie lets one DFS check all words at once and prune paths that match no prefix, which is far better than searching each word separately.

**510. Replace Words**  
Replace each word in a sentence with its shortest root from a dictionary.

```java
public String replaceWords(List<String> dictionary, String sentence) {
    Trie root = new Trie();
    for (String w : dictionary) root.insert(w);
    StringBuilder sb = new StringBuilder();
    for (String word : sentence.split(" ")) {
        if (sb.length() > 0) sb.append(' ');
        sb.append(root.shortestRoot(word));
    }
    return sb.toString();
}

static class Trie {
    Trie[] next = new Trie[26];
    boolean end;

    void insert(String w) {
        Trie n = this;
        for (char c : w.toCharArray()) n = n.next[c - 'a'] == null ? (n.next[c - 'a'] = new Trie()) : n.next[c - 'a'];
        n.end = true;
    }

    String shortestRoot(String w) {
        Trie n = this;
        for (int i = 0; i < w.length(); i++) {
            n = n.next[w.charAt(i) - 'a'];
            if (n == null) return w;
            if (n.end) return w.substring(0, i + 1);
        }
        return w;
    }
}
```

*Time O(D + S), space O(D)* for total dictionary length D and sentence length S. Each word walks the trie only until the first root ends.

**511. Longest Word in Dictionary**  
Longest word buildable one character at a time from other words (smallest lexicographically on ties).

```java
public String longestWord(String[] words) {
    Arrays.sort(words);
    Set<String> built = new HashSet<>(List.of(""));
    String best = "";
    for (String w : words) {
        if (built.contains(w.substring(0, w.length() - 1))) {
            built.add(w);
            if (w.length() > best.length()) best = w;
        }
    }
    return best;
}
```

*Time O(n log n · L), space O(n·L).* After sorting, every prefix of a word comes before it, so one pass knows whether its parent was buildable. Sorting also makes the first longest word the lexicographically smallest. A trie with BFS/DFS gives O(total length).

**512. Maximum XOR of Two Numbers in an Array**  
Max `nums[i] XOR nums[j]`.

```java
public int findMaximumXOR(int[] nums) {
    int[][] trie = new int[nums.length * 31 + 1][2];
    int nodes = 1, best = 0;
    for (int x : nums) {
        int cur = 0, alt = 0, xor = 0;
        for (int b = 30; b >= 0; b--) {                       // insert x
            int bit = (x >> b) & 1;
            if (trie[cur][bit] == 0) trie[cur][bit] = nodes++;
            cur = trie[cur][bit];
        }
        for (int b = 30; b >= 0; b--) {                       // greedily take the opposite bit
            int want = ((x >> b) & 1) ^ 1;
            if (trie[alt][want] != 0) { xor |= 1 << b; alt = trie[alt][want]; }
            else alt = trie[alt][want ^ 1];
        }
        best = Math.max(best, xor);
    }
    return best;
}
```

*Time O(31·n), space O(31·n).* A binary trie of the numbers seen so far; to maximise XOR, prefer the opposite bit at every level from the top, since a higher bit outweighs all lower bits together. Inserting x before querying makes the trie non-empty (x XOR x = 0 is a valid fallback).

**513. Search Suggestions System**  
After each typed character, up to three lexicographically smallest products with that prefix.

```java
public List<List<String>> suggestedProducts(String[] products, String searchWord) {
    Arrays.sort(products);
    List<List<String>> res = new ArrayList<>();
    String prefix = "";
    for (char c : searchWord.toCharArray()) {
        prefix += c;
        int lo = 0, hi = products.length;                     // first product >= prefix
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (products[mid].compareTo(prefix) >= 0) hi = mid; else lo = mid + 1; }
        List<String> row = new ArrayList<>();
        for (int i = lo; i < Math.min(lo + 3, products.length) && products[i].startsWith(prefix); i++) row.add(products[i]);
        res.add(row);
    }
    return res;
}
```

*Time O(n log n · L + m · L log n), space O(1)* beyond the output. Sorted strings that share a prefix are contiguous, so binary search finds the first one; a trie storing the top three per node is the alternative with O(m) queries.

**514. Map Sum Pairs**  
`insert(key, val)` and `sum(prefix)` = sum of values of keys with that prefix.

```java
class MapSum {
    private final int[][] next = new int[2501][26];
    private final int[] score = new int[2501];
    private final Map<String, Integer> values = new HashMap<>();
    private int nodes = 1;

    public void insert(String key, int val) {
        int delta = val - values.getOrDefault(key, 0);      // overwriting adjusts by the difference
        values.put(key, val);
        int cur = 0;
        for (char c : key.toCharArray()) {
            if (next[cur][c - 'a'] == 0) next[cur][c - 'a'] = nodes++;
            cur = next[cur][c - 'a'];
            score[cur] += delta;
        }
    }

    public int sum(String prefix) {
        int cur = 0;
        for (char c : prefix.toCharArray()) if ((cur = next[cur][c - 'a']) == 0) return 0;
        return score[cur];
    }
}
```

*Both O(L), space O(total characters).* Each trie node stores the total value of keys passing through it, so a prefix sum is one walk. The array sizes follow the problem's limits (50 calls × length 50).

**515. Stream of Characters**  
After each streamed letter, does some suffix of the stream equal a dictionary word?

```java
class StreamChecker {
    private static final class Node { Node[] next = new Node[26]; boolean end; }
    private final Node root = new Node();
    private final StringBuilder stream = new StringBuilder();
    private int maxLen = 0;

    public StreamChecker(String[] words) {
        for (String w : words) {                             // insert reversed words
            Node cur = root;
            for (int i = w.length() - 1; i >= 0; i--) {
                int c = w.charAt(i) - 'a';
                if (cur.next[c] == null) cur.next[c] = new Node();
                cur = cur.next[c];
            }
            cur.end = true;
            maxLen = Math.max(maxLen, w.length());
        }
    }

    public boolean query(char letter) {
        stream.append(letter);
        Node cur = root;
        for (int i = stream.length() - 1; i >= 0 && i >= stream.length() - maxLen; i--) {
            cur = cur.next[stream.charAt(i) - 'a'];
            if (cur == null) return false;
            if (cur.end) return true;
        }
        return false;
    }
}
```

*Query O(L) for the longest word L, space O(total characters).* Storing reversed words turns "suffix of the stream" into "prefix of the reversed stream", which a trie handles by walking backwards from the newest letter.

**516. Concatenated Words**  
Words that are made of at least two shorter words from the list.

```java
public List<String> findAllConcatenatedWordsInADict(String[] words) {
    Set<String> dict = new HashSet<>(Arrays.asList(words));
    List<String> res = new ArrayList<>();
    for (String w : words) {
        if (w.isEmpty()) continue;
        dict.remove(w);                                      // must use other words
        boolean[] can = new boolean[w.length() + 1];
        can[0] = true;
        for (int i = 1; i <= w.length(); i++)
            for (int j = 0; j < i && !can[i]; j++) can[i] = can[j] && dict.contains(w.substring(j, i));
        if (can[w.length()]) res.add(w);
        dict.add(w);
    }
    return res;
}
```

*Time O(n·L³), space O(n·L).* Word Break per word: O(L²) split points, each with an O(L) substring hash. A trie walk from each start position cuts the substring cost and brings it to O(n·L²).

**517. Sum of Prefix Scores of Strings**  
For each word, sum over its prefixes of how many words start with that prefix.

```java
public int[] sumPrefixScores(String[] words) {
    int total = 0;
    for (String w : words) total += w.length();
    int[][] next = new int[total + 1][26];
    int[] count = new int[total + 1];
    int nodes = 1;
    for (String w : words) {
        int cur = 0;
        for (char c : w.toCharArray()) {
            if (next[cur][c - 'a'] == 0) next[cur][c - 'a'] = nodes++;
            cur = next[cur][c - 'a'];
            count[cur]++;
        }
    }
    int[] res = new int[words.length];
    for (int i = 0; i < words.length; i++) {
        int cur = 0;
        for (char c : words[i].toCharArray()) { cur = next[cur][c - 'a']; res[i] += count[cur]; }
    }
    return res;
}
```

*Time O(total length), space O(26 × total length).* Each node counts how many words pass through it, which is exactly that prefix's score.

**518. Maximum XOR With an Element From Array**  
For each query `(x, m)`, max `x XOR nums[j]` over `nums[j] <= m`.

```java
public int[] maximizeXor(int[] nums, int[][] queries) {
    Arrays.sort(nums);
    Integer[] order = new Integer[queries.length];
    for (int i = 0; i < order.length; i++) order[i] = i;
    Arrays.sort(order, Comparator.comparingInt(i -> queries[i][1]));
    int[][] trie = new int[nums.length * 31 + 1][2];
    int nodes = 1, k = 0;
    int[] res = new int[queries.length];
    for (int qi : order) {
        int x = queries[qi][0], m = queries[qi][1];
        while (k < nums.length && nums[k] <= m) {              // add every number allowed by this query
            int cur = 0;
            for (int b = 30; b >= 0; b--) {
                int bit = (nums[k] >> b) & 1;
                if (trie[cur][bit] == 0) trie[cur][bit] = nodes++;
                cur = trie[cur][bit];
            }
            k++;
        }
        if (k == 0) { res[qi] = -1; continue; }
        int cur = 0, xor = 0;
        for (int b = 30; b >= 0; b--) {
            int want = ((x >> b) & 1) ^ 1;
            if (trie[cur][want] != 0) { xor |= 1 << b; cur = trie[cur][want]; } else cur = trie[cur][want ^ 1];
        }
        res[qi] = xor;
    }
    return res;
}
```

*Time O((n + q)·31 + n log n + q log q), space O(31·n).* Answering queries offline in order of m means the trie only ever grows; each query is then the plain max-XOR walk.

**519. Short Encoding of Words**  
Shortest reference string `"time#bell#"` such that every word is a suffix ending at some `#`.

```java
public int minimumLengthEncoding(String[] words) {
    Set<String> keep = new HashSet<>(Arrays.asList(words));
    for (String w : words) for (int i = 1; i < w.length(); i++) keep.remove(w.substring(i));   // drop proper suffixes
    int len = 0;
    for (String w : keep) len += w.length() + 1;
    return len;
}
```

*Time O(n·L²), space O(n·L).* A word that is a suffix of another is encoded for free. A trie of reversed words (counting only leaves) gives O(n·L).

**520. Palindrome Pairs**  
All pairs `(i, j)` where `words[i] + words[j]` is a palindrome.

```java
public List<List<Integer>> palindromePairs(String[] words) {
    Map<String, Integer> index = new HashMap<>();
    for (int i = 0; i < words.length; i++) index.put(new StringBuilder(words[i]).reverse().toString(), i);
    List<List<Integer>> res = new ArrayList<>();
    for (int i = 0; i < words.length; i++) {
        String w = words[i];
        for (int cut = 0; cut <= w.length(); cut++) {
            String left = w.substring(0, cut), right = w.substring(cut);
            Integer j = index.get(left);                         // w = left + palindrome, partner = reverse(left)
            if (j != null && j != i && isPal(right)) res.add(List.of(i, j));
            j = index.get(right);                                // w = palindrome + right, partner goes first
            if (cut > 0 && j != null && j != i && isPal(left)) res.add(List.of(j, i));
        }
    }
    return res;
}

private boolean isPal(String s) {
    for (int l = 0, r = s.length() - 1; l < r; l++, r--) if (s.charAt(l) != s.charAt(r)) return false;
    return true;
}
```

*Time O(n·L²), space O(n·L).* For each split of a word into a palindrome part and a rest, the partner must be the reverse of the rest; a map of reversed words finds it in O(L). The `cut > 0` check stops an empty-left split from being counted twice.

## Heaps, Top-K and K-Way Merge

### How the Pattern Works

A heap (`PriorityQueue` in Java) gives you the smallest (or largest) element in O(1) and lets you add or remove in O(log n). Four recurring uses:

1. **Top K:** keep a heap of size k. For the k largest, use a **min**-heap and evict the smallest whenever it exceeds k; what remains are the k largest. This costs O(n log k) instead of sorting at O(n log n).
2. **K-way merge:** put the head of each of k sorted lists in a min-heap; repeatedly pop the smallest and push its successor.
3. **Two heaps:** a max-heap for the lower half and a min-heap for the upper half keep a running median.
4. **Greedy scheduling:** "always process the most urgent / cheapest / most frequent next" (task scheduler, IPO, refuelling, CPU scheduling).

**Signals:** "k largest / smallest / most frequent", "k closest", "merge k sorted", "median of a stream", "schedule", "always pick the best available".

**Why the complexity is what it is:** a binary heap is a complete tree stored in an array, so its height is log n; `offer` sifts up and `poll` sifts down along one path: O(log n) each. `peek` is O(1). Building a heap from n items one by one is O(n log n); the `PriorityQueue(Collection)` constructor heapifies in O(n). A size-k heap processed over n items costs O(n log k) time and O(k) space. Note that `PriorityQueue.remove(Object)` is O(n), which is why "lazy deletion" (skip stale entries when they surface) is common.

```java
// Template: k largest with a size-k min-heap
public List<Integer> topKOrderValues(int[] orderValues, int k) {
    PriorityQueue<Integer> heap = new PriorityQueue<>();     // min-heap
    for (int v : orderValues) {
        heap.offer(v);
        if (heap.size() > k) heap.poll();                    // evict the smallest
    }
    return new ArrayList<>(heap);                            // the k largest, in heap order
}
```

### Problems

**521. Kth Largest Element in an Array**  
k-th largest element, without sorting.

```java
public int findKthLargest(int[] nums, int k) {
    int target = nums.length - k, lo = 0, hi = nums.length - 1;
    Random rnd = new Random();
    while (true) {
        int p = partition(nums, lo, hi, lo + rnd.nextInt(hi - lo + 1));
        if (p == target) return nums[p];
        if (p < target) lo = p + 1; else hi = p - 1;
    }
}

private int partition(int[] a, int lo, int hi, int pivotIdx) {   // Lomuto partition
    int pivot = a[pivotIdx];
    swap(a, pivotIdx, hi);
    int store = lo;
    for (int i = lo; i < hi; i++) if (a[i] < pivot) swap(a, i, store++);
    swap(a, store, hi);
    return store;
}

private void swap(int[] a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }
```

*Quickselect: O(n) average, O(n²) worst; space O(1).* Each partition discards one side, so the expected work is n + n/2 + n/4 + … = O(2n). A random pivot makes the worst case unlikely. The heap alternative is O(n log k) with O(k) space and no bad worst case. (With many duplicates, a three-way partition avoids quadratic behaviour.)

**522. Kth Largest Element in a Stream**  
Return the k-th largest after each insertion.

```java
class KthLargest {
    private final PriorityQueue<Integer> heap = new PriorityQueue<>();
    private final int k;

    public KthLargest(int k, int[] nums) {
        this.k = k;
        for (int x : nums) add(x);
    }

    public int add(int val) {
        heap.offer(val);
        if (heap.size() > k) heap.poll();
        return heap.peek();
    }
}
```

*`add` O(log k), space O(k).* The min-heap's root is the smallest of the k largest, i.e. the k-th largest.

**523. Top K Frequent Elements**  
The `k` most frequent values.

```java
public int[] topKFrequent(int[] nums, int k) {
    Map<Integer, Integer> freq = new HashMap<>();
    for (int x : nums) freq.merge(x, 1, Integer::sum);
    List<Integer>[] buckets = new List[nums.length + 1];
    for (var e : freq.entrySet()) {
        if (buckets[e.getValue()] == null) buckets[e.getValue()] = new ArrayList<>();
        buckets[e.getValue()].add(e.getKey());
    }
    int[] res = new int[k];
    for (int f = nums.length, i = 0; f > 0 && i < k; f--)
        if (buckets[f] != null) for (int v : buckets[f]) if (i < k) res[i++] = v;
    return res;
}
```

*Time O(n), space O(n).* Frequencies are at most n, so bucket sort by frequency avoids the O(n log k) heap. The heap version is still the one to know for streams.

**524. Top K Frequent Words**  
The k most frequent words, ties broken alphabetically.

```java
public List<String> topKFrequentWords(String[] words, int k) {
    Map<String, Integer> freq = new HashMap<>();
    for (String w : words) freq.merge(w, 1, Integer::sum);
    PriorityQueue<String> heap = new PriorityQueue<>(       // "worst" on top: lowest freq, then alphabetically last
        (a, b) -> !freq.get(a).equals(freq.get(b)) ? freq.get(a) - freq.get(b) : b.compareTo(a));
    for (String w : freq.keySet()) {
        heap.offer(w);
        if (heap.size() > k) heap.poll();
    }
    LinkedList<String> res = new LinkedList<>();
    while (!heap.isEmpty()) res.addFirst(heap.poll());
    return res;
}
```

*Time O(n log k), space O(n).* The heap's order is the reverse of the desired output, so popping and prepending gives the answer.

**525. K Closest Points to Origin**  
The `k` points nearest to (0, 0).

```java
public int[][] kClosest(int[][] points, int k) {
    PriorityQueue<int[]> heap = new PriorityQueue<>(            // max-heap by distance
        (a, b) -> Integer.compare(b[0] * b[0] + b[1] * b[1], a[0] * a[0] + a[1] * a[1]));
    for (int[] p : points) {
        heap.offer(p);
        if (heap.size() > k) heap.poll();
    }
    return heap.toArray(new int[0][]);
}
```

*Time O(n log k), space O(k).* Squared distances avoid `sqrt`; a max-heap evicts the farthest. Quickselect gives O(n) average.

**526. Last Stone Weight**  
Smash the two heaviest stones repeatedly; weight of the last stone.

```java
public int lastStoneWeight(int[] stones) {
    PriorityQueue<Integer> heap = new PriorityQueue<>(Collections.reverseOrder());
    for (int s : stones) heap.offer(s);
    while (heap.size() > 1) {
        int a = heap.poll(), b = heap.poll();
        if (a != b) heap.offer(a - b);
    }
    return heap.isEmpty() ? 0 : heap.peek();
}
```

*Time O(n log n), space O(n).* Each round removes at least one stone, so there are at most n rounds of O(log n) work.

**527. Find Median from Data Stream**  
`addNum` and `findMedian`.

```java
class MedianFinder {
    private final PriorityQueue<Integer> low = new PriorityQueue<>(Collections.reverseOrder()); // max-heap
    private final PriorityQueue<Integer> high = new PriorityQueue<>();                          // min-heap

    public void addNum(int num) {
        low.offer(num);
        high.offer(low.poll());                       // the largest of the low half moves up
        if (high.size() > low.size()) low.offer(high.poll());
    }

    public double findMedian() {
        return low.size() > high.size() ? low.peek() : (low.peek() + (double) high.peek()) / 2;
    }
}
```

*`addNum` O(log n), `findMedian` O(1), space O(n).* The two heaps hold the lower and upper halves; their tops are the middle elements. Routing every number through both heaps keeps every low value ≤ every high value.

**528. Sliding Window Median**  
Median of each window of size `k`.

```java
public double[] medianSlidingWindow(int[] nums, int k) {
    Comparator<Integer> byValue = (a, b) -> nums[a] != nums[b] ? Integer.compare(nums[a], nums[b]) : Integer.compare(a, b);
    TreeSet<Integer> low = new TreeSet<>(byValue), high = new TreeSet<>(byValue);   // indices, so duplicates are distinct
    double[] res = new double[nums.length - k + 1];
    for (int i = 0; i < nums.length; i++) {
        if (i >= k && !low.remove(i - k)) high.remove(i - k);
        low.add(i);
        high.add(low.pollLast());
        if (high.size() > low.size()) low.add(high.pollFirst());
        if (i >= k - 1)
            res[i - k + 1] = k % 2 == 1 ? nums[low.last()] : ((double) nums[low.last()] + nums[high.first()]) / 2;
    }
    return res;
}
```

*Time O(n log k), space O(k).* Same two-halves idea, but `TreeSet`s allow O(log k) removal of the element leaving the window, which a `PriorityQueue` can only do in O(k). Storing indices keeps equal values distinct.

**529. Merge k Sorted Lists**  
Merge `k` sorted linked lists.

```java
public ListNode mergeKLists(ListNode[] lists) {
    PriorityQueue<ListNode> heap = new PriorityQueue<>(Comparator.comparingInt(n -> n.val));
    for (ListNode l : lists) if (l != null) heap.offer(l);
    ListNode dummy = new ListNode(), tail = dummy;
    while (!heap.isEmpty()) {
        ListNode n = heap.poll();
        tail = tail.next = n;
        if (n.next != null) heap.offer(n.next);
    }
    return dummy.next;
}
```

*Time O(N log k), space O(k)* for N nodes in total. The heap only ever holds one node per list. Merging lists pairwise in rounds is also O(N log k).

**530. Smallest Range Covering Elements from K Lists**  
Smallest range containing at least one number from each sorted list.

```java
public int[] smallestRange(List<List<Integer>> lists) {
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[0]));   // {value, list, index}
    int max = Integer.MIN_VALUE;
    for (int i = 0; i < lists.size(); i++) {
        heap.offer(new int[]{lists.get(i).get(0), i, 0});
        max = Math.max(max, lists.get(i).get(0));
    }
    int[] best = {heap.peek()[0], max};
    while (true) {
        int[] min = heap.poll();
        if (max - min[0] < best[1] - best[0]) best = new int[]{min[0], max};
        if (min[2] + 1 == lists.get(min[1]).size()) return best;     // a list ran out
        int next = lists.get(min[1]).get(min[2] + 1);
        heap.offer(new int[]{next, min[1], min[2] + 1});
        max = Math.max(max, next);
    }
}
```

*Time O(N log k), space O(k).* The heap holds one pointer per list; the range is [heap min, current max]. Only advancing the minimum can shrink the range, so the search moves it forward until some list is exhausted.

**531. Find K Pairs with Smallest Sums**  
k pairs `(a[i], b[j])` with the smallest sums from two sorted arrays.

```java
public List<List<Integer>> kSmallestPairs(int[] a, int[] b, int k) {
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(p -> a[p[0]] + b[p[1]]));
    for (int i = 0; i < Math.min(a.length, k); i++) heap.offer(new int[]{i, 0});
    List<List<Integer>> res = new ArrayList<>();
    while (!heap.isEmpty() && res.size() < k) {
        int[] p = heap.poll();
        res.add(List.of(a[p[0]], b[p[1]]));
        if (p[1] + 1 < b.length) heap.offer(new int[]{p[0], p[1] + 1});
    }
    return res;
}
```

*Time O(k log k), space O(k).* Treat each `a[i]` as a sorted list `a[i] + b[0], a[i] + b[1], …` and k-way merge the first k lists.

**532. Task Scheduler**  
Tasks with a cooldown `n` between identical tasks; minimum time units.

```java
public int leastInterval(char[] tasks, int n) {
    int[] count = new int[26];
    for (char t : tasks) count[t - 'A']++;
    int max = 0, maxCount = 0;
    for (int c : count) {
        if (c > max) { max = c; maxCount = 1; }
        else if (c == max) maxCount++;
    }
    return Math.max(tasks.length, (max - 1) * (n + 1) + maxCount);
}
```

*Time O(n), space O(1).* The most frequent task forces `max - 1` full frames of length n + 1, plus a final frame holding every task tied for most frequent. If there are enough other tasks to fill all idle slots, the answer is just the task count. (A max-heap simulation gives the same result in O(T log 26).)

**533. Reorganize String**  
Rearrange so no two adjacent characters are equal, or return "".

```java
public String reorganizeString(String s) {
    int[] count = new int[26];
    for (char c : s.toCharArray()) count[c - 'a']++;
    int maxLetter = 0;
    for (int i = 0; i < 26; i++) if (count[i] > count[maxLetter]) maxLetter = i;
    if (count[maxLetter] > (s.length() + 1) / 2) return "";
    char[] res = new char[s.length()];
    int idx = 0;
    while (count[maxLetter] > 0) { res[idx] = (char) ('a' + maxLetter); idx += 2; count[maxLetter]--; }
    for (int letter = 0; letter < 26; letter++) {
        while (count[letter] > 0) {
            if (idx >= res.length) idx = 1;               // even slots full: switch to odd slots
            res[idx] = (char) ('a' + letter);
            idx += 2;
            count[letter]--;
        }
    }
    return new String(res);
}
```

*Time O(n), space O(n).* Fill even indices first starting with the most frequent letter, then odd ones; letters are placed two apart so equal letters can never touch, as long as the top letter fits in the ⌈n/2⌉ even slots. (A max-heap that always places the two most frequent remaining letters is the general O(n log 26) approach.)

**534. Rearrange String k Distance Apart**  
Same characters at least `k` apart.

```java
public String rearrangeString(String s, int k) {
    if (k <= 1) return s;
    int[] count = new int[26];
    for (char c : s.toCharArray()) count[c - 'a']++;
    PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[1] != b[1] ? b[1] - a[1] : a[0] - b[0]);
    for (int i = 0; i < 26; i++) if (count[i] > 0) heap.offer(new int[]{i, count[i]});
    Queue<int[]> cooling = new ArrayDeque<>();
    StringBuilder sb = new StringBuilder();
    while (!heap.isEmpty()) {
        int[] cur = heap.poll();
        sb.append((char) ('a' + cur[0]));
        cur[1]--;
        cooling.add(cur);
        if (cooling.size() == k) {                         // the oldest letter has cooled down
            int[] ready = cooling.poll();
            if (ready[1] > 0) heap.offer(ready);
        }
    }
    return sb.length() == s.length() ? sb.toString() : "";
}
```

*Time O(n log 26) = O(n), space O(1).* Greedily place the most frequent available letter; a queue of the last k−1 placements holds letters back until they're allowed again.

**535. IPO**  
Pick at most `k` projects to maximise final capital; each needs a minimum capital and adds profit.

```java
public int findMaximizedCapital(int k, int capital0, int[] profits, int[] capital) {
    int n = profits.length;
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, Comparator.comparingInt(i -> capital[i]));
    PriorityQueue<Integer> affordable = new PriorityQueue<>(Collections.reverseOrder());   // profits
    int w = capital0;
    for (int i = 0; k-- > 0; ) {
        while (i < n && capital[order[i]] <= w) affordable.offer(profits[order[i++]]);
        if (affordable.isEmpty()) break;
        w += affordable.poll();
    }
    return w;
}
```

*Time O(n log n), space O(n).* Capital only grows, so projects unlock in order of required capital; among unlocked ones, the most profitable is always the best choice.

**536. Meeting Rooms III**  
`n` rooms; each meeting takes the lowest free room, or waits for the earliest-free room. Which room hosts the most meetings?

```java
public int mostBooked(int n, int[][] meetings) {
    Arrays.sort(meetings, (a, b) -> Integer.compare(a[0], b[0]));
    PriorityQueue<Integer> free = new PriorityQueue<>();
    for (int i = 0; i < n; i++) free.offer(i);
    PriorityQueue<long[]> busy = new PriorityQueue<>((a, b) -> a[0] != b[0] ? Long.compare(a[0], b[0]) : Long.compare(a[1], b[1])); // {endTime, room}
    int[] count = new int[n];
    for (int[] m : meetings) {
        while (!busy.isEmpty() && busy.peek()[0] <= m[0]) free.offer((int) busy.poll()[1]);
        long start = m[0];
        if (free.isEmpty()) {                               // wait for the earliest room
            long[] next = busy.poll();
            start = next[0];
            free.offer((int) next[1]);
        }
        int room = free.poll();
        count[room]++;
        busy.offer(new long[]{start + m[1] - m[0], room});
    }
    int best = 0;
    for (int i = 1; i < n; i++) if (count[i] > count[best]) best = i;
    return best;
}
```

*Time O(m log m + m log n), space O(n).* Two heaps: free rooms by number, busy rooms by end time. Delays can push end times past `int` range, hence `long`.

**537. Single-Threaded CPU**  
Tasks `[enqueueTime, processingTime]`; the CPU picks the shortest available (then lowest index). Return the order.

```java
public int[] getOrder(int[][] tasks) {
    int n = tasks.length;
    Integer[] byTime = new Integer[n];
    for (int i = 0; i < n; i++) byTime[i] = i;
    Arrays.sort(byTime, Comparator.comparingInt(i -> tasks[i][0]));
    PriorityQueue<Integer> ready = new PriorityQueue<>((a, b) -> tasks[a][1] != tasks[b][1] ? Integer.compare(tasks[a][1], tasks[b][1]) : Integer.compare(a, b));
    int[] order = new int[n];
    long time = 0;
    for (int done = 0, i = 0; done < n; ) {
        if (ready.isEmpty() && time < tasks[byTime[i]][0]) time = tasks[byTime[i]][0];   // idle: jump ahead
        while (i < n && tasks[byTime[i]][0] <= time) ready.offer(byTime[i++]);
        int t = ready.poll();
        time += tasks[t][1];
        order[done++] = t;
    }
    return order;
}
```

*Time O(n log n), space O(n).* Sort by arrival, feed arrived tasks into a heap ordered by processing time, and jump the clock forward when idle.

**538. Process Tasks Using Servers**  
Assign each task (arriving at second j) to the free server with the smallest weight, then index.

```java
public int[] assignTasks(int[] servers, int[] tasks) {
    PriorityQueue<int[]> free = new PriorityQueue<>((a, b) -> a[0] != b[0] ? a[0] - b[0] : a[1] - b[1]);  // {weight, index}
    PriorityQueue<long[]> busy = new PriorityQueue<>((a, b) -> a[0] != b[0] ? Long.compare(a[0], b[0])
            : servers[(int) a[1]] != servers[(int) b[1]] ? servers[(int) a[1]] - servers[(int) b[1]] : Long.compare(a[1], b[1]));
    for (int i = 0; i < servers.length; i++) free.offer(new int[]{servers[i], i});
    int[] res = new int[tasks.length];
    long time = 0;
    for (int j = 0; j < tasks.length; j++) {
        time = Math.max(time, j);
        if (free.isEmpty()) time = Math.max(time, busy.peek()[0]);
        while (!busy.isEmpty() && busy.peek()[0] <= time) {
            int s = (int) busy.poll()[1];
            free.offer(new int[]{servers[s], s});
        }
        int[] s = free.poll();
        res[j] = s[1];
        busy.offer(new long[]{time + tasks[j], s[1]});
    }
    return res;
}
```

*Time O((n + m) log n), space O(n).* The same free/busy two-heap simulation as Meeting Rooms III.

**539. Furthest Building You Can Reach**  
Climb with `bricks` (cost = height difference) or `ladders` (any height). How far can you go?

```java
public int furthestBuilding(int[] heights, int bricks, int ladders) {
    PriorityQueue<Integer> climbs = new PriorityQueue<>();          // climbs currently using ladders
    for (int i = 0; i + 1 < heights.length; i++) {
        int d = heights[i + 1] - heights[i];
        if (d <= 0) continue;
        climbs.offer(d);
        if (climbs.size() > ladders) bricks -= climbs.poll();         // smallest climb switches to bricks
        if (bricks < 0) return i;
    }
    return heights.length - 1;
}
```

*Time O(n log L), space O(L)* for L ladders. Ladders should go to the largest climbs so far; a min-heap of size L keeps those, and any climb pushed out is paid with bricks.

**540. Minimum Cost to Hire K Workers**  
Hire k workers; pay is proportional to quality and at least each worker's wage. Minimum total cost.

```java
public double mincostToHireWorkers(int[] quality, int[] wage, int k) {
    int n = quality.length;
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, Comparator.comparingDouble(i -> (double) wage[i] / quality[i]));
    PriorityQueue<Integer> maxQ = new PriorityQueue<>(Collections.reverseOrder());
    double best = Double.MAX_VALUE;
    int qualitySum = 0;
    for (int i : order) {
        maxQ.offer(quality[i]);
        qualitySum += quality[i];
        if (maxQ.size() > k) qualitySum -= maxQ.poll();
        if (maxQ.size() == k) best = Math.min(best, qualitySum * ((double) wage[i] / quality[i]));
    }
    return best;
}
```

*Time O(n log n), space O(n).* The group is paid at the highest wage/quality ratio among them. Sorting by ratio fixes the current worker as that "captain"; then the cheapest group is the k smallest qualities seen so far, kept with a max-heap.

**541. Maximum Performance of a Team**  
Choose at most k engineers to maximise `sum(speed) * min(efficiency)` mod 1e9+7.

```java
public int maxPerformance(int n, int[] speed, int[] efficiency, int k) {
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, (a, b) -> Integer.compare(efficiency[b], efficiency[a]));
    PriorityQueue<Integer> speeds = new PriorityQueue<>();
    long sum = 0, best = 0;
    for (int i : order) {
        speeds.offer(speed[i]);
        sum += speed[i];
        if (speeds.size() > k) sum -= speeds.poll();
        best = Math.max(best, sum * efficiency[i]);
    }
    return (int) (best % 1_000_000_007);
}
```

*Time O(n log n), space O(n).* Fix the minimum efficiency by processing in decreasing efficiency; then keep the k fastest so far with a min-heap.

**542. Maximum Subsequence Score**  
Choose k indices maximising `sum(nums1) * min(nums2)`.

```java
public long maxScore(int[] nums1, int[] nums2, int k) {
    int n = nums1.length;
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, (a, b) -> Integer.compare(nums2[b], nums2[a]));
    PriorityQueue<Integer> heap = new PriorityQueue<>();
    long sum = 0, best = 0;
    for (int i : order) {
        heap.offer(nums1[i]);
        sum += nums1[i];
        if (heap.size() > k) sum -= heap.poll();
        if (heap.size() == k) best = Math.max(best, sum * nums2[i]);
    }
    return best;
}
```

*Time O(n log n), space O(n).* The same "fix the minimum, keep the best k" pattern, with exactly k chosen.

**543. Total Cost to Hire K Workers**  
Each round hires the cheapest among the first and last `candidates` workers (lowest index on ties).

```java
public long totalCost(int[] costs, int k, int candidates) {
    PriorityQueue<Integer> left = new PriorityQueue<>(), right = new PriorityQueue<>();
    int i = 0, j = costs.length - 1;
    long total = 0;
    while (k-- > 0) {
        while (left.size() < candidates && i <= j) left.offer(costs[i++]);
        while (right.size() < candidates && i <= j) right.offer(costs[j--]);
        int l = left.isEmpty() ? Integer.MAX_VALUE : left.peek(), r = right.isEmpty() ? Integer.MAX_VALUE : right.peek();
        if (l <= r) total += left.poll(); else total += right.poll();
    }
    return total;
}
```

*Time O((k + c) log c), space O(c).* Two heaps for the two candidate pools; the pointers never cross, so no worker is in both. Ties go left, which has the lower indices.

**544. Ugly Number II**  
n-th number whose only prime factors are 2, 3 and 5.

```java
public int nthUglyNumber(int n) {
    int[] ugly = new int[n];
    ugly[0] = 1;
    for (int i = 1, p2 = 0, p3 = 0, p5 = 0; i < n; i++) {
        int next = Math.min(ugly[p2] * 2, Math.min(ugly[p3] * 3, ugly[p5] * 5));
        ugly[i] = next;
        if (next == ugly[p2] * 2) p2++;                  // advance every pointer that produced it (dedupes)
        if (next == ugly[p3] * 3) p3++;
        if (next == ugly[p5] * 5) p5++;
    }
    return ugly[n - 1];
}
```

*Time O(n), space O(n).* A three-way merge of the sequences `2×ugly`, `3×ugly`, `5×ugly`; three pointers replace the heap because there are only three lists.

**545. Super Ugly Number**  
n-th number whose prime factors are all in `primes`.

```java
public int nthSuperUglyNumber(int n, int[] primes) {
    long[] ugly = new long[n];
    ugly[0] = 1;
    PriorityQueue<long[]> heap = new PriorityQueue<>(Comparator.comparingLong(a -> a[0]));   // {value, prime, index}
    for (int p : primes) heap.offer(new long[]{p, p, 0});
    for (int i = 1; i < n; ) {
        long[] top = heap.poll();
        if (top[0] != ugly[i - 1]) ugly[i++] = top[0];   // skip duplicates
        heap.offer(new long[]{top[1] * ugly[(int) top[2] + 1], top[1], top[2] + 1});
    }
    return (int) ugly[n - 1];
}
```

*Time O(n·k log k) worst case with duplicates, typically O(n log k); space O(n + k).* A k-way merge over `prime × ugly[...]` sequences.

**546. Minimum Number of Refueling Stops**  
Reach `target` with `startFuel`; stations `[position, fuel]`. Minimum stops.

```java
public int minRefuelStops(int target, int startFuel, int[][] stations) {
    PriorityQueue<Integer> passed = new PriorityQueue<>(Collections.reverseOrder());
    long reach = startFuel;
    int stops = 0, i = 0;
    while (reach < target) {
        while (i < stations.length && stations[i][0] <= reach) passed.offer(stations[i++][1]);
        if (passed.isEmpty()) return -1;
        reach += passed.poll();                          // retroactively stop at the biggest station passed
        stops++;
    }
    return stops;
}
```

*Time O(n log n), space O(n).* Drive as far as possible; when stuck, "go back in time" and refuel at the largest station already passed. Choosing the largest each time minimises stops.

**547. Seat Reservation Manager**  
`reserve` the smallest free seat; `unreserve` a seat.

```java
class SeatManager {
    private final PriorityQueue<Integer> returned = new PriorityQueue<>();
    private int nextFresh = 1;

    public SeatManager(int n) {}

    public int reserve() { return returned.isEmpty() ? nextFresh++ : returned.poll(); }

    public void unreserve(int seat) { returned.offer(seat); }
}
```

*Both O(log n), constructor O(1).* Seats never touched are handed out from a counter, so the heap only holds returned seats; every returned seat is smaller than `nextFresh`.

**548. Smallest Number in Infinite Set**  
`popSmallest` and `addBack` over the set of all positive integers.

```java
class SmallestInfiniteSet {
    private final TreeSet<Integer> added = new TreeSet<>();
    private int next = 1;

    public int popSmallest() { return added.isEmpty() ? next++ : added.pollFirst(); }

    public void addBack(int num) { if (num < next) added.add(num); }
}
```

*Both O(log n).* Same counter-plus-heap structure; a `TreeSet` avoids duplicates.

**549. Maximum Number of Events That Can Be Attended**  
Attend at most one event per day; each event `[start, end]` can be attended on any day in range.

```java
public int maxEvents(int[][] events) {
    Arrays.sort(events, (a, b) -> Integer.compare(a[0], b[0]));
    PriorityQueue<Integer> ends = new PriorityQueue<>();
    int attended = 0, i = 0, n = events.length;
    for (int day = 1; i < n || !ends.isEmpty(); day++) {
        if (ends.isEmpty()) day = Math.max(day, events[i][0]);          // skip empty days
        while (i < n && events[i][0] <= day) ends.offer(events[i++][1]);
        while (!ends.isEmpty() && ends.peek() < day) ends.poll();         // expired
        if (!ends.isEmpty()) { ends.poll(); attended++; }
    }
    return attended;
}
```

*Time O(n log n), space O(n).* Each day, attend the available event that ends soonest: it's the one most at risk of expiring.

**550. Course Schedule III**  
Courses `[duration, lastDay]`; take the most courses, each finished by its last day.

```java
public int scheduleCourse(int[][] courses) {
    Arrays.sort(courses, (a, b) -> Integer.compare(a[1], b[1]));
    PriorityQueue<Integer> taken = new PriorityQueue<>(Collections.reverseOrder());
    int time = 0;
    for (int[] c : courses) {
        taken.offer(c[0]);
        time += c[0];
        if (time > c[1]) time -= taken.poll();           // drop the longest course so far
    }
    return taken.size();
}
```

*Time O(n log n), space O(n).* Process by deadline; if the schedule overflows, dropping the longest course frees the most time without reducing the count below what's achievable.

**551. Minimum Cost to Connect Sticks**  
Joining two sticks costs their total length; minimum cost to join all.

```java
public int connectSticks(int[] sticks) {
    PriorityQueue<Integer> heap = new PriorityQueue<>();
    for (int s : sticks) heap.offer(s);
    int cost = 0;
    while (heap.size() > 1) {
        int joined = heap.poll() + heap.poll();
        cost += joined;
        heap.offer(joined);
    }
    return cost;
}
```

*Time O(n log n), space O(n).* Huffman coding: the shortest sticks should be added earliest since early sums are paid again in every later join.

**552. Remove Stones to Minimize the Total**  
`k` times, halve (floor) the largest pile. Minimum total.

```java
public int minStoneSum(int[] piles, int k) {
    PriorityQueue<Integer> heap = new PriorityQueue<>(Collections.reverseOrder());
    int total = 0;
    for (int p : piles) { heap.offer(p); total += p; }
    while (k-- > 0) {
        int p = heap.poll();
        total -= p / 2;
        heap.offer(p - p / 2);
    }
    return total;
}
```

*Time O((n + k) log n), space O(n).* The largest pile always removes the most stones.

**553. Find Subsequence of Length K With the Largest Sum**  
Return the k largest values in their original order.

```java
public int[] maxSubsequence(int[] nums, int k) {
    PriorityQueue<Integer> heap = new PriorityQueue<>((a, b) -> Integer.compare(nums[a], nums[b]));   // indices
    for (int i = 0; i < nums.length; i++) {
        heap.offer(i);
        if (heap.size() > k) heap.poll();
    }
    int[] idx = heap.stream().mapToInt(Integer::intValue).sorted().toArray();
    int[] res = new int[k];
    for (int i = 0; i < k; i++) res[i] = nums[idx[i]];
    return res;
}
```

*Time O(n log k), space O(k).* Keep indices of the k largest, then restore the original order by sorting the k indices.

**554. Longest Happy String**  
Longest string of 'a', 'b', 'c' (with counts) with no three equal letters in a row.

```java
public String longestDiverseString(int a, int b, int c) {
    PriorityQueue<int[]> heap = new PriorityQueue<>((x, y) -> y[1] - x[1]);
    if (a > 0) heap.offer(new int[]{'a', a});
    if (b > 0) heap.offer(new int[]{'b', b});
    if (c > 0) heap.offer(new int[]{'c', c});
    StringBuilder sb = new StringBuilder();
    while (!heap.isEmpty()) {
        int[] first = heap.poll();
        int n = sb.length();
        if (n >= 2 && sb.charAt(n - 1) == first[0] && sb.charAt(n - 2) == first[0]) {
            if (heap.isEmpty()) break;
            int[] second = heap.poll();                    // use the next letter once instead
            sb.append((char) second[0]);
            if (--second[1] > 0) heap.offer(second);
            heap.offer(first);
        } else {
            sb.append((char) first[0]);
            if (--first[1] > 0) heap.offer(first);
        }
    }
    return sb.toString();
}
```

*Time O(n), space O(1)* (heap of three). Always use the most plentiful letter unless it would make three in a row.

**555. Distant Barcodes**  
Rearrange so no two adjacent barcodes are equal (always possible).

```java
public int[] rearrangeBarcodes(int[] barcodes) {
    Map<Integer, Integer> count = new HashMap<>();
    for (int b : barcodes) count.merge(b, 1, Integer::sum);
    List<Integer> keys = new ArrayList<>(count.keySet());
    keys.sort((x, y) -> count.get(y) - count.get(x));
    int[] res = new int[barcodes.length];
    int idx = 0;
    for (int key : keys)
        for (int c = count.get(key); c > 0; c--) {
            if (idx >= res.length) idx = 1;
            res[idx] = key;
            idx += 2;
        }
    return res;
}
```

*Time O(n log n), space O(n).* Fill even slots then odd slots, most frequent first, the same placement as Reorganize String.

**556. Maximum Average Pass Ratio**  
Assign extra students (who always pass) to classes to maximise the average pass ratio.

```java
public double maxAverageRatio(int[][] classes, int extra) {
    PriorityQueue<double[]> heap = new PriorityQueue<>((a, b) -> Double.compare(gain(b), gain(a)));
    for (int[] c : classes) heap.offer(new double[]{c[0], c[1]});
    while (extra-- > 0) {
        double[] c = heap.poll();
        c[0]++; c[1]++;
        heap.offer(c);
    }
    double sum = 0;
    for (double[] c : heap) sum += c[0] / c[1];
    return sum / classes.length;
}

private double gain(double[] c) { return (c[0] + 1) / (c[1] + 1) - c[0] / c[1]; }
```

*Time O((n + e) log n), space O(n).* The marginal gain of adding a student to a class shrinks with each addition, so greedily giving each student to the class with the largest current gain is optimal.

**557. Trapping Rain Water II**  
Water trapped on a 2D height map.

```java
public int trapRainWater(int[][] h) {
    int m = h.length, n = h[0].length, water = 0;
    boolean[][] seen = new boolean[m][n];
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[0]));   // {height, r, c}
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++)
        if (r == 0 || c == 0 || r == m - 1 || c == n - 1) { heap.offer(new int[]{h[r][c], r, c}); seen[r][c] = true; }
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!heap.isEmpty()) {
        int[] cell = heap.poll();                          // lowest point of the current wall
        for (int[] d : dirs) {
            int r = cell[1] + d[0], c = cell[2] + d[1];
            if (r < 0 || c < 0 || r >= m || c >= n || seen[r][c]) continue;
            seen[r][c] = true;
            water += Math.max(0, cell[0] - h[r][c]);
            heap.offer(new int[]{Math.max(cell[0], h[r][c]), r, c});   // the wall height carries inward
        }
    }
    return water;
}
```

*Time O(m·n log(m·n)), space O(m·n).* Start with the border as a wall and always expand from its lowest point: water over a neighbour is bounded by that lowest wall, since any escape path must pass a wall at least that high.

**558. Maximal Score After Applying K Operations**  
k times: take the largest `x`, add it to the score and replace it with `ceil(x/3)`.

```java
public long maxKelements(int[] nums, int k) {
    PriorityQueue<Integer> heap = new PriorityQueue<>(Collections.reverseOrder());
    for (int x : nums) heap.offer(x);
    long score = 0;
    while (k-- > 0) {
        int x = heap.poll();
        score += x;
        heap.offer((x + 2) / 3);
    }
    return score;
}
```

*Time O((n + k) log n), space O(n).*

**559. Minimum Operations to Halve Array Sum**  
Minimum halvings (of any element) to cut the total sum by at least half.

```java
public int halveArray(int[] nums) {
    PriorityQueue<Double> heap = new PriorityQueue<>(Collections.reverseOrder());
    double sum = 0;
    for (int x : nums) { heap.offer((double) x); sum += x; }
    double target = sum / 2, removed = 0;
    int ops = 0;
    while (removed < target) {
        double x = heap.poll();
        removed += x / 2;
        heap.offer(x / 2);
        ops++;
    }
    return ops;
}
```

*Time O(n log n), space O(n).* Halving the largest element removes the most each time. The loop runs at most O(n) times, since halving every original element once already removes half.

**560. Construct Target Array With Multiple Sums**  
Starting from all 1s, can you reach `target` by replacing an element with the array's sum?

```java
public boolean isPossible(int[] target) {
    PriorityQueue<Long> heap = new PriorityQueue<>(Collections.reverseOrder());
    long sum = 0;
    for (int t : target) { heap.offer((long) t); sum += t; }
    while (heap.peek() > 1) {
        long max = heap.poll(), rest = sum - max;
        if (rest == 1) return true;                       // [x, 1] can always be reached
        if (rest == 0 || max <= rest) return false;
        long prev = max % rest;                           // undo many steps at once
        if (prev == 0) return false;
        heap.offer(prev);
        sum = rest + prev;
    }
    return true;
}
```

*Time O(n log n · log M), space O(n).* Work backwards: the largest element was the last one set, and its previous value is `max - rest`. Using modulo undoes repeated subtractions at once, so each element shrinks quickly (as in Euclid's algorithm).

**561. K-th Smallest Prime Fraction**  
k-th smallest fraction `arr[i] / arr[j]` from a sorted array of 1 and primes.

```java
public int[] kthSmallestPrimeFraction(int[] arr, int k) {
    int n = arr.length;
    PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> Integer.compare(arr[a[0]] * arr[b[1]], arr[b[0]] * arr[a[1]]));
    for (int i = 0; i < n - 1; i++) heap.offer(new int[]{i, n - 1});     // smallest fraction for each numerator
    while (--k > 0) {
        int[] f = heap.poll();
        if (f[1] - 1 > f[0]) heap.offer(new int[]{f[0], f[1] - 1});
    }
    int[] f = heap.peek();
    return new int[]{arr[f[0]], arr[f[1]]};
}
```

*Time O(k log n), space O(n).* For a fixed numerator, fractions grow as the denominator shrinks: n sorted lists, merged with a heap. Comparing by cross-multiplication avoids floating point.

**562. Least Number of Unique Integers after K Removals**  
Remove exactly `k` elements to minimise the number of distinct values.

```java
public int findLeastNumOfUniqueInts(int[] arr, int k) {
    Map<Integer, Integer> freq = new HashMap<>();
    for (int x : arr) freq.merge(x, 1, Integer::sum);
    PriorityQueue<Integer> counts = new PriorityQueue<>(freq.values());   // heapify in O(n)
    while (!counts.isEmpty() && k >= counts.peek()) k -= counts.poll();
    return counts.size();
}
```

*Time O(n log n), space O(n).* Removing the rarest values first eliminates the most distinct values per removal.

## Backtracking

### How the Pattern Works

Backtracking builds candidates one choice at a time and abandons a partial candidate as soon as it can't lead to a valid answer. It is a depth-first search over a tree of decisions:

```java
// Template: choose, explore, un-choose
private void backtrack(List<Integer> path, int start, int[] items, List<List<Integer>> out) {
    out.add(new ArrayList<>(path));              // record (for subsets) or check a goal
    for (int i = start; i < items.length; i++) {
        path.add(items[i]);                      // choose
        backtrack(path, i + 1, items, out);      // explore
        path.remove(path.size() - 1);            // un-choose
    }
}
```

Three shapes cover most problems: **subsets/combinations** (a `start` index so each element is used at most once and order doesn't matter), **permutations** (a `used[]` array, every position can take any unused element), and **constraint placement** (N-Queens, Sudoku: try each value, check validity, recurse). With duplicates in the input, sort first and skip `items[i] == items[i-1]` at the same depth.

**Signals:** "all combinations / subsets / permutations", "generate every", "partition into", "place N…", "is there an arrangement", small input sizes (n ≤ 20 or so).

**Why the complexity is what it is:** backtracking is exponential because the answer is. There are 2ⁿ subsets and n! permutations, and copying each answer costs O(n), so the bounds are O(n·2ⁿ) and O(n·n!). Pruning (checking constraints before recursing) cuts the explored tree dramatically in practice but rarely changes the worst-case bound. Space is O(n) for the recursion depth and the current path, not counting the output.

### Problems

**563. Subsets**  
All subsets of distinct integers.

```java
public List<List<Integer>> subsets(int[] nums) {
    List<List<Integer>> res = new ArrayList<>();
    build(nums, 0, new ArrayList<>(), res);
    return res;
}

private void build(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
    res.add(new ArrayList<>(path));
    for (int i = start; i < nums.length; i++) {
        path.add(nums[i]);
        build(nums, i + 1, path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(n·2ⁿ), space O(n)* beyond the output. Each of the 2ⁿ subsets is recorded once at a cost of O(n) for the copy. A bitmask loop from 0 to 2ⁿ−1 is the iterative equivalent.

**564. Subsets II**  
All unique subsets when the input has duplicates.

```java
public List<List<Integer>> subsetsWithDup(int[] nums) {
    Arrays.sort(nums);
    List<List<Integer>> res = new ArrayList<>();
    build(nums, 0, new ArrayList<>(), res);
    return res;
}

private void build(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
    res.add(new ArrayList<>(path));
    for (int i = start; i < nums.length; i++) {
        if (i > start && nums[i] == nums[i - 1]) continue;       // same value at the same depth
        path.add(nums[i]);
        build(nums, i + 1, path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(n·2ⁿ), space O(n).* Sorting puts duplicates together; choosing only the first copy at each depth prevents identical branches.

**565. Permutations**  
All permutations of distinct integers.

```java
public List<List<Integer>> permute(int[] nums) {
    List<List<Integer>> res = new ArrayList<>();
    perm(nums, new boolean[nums.length], new ArrayList<>(), res);
    return res;
}

private void perm(int[] nums, boolean[] used, List<Integer> path, List<List<Integer>> res) {
    if (path.size() == nums.length) { res.add(new ArrayList<>(path)); return; }
    for (int i = 0; i < nums.length; i++) {
        if (used[i]) continue;
        used[i] = true;
        path.add(nums[i]);
        perm(nums, used, path, res);
        path.remove(path.size() - 1);
        used[i] = false;
    }
}
```

*Time O(n·n!), space O(n).* n! leaves, each copied in O(n); the internal nodes add a constant factor (about e·n!).

**566. Permutations II**  
Unique permutations with duplicates.

```java
public List<List<Integer>> permuteUnique(int[] nums) {
    Arrays.sort(nums);
    List<List<Integer>> res = new ArrayList<>();
    perm(nums, new boolean[nums.length], new ArrayList<>(), res);
    return res;
}

private void perm(int[] nums, boolean[] used, List<Integer> path, List<List<Integer>> res) {
    if (path.size() == nums.length) { res.add(new ArrayList<>(path)); return; }
    for (int i = 0; i < nums.length; i++) {
        if (used[i] || (i > 0 && nums[i] == nums[i - 1] && !used[i - 1])) continue;   // copies used in order
        used[i] = true;
        path.add(nums[i]);
        perm(nums, used, path, res);
        path.remove(path.size() - 1);
        used[i] = false;
    }
}
```

*Time O(n·n!), space O(n).* Requiring equal values to be used left to right means each distinct permutation is generated exactly once.

**567. Combinations**  
All k-element combinations of 1..n.

```java
public List<List<Integer>> combine(int n, int k) {
    List<List<Integer>> res = new ArrayList<>();
    choose(1, n, k, new ArrayList<>(), res);
    return res;
}

private void choose(int start, int n, int k, List<Integer> path, List<List<Integer>> res) {
    if (path.size() == k) { res.add(new ArrayList<>(path)); return; }
    for (int i = start; i <= n - (k - path.size()) + 1; i++) {     // leave room for the rest
        path.add(i);
        choose(i + 1, n, k, path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(k·C(n, k)), space O(k).* The loop bound prunes starts that can't fill k slots.

**568. Combination Sum**  
Combinations (with repetition) of distinct candidates that sum to `target`.

```java
public List<List<Integer>> combinationSum(int[] candidates, int target) {
    Arrays.sort(candidates);
    List<List<Integer>> res = new ArrayList<>();
    sum(candidates, 0, target, new ArrayList<>(), res);
    return res;
}

private void sum(int[] c, int start, int remaining, List<Integer> path, List<List<Integer>> res) {
    if (remaining == 0) { res.add(new ArrayList<>(path)); return; }
    for (int i = start; i < c.length && c[i] <= remaining; i++) {   // sorted: stop early
        path.add(c[i]);
        sum(c, i, remaining - c[i], path, res);                        // i, not i + 1: reuse allowed
        path.remove(path.size() - 1);
    }
}
```

*Time O(n^(T/m)) roughly, space O(T/m)* for target T and smallest candidate m: the depth is at most T/m and each level branches up to n ways. Sorting lets the loop stop once a candidate is too large.

**569. Combination Sum II**  
Each candidate used at most once; input has duplicates.

```java
public List<List<Integer>> combinationSum2(int[] candidates, int target) {
    Arrays.sort(candidates);
    List<List<Integer>> res = new ArrayList<>();
    sum(candidates, 0, target, new ArrayList<>(), res);
    return res;
}

private void sum(int[] c, int start, int remaining, List<Integer> path, List<List<Integer>> res) {
    if (remaining == 0) { res.add(new ArrayList<>(path)); return; }
    for (int i = start; i < c.length && c[i] <= remaining; i++) {
        if (i > start && c[i] == c[i - 1]) continue;
        path.add(c[i]);
        sum(c, i + 1, remaining - c[i], path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(n·2ⁿ), space O(n).* The subset tree with the duplicate-skipping rule.

**570. Combination Sum III**  
k distinct digits 1–9 summing to `n`.

```java
public List<List<Integer>> combinationSum3(int k, int n) {
    List<List<Integer>> res = new ArrayList<>();
    pick(1, k, n, new ArrayList<>(), res);
    return res;
}

private void pick(int start, int k, int remaining, List<Integer> path, List<List<Integer>> res) {
    if (path.size() == k) { if (remaining == 0) res.add(new ArrayList<>(path)); return; }
    for (int d = start; d <= 9 && d <= remaining; d++) {
        path.add(d);
        pick(d + 1, k, remaining - d, path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(C(9, k)·k), space O(k).* At most C(9, k) combinations exist, a constant bound.

**571. Letter Combinations of a Phone Number**  
All letter strings a digit string could represent.

```java
private static final String[] KEYS = {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

public List<String> letterCombinations(String digits) {
    List<String> res = new ArrayList<>();
    if (!digits.isEmpty()) spell(digits, 0, new StringBuilder(), res);
    return res;
}

private void spell(String digits, int i, StringBuilder sb, List<String> res) {
    if (i == digits.length()) { res.add(sb.toString()); return; }
    for (char c : KEYS[digits.charAt(i) - '0'].toCharArray()) {
        sb.append(c);
        spell(digits, i + 1, sb, res);
        sb.setLength(sb.length() - 1);
    }
}
```

*Time O(n·4ⁿ), space O(n).* Up to 4 letters per digit; each full string costs O(n) to build.

**572. Generate Parentheses**  
All well-formed strings of `n` pairs.

```java
public List<String> generateParenthesis(int n) {
    List<String> res = new ArrayList<>();
    gen(n, 0, 0, new StringBuilder(), res);
    return res;
}

private void gen(int n, int open, int close, StringBuilder sb, List<String> res) {
    if (sb.length() == 2 * n) { res.add(sb.toString()); return; }
    if (open < n) { sb.append('('); gen(n, open + 1, close, sb, res); sb.setLength(sb.length() - 1); }
    if (close < open) { sb.append(')'); gen(n, open, close + 1, sb, res); sb.setLength(sb.length() - 1); }
}
```

*Time O(4ⁿ/√n), space O(n).* The number of valid strings is the n-th Catalan number, about 4ⁿ/(n^1.5·√π), and each costs O(n). Only adding `)` when `close < open` means invalid prefixes are never built.

**573. Palindrome Partitioning**  
All ways to split a string into palindromes.

```java
public List<List<String>> partition(String s) {
    int n = s.length();
    boolean[][] pal = new boolean[n][n];
    for (int i = n - 1; i >= 0; i--)
        for (int j = i; j < n; j++) pal[i][j] = s.charAt(i) == s.charAt(j) && (j - i < 2 || pal[i + 1][j - 1]);
    List<List<String>> res = new ArrayList<>();
    cut(s, 0, pal, new ArrayList<>(), res);
    return res;
}

private void cut(String s, int start, boolean[][] pal, List<String> path, List<List<String>> res) {
    if (start == s.length()) { res.add(new ArrayList<>(path)); return; }
    for (int end = start; end < s.length(); end++) {
        if (!pal[start][end]) continue;
        path.add(s.substring(start, end + 1));
        cut(s, end + 1, pal, path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(n·2ⁿ), space O(n²).* There are up to 2ⁿ⁻¹ ways to cut (all palindromes when every character is equal). Precomputing the palindrome table in O(n²) makes each check O(1).

**574. Word Search**  
Can `word` be traced on the grid through adjacent cells, each used once?

```java
public boolean exist(char[][] board, String word) {
    for (int r = 0; r < board.length; r++)
        for (int c = 0; c < board[0].length; c++) if (trace(board, word, 0, r, c)) return true;
    return false;
}

private boolean trace(char[][] b, String w, int i, int r, int c) {
    if (i == w.length()) return true;
    if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != w.charAt(i)) return false;
    char saved = b[r][c];
    b[r][c] = '#';                                    // mark as used on this path
    boolean found = trace(b, w, i + 1, r + 1, c) || trace(b, w, i + 1, r - 1, c)
                 || trace(b, w, i + 1, r, c + 1) || trace(b, w, i + 1, r, c - 1);
    b[r][c] = saved;
    return found;
}
```

*Time O(m·n·3^L), space O(L)* for word length L. From each start, every step after the first has at most 3 new directions. Marking the board in place avoids a separate visited array.

**575. N-Queens**  
All placements of n non-attacking queens.

```java
public List<List<String>> solveNQueens(int n) {
    List<List<String>> res = new ArrayList<>();
    place(0, n, new int[n], new boolean[n], new boolean[2 * n], new boolean[2 * n], res);
    return res;
}

private void place(int row, int n, int[] colAt, boolean[] cols, boolean[] diag, boolean[] anti, List<List<String>> res) {
    if (row == n) {
        List<String> board = new ArrayList<>();
        for (int r = 0; r < n; r++) { char[] line = new char[n]; Arrays.fill(line, '.'); line[colAt[r]] = 'Q'; board.add(new String(line)); }
        res.add(board);
        return;
    }
    for (int c = 0; c < n; c++) {
        if (cols[c] || diag[row - c + n] || anti[row + c]) continue;
        cols[c] = diag[row - c + n] = anti[row + c] = true;
        colAt[row] = c;
        place(row + 1, n, colAt, cols, diag, anti, res);
        cols[c] = diag[row - c + n] = anti[row + c] = false;
    }
}
```

*Time O(n!), space O(n).* One queen per row; columns and both diagonals are checked in O(1) with boolean arrays (cells on a diagonal share `row - col`, on an anti-diagonal `row + col`). The first row has n choices, the next at most n − 1, and so on.

**576. N-Queens II**  
Count the solutions.

```java
public int totalNQueens(int n) { return count(0, n, 0, 0, 0); }

private int count(int row, int n, int cols, int diag, int anti) {
    if (row == n) return 1;
    int total = 0;
    for (int free = ~(cols | diag | anti) & ((1 << n) - 1); free != 0; free &= free - 1) {
        int bit = free & -free;                               // lowest free column
        total += count(row + 1, n, cols | bit, (diag | bit) << 1, (anti | bit) >> 1);
    }
    return total;
}
```

*Time O(n!), space O(n).* Bitmasks make the attack check a few machine operations: shifting the diagonal masks by one per row moves each attack to the next row's columns.

**577. Sudoku Solver**  
Fill a 9×9 Sudoku in place.

```java
public void solveSudoku(char[][] board) {
    int[] row = new int[9], col = new int[9], box = new int[9];
    for (int r = 0; r < 9; r++) for (int c = 0; c < 9; c++)
        if (board[r][c] != '.') { int bit = 1 << (board[r][c] - '1'); row[r] |= bit; col[c] |= bit; box[r / 3 * 3 + c / 3] |= bit; }
    fill(board, 0, row, col, box);
}

private boolean fill(char[][] b, int pos, int[] row, int[] col, int[] box) {
    if (pos == 81) return true;
    int r = pos / 9, c = pos % 9, bx = r / 3 * 3 + c / 3;
    if (b[r][c] != '.') return fill(b, pos + 1, row, col, box);
    for (int d = 0; d < 9; d++) {
        int bit = 1 << d;
        if (((row[r] | col[c] | box[bx]) & bit) != 0) continue;
        row[r] |= bit; col[c] |= bit; box[bx] |= bit;
        b[r][c] = (char) ('1' + d);
        if (fill(b, pos + 1, row, col, box)) return true;
        row[r] ^= bit; col[c] ^= bit; box[bx] ^= bit;
        b[r][c] = '.';
    }
    return false;
}
```

*Time O(9^E) worst case for E empty cells, space O(E).* Bitmasks per row, column and box check a digit in O(1). Picking the cell with the fewest options first (MRV) is the standard speed-up.

**578. Restore IP Addresses**  
All valid IPv4 addresses formed by inserting dots.

```java
public List<String> restoreIpAddresses(String s) {
    List<String> res = new ArrayList<>();
    dot(s, 0, new ArrayList<>(), res);
    return res;
}

private void dot(String s, int start, List<String> parts, List<String> res) {
    if (parts.size() == 4) { if (start == s.length()) res.add(String.join(".", parts)); return; }
    for (int len = 1; len <= 3 && start + len <= s.length(); len++) {
        String part = s.substring(start, start + len);
        if ((part.length() > 1 && part.charAt(0) == '0') || Integer.parseInt(part) > 255) break;
        parts.add(part);
        dot(s, start + len, parts, res);
        parts.remove(parts.size() - 1);
    }
}
```

*Time O(1), space O(1).* Four parts of 1–3 digits give at most 3⁴ = 81 branches regardless of input, since longer strings can't form addresses.

**579. Letter Case Permutation**  
All strings formed by changing the case of letters.

```java
public List<String> letterCasePermutation(String s) {
    List<String> res = new ArrayList<>();
    flip(s.toCharArray(), 0, res);
    return res;
}

private void flip(char[] c, int i, List<String> res) {
    if (i == c.length) { res.add(new String(c)); return; }
    flip(c, i + 1, res);
    if (Character.isLetter(c[i])) {
        c[i] ^= 32;                                         // toggles ASCII case
        flip(c, i + 1, res);
        c[i] ^= 32;
    }
}
```

*Time O(n·2^L), space O(n)* for L letters.

**580. Beautiful Arrangement**  
Count permutations of 1..n where each `perm[i]` divides `i` or `i` divides `perm[i]`.

```java
public int countArrangement(int n) { return arrange(n, 1, new boolean[n + 1]); }

private int arrange(int n, int pos, boolean[] used) {
    if (pos > n) return 1;
    int total = 0;
    for (int v = 1; v <= n; v++) {
        if (used[v] || (v % pos != 0 && pos % v != 0)) continue;   // prune before recursing
        used[v] = true;
        total += arrange(n, pos + 1, used);
        used[v] = false;
    }
    return total;
}
```

*Time O(k) for k valid partial arrangements, bounded by O(n!); space O(n).* The divisibility check prunes most branches early (n ≤ 15 runs instantly).

**581. Partition to K Equal Sum Subsets**  
Can the array be split into k subsets with equal sums?

```java
public boolean canPartitionKSubsets(int[] nums, int k) {
    int sum = Arrays.stream(nums).sum();
    if (sum % k != 0) return false;
    Arrays.sort(nums);
    int target = sum / k, n = nums.length;
    if (nums[n - 1] > target) return false;
    return fillBuckets(nums, n - 1, new int[k], target);
}

private boolean fillBuckets(int[] nums, int i, int[] buckets, int target) {
    if (i < 0) return true;
    for (int b = 0; b < buckets.length; b++) {
        if (buckets[b] + nums[i] > target) continue;
        buckets[b] += nums[i];
        if (fillBuckets(nums, i - 1, buckets, target)) return true;
        buckets[b] -= nums[i];
        if (buckets[b] == 0) break;                         // an empty bucket failed: every other empty one would too
    }
    return false;
}
```

*Time O(kⁿ) worst case, space O(n).* Placing the largest numbers first fails fast, and the empty-bucket rule removes symmetric branches. A bitmask DP gives O(n·2ⁿ).

**582. Matchsticks to Square**  
Can all matchsticks form a square?

```java
public boolean makesquare(int[] sticks) {
    int sum = Arrays.stream(sticks).sum();
    if (sum % 4 != 0 || sticks.length < 4) return false;
    Integer[] s = Arrays.stream(sticks).boxed().sorted(Collections.reverseOrder()).toArray(Integer[]::new);
    return sides(s, 0, new int[4], sum / 4);
}

private boolean sides(Integer[] s, int i, int[] side, int target) {
    if (i == s.length) return true;
    for (int k = 0; k < 4; k++) {
        if (side[k] + s[i] > target) continue;
        side[k] += s[i];
        if (sides(s, i + 1, side, target)) return true;
        side[k] -= s[i];
        if (side[k] == 0) break;
    }
    return false;
}
```

*Time O(4ⁿ) worst case, space O(n).* The same problem as k-partition with k = 4.

**583. Expression Add Operators**  
Insert `+`, `-`, `*` between digits to reach `target`.

```java
public List<String> addOperators(String num, int target) {
    List<String> res = new ArrayList<>();
    ops(num, target, 0, 0, 0, new StringBuilder(), res);
    return res;
}

private void ops(String num, int target, int pos, long value, long last, StringBuilder expr, List<String> res) {
    if (pos == num.length()) { if (value == target) res.add(expr.toString()); return; }
    int len = expr.length();
    for (int end = pos; end < num.length(); end++) {
        if (end > pos && num.charAt(pos) == '0') break;              // no leading zeros
        long operand = Long.parseLong(num.substring(pos, end + 1));
        if (pos == 0) {
            ops(num, target, end + 1, operand, operand, expr.append(operand), res);
        } else {
            ops(num, target, end + 1, value + operand, operand, expr.append('+').append(operand), res);
            expr.setLength(len);
            ops(num, target, end + 1, value - operand, -operand, expr.append('-').append(operand), res);
            expr.setLength(len);
            ops(num, target, end + 1, value - last + last * operand, last * operand, expr.append('*').append(operand), res);
        }
        expr.setLength(len);
    }
}
```

*Time O(n·4ⁿ), space O(n).* Between each pair of digits there are four choices (+, −, ×, or join). Keeping the last term lets multiplication undo it and apply precedence: `value - last + last * operand`.

**584. Word Break II**  
All sentences formed by splitting `s` into dictionary words.

```java
public List<String> wordBreak(String s, List<String> wordDict) {
    return breakFrom(s, 0, new HashSet<>(wordDict), new HashMap<>());
}

private List<String> breakFrom(String s, int start, Set<String> dict, Map<Integer, List<String>> memo) {
    if (memo.containsKey(start)) return memo.get(start);
    List<String> res = new ArrayList<>();
    if (start == s.length()) res.add("");
    for (int end = start + 1; end <= s.length(); end++) {
        String word = s.substring(start, end);
        if (!dict.contains(word)) continue;
        for (String rest : breakFrom(s, end, dict, memo)) res.add(rest.isEmpty() ? word : word + " " + rest);
    }
    memo.put(start, res);
    return res;
}
```

*Time O(n·2ⁿ) worst case (output size), space the same.* Memoising by start index avoids recomputing suffixes, but the number of sentences can itself be exponential (e.g. "aaaa…" with "a", "aa", "aaa").

**585. Remove Invalid Parentheses**  
Remove the minimum number of parentheses to make the string valid; return all results.

```java
public List<String> removeInvalidParentheses(String s) {
    int openExtra = 0, closeExtra = 0;
    for (char c : s.toCharArray()) {
        if (c == '(') openExtra++;
        else if (c == ')') { if (openExtra > 0) openExtra--; else closeExtra++; }
    }
    Set<String> res = new HashSet<>();
    remove(s, 0, openExtra, closeExtra, 0, new StringBuilder(), res);
    return new ArrayList<>(res);
}

private void remove(String s, int i, int open, int close, int balance, StringBuilder sb, Set<String> res) {
    if (balance < 0) return;
    if (i == s.length()) { if (open == 0 && close == 0 && balance == 0) res.add(sb.toString()); return; }
    char c = s.charAt(i);
    int len = sb.length();
    if (c == '(' && open > 0) remove(s, i + 1, open - 1, close, balance, sb, res);    // drop it
    if (c == ')' && close > 0) remove(s, i + 1, open, close - 1, balance, sb, res);
    sb.append(c);                                                                       // keep it
    if (c == '(') remove(s, i + 1, open, close, balance + 1, sb, res);
    else if (c == ')') remove(s, i + 1, open, close, balance - 1, sb, res);
    else remove(s, i + 1, open, close, balance, sb, res);
    sb.setLength(len);
}
```

*Time O(2ⁿ), space O(n).* Counting the surplus of each bracket type first fixes exactly how many to remove, which prunes heavily; the set removes duplicate results.

**586. Gray Code**  
A sequence of all n-bit numbers where neighbours differ by one bit.

```java
public List<Integer> grayCode(int n) {
    List<Integer> res = new ArrayList<>();
    for (int i = 0; i < 1 << n; i++) res.add(i ^ (i >> 1));
    return res;
}
```

*Time O(2ⁿ), space O(1)* beyond the output. The reflected binary code `i ^ (i >> 1)` is the closed form of the backtracking construction (prefix 0 to the list, then 1 to the list reversed).

**587. Factor Combinations**  
All ways to write n as a product of factors ≥ 2 (excluding n itself).

```java
public List<List<Integer>> getFactors(int n) {
    List<List<Integer>> res = new ArrayList<>();
    factor(n, 2, new ArrayList<>(), res);
    return res;
}

private void factor(int n, int start, List<Integer> path, List<List<Integer>> res) {
    for (int f = start; (long) f * f <= n; f++) {
        if (n % f != 0) continue;
        path.add(f);
        path.add(n / f);
        res.add(new ArrayList<>(path));
        path.remove(path.size() - 1);
        factor(n / f, f, path, res);                       // non-decreasing factors avoid duplicates
        path.remove(path.size() - 1);
    }
}
```

*Time roughly O(√n · number of factorisations), space O(log n).* Factors are kept non-decreasing and only tried up to √n.

**588. Splitting a String Into Descending Consecutive Values**  
Can the digit string split into ≥ 2 parts whose values decrease by exactly 1?

```java
public boolean splitString(String s) {
    long first = 0;
    for (int i = 0; i < s.length() - 1; i++) {
        first = first * 10 + (s.charAt(i) - '0');
        if (first > 10_000_000_000L) break;                // larger than any value the rest could match
        if (descend(s, i + 1, first)) return true;
    }
    return false;
}

private boolean descend(String s, int start, long prev) {
    if (start == s.length()) return true;
    long v = 0;
    for (int i = start; i < s.length(); i++) {
        v = v * 10 + (s.charAt(i) - '0');
        if (v > prev) break;
        if (v == prev - 1 && descend(s, i + 1, v)) return true;
    }
    return false;
}
```

*Time O(n²) in practice, space O(n).* Once the first value is chosen, every later part is forced to be `prev - 1`, so each start has essentially one successful branch.

**589. Maximum Length of a Concatenated String with Unique Characters**  
Longest concatenation of a subsequence of words with all characters unique.

```java
public int maxLength(List<String> arr) {
    List<Integer> masks = new ArrayList<>();
    for (String w : arr) {
        int m = 0;
        boolean ok = true;
        for (char c : w.toCharArray()) { if ((m >> (c - 'a') & 1) == 1) { ok = false; break; } m |= 1 << (c - 'a'); }
        if (ok) masks.add(m);
    }
    return best(masks, 0, 0);
}

private int best(List<Integer> masks, int i, int used) {
    if (i == masks.size()) return Integer.bitCount(used);
    int skip = best(masks, i + 1, used);
    int m = masks.get(i);
    return (used & m) == 0 ? Math.max(skip, best(masks, i + 1, used | m)) : skip;
}
```

*Time O(2ⁿ), space O(n).* Each word becomes a 26-bit mask, so the "no shared letters" test is one AND.

**590. Path with Maximum Gold**  
Collect the most gold walking a path of non-zero cells without revisiting.

```java
public int getMaximumGold(int[][] grid) {
    int best = 0;
    for (int r = 0; r < grid.length; r++)
        for (int c = 0; c < grid[0].length; c++) if (grid[r][c] > 0) best = Math.max(best, collect(grid, r, c));
    return best;
}

private int collect(int[][] g, int r, int c) {
    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] == 0) return 0;
    int gold = g[r][c];
    g[r][c] = 0;
    int more = Math.max(Math.max(collect(g, r + 1, c), collect(g, r - 1, c)), Math.max(collect(g, r, c + 1), collect(g, r, c - 1)));
    g[r][c] = gold;
    return gold + more;
}
```

*Time O(k·3^k) for k gold cells, space O(k).* The problem caps gold cells at 25, which keeps the exponential search feasible.

**591. Unique Paths III**  
Count walks from start to end that cover every empty cell exactly once.

```java
public int uniquePathsIII(int[][] grid) {
    int empty = 1, sr = 0, sc = 0;                       // the start counts as a cell to walk
    for (int r = 0; r < grid.length; r++) for (int c = 0; c < grid[0].length; c++) {
        if (grid[r][c] == 0) empty++;
        else if (grid[r][c] == 1) { sr = r; sc = c; }
    }
    return walk(grid, sr, sc, empty);
}

private int walk(int[][] g, int r, int c, int remaining) {
    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] < 0) return 0;
    if (g[r][c] == 2) return remaining == 0 ? 1 : 0;
    int saved = g[r][c];
    g[r][c] = -2;
    int paths = walk(g, r + 1, c, remaining - 1) + walk(g, r - 1, c, remaining - 1)
              + walk(g, r, c + 1, remaining - 1) + walk(g, r, c - 1, remaining - 1);
    g[r][c] = saved;
    return paths;
}
```

*Time O(3^(m·n)), space O(m·n).* Exponential, but grids are at most 20 cells.

**592. The k-th Lexicographical String of All Happy Strings of Length n**  
Happy strings use 'a', 'b', 'c' with no equal neighbours; return the k-th of length n.

```java
public String getHappyString(int n, int k) {
    int total = 3 * (1 << (n - 1));
    if (k > total) return "";
    k--;                                                   // 0-indexed
    StringBuilder sb = new StringBuilder();
    int block = 1 << (n - 1);                              // strings per first-letter choice
    sb.append((char) ('a' + k / block));
    k %= block;
    for (int i = 1; i < n; i++) {
        block >>= 1;
        int choice = k / block;                            // 0 or 1 among the two letters != previous
        k %= block;
        char prev = sb.charAt(i - 1), c = 'a';
        for (int seen = -1; ; c++) if (c != prev && ++seen == choice) break;
        sb.append(c);
    }
    return sb.toString();
}
```

*Time O(n), space O(n).* Counting how many happy strings follow each prefix lets you jump straight to the k-th one instead of generating k strings.

**593. Letter Tile Possibilities**  
Number of non-empty sequences you can make from the tiles.

```java
public int numTilePossibilities(String tiles) {
    int[] count = new int[26];
    for (char c : tiles.toCharArray()) count[c - 'A']++;
    return sequences(count);
}

private int sequences(int[] count) {
    int total = 0;
    for (int i = 0; i < 26; i++) {
        if (count[i] == 0) continue;
        count[i]--;
        total += 1 + sequences(count);                     // this sequence + all its extensions
        count[i]++;
    }
    return total;
}
```

*Time O(answer), space O(n).* Branching on distinct letters (via counts) instead of positions means each distinct sequence is produced once.

**594. Iterator for Combination**  
Iterate k-length combinations of a sorted string in lexicographic order.

```java
class CombinationIterator {
    private final String chars;
    private final int[] idx;
    private boolean hasMore = true;

    public CombinationIterator(String characters, int combinationLength) {
        chars = characters;
        idx = new int[combinationLength];
        for (int i = 0; i < combinationLength; i++) idx[i] = i;
    }

    public String next() {
        StringBuilder sb = new StringBuilder();
        for (int i : idx) sb.append(chars.charAt(i));
        int k = idx.length, n = chars.length(), i = k - 1;
        while (i >= 0 && idx[i] == n - k + i) i--;          // rightmost index that can still move
        if (i < 0) hasMore = false;
        else { idx[i]++; for (int j = i + 1; j < k; j++) idx[j] = idx[j - 1] + 1; }
        return sb.toString();
    }

    public boolean hasNext() { return hasMore; }
}
```

*O(k) per call, O(k) space.* Generating the next combination from the current index array avoids storing all C(n, k) combinations.

**595. Non-decreasing Subsequences**  
All distinct non-decreasing subsequences of length ≥ 2.

```java
public List<List<Integer>> findSubsequences(int[] nums) {
    List<List<Integer>> res = new ArrayList<>();
    extend(nums, 0, new ArrayList<>(), res);
    return res;
}

private void extend(int[] nums, int start, List<Integer> path, List<List<Integer>> res) {
    if (path.size() >= 2) res.add(new ArrayList<>(path));
    Set<Integer> usedHere = new HashSet<>();                // can't sort, so dedupe per depth with a set
    for (int i = start; i < nums.length; i++) {
        if ((!path.isEmpty() && nums[i] < path.get(path.size() - 1)) || !usedHere.add(nums[i])) continue;
        path.add(nums[i]);
        extend(nums, i + 1, path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(n·2ⁿ), space O(n²)* for the per-level sets. Sorting would destroy the order the problem depends on, so duplicates are skipped with a set per depth instead.

**596. Additive Number**  
Can the digit string be split into a sequence where each number is the sum of the two before it?

```java
public boolean isAdditiveNumber(String num) {
    int n = num.length();
    for (int i = 1; i <= n / 2; i++)
        for (int j = 1; Math.max(i, j) <= n - i - j; j++)
            if (valid(num, i, j)) return true;
    return false;
}

private boolean valid(String num, int i, int j) {
    if ((num.charAt(0) == '0' && i > 1) || (num.charAt(i) == '0' && j > 1)) return false;
    java.math.BigInteger a = new java.math.BigInteger(num.substring(0, i)), b = new java.math.BigInteger(num.substring(i, i + j));
    for (int start = i + j; start < num.length(); ) {
        java.math.BigInteger c = a.add(b);
        String s = c.toString();
        if (!num.startsWith(s, start)) return false;
        start += s.length();
        a = b;
        b = c;
    }
    return true;
}
```

*Time O(n³), space O(n).* The first two numbers determine everything else, so try O(n²) pairs and verify each in O(n). `BigInteger` handles numbers beyond `long`.

**597. Fair Distribution of Cookies**  
Give cookie bags to k children, minimising the largest total any child gets.

```java
public int distributeCookies(int[] cookies, int k) { return give(cookies, 0, new int[k], Integer.MAX_VALUE); }

private int give(int[] cookies, int i, int[] kids, int best) {
    if (i == cookies.length) return Math.min(best, Arrays.stream(kids).max().getAsInt());
    for (int c = 0; c < kids.length; c++) {
        if (kids[c] + cookies[i] >= best) continue;                // can't beat the best
        kids[c] += cookies[i];
        best = give(cookies, i + 1, kids, best);
        kids[c] -= cookies[i];
        if (kids[c] == 0) break;                                   // symmetric empty children
    }
    return best;
}
```

*Time O(kⁿ) worst case, space O(n + k).* Branch-and-bound plus symmetry pruning keeps n ≤ 8 trivial.

**598. Maximum Score Words Formed by Letters**  
Choose words (each once) using available letters to maximise total letter score.

```java
public int maxScoreWords(String[] words, char[] letters, int[] score) {
    int[] count = new int[26];
    for (char c : letters) count[c - 'a']++;
    return pickWords(words, 0, count, score);
}

private int pickWords(String[] words, int i, int[] count, int[] score) {
    if (i == words.length) return 0;
    int best = pickWords(words, i + 1, count, score);              // skip words[i]
    int gain = 0;
    boolean ok = true;
    for (char c : words[i].toCharArray()) { if (--count[c - 'a'] < 0) ok = false; gain += score[c - 'a']; }
    if (ok) best = Math.max(best, gain + pickWords(words, i + 1, count, score));
    for (char c : words[i].toCharArray()) count[c - 'a']++;       // undo
    return best;
}
```

*Time O(2ⁿ · L), space O(n).* Include or exclude each word; letter counts are updated and restored in O(word length).

**599. Count Number of Maximum Bitwise-OR Subsets**  
Count subsets whose OR equals the maximum possible OR.

```java
public int countMaxOrSubsets(int[] nums) {
    int target = 0;
    for (int x : nums) target |= x;
    return countOr(nums, 0, 0, target);
}

private int countOr(int[] nums, int i, int or, int target) {
    if (or == target) return 1 << (nums.length - i);              // every completion still works
    if (i == nums.length) return 0;
    return countOr(nums, i + 1, or | nums[i], target) + countOr(nums, i + 1, or, target);
}
```

*Time O(2ⁿ), space O(n).* The maximum OR is the OR of everything. Once a prefix reaches it, all 2^(remaining) completions count, which prunes a lot.

**600. Find Unique Binary String**  
Given n distinct binary strings of length n, return one that isn't in the list.

```java
public String findDifferentBinaryString(String[] nums) {
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < nums.length; i++) sb.append(nums[i].charAt(i) == '0' ? '1' : '0');
    return sb.toString();
}
```

*Time O(n), space O(n).* Cantor's diagonal argument: the result differs from string i at position i, so it equals none of them. No backtracking needed.

**601. Construct Smallest Number From DI String**  
Smallest number (digits 1–9 used once) matching an `I`/`D` pattern.

```java
public String smallestNumber(String pattern) {
    StringBuilder res = new StringBuilder();
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i <= pattern.length(); i++) {
        stack.push(i + 1);
        if (i == pattern.length() || pattern.charAt(i) == 'I') while (!stack.isEmpty()) res.append(stack.pop());
    }
    return res.toString();
}
```

*Time O(n), space O(n).* Write digits in increasing order, but reverse each run that sits under a block of `D`s; the stack does the reversal. This beats a backtracking search over permutations.

**602. Numbers With Same Consecutive Differences**  
All n-digit numbers whose adjacent digits differ by exactly `k`.

```java
public int[] numsSameConsecDiff(int n, int k) {
    List<Integer> res = new ArrayList<>();
    for (int d = 1; d <= 9; d++) grow(d, n - 1, k, res);
    return res.stream().mapToInt(Integer::intValue).toArray();
}

private void grow(int num, int left, int k, List<Integer> res) {
    if (left == 0) { res.add(num); return; }
    int last = num % 10;
    if (last + k <= 9) grow(num * 10 + last + k, left - 1, k, res);
    if (k > 0 && last - k >= 0) grow(num * 10 + last - k, left - 1, k, res);   // k == 0 would duplicate
}
```

*Time O(9·2ⁿ), space O(n).* At most two choices per digit after the first.

**603. Permutation Sequence**  
k-th permutation of 1..n in lexicographic order.

```java
public String getPermutation(int n, int k) {
    List<Integer> digits = new ArrayList<>();
    int[] fact = new int[n + 1];
    fact[0] = 1;
    for (int i = 1; i <= n; i++) { digits.add(i); fact[i] = fact[i - 1] * i; }
    StringBuilder sb = new StringBuilder();
    k--;
    for (int i = n; i >= 1; i--) {
        int idx = k / fact[i - 1];                     // which block of (i-1)! permutations
        sb.append(digits.remove(idx));
        k %= fact[i - 1];
    }
    return sb.toString();
}
```

*Time O(n²), space O(n).* Each leading digit owns a block of (n−1)! permutations, so division picks the digit directly; removing from the list is O(n).

**604. Brace Expansion**  
Expand `{a,b}c{d,e}f` into all words in sorted order.

```java
public String[] expand(String s) {
    List<List<Character>> options = new ArrayList<>();
    for (int i = 0; i < s.length(); i++) {
        List<Character> opt = new ArrayList<>();
        if (s.charAt(i) == '{') {
            for (i++; s.charAt(i) != '}'; i++) if (s.charAt(i) != ',') opt.add(s.charAt(i));
            Collections.sort(opt);
        } else opt.add(s.charAt(i));
        options.add(opt);
    }
    List<String> res = new ArrayList<>();
    expandFrom(options, 0, new StringBuilder(), res);
    return res.toArray(new String[0]);
}

private void expandFrom(List<List<Character>> options, int i, StringBuilder sb, List<String> res) {
    if (i == options.size()) { res.add(sb.toString()); return; }
    for (char c : options.get(i)) {
        sb.append(c);
        expandFrom(options, i + 1, sb, res);
        sb.setLength(sb.length() - 1);
    }
}
```

*Time O(L · product of option counts), space O(L).* Sorting each group's options makes the DFS emit words in lexicographic order with no final sort.

**605. Generalized Abbreviation**  
All abbreviations of a word (e.g. "w1rd", "4").

```java
public List<String> generateAbbreviations(String word) {
    List<String> res = new ArrayList<>();
    abbreviate(word, 0, 0, new StringBuilder(), res);
    return res;
}

private void abbreviate(String w, int i, int run, StringBuilder sb, List<String> res) {
    int len = sb.length();
    if (i == w.length()) { if (run > 0) sb.append(run); res.add(sb.toString()); sb.setLength(len); return; }
    abbreviate(w, i + 1, run + 1, sb, res);                    // abbreviate this character
    if (run > 0) sb.append(run);
    sb.append(w.charAt(i));
    abbreviate(w, i + 1, 0, sb, res);                          // keep this character
    sb.setLength(len);
}
```

*Time O(n·2ⁿ), space O(n).* Each character is either kept or folded into a running count.

**606. Split a String Into the Max Number of Unique Substrings**  
Max number of distinct substrings in a split.

```java
public int maxUniqueSplit(String s) { return splitUnique(s, 0, new HashSet<>()); }

private int splitUnique(String s, int start, Set<String> used) {
    if (start == s.length()) return 0;
    int best = -1;                                    // -1 means "impossible from here"
    for (int end = start + 1; end <= s.length(); end++) {
        String part = s.substring(start, end);
        if (!used.add(part)) continue;
        int rest = splitUnique(s, end, used);
        if (rest >= 0) best = Math.max(best, 1 + rest);
        used.remove(part);
    }
    return best;
}
```

*Time O(n·2ⁿ), space O(n).* Up to 2ⁿ⁻¹ ways to cut; n ≤ 16 keeps it fast.

**607. The Number of Beautiful Subsets**  
Count non-empty subsets with no two elements differing by exactly `k`.

```java
public int beautifulSubsets(int[] nums, int k) {
    Arrays.sort(nums);
    return beautiful(nums, 0, k, new HashMap<>()) - 1;        // minus the empty subset
}

private int beautiful(int[] nums, int i, int k, Map<Integer, Integer> chosen) {
    if (i == nums.length) return 1;
    int count = beautiful(nums, i + 1, k, chosen);           // skip
    if (chosen.getOrDefault(nums[i] - k, 0) == 0) {          // sorted: only the smaller partner can be chosen already
        chosen.merge(nums[i], 1, Integer::sum);
        count += beautiful(nums, i + 1, k, chosen);
        chosen.merge(nums[i], -1, Integer::sum);
    }
    return count;
}
```

*Time O(2ⁿ), space O(n).* Sorting means only `x - k` can conflict with x among earlier choices.

**608. Sum of All Subset XOR Totals**  
Sum of the XOR of every subset.

```java
public int subsetXORSum(int[] nums) {
    int or = 0;
    for (int x : nums) or |= x;
    return or << (nums.length - 1);
}
```

*Time O(n), space O(1).* A bit that appears in any element is set in exactly half of the 2ⁿ subset XORs, so each set bit of the OR contributes `bit × 2ⁿ⁻¹`. The backtracking version is O(2ⁿ).

**609. Strobogrammatic Number II**  
All n-digit numbers that look the same rotated 180°.

```java
public List<String> findStrobogrammatic(int n) { return strobo(n, n); }

private List<String> strobo(int len, int total) {
    if (len == 0) return new ArrayList<>(List.of(""));
    if (len == 1) return new ArrayList<>(List.of("0", "1", "8"));
    List<String> res = new ArrayList<>();
    for (String mid : strobo(len - 2, total)) {
        if (len != total) res.add("0" + mid + "0");          // no leading zero on the outermost pair
        res.add("1" + mid + "1");
        res.add("6" + mid + "9");
        res.add("8" + mid + "8");
        res.add("9" + mid + "6");
    }
    return res;
}
```

*Time O(n·5^(n/2)), space the same.* Build from the middle out, wrapping each inner number with one of five valid pairs.

## Graphs: BFS and DFS

### How the Pattern Works

A graph is nodes plus edges; grids are graphs too, where each cell connects to its four neighbours. Two traversals cover most problems:

- **DFS** (recursion or a stack) explores as deep as possible first. Use it for connectivity, counting components (islands), flood fill, cycle detection and anything that needs to "explore everything reachable".
- **BFS** (a queue) explores in rings of increasing distance. In an **unweighted** graph, the first time BFS reaches a node is along a shortest path, so it's the tool for "minimum number of steps/moves/transformations". **Multi-source BFS** starts with every source in the queue at distance 0 (rotting oranges, distance to nearest gate).

Always mark nodes visited **when you enqueue them**, not when you dequeue, or the same node can be queued many times.

**Signals:** grids of 0/1 or characters, "islands", "connected", "reachable", "minimum steps", "shortest transformation", "spread", "nearest", "can you reach".

**Why the complexity is what it is:** each node is visited once and each edge is examined once (twice for undirected graphs), so time is O(V + E). On an m×n grid, V = m·n and E ≈ 4·m·n, so it's O(m·n). Space is O(V) for the visited set plus the queue or the recursion stack; recursive DFS on a large grid can reach depth m·n, which is why iterative BFS is safer for 10⁶-cell grids. Building an adjacency list from an edge list is O(V + E) time and space.

```java
// Template: multi-source BFS on a grid
public int minutesUntilAllAlerted(int[][] office) {      // 2 = alerted, 1 = not yet, 0 = empty
    int rows = office.length, cols = office[0].length, pending = 0, minutes = 0;
    Queue<int[]> q = new ArrayDeque<>();
    for (int r = 0; r < rows; r++) for (int c = 0; c < cols; c++) {
        if (office[r][c] == 2) q.add(new int[]{r, c});
        else if (office[r][c] == 1) pending++;
    }
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!q.isEmpty() && pending > 0) {
        minutes++;
        for (int size = q.size(); size > 0; size--) {
            int[] cell = q.poll();
            for (int[] d : dirs) {
                int r = cell[0] + d[0], c = cell[1] + d[1];
                if (r < 0 || c < 0 || r >= rows || c >= cols || office[r][c] != 1) continue;
                office[r][c] = 2;                       // mark when enqueuing
                pending--;
                q.add(new int[]{r, c});
            }
        }
    }
    return pending == 0 ? minutes : -1;
}
```

### Problems

**610. Number of Islands**  
Count groups of '1's connected horizontally or vertically.

```java
public int numIslands(char[][] grid) {
    int count = 0;
    for (int r = 0; r < grid.length; r++)
        for (int c = 0; c < grid[0].length; c++)
            if (grid[r][c] == '1') { count++; sink(grid, r, c); }
    return count;
}

private void sink(char[][] g, int r, int c) {
    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != '1') return;
    g[r][c] = '0';
    sink(g, r + 1, c); sink(g, r - 1, c); sink(g, r, c + 1); sink(g, r, c - 1);
}
```

*Time O(m·n), space O(m·n)* for the recursion in the worst case (one giant snake-shaped island). Each land cell is sunk once, so the nested loops plus all DFS calls touch each cell a constant number of times.

**611. Max Area of Island**  
Largest island area.

```java
public int maxAreaOfIsland(int[][] grid) {
    int best = 0;
    for (int r = 0; r < grid.length; r++)
        for (int c = 0; c < grid[0].length; c++) best = Math.max(best, area(grid, r, c));
    return best;
}

private int area(int[][] g, int r, int c) {
    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != 1) return 0;
    g[r][c] = 0;
    return 1 + area(g, r + 1, c) + area(g, r - 1, c) + area(g, r, c + 1) + area(g, r, c - 1);
}
```

*Time O(m·n), space O(m·n).*

**612. Flood Fill**  
Recolour the region connected to `(sr, sc)`.

```java
public int[][] floodFill(int[][] image, int sr, int sc, int color) {
    if (image[sr][sc] != color) paint(image, sr, sc, image[sr][sc], color);
    return image;
}

private void paint(int[][] img, int r, int c, int from, int to) {
    if (r < 0 || c < 0 || r >= img.length || c >= img[0].length || img[r][c] != from) return;
    img[r][c] = to;
    paint(img, r + 1, c, from, to); paint(img, r - 1, c, from, to);
    paint(img, r, c + 1, from, to); paint(img, r, c - 1, from, to);
}
```

*Time O(m·n), space O(m·n).* The early return when the colour is already right prevents infinite recursion.

**613. Surrounded Regions**  
Capture 'O' regions not connected to the border by flipping them to 'X'.

```java
public void solve(char[][] board) {
    int m = board.length, n = board[0].length;
    for (int r = 0; r < m; r++) { keep(board, r, 0); keep(board, r, n - 1); }
    for (int c = 0; c < n; c++) { keep(board, 0, c); keep(board, m - 1, c); }
    for (char[] row : board)
        for (int c = 0; c < n; c++) row[c] = row[c] == 'S' ? 'O' : 'X';
}

private void keep(char[][] b, int r, int c) {                 // mark border-connected 'O' as safe
    if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != 'O') return;
    b[r][c] = 'S';
    keep(b, r + 1, c); keep(b, r - 1, c); keep(b, r, c + 1); keep(b, r, c - 1);
}
```

*Time O(m·n), space O(m·n).* Invert the question: instead of checking each region for an escape, start from the border and mark everything that escapes.

**614. Pacific Atlantic Water Flow**  
Cells from which water can flow to both oceans.

```java
public List<List<Integer>> pacificAtlantic(int[][] h) {
    int m = h.length, n = h[0].length;
    boolean[][] pac = new boolean[m][n], atl = new boolean[m][n];
    for (int r = 0; r < m; r++) { climb(h, r, 0, pac, 0); climb(h, r, n - 1, atl, 0); }
    for (int c = 0; c < n; c++) { climb(h, 0, c, pac, 0); climb(h, m - 1, c, atl, 0); }
    List<List<Integer>> res = new ArrayList<>();
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) if (pac[r][c] && atl[r][c]) res.add(List.of(r, c));
    return res;
}

private void climb(int[][] h, int r, int c, boolean[][] seen, int prev) {
    if (r < 0 || c < 0 || r >= h.length || c >= h[0].length || seen[r][c] || h[r][c] < prev) return;
    seen[r][c] = true;
    climb(h, r + 1, c, seen, h[r][c]); climb(h, r - 1, c, seen, h[r][c]);
    climb(h, r, c + 1, seen, h[r][c]); climb(h, r, c - 1, seen, h[r][c]);
}
```

*Time O(m·n), space O(m·n).* Search uphill from each ocean's edge (reverse flow); cells reached by both searches drain to both. Doing a search from every cell instead would be O((m·n)²).

**615. Rotting Oranges**  
Minutes until no fresh orange remains (rot spreads to neighbours each minute), or -1.

```java
public int orangesRotting(int[][] grid) {
    int m = grid.length, n = grid[0].length, fresh = 0, minutes = 0;
    Queue<int[]> q = new ArrayDeque<>();
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) {
        if (grid[r][c] == 2) q.add(new int[]{r, c});
        else if (grid[r][c] == 1) fresh++;
    }
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!q.isEmpty() && fresh > 0) {
        minutes++;
        for (int size = q.size(); size > 0; size--) {
            int[] cell = q.poll();
            for (int[] d : dirs) {
                int r = cell[0] + d[0], c = cell[1] + d[1];
                if (r < 0 || c < 0 || r >= m || c >= n || grid[r][c] != 1) continue;
                grid[r][c] = 2;
                fresh--;
                q.add(new int[]{r, c});
            }
        }
    }
    return fresh == 0 ? minutes : -1;
}
```

*Time O(m·n), space O(m·n).* Multi-source BFS: all rotten oranges start at time 0, and each BFS level is one minute.

**616. Walls and Gates**  
Fill each empty room with the distance to its nearest gate.

```java
public void wallsAndGates(int[][] rooms) {
    final int EMPTY = Integer.MAX_VALUE;
    int m = rooms.length, n = rooms[0].length;
    Queue<int[]> q = new ArrayDeque<>();
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) if (rooms[r][c] == 0) q.add(new int[]{r, c});
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!q.isEmpty()) {
        int[] cell = q.poll();
        for (int[] d : dirs) {
            int r = cell[0] + d[0], c = cell[1] + d[1];
            if (r < 0 || c < 0 || r >= m || c >= n || rooms[r][c] != EMPTY) continue;
            rooms[r][c] = rooms[cell[0]][cell[1]] + 1;
            q.add(new int[]{r, c});
        }
    }
}
```

*Time O(m·n), space O(m·n).* BFS from all gates at once; the first gate to reach a room is the nearest. Running a BFS from each gate separately would be O(g·m·n).

**617. 01 Matrix**  
Distance of each cell to the nearest 0.

```java
public int[][] updateMatrix(int[][] mat) {
    int m = mat.length, n = mat[0].length;
    int[][] dist = new int[m][n];
    Queue<int[]> q = new ArrayDeque<>();
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) {
        if (mat[r][c] == 0) q.add(new int[]{r, c}); else dist[r][c] = -1;
    }
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!q.isEmpty()) {
        int[] cell = q.poll();
        for (int[] d : dirs) {
            int r = cell[0] + d[0], c = cell[1] + d[1];
            if (r < 0 || c < 0 || r >= m || c >= n || dist[r][c] != -1) continue;
            dist[r][c] = dist[cell[0]][cell[1]] + 1;
            q.add(new int[]{r, c});
        }
    }
    return dist;
}
```

*Time O(m·n), space O(m·n).* Multi-source BFS from every 0. (A two-pass DP, top-left then bottom-right, also works in O(m·n).)

**618. Shortest Path in Binary Matrix**  
Shortest 8-directional path of 0s from the top-left to the bottom-right cell.

```java
public int shortestPathBinaryMatrix(int[][] grid) {
    int n = grid.length;
    if (grid[0][0] == 1 || grid[n - 1][n - 1] == 1) return -1;
    Queue<int[]> q = new ArrayDeque<>(List.of(new int[]{0, 0}));
    grid[0][0] = 1;                                           // store the path length in the grid
    while (!q.isEmpty()) {
        int[] cell = q.poll();
        int dist = grid[cell[0]][cell[1]];
        if (cell[0] == n - 1 && cell[1] == n - 1) return dist;
        for (int dr = -1; dr <= 1; dr++) for (int dc = -1; dc <= 1; dc++) {
            int r = cell[0] + dr, c = cell[1] + dc;
            if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != 0) continue;
            grid[r][c] = dist + 1;
            q.add(new int[]{r, c});
        }
    }
    return -1;
}
```

*Time O(n²), space O(n²).* Unweighted grid, so BFS gives the shortest path; up to 8 neighbours per cell is still a constant.

**619. Clone Graph**  
Deep-copy a connected undirected graph.

```java
static class Node { int val; List<Node> neighbors = new ArrayList<>(); Node(int v) { val = v; } }

public Node cloneGraph(Node node) {
    if (node == null) return null;
    Map<Node, Node> copies = new HashMap<>();
    copies.put(node, new Node(node.val));
    Queue<Node> q = new ArrayDeque<>(List.of(node));
    while (!q.isEmpty()) {
        Node cur = q.poll();
        for (Node nb : cur.neighbors) {
            if (!copies.containsKey(nb)) { copies.put(nb, new Node(nb.val)); q.add(nb); }
            copies.get(cur).neighbors.add(copies.get(nb));
        }
    }
    return copies.get(node);
}
```

*Time O(V + E), space O(V).* The map doubles as the visited set and lets cycles point to already-created copies.

**620. Word Ladder**  
Shortest transformation sequence length from `beginWord` to `endWord`, changing one letter at a time through dictionary words.

```java
public int ladderLength(String beginWord, String endWord, List<String> wordList) {
    Set<String> dict = new HashSet<>(wordList);
    if (!dict.contains(endWord)) return 0;
    Queue<String> q = new ArrayDeque<>(List.of(beginWord));
    dict.remove(beginWord);
    for (int steps = 1; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            char[] w = q.poll().toCharArray();
            for (int i = 0; i < w.length; i++) {
                char orig = w[i];
                for (char c = 'a'; c <= 'z'; c++) {
                    if (c == orig) continue;
                    w[i] = c;
                    String next = new String(w);
                    if (next.equals(endWord)) return steps + 1;
                    if (dict.remove(next)) q.add(next);           // remove = mark visited
                }
                w[i] = orig;
            }
        }
    }
    return 0;
}
```

*Time O(N·L²·26), space O(N·L)* for N words of length L. Each word generates 26·L neighbours, and building/hashing each costs O(L). Bidirectional BFS cuts the explored frontier sharply in practice.

**621. Open the Lock**  
Minimum turns of a 4-wheel lock from "0000" to `target`, avoiding deadends.

```java
public int openLock(String[] deadends, String target) {
    Set<String> seen = new HashSet<>(Arrays.asList(deadends));
    if (seen.contains("0000")) return -1;
    seen.add("0000");
    Queue<String> q = new ArrayDeque<>(List.of("0000"));
    for (int turns = 0; !q.isEmpty(); turns++) {
        for (int size = q.size(); size > 0; size--) {
            String cur = q.poll();
            if (cur.equals(target)) return turns;
            char[] c = cur.toCharArray();
            for (int i = 0; i < 4; i++) {
                char orig = c[i];
                for (int delta : new int[]{1, 9}) {               // +1 or -1 mod 10
                    c[i] = (char) ('0' + (orig - '0' + delta) % 10);
                    String next = new String(c);
                    if (seen.add(next)) q.add(next);
                }
                c[i] = orig;
            }
        }
    }
    return -1;
}
```

*Time O(10⁴ · 8), space O(10⁴).* The state space is fixed at 10,000 combinations, each with 8 neighbours.

**622. Minimum Genetic Mutation**  
Minimum single-character mutations (A/C/G/T) from `start` to `end` through a bank.

```java
public int minMutation(String start, String end, String[] bank) {
    Set<String> valid = new HashSet<>(Arrays.asList(bank));
    if (!valid.contains(end)) return -1;
    Queue<String> q = new ArrayDeque<>(List.of(start));
    valid.remove(start);
    for (int steps = 0; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            String cur = q.poll();
            if (cur.equals(end)) return steps;
            char[] g = cur.toCharArray();
            for (int i = 0; i < g.length; i++) {
                char orig = g[i];
                for (char c : "ACGT".toCharArray()) {
                    g[i] = c;
                    String next = new String(g);
                    if (valid.remove(next)) q.add(next);
                }
                g[i] = orig;
            }
        }
    }
    return -1;
}
```

*Time O(B·L·4), space O(B)* for bank size B and gene length 8.

**623. Keys and Rooms**  
Starting in room 0, can you visit every room using the keys you find?

```java
public boolean canVisitAllRooms(List<List<Integer>> rooms) {
    boolean[] seen = new boolean[rooms.size()];
    Deque<Integer> stack = new ArrayDeque<>(List.of(0));
    seen[0] = true;
    int visited = 1;
    while (!stack.isEmpty())
        for (int key : rooms.get(stack.pop()))
            if (!seen[key]) { seen[key] = true; visited++; stack.push(key); }
    return visited == rooms.size();
}
```

*Time O(V + E), space O(V)* where E is the total number of keys.

**624. Island Perimeter**  
Perimeter of the single island.

```java
public int islandPerimeter(int[][] grid) {
    int perimeter = 0;
    for (int r = 0; r < grid.length; r++)
        for (int c = 0; c < grid[0].length; c++) {
            if (grid[r][c] == 0) continue;
            perimeter += 4;
            if (r > 0 && grid[r - 1][c] == 1) perimeter -= 2;    // shared edge with the cell above
            if (c > 0 && grid[r][c - 1] == 1) perimeter -= 2;    // shared edge with the cell to the left
        }
    return perimeter;
}
```

*Time O(m·n), space O(1).* Counting edges directly needs no traversal: every shared edge removes 2 from the total.

**625. Number of Closed Islands**  
Count islands of 0s not touching the border (1 is water here).

```java
public int closedIsland(int[][] grid) {
    int m = grid.length, n = grid[0].length, count = 0;
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++)
        if ((r == 0 || c == 0 || r == m - 1 || c == n - 1) && grid[r][c] == 0) fill(grid, r, c);
    for (int r = 1; r < m - 1; r++) for (int c = 1; c < n - 1; c++)
        if (grid[r][c] == 0) { count++; fill(grid, r, c); }
    return count;
}

private void fill(int[][] g, int r, int c) {
    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != 0) return;
    g[r][c] = 1;
    fill(g, r + 1, c); fill(g, r - 1, c); fill(g, r, c + 1); fill(g, r, c - 1);
}
```

*Time O(m·n), space O(m·n).* Remove border-touching islands first; whatever remains is closed.

**626. Number of Enclaves**  
Land cells from which you can't walk off the grid.

```java
public int numEnclaves(int[][] grid) {
    int m = grid.length, n = grid[0].length;
    for (int r = 0; r < m; r++) { drown(grid, r, 0); drown(grid, r, n - 1); }
    for (int c = 0; c < n; c++) { drown(grid, 0, c); drown(grid, m - 1, c); }
    int count = 0;
    for (int[] row : grid) for (int v : row) count += v;
    return count;
}

private void drown(int[][] g, int r, int c) {
    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != 1) return;
    g[r][c] = 0;
    drown(g, r + 1, c); drown(g, r - 1, c); drown(g, r, c + 1); drown(g, r, c - 1);
}
```

*Time O(m·n), space O(m·n).*

**627. Count Sub Islands**  
Count islands of `grid2` entirely covered by land in `grid1`.

```java
public int countSubIslands(int[][] grid1, int[][] grid2) {
    int count = 0;
    for (int r = 0; r < grid2.length; r++)
        for (int c = 0; c < grid2[0].length; c++)
            if (grid2[r][c] == 1 && covered(grid1, grid2, r, c)) count++;
    return count;
}

private boolean covered(int[][] g1, int[][] g2, int r, int c) {
    if (r < 0 || c < 0 || r >= g2.length || c >= g2[0].length || g2[r][c] == 0) return true;
    g2[r][c] = 0;
    boolean ok = g1[r][c] == 1;
    // evaluate every direction (no short-circuit) so the whole island is sunk
    ok &= covered(g1, g2, r + 1, c);
    ok &= covered(g1, g2, r - 1, c);
    ok &= covered(g1, g2, r, c + 1);
    ok &= covered(g1, g2, r, c - 1);
    return ok;
}
```

*Time O(m·n), space O(m·n).* `&=` avoids the short-circuit of `&&`, which would leave half-explored islands behind to be counted again.

**628. Number of Distinct Islands**  
Count islands with distinct shapes (translation only).

```java
public int numDistinctIslands(int[][] grid) {
    Set<String> shapes = new HashSet<>();
    for (int r = 0; r < grid.length; r++)
        for (int c = 0; c < grid[0].length; c++)
            if (grid[r][c] == 1) {
                StringBuilder path = new StringBuilder();
                trace(grid, r, c, 'S', path);
                shapes.add(path.toString());
            }
    return shapes.size();
}

private void trace(int[][] g, int r, int c, char dir, StringBuilder path) {
    if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != 1) return;
    g[r][c] = 0;
    path.append(dir);
    trace(g, r + 1, c, 'D', path); trace(g, r - 1, c, 'U', path);
    trace(g, r, c + 1, 'R', path); trace(g, r, c - 1, 'L', path);
    path.append('B');                                         // backtrack marker keeps encodings unambiguous
}
```

*Time O(m·n), space O(m·n).* The DFS move sequence (with backtrack markers) is a canonical encoding of the shape, because DFS explores in a fixed direction order from the island's top-left cell.

**629. Making A Large Island**  
Flip at most one 0 to 1; largest island possible.

```java
public int largestIsland(int[][] grid) {
    int n = grid.length, id = 2, best = 0;
    Map<Integer, Integer> size = new HashMap<>();
    for (int r = 0; r < n; r++) for (int c = 0; c < n; c++)
        if (grid[r][c] == 1) { int s = label(grid, r, c, id); size.put(id++, s); best = Math.max(best, s); }
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int r = 0; r < n; r++) for (int c = 0; c < n; c++) {
        if (grid[r][c] != 0) continue;
        Set<Integer> touching = new HashSet<>();
        for (int[] d : dirs) {
            int rr = r + d[0], cc = c + d[1];
            if (rr >= 0 && cc >= 0 && rr < n && cc < n && grid[rr][cc] > 1) touching.add(grid[rr][cc]);
        }
        int total = 1;
        for (int t : touching) total += size.get(t);
        best = Math.max(best, total);
    }
    return best;
}

private int label(int[][] g, int r, int c, int id) {
    if (r < 0 || c < 0 || r >= g.length || c >= g.length || g[r][c] != 1) return 0;
    g[r][c] = id;
    return 1 + label(g, r + 1, c, id) + label(g, r - 1, c, id) + label(g, r, c + 1, id) + label(g, r, c - 1, id);
}
```

*Time O(n²), space O(n²).* Label every island with an id and size once; then each 0 adds up the sizes of its distinct neighbouring islands in O(1) (the set stops an island being counted twice).

**630. As Far from Land as Possible**  
Water cell whose distance to the nearest land is maximal (Manhattan).

```java
public int maxDistance(int[][] grid) {
    int n = grid.length;
    Queue<int[]> q = new ArrayDeque<>();
    for (int r = 0; r < n; r++) for (int c = 0; c < n; c++) if (grid[r][c] == 1) q.add(new int[]{r, c});
    if (q.isEmpty() || q.size() == n * n) return -1;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    int dist = -1;
    while (!q.isEmpty()) {
        dist++;
        for (int size = q.size(); size > 0; size--) {
            int[] cell = q.poll();
            for (int[] d : dirs) {
                int r = cell[0] + d[0], c = cell[1] + d[1];
                if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != 0) continue;
                grid[r][c] = 1;
                q.add(new int[]{r, c});
            }
        }
    }
    return dist;
}
```

*Time O(n²), space O(n²).* Multi-source BFS from all land; the number of rings until the queue empties is the farthest distance.

**631. Shortest Bridge**  
Two islands; minimum 0s to flip to connect them.

```java
public int shortestBridge(int[][] grid) {
    int n = grid.length;
    Queue<int[]> q = new ArrayDeque<>();
    outer:
    for (int r = 0; r < n; r++) for (int c = 0; c < n; c++)
        if (grid[r][c] == 1) { mark(grid, r, c, q); break outer; }      // the first island becomes 2s
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int flips = 0; !q.isEmpty(); flips++) {
        for (int size = q.size(); size > 0; size--) {
            int[] cell = q.poll();
            for (int[] d : dirs) {
                int r = cell[0] + d[0], c = cell[1] + d[1];
                if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] == 2) continue;
                if (grid[r][c] == 1) return flips;
                grid[r][c] = 2;
                q.add(new int[]{r, c});
            }
        }
    }
    return -1;
}

private void mark(int[][] g, int r, int c, Queue<int[]> q) {
    if (r < 0 || c < 0 || r >= g.length || c >= g.length || g[r][c] != 1) return;
    g[r][c] = 2;
    q.add(new int[]{r, c});
    mark(g, r + 1, c, q); mark(g, r - 1, c, q); mark(g, r, c + 1, q); mark(g, r, c - 1, q);
}
```

*Time O(n²), space O(n²).* DFS collects the whole first island as BFS sources; BFS outward until it touches the second island.

**632. Nearest Exit from Entrance in Maze**  
Fewest steps from the entrance to any border empty cell (not the entrance).

```java
public int nearestExit(char[][] maze, int[] entrance) {
    int m = maze.length, n = maze[0].length;
    Queue<int[]> q = new ArrayDeque<>(List.of(entrance));
    maze[entrance[0]][entrance[1]] = '+';
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int steps = 1; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            int[] cell = q.poll();
            for (int[] d : dirs) {
                int r = cell[0] + d[0], c = cell[1] + d[1];
                if (r < 0 || c < 0 || r >= m || c >= n || maze[r][c] == '+') continue;
                if (r == 0 || c == 0 || r == m - 1 || c == n - 1) return steps;
                maze[r][c] = '+';
                q.add(new int[]{r, c});
            }
        }
    }
    return -1;
}
```

*Time O(m·n), space O(m·n).*

**633. Snakes and Ladders**  
Minimum dice rolls to reach the last square on a boustrophedon board.

```java
public int snakesAndLadders(int[][] board) {
    int n = board.length, target = n * n;
    int[] dist = new int[target + 1];
    Arrays.fill(dist, -1);
    dist[1] = 0;
    Queue<Integer> q = new ArrayDeque<>(List.of(1));
    while (!q.isEmpty()) {
        int cur = q.poll();
        if (cur == target) return dist[cur];
        for (int next = cur + 1; next <= Math.min(cur + 6, target); next++) {
            int row = (next - 1) / n, col = (next - 1) % n;
            int r = n - 1 - row, c = row % 2 == 0 ? col : n - 1 - col;   // rows alternate direction
            int dest = board[r][c] == -1 ? next : board[r][c];
            if (dist[dest] == -1) { dist[dest] = dist[cur] + 1; q.add(dest); }
        }
    }
    return -1;
}
```

*Time O(n²), space O(n²).* Each square has at most 6 outgoing edges; the only tricky part is converting a square number to its row and column.

**634. Jump Game III**  
From `start`, jump to `i ± arr[i]`; can you reach any index with value 0?

```java
public boolean canReach(int[] arr, int start) {
    if (start < 0 || start >= arr.length || arr[start] < 0) return false;
    if (arr[start] == 0) return true;
    arr[start] = -arr[start];                               // mark visited
    return canReach(arr, start + arr[start]) || canReach(arr, start - arr[start]);
}
```

*Time O(n), space O(n).* Each index is visited once; negating the value marks it while keeping the jump length recoverable.

**635. Jump Game IV**  
Jump to `i - 1`, `i + 1` or any `j` with `arr[j] == arr[i]`; minimum jumps to the last index.

```java
public int minJumps(int[] arr) {
    int n = arr.length;
    Map<Integer, List<Integer>> same = new HashMap<>();
    for (int i = 0; i < n; i++) same.computeIfAbsent(arr[i], k -> new ArrayList<>()).add(i);
    boolean[] seen = new boolean[n];
    seen[0] = true;
    Queue<Integer> q = new ArrayDeque<>(List.of(0));
    for (int steps = 0; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            int i = q.poll();
            if (i == n - 1) return steps;
            List<Integer> next = same.getOrDefault(arr[i], new ArrayList<>());
            next.add(i - 1);
            next.add(i + 1);
            for (int j : next) if (j >= 0 && j < n && !seen[j]) { seen[j] = true; q.add(j); }
            same.remove(arr[i]);                              // never scan this value group again
        }
    }
    return -1;
}
```

*Time O(n), space O(n).* Without removing a value group after its first use, an array of all-equal values would make BFS O(n²); with it, each group is scanned once.

**636. Bus Routes**  
Minimum buses to take from `source` to `target` stop.

```java
public int numBusesToDestination(int[][] routes, int source, int target) {
    if (source == target) return 0;
    Map<Integer, List<Integer>> busesAt = new HashMap<>();
    for (int b = 0; b < routes.length; b++) for (int stop : routes[b]) busesAt.computeIfAbsent(stop, k -> new ArrayList<>()).add(b);
    boolean[] busTaken = new boolean[routes.length];
    Set<Integer> stopSeen = new HashSet<>(List.of(source));
    Queue<Integer> q = new ArrayDeque<>(List.of(source));
    for (int buses = 1; !q.isEmpty(); buses++) {
        for (int size = q.size(); size > 0; size--) {
            for (int b : busesAt.getOrDefault(q.poll(), List.of())) {
                if (busTaken[b]) continue;
                busTaken[b] = true;
                for (int stop : routes[b]) {
                    if (stop == target) return buses;
                    if (stopSeen.add(stop)) q.add(stop);
                }
            }
        }
    }
    return -1;
}
```

*Time O(total stops), space O(total stops).* Each bus route is expanded once (marking buses, not just stops, is what keeps it linear).

**637. Shortest Path in a Grid with Obstacles Elimination**  
Shortest path from top-left to bottom-right removing at most `k` obstacles.

```java
public int shortestPath(int[][] grid, int k) {
    int m = grid.length, n = grid[0].length;
    if (k >= m + n - 2) return m + n - 2;                       // enough to go straight
    int[][] bestK = new int[m][n];                              // most removals left when reaching a cell
    for (int[] row : bestK) Arrays.fill(row, -1);
    Queue<int[]> q = new ArrayDeque<>(List.of(new int[]{0, 0, k}));
    bestK[0][0] = k;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int steps = 0; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            int[] s = q.poll();
            if (s[0] == m - 1 && s[1] == n - 1) return steps;
            for (int[] d : dirs) {
                int r = s[0] + d[0], c = s[1] + d[1];
                if (r < 0 || c < 0 || r >= m || c >= n) continue;
                int left = s[2] - grid[r][c];
                if (left < 0 || left <= bestK[r][c]) continue;     // reached before with more removals left
                bestK[r][c] = left;
                q.add(new int[]{r, c, left});
            }
        }
    }
    return -1;
}
```

*Time O(m·n·k), space O(m·n·k)* in the worst case. The state is (cell, removals left); keeping only the best "removals left" per cell prunes states that are dominated.

**638. Shortest Path to Get All Keys**  
Grid with keys a–f and locks A–F; fewest moves to collect all keys.

```java
public int shortestPathAllKeys(String[] grid) {
    int m = grid.length, n = grid[0].length(), keys = 0, sr = 0, sc = 0;
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) {
        char ch = grid[r].charAt(c);
        if (ch == '@') { sr = r; sc = c; }
        else if (ch >= 'a' && ch <= 'f') keys = Math.max(keys, ch - 'a' + 1);
    }
    int all = (1 << keys) - 1;
    boolean[][][] seen = new boolean[m][n][1 << keys];
    Queue<int[]> q = new ArrayDeque<>(List.of(new int[]{sr, sc, 0}));
    seen[sr][sc][0] = true;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int steps = 0; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            int[] s = q.poll();
            if (s[2] == all) return steps;
            for (int[] d : dirs) {
                int r = s[0] + d[0], c = s[1] + d[1], mask = s[2];
                if (r < 0 || c < 0 || r >= m || c >= n) continue;
                char ch = grid[r].charAt(c);
                if (ch == '#' || (ch >= 'A' && ch <= 'F' && (mask >> (ch - 'A') & 1) == 0)) continue;
                if (ch >= 'a' && ch <= 'f') mask |= 1 << (ch - 'a');
                if (!seen[r][c][mask]) { seen[r][c][mask] = true; q.add(new int[]{r, c, mask}); }
            }
        }
    }
    return -1;
}
```

*Time O(m·n·2ᴷ), space O(m·n·2ᴷ)* for K ≤ 6 keys. BFS over (position, keys held): the same cell with different keys is a different state.

**639. Shortest Path Visiting All Nodes**  
Shortest walk visiting every node of an undirected graph (n ≤ 12).

```java
public int shortestPathLength(int[][] graph) {
    int n = graph.length, all = (1 << n) - 1;
    boolean[][] seen = new boolean[n][1 << n];
    Queue<int[]> q = new ArrayDeque<>();
    for (int i = 0; i < n; i++) { q.add(new int[]{i, 1 << i}); seen[i][1 << i] = true; }  // start anywhere
    for (int steps = 0; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            int[] s = q.poll();
            if (s[1] == all) return steps;
            for (int nb : graph[s[0]]) {
                int mask = s[1] | 1 << nb;
                if (!seen[nb][mask]) { seen[nb][mask] = true; q.add(new int[]{nb, mask}); }
            }
        }
    }
    return 0;
}
```

*Time O(2ⁿ·n²), space O(2ⁿ·n).* There are n·2ⁿ states (node, visited set), each with up to n edges.

**640. Sliding Puzzle**  
Fewest moves to solve a 2×3 sliding puzzle.

```java
public int slidingPuzzle(int[][] board) {
    StringBuilder sb = new StringBuilder();
    for (int[] row : board) for (int v : row) sb.append(v);
    int[][] moves = {{1, 3}, {0, 2, 4}, {1, 5}, {0, 4}, {1, 3, 5}, {2, 4}};   // neighbours of each index
    Set<String> seen = new HashSet<>(List.of(sb.toString()));
    Queue<String> q = new ArrayDeque<>(List.of(sb.toString()));
    for (int steps = 0; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            String s = q.poll();
            if (s.equals("123450")) return steps;
            int z = s.indexOf('0');
            for (int to : moves[z]) {
                char[] c = s.toCharArray();
                c[z] = c[to];
                c[to] = '0';
                String next = new String(c);
                if (seen.add(next)) q.add(next);
            }
        }
    }
    return -1;
}
```

*Time O(6!·3), space O(6!).* At most 720 board states.

**641. Minimum Knight Moves**  
Fewest knight moves from (0, 0) to (x, y) on an infinite board.

```java
public int minKnightMoves(int x, int y) {
    x = Math.abs(x);
    y = Math.abs(y);                                              // symmetry: solve in the first quadrant
    int[][] dirs = {{1, 2}, {2, 1}, {2, -1}, {1, -2}, {-1, -2}, {-2, -1}, {-2, 1}, {-1, 2}};
    Set<Long> seen = new HashSet<>(List.of(0L));
    Queue<int[]> q = new ArrayDeque<>(List.of(new int[]{0, 0}));
    for (int steps = 0; ; steps++) {
        for (int size = q.size(); size > 0; size--) {
            int[] p = q.poll();
            if (p[0] == x && p[1] == y) return steps;
            for (int[] d : dirs) {
                int nx = p[0] + d[0], ny = p[1] + d[1];
                if (nx < -2 || ny < -2) continue;                  // small detours below zero can still be needed
                if (seen.add(((long) nx << 32) ^ (ny & 0xffffffffL))) q.add(new int[]{nx, ny});
            }
        }
    }
}
```

*Time O(|x|·|y|), space O(|x|·|y|).* BFS explores roughly the rectangle between the origin and the target; symmetry plus a small negative margin keeps it bounded.

**642. All Paths From Source to Target**  
All paths from node 0 to node n−1 in a DAG.

```java
public List<List<Integer>> allPathsSourceTarget(int[][] graph) {
    List<List<Integer>> res = new ArrayList<>();
    List<Integer> path = new ArrayList<>(List.of(0));
    walk(graph, 0, path, res);
    return res;
}

private void walk(int[][] g, int node, List<Integer> path, List<List<Integer>> res) {
    if (node == g.length - 1) { res.add(new ArrayList<>(path)); return; }
    for (int next : g[node]) {
        path.add(next);
        walk(g, next, path, res);
        path.remove(path.size() - 1);
    }
}
```

*Time O(n·2ⁿ), space O(n).* A DAG can have up to 2ⁿ⁻² source-to-target paths, each of length O(n). No visited set is needed because there are no cycles.

**643. Find if Path Exists in Graph**  
Is there a path between `source` and `destination`?

```java
public boolean validPath(int n, int[][] edges, int source, int destination) {
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (int[] e : edges) { adj.get(e[0]).add(e[1]); adj.get(e[1]).add(e[0]); }
    boolean[] seen = new boolean[n];
    Deque<Integer> stack = new ArrayDeque<>(List.of(source));
    seen[source] = true;
    while (!stack.isEmpty()) {
        int u = stack.pop();
        if (u == destination) return true;
        for (int v : adj.get(u)) if (!seen[v]) { seen[v] = true; stack.push(v); }
    }
    return false;
}
```

*Time O(V + E), space O(V + E).*

**644. Reorder Routes to Make All Paths Lead to the City Zero**  
Minimum directed edges to reverse so every city can reach city 0.

```java
public int minReorder(int n, int[][] connections) {
    List<List<int[]>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (int[] c : connections) {
        adj.get(c[0]).add(new int[]{c[1], 1});        // original direction: away from 0 if we walk it
        adj.get(c[1]).add(new int[]{c[0], 0});
    }
    int flips = 0;
    boolean[] seen = new boolean[n];
    Deque<Integer> stack = new ArrayDeque<>(List.of(0));
    seen[0] = true;
    while (!stack.isEmpty()) {
        int u = stack.pop();
        for (int[] e : adj.get(u)) if (!seen[e[0]]) { seen[e[0]] = true; flips += e[1]; stack.push(e[0]); }
    }
    return flips;
}
```

*Time O(n), space O(n).* Walk outward from 0 over the undirected tree; every original edge pointing away from 0 must be flipped.

**645. Is Graph Bipartite?**  
Can the nodes be coloured with two colours so every edge joins different colours?

```java
public boolean isBipartite(int[][] graph) {
    int[] color = new int[graph.length];              // 0 = uncoloured, 1 / -1
    for (int s = 0; s < graph.length; s++) {
        if (color[s] != 0) continue;
        color[s] = 1;
        Queue<Integer> q = new ArrayDeque<>(List.of(s));
        while (!q.isEmpty()) {
            int u = q.poll();
            for (int v : graph[u]) {
                if (color[v] == color[u]) return false;
                if (color[v] == 0) { color[v] = -color[u]; q.add(v); }
            }
        }
    }
    return true;
}
```

*Time O(V + E), space O(V).* BFS colours alternately; a conflict means an odd cycle. The outer loop handles disconnected graphs.

**646. Possible Bipartition**  
Can people be split into two groups so no two who dislike each other share a group?

```java
public boolean possibleBipartition(int n, int[][] dislikes) {
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
    for (int[] d : dislikes) { adj.get(d[0]).add(d[1]); adj.get(d[1]).add(d[0]); }
    int[] color = new int[n + 1];
    for (int s = 1; s <= n; s++) {
        if (color[s] != 0) continue;
        color[s] = 1;
        Deque<Integer> stack = new ArrayDeque<>(List.of(s));
        while (!stack.isEmpty()) {
            int u = stack.pop();
            for (int v : adj.get(u)) {
                if (color[v] == color[u]) return false;
                if (color[v] == 0) { color[v] = -color[u]; stack.push(v); }
            }
        }
    }
    return true;
}
```

*Time O(n + d), space O(n + d).* Bipartite check on the "dislike" graph.

**647. Evaluate Division**  
Given `a / b = k` equations, answer queries `x / y`.

```java
public double[] calcEquation(List<List<String>> equations, double[] values, List<List<String>> queries) {
    Map<String, Map<String, Double>> g = new HashMap<>();
    for (int i = 0; i < values.length; i++) {
        String a = equations.get(i).get(0), b = equations.get(i).get(1);
        g.computeIfAbsent(a, k -> new HashMap<>()).put(b, values[i]);
        g.computeIfAbsent(b, k -> new HashMap<>()).put(a, 1 / values[i]);
    }
    double[] res = new double[queries.size()];
    for (int i = 0; i < res.length; i++) {
        String from = queries.get(i).get(0), to = queries.get(i).get(1);
        res[i] = g.containsKey(from) && g.containsKey(to) ? ratio(g, from, to, new HashSet<>()) : -1.0;
    }
    return res;
}

private double ratio(Map<String, Map<String, Double>> g, String cur, String to, Set<String> seen) {
    if (cur.equals(to)) return 1.0;
    seen.add(cur);
    for (var e : g.get(cur).entrySet()) {
        if (seen.contains(e.getKey())) continue;
        double r = ratio(g, e.getKey(), to, seen);
        if (r != -1.0) return e.getValue() * r;
    }
    return -1.0;
}
```

*Time O(Q·(V + E)), space O(V + E).* Each equation is a weighted edge (and its reciprocal); a query multiplies weights along any path. Weighted union-find answers each query in near O(1).

**648. Find Eventual Safe States**  
Nodes from which every path ends at a terminal node.

```java
public List<Integer> eventualSafeNodes(int[][] graph) {
    int[] state = new int[graph.length];            // 0 unvisited, 1 visiting, 2 safe
    List<Integer> res = new ArrayList<>();
    for (int i = 0; i < graph.length; i++) if (safe(graph, i, state)) res.add(i);
    return res;
}

private boolean safe(int[][] g, int u, int[] state) {
    if (state[u] > 0) return state[u] == 2;          // "visiting" again means a cycle
    state[u] = 1;
    for (int v : g[u]) if (!safe(g, v, state)) return false;   // u stays "visiting" = unsafe
    state[u] = 2;
    return true;
}
```

*Time O(V + E), space O(V).* Three-colour DFS: a node on a cycle, or one that can reach one, is never marked safe. Each node is finalised once.

**649. Detonate the Maximum Bombs**  
A bomb detonates every bomb within its radius (chain reactions). Max detonated starting from one.

```java
public int maximumDetonation(int[][] bombs) {
    int n = bombs.length, best = 0;
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) {
        adj.add(new ArrayList<>());
        for (int j = 0; j < n; j++) {
            long dx = bombs[i][0] - bombs[j][0], dy = bombs[i][1] - bombs[j][1], r = bombs[i][2];
            if (i != j && dx * dx + dy * dy <= r * r) adj.get(i).add(j);     // directed: i reaches j
        }
    }
    for (int s = 0; s < n; s++) {
        boolean[] seen = new boolean[n];
        seen[s] = true;
        Deque<Integer> stack = new ArrayDeque<>(List.of(s));
        int count = 1;
        while (!stack.isEmpty()) for (int v : adj.get(stack.pop())) if (!seen[v]) { seen[v] = true; count++; stack.push(v); }
        best = Math.max(best, count);
    }
    return best;
}
```

*Time O(n³), space O(n²).* The graph is directed (a big bomb reaches a small one but not always back), so it needs one DFS per start: n DFS runs over up to n² edges.

**650. Minimum Fuel Cost to Report to the Capital**  
Representatives drive to city 0 in cars with `seats` seats, picking up others along the tree. Minimum litres.

```java
private long fuel;

public long minimumFuelCost(int[][] roads, int seats) {
    int n = roads.length + 1;
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (int[] r : roads) { adj.get(r[0]).add(r[1]); adj.get(r[1]).add(r[0]); }
    fuel = 0;
    people(adj, 0, -1, seats);
    return fuel;
}

private int people(List<List<Integer>> adj, int u, int parent, int seats) {
    int count = 1;
    for (int v : adj.get(u)) if (v != parent) count += people(adj, v, u, seats);
    if (u != 0) fuel += (count + seats - 1) / seats;          // cars needed on the edge to the parent
    return count;
}
```

*Time O(n), space O(n).* Everyone in a subtree must cross the edge above it, needing `ceil(people / seats)` cars, one litre each.

**651. Count Unreachable Pairs of Nodes in an Undirected Graph**  
Number of node pairs with no path between them.

```java
public long countPairs(int n, int[][] edges) {
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (int[] e : edges) { adj.get(e[0]).add(e[1]); adj.get(e[1]).add(e[0]); }
    boolean[] seen = new boolean[n];
    long pairs = 0, before = 0;
    for (int s = 0; s < n; s++) {
        if (seen[s]) continue;
        long size = 0;
        Deque<Integer> stack = new ArrayDeque<>(List.of(s));
        seen[s] = true;
        while (!stack.isEmpty()) { size++; for (int v : adj.get(stack.pop())) if (!seen[v]) { seen[v] = true; stack.push(v); } }
        pairs += size * before;                     // pairs between this component and earlier ones
        before += size;
    }
    return pairs;
}
```

*Time O(V + E), space O(V + E).* Find component sizes; each new component pairs with every node in earlier components.

**652. Time Needed to Inform All Employees**  
News flows from the head down the org tree; each manager takes `informTime[i]`. Total time.

```java
public int numOfMinutes(int n, int headID, int[] manager, int[] informTime) {
    List<List<Integer>> reports = new ArrayList<>();
    for (int i = 0; i < n; i++) reports.add(new ArrayList<>());
    for (int i = 0; i < n; i++) if (manager[i] != -1) reports.get(manager[i]).add(i);
    return inform(headID, reports, informTime);
}

private int inform(int u, List<List<Integer>> reports, int[] t) {
    int slowest = 0;
    for (int v : reports.get(u)) slowest = Math.max(slowest, inform(v, reports, t));
    return t[u] + slowest;
}
```

*Time O(n), space O(n).* The total is the longest weighted root-to-leaf path.

**653. The Maze**  
A ball rolls until it hits a wall; can it stop at `destination`?

```java
public boolean hasPath(int[][] maze, int[] start, int[] destination) {
    int m = maze.length, n = maze[0].length;
    boolean[][] seen = new boolean[m][n];
    Queue<int[]> q = new ArrayDeque<>(List.of(start));
    seen[start[0]][start[1]] = true;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!q.isEmpty()) {
        int[] p = q.poll();
        if (p[0] == destination[0] && p[1] == destination[1]) return true;
        for (int[] d : dirs) {
            int r = p[0], c = p[1];
            while (r + d[0] >= 0 && c + d[1] >= 0 && r + d[0] < m && c + d[1] < n && maze[r + d[0]][c + d[1]] == 0) { r += d[0]; c += d[1]; }
            if (!seen[r][c]) { seen[r][c] = true; q.add(new int[]{r, c}); }
        }
    }
    return false;
}
```

*Time O(m·n·(m + n)), space O(m·n).* Nodes are stopping points; each roll can travel up to m + n cells.

**654. Find the Town Judge**  
The judge trusts nobody and is trusted by everyone else.

```java
public int findJudge(int n, int[][] trust) {
    int[] score = new int[n + 1];
    for (int[] t : trust) { score[t[0]]--; score[t[1]]++; }
    for (int i = 1; i <= n; i++) if (score[i] == n - 1) return i;
    return -1;
}
```

*Time O(n + t), space O(n).* In-degree minus out-degree equals n − 1 only for the judge.

**655. Find Center of Star Graph**  
Return the centre node of a star graph.

```java
public int findCenter(int[][] edges) {
    int a = edges[0][0], b = edges[0][1];
    return a == edges[1][0] || a == edges[1][1] ? a : b;
}
```

*Time O(1), space O(1).* The centre is the only node in both of the first two edges.

**656. Employee Importance**  
Total importance of an employee and all their subordinates.

```java
static class Employee { int id, importance; List<Integer> subordinates = new ArrayList<>(); }

public int getImportance(List<Employee> employees, int id) {
    Map<Integer, Employee> byId = new HashMap<>();
    for (Employee e : employees) byId.put(e.id, e);
    int total = 0;
    Deque<Integer> stack = new ArrayDeque<>(List.of(id));
    while (!stack.isEmpty()) {
        Employee e = byId.get(stack.pop());
        total += e.importance;
        for (int s : e.subordinates) stack.push(s);
    }
    return total;
}
```

*Time O(n), space O(n).*

**657. Longest Cycle in a Graph**  
Each node has at most one outgoing edge; length of the longest cycle.

```java
public int longestCycle(int[] edges) {
    int n = edges.length, best = -1;
    int[] visitTime = new int[n];
    for (int s = 0, clock = 1; s < n; s++) {
        if (visitTime[s] != 0) continue;
        int start = clock;
        int u = s;
        while (u != -1 && visitTime[u] == 0) { visitTime[u] = clock++; u = edges[u]; }
        if (u != -1 && visitTime[u] >= start) best = Math.max(best, clock - visitTime[u]);   // cycle found in this walk
    }
    return best;
}
```

*Time O(n), space O(n).* With out-degree 1, a walk is a path ending in a cycle or a dead end. Timestamps tell whether the repeated node belongs to the current walk and how long the loop is. Each node is visited once.

**658. Minimum Jumps to Reach Home**  
Jump forward `a` or backward `b` (not twice backward in a row), avoiding forbidden spots; min jumps to `x`.

```java
public int minimumJumps(int[] forbidden, int a, int b, int x) {
    int limit = 6000;                                   // safe bound from the problem's constraints
    boolean[][] seen = new boolean[limit + 1][2];       // [position][last jump was backward]
    for (int f : forbidden) { seen[f][0] = true; seen[f][1] = true; }
    Queue<int[]> q = new ArrayDeque<>(List.of(new int[]{0, 0}));
    seen[0][0] = true;
    for (int steps = 0; !q.isEmpty(); steps++) {
        for (int size = q.size(); size > 0; size--) {
            int[] s = q.poll();
            if (s[0] == x) return steps;
            int fwd = s[0] + a, back = s[0] - b;
            if (fwd <= limit && !seen[fwd][0]) { seen[fwd][0] = true; q.add(new int[]{fwd, 0}); }
            if (s[1] == 0 && back >= 0 && !seen[back][1]) { seen[back][1] = true; q.add(new int[]{back, 1}); }
        }
    }
    return -1;
}
```

*Time O(L), space O(L)* for the position bound L. The state includes whether the last move was backward, since that restricts the next move. Positions beyond about `max(x, max forbidden) + a + b` never help, which is where the bound comes from.

**659. Shortest Path with Alternating Colors**  
Shortest path lengths from node 0 using edges that alternate red and blue.

```java
public int[] shortestAlternatingPaths(int n, int[][] redEdges, int[][] blueEdges) {
    List<List<Integer>>[] adj = new List[]{new ArrayList<>(), new ArrayList<>()};
    for (int c = 0; c < 2; c++) for (int i = 0; i < n; i++) adj[c].add(new ArrayList<>());
    for (int[] e : redEdges) adj[0].get(e[0]).add(e[1]);
    for (int[] e : blueEdges) adj[1].get(e[0]).add(e[1]);
    int[] res = new int[n];
    Arrays.fill(res, -1);
    boolean[][] seen = new boolean[n][2];
    Queue<int[]> q = new ArrayDeque<>(List.of(new int[]{0, 0}, new int[]{0, 1}));   // {node, colour of next edge}
    seen[0][0] = seen[0][1] = true;
    for (int d = 0; !q.isEmpty(); d++) {
        for (int size = q.size(); size > 0; size--) {
            int[] s = q.poll();
            if (res[s[0]] == -1) res[s[0]] = d;
            for (int v : adj[s[1]].get(s[0]))
                if (!seen[v][1 - s[1]]) { seen[v][1 - s[1]] = true; q.add(new int[]{v, 1 - s[1]}); }
        }
    }
    return res;
}
```

*Time O(V + E), space O(V + E).* Doubling the state with "colour of the next edge" turns the colour rule into an ordinary BFS.

## Graphs: Topological Sort

### How the Pattern Works

A topological order lists the nodes of a directed graph so every edge goes from an earlier node to a later one. It exists exactly when the graph has no cycle (a DAG). Kahn's algorithm builds it with BFS:

1. Count each node's in-degree (incoming edges).
2. Queue every node with in-degree 0: nothing must come before them.
3. Pop a node, append it to the order, and decrement the in-degree of its neighbours; any neighbour reaching 0 joins the queue.
4. If fewer than V nodes were output, the rest are stuck on a cycle.

Processing the queue level by level gives the minimum number of "semesters" or rounds; processing in topological order lets you run DP over a DAG (longest path, counting).

**Signals:** "prerequisites", "dependencies", "build order", "course schedule", "is there a cycle in a directed graph", "order the letters of an alien language".

**Why the complexity is what it is:** each node enters the queue once and each edge is used once to decrement an in-degree, so Kahn's algorithm is O(V + E) time. Space is O(V + E) for the adjacency list, plus O(V) for in-degrees and the queue.

```java
// Template: Kahn's algorithm
public List<Integer> buildOrder(int services, int[][] dependsOn) {   // {a, b}: a needs b first
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i < services; i++) next.add(new ArrayList<>());
    int[] indegree = new int[services];
    for (int[] d : dependsOn) { next.get(d[1]).add(d[0]); indegree[d[0]]++; }
    Queue<Integer> ready = new ArrayDeque<>();
    for (int i = 0; i < services; i++) if (indegree[i] == 0) ready.add(i);
    List<Integer> order = new ArrayList<>();
    while (!ready.isEmpty()) {
        int u = ready.poll();
        order.add(u);
        for (int v : next.get(u)) if (--indegree[v] == 0) ready.add(v);
    }
    return order.size() == services ? order : List.of();             // empty: there is a cycle
}
```

### Problems

**660. Course Schedule**  
Can all courses be finished given prerequisite pairs `[course, prereq]`?

```java
public boolean canFinish(int numCourses, int[][] prerequisites) {
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i < numCourses; i++) next.add(new ArrayList<>());
    int[] indegree = new int[numCourses];
    for (int[] p : prerequisites) { next.get(p[1]).add(p[0]); indegree[p[0]]++; }
    Queue<Integer> q = new ArrayDeque<>();
    for (int i = 0; i < numCourses; i++) if (indegree[i] == 0) q.add(i);
    int taken = 0;
    while (!q.isEmpty()) {
        int u = q.poll();
        taken++;
        for (int v : next.get(u)) if (--indegree[v] == 0) q.add(v);
    }
    return taken == numCourses;
}
```

*Time O(V + E), space O(V + E).* It is possible exactly when there's no cycle, i.e. Kahn's algorithm outputs every course.

**661. Course Schedule II**  
Return an order to take all courses, or an empty array.

```java
public int[] findOrder(int numCourses, int[][] prerequisites) {
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i < numCourses; i++) next.add(new ArrayList<>());
    int[] indegree = new int[numCourses], order = new int[numCourses];
    for (int[] p : prerequisites) { next.get(p[1]).add(p[0]); indegree[p[0]]++; }
    int head = 0, tail = 0;
    for (int i = 0; i < numCourses; i++) if (indegree[i] == 0) order[tail++] = i;   // the order array is the queue
    while (head < tail) for (int v : next.get(order[head++])) if (--indegree[v] == 0) order[tail++] = v;
    return tail == numCourses ? order : new int[0];
}
```

*Time O(V + E), space O(V + E).* The output array doubles as the BFS queue, since nodes are dequeued in exactly the order they're output.

**662. Course Schedule IV**  
Answer queries "is course u a prerequisite (directly or indirectly) of v?".

```java
public List<Boolean> checkIfPrerequisite(int n, int[][] prerequisites, int[][] queries) {
    boolean[][] reach = new boolean[n][n];
    for (int[] p : prerequisites) reach[p[0]][p[1]] = true;
    for (int k = 0; k < n; k++)
        for (int i = 0; i < n; i++)
            if (reach[i][k]) for (int j = 0; j < n; j++) if (reach[k][j]) reach[i][j] = true;
    List<Boolean> res = new ArrayList<>();
    for (int[] q : queries) res.add(reach[q[0]][q[1]]);
    return res;
}
```

*Time O(n³ + q), space O(n²).* Transitive closure via Floyd–Warshall; with n ≤ 100 that's a million steps, and each query is then O(1). A BFS from every node gives O(n·(n + E)).

**663. Alien Dictionary**  
Given words sorted in an unknown alphabet, derive a valid letter order.

```java
public String alienOrder(String[] words) {
    Map<Character, Set<Character>> next = new HashMap<>();
    Map<Character, Integer> indegree = new HashMap<>();
    for (String w : words) for (char c : w.toCharArray()) { next.putIfAbsent(c, new HashSet<>()); indegree.putIfAbsent(c, 0); }
    for (int i = 0; i + 1 < words.length; i++) {
        String a = words[i], b = words[i + 1];
        if (a.length() > b.length() && a.startsWith(b)) return "";         // "abc" before "ab" is invalid
        for (int j = 0; j < Math.min(a.length(), b.length()); j++) {
            char x = a.charAt(j), y = b.charAt(j);
            if (x != y) {
                if (next.get(x).add(y)) indegree.merge(y, 1, Integer::sum);
                break;                                                     // only the first difference tells us anything
            }
        }
    }
    Queue<Character> q = new ArrayDeque<>();
    for (var e : indegree.entrySet()) if (e.getValue() == 0) q.add(e.getKey());
    StringBuilder sb = new StringBuilder();
    while (!q.isEmpty()) {
        char c = q.poll();
        sb.append(c);
        for (char d : next.get(c)) if (indegree.merge(d, -1, Integer::sum) == 0) q.add(d);
    }
    return sb.length() == indegree.size() ? sb.toString() : "";
}
```

*Time O(C), space O(1)* for C total characters (the graph has at most 26 nodes and 26² edges). Adjacent words give one ordering constraint each, at their first differing letter.

**664. Minimum Height Trees**  
Roots that minimise the height of an undirected tree.

```java
public List<Integer> findMinHeightTrees(int n, int[][] edges) {
    if (n == 1) return List.of(0);
    List<Set<Integer>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new HashSet<>());
    for (int[] e : edges) { adj.get(e[0]).add(e[1]); adj.get(e[1]).add(e[0]); }
    List<Integer> leaves = new ArrayList<>();
    for (int i = 0; i < n; i++) if (adj.get(i).size() == 1) leaves.add(i);
    int remaining = n;
    while (remaining > 2) {                                  // peel leaves layer by layer
        remaining -= leaves.size();
        List<Integer> nextLeaves = new ArrayList<>();
        for (int leaf : leaves) {
            int nb = adj.get(leaf).iterator().next();
            adj.get(nb).remove(leaf);
            if (adj.get(nb).size() == 1) nextLeaves.add(nb);
        }
        leaves = nextLeaves;
    }
    return leaves;
}
```

*Time O(n), space O(n).* The best roots are the centre(s) of the longest path; trimming leaves inward, like Kahn's algorithm on an undirected tree, ends at those one or two centres.

**665. Parallel Courses**  
Minimum semesters to take all courses (any number per semester), or -1 on a cycle.

```java
public int minimumSemesters(int n, int[][] relations) {
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i <= n; i++) next.add(new ArrayList<>());
    int[] indegree = new int[n + 1];
    for (int[] r : relations) { next.get(r[0]).add(r[1]); indegree[r[1]]++; }
    Queue<Integer> q = new ArrayDeque<>();
    for (int i = 1; i <= n; i++) if (indegree[i] == 0) q.add(i);
    int semesters = 0, taken = 0;
    while (!q.isEmpty()) {
        semesters++;
        for (int size = q.size(); size > 0; size--) {
            int u = q.poll();
            taken++;
            for (int v : next.get(u)) if (--indegree[v] == 0) q.add(v);
        }
    }
    return taken == n ? semesters : -1;
}
```

*Time O(V + E), space O(V + E).* Each BFS level of Kahn's algorithm is one semester; the number of levels is the longest dependency chain.

**666. Parallel Courses III**  
Courses have durations; minimum total time with unlimited parallelism.

```java
public int minimumTime(int n, int[][] relations, int[] time) {
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i < n; i++) next.add(new ArrayList<>());
    int[] indegree = new int[n], finish = new int[n];
    for (int[] r : relations) { next.get(r[0] - 1).add(r[1] - 1); indegree[r[1] - 1]++; }
    Queue<Integer> q = new ArrayDeque<>();
    for (int i = 0; i < n; i++) if (indegree[i] == 0) { q.add(i); finish[i] = time[i]; }
    int best = 0;
    while (!q.isEmpty()) {
        int u = q.poll();
        best = Math.max(best, finish[u]);
        for (int v : next.get(u)) {
            finish[v] = Math.max(finish[v], finish[u] + time[v]);   // starts after its slowest prerequisite
            if (--indegree[v] == 0) q.add(v);
        }
    }
    return best;
}
```

*Time O(V + E), space O(V + E).* DP in topological order: a course finishes at its duration plus the latest finish of its prerequisites. That's the longest weighted path in the DAG.

**667. Find All Possible Recipes from Given Supplies**  
Recipes need ingredients (supplies or other recipes); which recipes can be made?

```java
public List<String> findAllRecipes(String[] recipes, List<List<String>> ingredients, String[] supplies) {
    Map<String, List<String>> usedBy = new HashMap<>();
    Map<String, Integer> missing = new HashMap<>();
    for (int i = 0; i < recipes.length; i++) {
        missing.put(recipes[i], ingredients.get(i).size());
        for (String ing : ingredients.get(i)) usedBy.computeIfAbsent(ing, k -> new ArrayList<>()).add(recipes[i]);
    }
    Queue<String> q = new ArrayDeque<>(Arrays.asList(supplies));
    List<String> made = new ArrayList<>();
    while (!q.isEmpty()) {
        for (String r : usedBy.getOrDefault(q.poll(), List.of())) {
            if (missing.merge(r, -1, Integer::sum) == 0) { made.add(r); q.add(r); }
        }
    }
    return made;
}
```

*Time O(R + I + S), space O(R + I).* Supplies are in-degree-zero sources; a recipe becomes available when all its ingredients are, exactly like Kahn's algorithm.

**668. Sequence Reconstruction**  
Is `nums` the only shortest supersequence of all `sequences`?

```java
public boolean sequenceReconstruction(int[] nums, List<List<Integer>> sequences) {
    int n = nums.length;
    List<Set<Integer>> next = new ArrayList<>();
    for (int i = 0; i <= n; i++) next.add(new HashSet<>());
    int[] indegree = new int[n + 1];
    for (List<Integer> s : sequences)
        for (int i = 0; i + 1 < s.size(); i++) if (next.get(s.get(i)).add(s.get(i + 1))) indegree[s.get(i + 1)]++;
    Queue<Integer> q = new ArrayDeque<>();
    for (int i = 1; i <= n; i++) if (indegree[i] == 0) q.add(i);
    int idx = 0;
    while (!q.isEmpty()) {
        if (q.size() > 1 || q.peek() != nums[idx++]) return false;   // a choice means more than one order
        int u = q.poll();
        for (int v : next.get(u)) if (--indegree[v] == 0) q.add(v);
    }
    return idx == n;
}
```

*Time O(n + total sequence length), space the same.* The topological order is unique exactly when the queue never holds more than one node.

**669. Loud and Rich**  
For each person, the quietest person among those at least as rich.

```java
public int[] loudAndRich(int[][] richer, int[] quiet) {
    int n = quiet.length;
    List<List<Integer>> poorer = new ArrayList<>();
    for (int i = 0; i < n; i++) poorer.add(new ArrayList<>());
    int[] indegree = new int[n], answer = new int[n];
    for (int[] r : richer) { poorer.get(r[0]).add(r[1]); indegree[r[1]]++; }
    Queue<Integer> q = new ArrayDeque<>();
    for (int i = 0; i < n; i++) { answer[i] = i; if (indegree[i] == 0) q.add(i); }
    while (!q.isEmpty()) {
        int u = q.poll();
        for (int v : poorer.get(u)) {
            if (quiet[answer[u]] < quiet[answer[v]]) answer[v] = answer[u];   // inherit the richer side's answer
            if (--indegree[v] == 0) q.add(v);
        }
    }
    return answer;
}
```

*Time O(V + E), space O(V + E).* Processing richest first guarantees each person's answer is final before it propagates to poorer people.

**670. Largest Color Value in a Directed Graph**  
Max count of the most frequent colour along any path; -1 on a cycle.

```java
public int largestPathValue(String colors, int[][] edges) {
    int n = colors.length();
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i < n; i++) next.add(new ArrayList<>());
    int[] indegree = new int[n];
    for (int[] e : edges) { next.get(e[0]).add(e[1]); indegree[e[1]]++; }
    int[][] best = new int[n][26];                       // best[v][c]: max count of colour c on a path ending at v
    Queue<Integer> q = new ArrayDeque<>();
    for (int i = 0; i < n; i++) if (indegree[i] == 0) q.add(i);
    int seen = 0, answer = 0;
    while (!q.isEmpty()) {
        int u = q.poll();
        seen++;
        answer = Math.max(answer, ++best[u][colors.charAt(u) - 'a']);
        for (int v : next.get(u)) {
            for (int c = 0; c < 26; c++) best[v][c] = Math.max(best[v][c], best[u][c]);
            if (--indegree[v] == 0) q.add(v);
        }
    }
    return seen == n ? answer : -1;
}
```

*Time O(26·(V + E)), space O(26·V).* DP over the topological order, tracking every colour separately because the best colour can differ by path.

**671. Build a Matrix With Conditions**  
Place 1..k in a k×k matrix respecting "above" and "left of" conditions.

```java
public int[][] buildMatrix(int k, int[][] rowConditions, int[][] colConditions) {
    int[] rowOrder = topo(k, rowConditions), colOrder = topo(k, colConditions);
    if (rowOrder.length == 0 || colOrder.length == 0) return new int[0][0];
    int[] rowOf = new int[k + 1], colOf = new int[k + 1];
    for (int i = 0; i < k; i++) { rowOf[rowOrder[i]] = i; colOf[colOrder[i]] = i; }
    int[][] m = new int[k][k];
    for (int v = 1; v <= k; v++) m[rowOf[v]][colOf[v]] = v;
    return m;
}

private int[] topo(int k, int[][] cond) {
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i <= k; i++) next.add(new ArrayList<>());
    int[] indegree = new int[k + 1], order = new int[k];
    for (int[] c : cond) { next.get(c[0]).add(c[1]); indegree[c[1]]++; }
    int head = 0, tail = 0;
    for (int i = 1; i <= k; i++) if (indegree[i] == 0) order[tail++] = i;
    while (head < tail) for (int v : next.get(order[head++])) if (--indegree[v] == 0) order[tail++] = v;
    return tail == k ? order : new int[0];
}
```

*Time O(k² + C), space O(k² + C).* Rows and columns are independent: two topological sorts give each number's row and column.

**672. Minimum Number of Vertices to Reach All Nodes**  
Smallest set of nodes from which every node in a DAG is reachable.

```java
public List<Integer> findSmallestSetOfVertices(int n, List<List<Integer>> edges) {
    boolean[] hasIncoming = new boolean[n];
    for (List<Integer> e : edges) hasIncoming[e.get(1)] = true;
    List<Integer> res = new ArrayList<>();
    for (int i = 0; i < n; i++) if (!hasIncoming[i]) res.add(i);
    return res;
}
```

*Time O(V + E), space O(V).* A node with no incoming edge can't be reached from anywhere, so it must be in the set; and every other node is reachable from some such source in a DAG.

**673. All Ancestors of a Node in a Directed Acyclic Graph**  
For each node, its sorted list of ancestors.

```java
public List<List<Integer>> getAncestors(int n, int[][] edges) {
    List<List<Integer>> children = new ArrayList<>();
    for (int i = 0; i < n; i++) children.add(new ArrayList<>());
    for (int[] e : edges) children.get(e[0]).add(e[1]);
    List<List<Integer>> res = new ArrayList<>();
    for (int i = 0; i < n; i++) res.add(new ArrayList<>());
    for (int src = 0; src < n; src++) {                      // src is an ancestor of everything it reaches
        boolean[] seen = new boolean[n];
        Deque<Integer> stack = new ArrayDeque<>(List.of(src));
        while (!stack.isEmpty())
            for (int v : children.get(stack.pop())) if (!seen[v]) { seen[v] = true; res.get(v).add(src); stack.push(v); }
    }
    return res;                                              // ascending src order keeps lists sorted
}
```

*Time O(V·(V + E)), space O(V + E)* plus the output, which can itself be O(V²). Running sources in increasing order produces sorted lists without a sort.

## Graphs: Union-Find (Disjoint Set Union)

### How the Pattern Works

Union-Find tracks which elements are in the same group as edges arrive. `find(x)` returns the representative (root) of x's group; `union(a, b)` merges two groups. Two optimisations make it nearly constant time:

- **Path compression:** while finding the root, point nodes directly at it, flattening the tree.
- **Union by rank (or size):** attach the shorter tree under the taller one, so trees stay shallow.

It shines when connectivity is built incrementally ("after each edge, how many components?"), for cycle detection in undirected graphs, Kruskal's MST, and grouping equivalent items (accounts, synonyms, equations).

**Signals:** "connected components", "groups", "merge", "are these equivalent", "redundant edge", "number of provinces", "after each addition", "minimum spanning tree".

**Why the complexity is what it is:** with both optimisations, a sequence of m operations on n elements takes O(m·α(n)), where α is the inverse Ackermann function. α(n) is at most 4 for any n you'll ever meet, so each operation is effectively O(1). With only one of the two optimisations it's O(log n) per operation; with neither it can degrade to O(n). Space is O(n) for the parent and rank arrays.

```java
// Template: union-find with path compression and union by rank
class DisjointSet {
    private final int[] parent, rank;
    private int groups;

    DisjointSet(int n) {
        parent = new int[n];
        rank = new int[n];
        groups = n;
        for (int i = 0; i < n; i++) parent[i] = i;
    }

    int find(int x) {
        while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }   // path halving
        return x;
    }

    boolean union(int a, int b) {
        int ra = find(a), rb = find(b);
        if (ra == rb) return false;                       // already connected
        if (rank[ra] < rank[rb]) { int t = ra; ra = rb; rb = t; }
        parent[rb] = ra;
        if (rank[ra] == rank[rb]) rank[ra]++;
        groups--;
        return true;
    }

    int groups() { return groups; }
}
```

The problems below each include a compact version so they stand alone.

### Problems

**674. Number of Provinces**  
Count connected groups in an adjacency matrix.

```java
public int findCircleNum(int[][] isConnected) {
    int n = isConnected.length, groups = n;
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++)
            if (isConnected[i][j] == 1) {
                int a = find(parent, i), b = find(parent, j);
                if (a != b) { parent[a] = b; groups--; }
            }
    return groups;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n²·α(n)), space O(n).* Reading the matrix is already O(n²); each successful union reduces the group count by one.

**675. Redundant Connection**  
A tree plus one extra edge; return the edge that makes the cycle (the last such in input order).

```java
public int[] findRedundantConnection(int[][] edges) {
    int[] parent = new int[edges.length + 1];
    for (int i = 0; i < parent.length; i++) parent[i] = i;
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (a == b) return e;                     // already connected: this edge closes a cycle
        parent[a] = b;
    }
    return new int[0];
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n·α(n)), space O(n).* The first edge whose endpoints are already connected is the one that creates the cycle.

**676. Graph Valid Tree**  
Do the `n` nodes and edges form a tree?

```java
public boolean validTree(int n, int[][] edges) {
    if (edges.length != n - 1) return false;            // a tree has exactly n - 1 edges
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (a == b) return false;                       // cycle
        parent[a] = b;
    }
    return true;                                        // n - 1 edges and no cycle means connected
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n·α(n)), space O(n).* With exactly n − 1 edges, "no cycle" and "connected" are equivalent, so checking one suffices.

**677. Number of Connected Components in an Undirected Graph**  
Count components.

```java
public int countComponents(int n, int[][] edges) {
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    int components = n;
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (a != b) { parent[a] = b; components--; }
    }
    return components;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O((V + E)·α(V)), space O(V).*

**678. Accounts Merge**  
Merge accounts that share any email; return name plus sorted emails.

```java
public List<List<String>> accountsMerge(List<List<String>> accounts) {
    int n = accounts.size();
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    Map<String, Integer> owner = new HashMap<>();
    for (int i = 0; i < n; i++)
        for (int j = 1; j < accounts.get(i).size(); j++) {
            Integer prev = owner.putIfAbsent(accounts.get(i).get(j), i);
            if (prev != null) parent[find(parent, i)] = find(parent, prev);    // shared email: same person
        }
    Map<Integer, TreeSet<String>> emails = new HashMap<>();
    for (var e : owner.entrySet()) emails.computeIfAbsent(find(parent, e.getValue()), k -> new TreeSet<>()).add(e.getKey());
    List<List<String>> res = new ArrayList<>();
    for (var e : emails.entrySet()) {
        List<String> row = new ArrayList<>(List.of(accounts.get(e.getKey()).get(0)));
        row.addAll(e.getValue());
        res.add(row);
    }
    return res;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(E log E), space O(E)* for E emails. Union-find over account indices is near-linear; sorting each group's emails dominates.

**679. Number of Islands II**  
Land is added one cell at a time; report the island count after each addition.

```java
public List<Integer> numIslands2(int m, int n, int[][] positions) {
    int[] parent = new int[m * n];
    Arrays.fill(parent, -1);                                // -1 = water
    List<Integer> res = new ArrayList<>();
    int islands = 0;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int[] p : positions) {
        int id = p[0] * n + p[1];
        if (parent[id] != -1) { res.add(islands); continue; }   // duplicate addition
        parent[id] = id;
        islands++;
        for (int[] d : dirs) {
            int r = p[0] + d[0], c = p[1] + d[1], nb = r * n + c;
            if (r < 0 || c < 0 || r >= m || c >= n || parent[nb] == -1) continue;
            int a = find(parent, id), b = find(parent, nb);
            if (a != b) { parent[a] = b; islands--; }
        }
        res.add(islands);
    }
    return res;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(m·n + k·α(m·n)), space O(m·n).* Re-running a full island count after every addition would be O(k·m·n); union-find updates the count in near O(1) per addition.

**680. Satisfiability of Equality Equations**  
Can variables satisfy all `a==b` and `a!=b` equations?

```java
public boolean equationsPossible(String[] equations) {
    int[] parent = new int[26];
    for (int i = 0; i < 26; i++) parent[i] = i;
    for (String e : equations) if (e.charAt(1) == '=') parent[find(parent, e.charAt(0) - 'a')] = find(parent, e.charAt(3) - 'a');
    for (String e : equations) if (e.charAt(1) == '!' && find(parent, e.charAt(0) - 'a') == find(parent, e.charAt(3) - 'a')) return false;
    return true;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n), space O(1).* Apply all equalities first, then check that no inequality joins two variables in the same group.

**681. Most Stones Removed with Same Row or Column**  
Remove stones that share a row or column with another stone; max removable.

```java
public int removeStones(int[][] stones) {
    Map<Integer, Integer> parent = new HashMap<>();
    int[] components = {0};
    for (int[] s : stones) union(parent, s[0], ~s[1], components);        // ~col keeps columns distinct from rows
    return stones.length - components[0];
}

private int find(Map<Integer, Integer> p, int x, int[] comps) {
    if (p.putIfAbsent(x, x) == null) comps[0]++;
    while (p.get(x) != x) { p.put(x, p.get(p.get(x))); x = p.get(x); }
    return x;
}

private void union(Map<Integer, Integer> p, int a, int b, int[] comps) {
    int ra = find(p, a, comps), rb = find(p, b, comps);
    if (ra != rb) { p.put(ra, rb); comps[0]--; }
}
```

*Time O(n·α(n)), space O(n).* Each connected group of stones can be removed down to one stone, so the answer is stones − components. Unioning a stone's row with its column connects every stone sharing either.

**682. Smallest String With Swaps**  
Swap characters at any given index pairs any number of times; lexicographically smallest result.

```java
public String smallestStringWithSwaps(String s, List<List<Integer>> pairs) {
    int n = s.length();
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    for (List<Integer> p : pairs) parent[find(parent, p.get(0))] = find(parent, p.get(1));
    Map<Integer, PriorityQueue<Character>> groups = new HashMap<>();
    for (int i = 0; i < n; i++) groups.computeIfAbsent(find(parent, i), k -> new PriorityQueue<>()).add(s.charAt(i));
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < n; i++) sb.append(groups.get(find(parent, i)).poll());
    return sb.toString();
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n log n + p·α(n)), space O(n).* Indices connected by swaps can be permuted arbitrarily, so each group's characters are sorted into its positions.

**683. Lexicographically Smallest Equivalent String**  
Equivalences from `s1[i] == s2[i]`; rewrite `baseStr` with the smallest equivalent letter.

```java
public String smallestEquivalentString(String s1, String s2, String baseStr) {
    int[] parent = new int[26];
    for (int i = 0; i < 26; i++) parent[i] = i;
    for (int i = 0; i < s1.length(); i++) {
        int a = find(parent, s1.charAt(i) - 'a'), b = find(parent, s2.charAt(i) - 'a');
        if (a < b) parent[b] = a; else parent[a] = b;      // the smaller letter is always the root
    }
    StringBuilder sb = new StringBuilder();
    for (char c : baseStr.toCharArray()) sb.append((char) ('a' + find(parent, c - 'a')));
    return sb.toString();
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n + m), space O(1).* Making the smallest letter the root means `find` directly returns the answer.

**684. Number of Operations to Make Network Connected**  
Move cables to connect all computers; minimum moves, or -1.

```java
public int makeConnected(int n, int[][] connections) {
    if (connections.length < n - 1) return -1;           // not enough cables
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    int components = n;
    for (int[] c : connections) {
        int a = find(parent, c[0]), b = find(parent, c[1]);
        if (a != b) { parent[a] = b; components--; }
    }
    return components - 1;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n + E·α(n)), space O(n).* With at least n − 1 cables there are always enough redundant ones; joining k components needs k − 1 moves.

**685. Regions Cut By Slashes**  
Count regions in an n×n grid of '/', '\' and ' '.

```java
public int regionsBySlashes(String[] grid) {
    int n = grid.length;
    int[] parent = new int[4 * n * n];                    // each cell split into 4 triangles: 0 top, 1 right, 2 bottom, 3 left
    for (int i = 0; i < parent.length; i++) parent[i] = i;
    int[] regions = {4 * n * n};
    for (int r = 0; r < n; r++)
        for (int c = 0; c < n; c++) {
            int base = 4 * (r * n + c);
            char ch = grid[r].charAt(c);
            if (ch != '\\') { join(parent, base, base + 3, regions); join(parent, base + 1, base + 2, regions); }
            if (ch != '/') { join(parent, base, base + 1, regions); join(parent, base + 2, base + 3, regions); }
            if (r + 1 < n) join(parent, base + 2, 4 * ((r + 1) * n + c), regions);       // bottom to the top of the cell below
            if (c + 1 < n) join(parent, base + 1, 4 * (r * n + c + 1) + 3, regions);     // right to the left of the next cell
        }
    return regions[0];
}

private void join(int[] p, int a, int b, int[] regions) {
    int ra = find(p, a), rb = find(p, b);
    if (ra != rb) { p[ra] = rb; regions[0]--; }
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n²·α(n)), space O(n²).* Splitting each cell into four triangles turns slashes into "which triangles are joined"; regions are then components.

**686. Similar String Groups**  
Two anagram strings are similar if one swap makes them equal; count connected groups.

```java
public int numSimilarGroups(String[] strs) {
    int n = strs.length, groups = n;
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++) {
            if (!similar(strs[i], strs[j])) continue;
            int a = find(parent, i), b = find(parent, j);
            if (a != b) { parent[a] = b; groups--; }
        }
    return groups;
}

private boolean similar(String a, String b) {
    int diff = 0;
    for (int i = 0; i < a.length() && diff <= 2; i++) if (a.charAt(i) != b.charAt(i)) diff++;
    return diff == 0 || diff == 2;                        // anagrams differing in exactly two places
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n²·L), space O(n).* Every pair is compared in O(L).

**687. The Earliest Moment When Everyone Become Friends**  
Friendship logs `[time, a, b]`; earliest time when everyone is connected.

```java
public int earliestAcq(int[][] logs, int n) {
    Arrays.sort(logs, (a, b) -> Integer.compare(a[0], b[0]));
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    int groups = n;
    for (int[] l : logs) {
        int a = find(parent, l[1]), b = find(parent, l[2]);
        if (a == b) continue;
        parent[a] = b;
        if (--groups == 1) return l[0];
    }
    return -1;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(m log m), space O(n).* Sort by time, union until one group remains.

**688. Remove Max Number of Edges to Keep Graph Fully Traversable**  
Edges of type 1 (Alice), 2 (Bob), 3 (both). Remove the most edges while both can still traverse everything.

```java
public int maxNumEdgesToRemove(int n, int[][] edges) {
    int[] alice = new int[n + 1], bob = new int[n + 1];
    for (int i = 0; i <= n; i++) alice[i] = bob[i] = i;
    int used = 0, aliceComp = n, bobComp = n;
    for (int[] e : edges) if (e[0] == 3) {                 // shared edges first: they serve both
        boolean a = unite(alice, e[1], e[2]), b = unite(bob, e[1], e[2]);
        if (a) aliceComp--;
        if (b) bobComp--;
        if (a || b) used++;
    }
    for (int[] e : edges) {
        if (e[0] == 1 && unite(alice, e[1], e[2])) { used++; aliceComp--; }
        if (e[0] == 2 && unite(bob, e[1], e[2])) { used++; bobComp--; }
    }
    return aliceComp == 1 && bobComp == 1 ? edges.length - used : -1;
}

private boolean unite(int[] p, int a, int b) {
    int ra = find(p, a), rb = find(p, b);
    if (ra == rb) return false;
    p[ra] = rb;
    return true;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(E·α(n)), space O(n).* Two union-finds, one per person. Type-3 edges are preferred because one of them can replace two single-person edges.

**689. Number of Good Paths**  
Count paths whose endpoints have the same value and that value is the max on the path.

```java
public int numberOfGoodPaths(int[] vals, int[][] edges) {
    int n = vals.length;
    int[] parent = new int[n], maxCount = new int[n];      // each root is a node holding its component's maximum
    for (int i = 0; i < n; i++) { parent[i] = i; maxCount[i] = 1; }
    Arrays.sort(edges, Comparator.comparingInt(e -> Math.max(vals[e[0]], vals[e[1]])));   // add edges by their larger value
    int paths = n;                                          // single-node paths
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (vals[a] == vals[b]) {
            paths += maxCount[a] * maxCount[b];             // every max node on one side pairs with every one on the other
            parent[a] = b;
            maxCount[b] += maxCount[a];
        } else if (vals[a] > vals[b]) parent[b] = a;
        else parent[a] = b;
    }
    return paths;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n log n), space O(n).* Adding edges in increasing order of their larger endpoint means each merged component's maximum is never exceeded by anything inside it. When two components with the same maximum meet, every max node on one side pairs with every max node on the other. (Keeping a maximum-holding node as each root means the component's maximum is just `vals[root]`.)

**690. Checking Existence of Edge Length Limited Paths**  
For each query `(p, q, limit)`, is there a path using only edges shorter than `limit`?

```java
public boolean[] distanceLimitedPathsExist(int n, int[][] edgeList, int[][] queries) {
    Arrays.sort(edgeList, Comparator.comparingInt(e -> e[2]));
    Integer[] order = new Integer[queries.length];
    for (int i = 0; i < order.length; i++) order[i] = i;
    Arrays.sort(order, Comparator.comparingInt(i -> queries[i][2]));
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    boolean[] res = new boolean[queries.length];
    int e = 0;
    for (int qi : order) {
        while (e < edgeList.length && edgeList[e][2] < queries[qi][2]) {     // add all short-enough edges
            parent[find(parent, edgeList[e][0])] = find(parent, edgeList[e][1]);
            e++;
        }
        res[qi] = find(parent, queries[qi][0]) == find(parent, queries[qi][1]);
    }
    return res;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(E log E + Q log Q), space O(n + Q).* Offline processing: sorting queries by limit means the set of usable edges only grows, so one union-find serves every query.

**691. Largest Component Size by Common Factor**  
Numbers are connected if they share a factor > 1; largest connected component.

```java
public int largestComponentSize(int[] nums) {
    int max = Arrays.stream(nums).max().getAsInt();
    int[] parent = new int[max + 1];
    for (int i = 0; i <= max; i++) parent[i] = i;
    for (int x : nums)
        for (int f = 2; f * f <= x; f++)
            if (x % f == 0) { union(parent, x, f); union(parent, x, x / f); }
    Map<Integer, Integer> size = new HashMap<>();
    int best = 0;
    for (int x : nums) best = Math.max(best, size.merge(find(parent, x), 1, Integer::sum));
    return best;
}

private void union(int[] p, int a, int b) { p[find(p, a)] = find(p, b); }

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n·√M·α(M)), space O(M)* for max value M. Union each number with its factors instead of comparing pairs (O(n²)); numbers sharing a factor end up in the same set through it.

**692. Count the Number of Complete Components**  
Count components where every pair of nodes is directly connected.

```java
public int countCompleteComponents(int n, int[][] edges) {
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    for (int[] e : edges) parent[find(parent, e[0])] = find(parent, e[1]);
    int[] nodes = new int[n], edgeCount = new int[n];
    for (int i = 0; i < n; i++) nodes[find(parent, i)]++;
    for (int[] e : edges) edgeCount[find(parent, e[0])]++;
    int complete = 0;
    for (int i = 0; i < n; i++) if (nodes[i] > 0 && edgeCount[i] == nodes[i] * (nodes[i] - 1) / 2) complete++;
    return complete;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(n + E), space O(n).* A component with k nodes is complete exactly when it has k(k−1)/2 edges (no duplicate edges are given).

## Graphs: Shortest Paths, Minimum Spanning Trees and Special Algorithms

### How the Pattern Works

When edges have weights, plain BFS no longer finds shortest paths. Pick the algorithm by the graph's properties:

| Situation | Algorithm | Time |
|---|---|---|
| Unweighted | BFS | O(V + E) |
| Weights only 0 or 1 | 0-1 BFS with a deque (0-edges to the front) | O(V + E) |
| Non-negative weights | Dijkstra with a min-heap | O((V + E) log V) |
| Negative weights, or "at most k edges" | Bellman-Ford (k + 1 rounds of relaxing every edge) | O(k·E) |
| All pairs, small V | Floyd–Warshall | O(V³) |
| Connect everything at minimum total cost | Kruskal (sort edges + union-find) or Prim (heap) | O(E log E) |

**Dijkstra** works because, with non-negative weights, the closest unsettled node can't be improved later: any other route goes through nodes that are at least as far. Use lazy deletion: push duplicates and skip a popped entry whose distance is stale.

**Signals:** "minimum cost / time / effort", weighted edges, "cheapest with at most k stops", "probability", "network delay", "connect all points at minimum cost".

**Why the complexity is what it is:** Dijkstra pushes at most one heap entry per edge relaxation, so there are O(E) pushes and pops at O(log E) = O(log V) each: O((V + E) log V). Bellman-Ford relaxes all E edges once per round. Floyd–Warshall has three nested loops over V. Kruskal is dominated by sorting the edges; the union-find work is near-linear.

```java
// Template: Dijkstra with lazy deletion
public int[] fastestDelivery(List<List<int[]>> roads, int depot) {        // roads.get(u) = {v, minutes}
    int[] dist = new int[roads.size()];
    Arrays.fill(dist, Integer.MAX_VALUE);
    dist[depot] = 0;
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[1]));   // {node, dist}
    heap.add(new int[]{depot, 0});
    while (!heap.isEmpty()) {
        int[] top = heap.poll();
        if (top[1] > dist[top[0]]) continue;                    // stale entry
        for (int[] e : roads.get(top[0])) {
            int nd = top[1] + e[1];
            if (nd < dist[e[0]]) { dist[e[0]] = nd; heap.add(new int[]{e[0], nd}); }
        }
    }
    return dist;
}
```

### Problems

**693. Network Delay Time**  
Time for a signal from node `k` to reach all nodes, or -1.

```java
public int networkDelayTime(int[][] times, int n, int k) {
    List<List<int[]>> adj = new ArrayList<>();
    for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
    for (int[] t : times) adj.get(t[0]).add(new int[]{t[1], t[2]});
    int[] dist = new int[n + 1];
    Arrays.fill(dist, Integer.MAX_VALUE);
    dist[k] = 0;
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[1]));
    heap.add(new int[]{k, 0});
    while (!heap.isEmpty()) {
        int[] top = heap.poll();
        if (top[1] > dist[top[0]]) continue;
        for (int[] e : adj.get(top[0]))
            if (top[1] + e[1] < dist[e[0]]) { dist[e[0]] = top[1] + e[1]; heap.add(new int[]{e[0], dist[e[0]]}); }
    }
    int worst = 0;
    for (int i = 1; i <= n; i++) worst = Math.max(worst, dist[i]);
    return worst == Integer.MAX_VALUE ? -1 : worst;
}
```

*Time O((V + E) log V), space O(V + E).* Single-source shortest paths with non-negative weights; the answer is the farthest node's distance.

**694. Cheapest Flights Within K Stops**  
Cheapest price from `src` to `dst` with at most `k` stops.

```java
public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
    int[] cost = new int[n];
    Arrays.fill(cost, Integer.MAX_VALUE);
    cost[src] = 0;
    for (int round = 0; round <= k; round++) {                     // k stops = k + 1 flights
        int[] next = cost.clone();                                  // only extend paths from the previous round
        for (int[] f : flights)
            if (cost[f[0]] != Integer.MAX_VALUE && cost[f[0]] + f[2] < next[f[1]]) next[f[1]] = cost[f[0]] + f[2];
        cost = next;
    }
    return cost[dst] == Integer.MAX_VALUE ? -1 : cost[dst];
}
```

*Time O(k·E), space O(V).* Bellman-Ford with k + 1 rounds: after round i, `cost` holds the cheapest prices using at most i + 1 flights. Copying the array each round stops a round from chaining several new flights. Plain Dijkstra fails here because the cheapest route might use too many stops.

**695. Path With Minimum Effort**  
Path from top-left to bottom-right minimising the largest height difference between consecutive cells.

```java
public int minimumEffortPath(int[][] heights) {
    int m = heights.length, n = heights[0].length;
    int[][] effort = new int[m][n];
    for (int[] row : effort) Arrays.fill(row, Integer.MAX_VALUE);
    effort[0][0] = 0;
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[2]));   // {r, c, effort}
    heap.add(new int[]{0, 0, 0});
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!heap.isEmpty()) {
        int[] s = heap.poll();
        if (s[0] == m - 1 && s[1] == n - 1) return s[2];
        if (s[2] > effort[s[0]][s[1]]) continue;
        for (int[] d : dirs) {
            int r = s[0] + d[0], c = s[1] + d[1];
            if (r < 0 || c < 0 || r >= m || c >= n) continue;
            int e = Math.max(s[2], Math.abs(heights[r][c] - heights[s[0]][s[1]]));
            if (e < effort[r][c]) { effort[r][c] = e; heap.add(new int[]{r, c, e}); }
        }
    }
    return 0;
}
```

*Time O(m·n log(m·n)), space O(m·n).* Dijkstra works for any path cost that never decreases as the path grows; here the cost is the maximum edge instead of the sum.

**696. Swim in Rising Water**  
At time t you can swim through cells with elevation ≤ t; earliest time to reach the bottom-right.

```java
public int swimInWater(int[][] grid) {
    int n = grid.length;
    boolean[][] seen = new boolean[n][n];
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[2]));
    heap.add(new int[]{0, 0, grid[0][0]});
    seen[0][0] = true;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (true) {
        int[] s = heap.poll();
        if (s[0] == n - 1 && s[1] == n - 1) return s[2];
        for (int[] d : dirs) {
            int r = s[0] + d[0], c = s[1] + d[1];
            if (r < 0 || c < 0 || r >= n || c >= n || seen[r][c]) continue;
            seen[r][c] = true;
            heap.add(new int[]{r, c, Math.max(s[2], grid[r][c])});
        }
    }
}
```

*Time O(n² log n), space O(n²).* Minimise the maximum elevation along the path: the same minimax Dijkstra. Binary search on t plus BFS also works.

**697. Path with Maximum Probability**  
Path from `start` to `end` maximising the product of edge success probabilities.

```java
public double maxProbability(int n, int[][] edges, double[] succProb, int start, int end) {
    List<List<double[]>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (int i = 0; i < edges.length; i++) {
        adj.get(edges[i][0]).add(new double[]{edges[i][1], succProb[i]});
        adj.get(edges[i][1]).add(new double[]{edges[i][0], succProb[i]});
    }
    double[] best = new double[n];
    best[start] = 1;
    PriorityQueue<double[]> heap = new PriorityQueue<>((a, b) -> Double.compare(b[1], a[1]));   // max-heap
    heap.add(new double[]{start, 1});
    while (!heap.isEmpty()) {
        double[] top = heap.poll();
        int u = (int) top[0];
        if (u == end) return top[1];
        if (top[1] < best[u]) continue;
        for (double[] e : adj.get(u)) {
            int v = (int) e[0];
            double p = top[1] * e[1];
            if (p > best[v]) { best[v] = p; heap.add(new double[]{v, p}); }
        }
    }
    return 0;
}
```

*Time O((V + E) log V), space O(V + E).* Multiplying by values in [0, 1] never increases a path's score, which is the mirror image of non-negative weights, so a max-heap Dijkstra is correct.

**698. Find the City With the Smallest Number of Neighbors at a Threshold Distance**  
City with the fewest cities reachable within `distanceThreshold` (largest index on ties).

```java
public int findTheCity(int n, int[][] edges, int distanceThreshold) {
    int[][] d = new int[n][n];
    for (int[] row : d) Arrays.fill(row, 1_000_000_000);
    for (int i = 0; i < n; i++) d[i][i] = 0;
    for (int[] e : edges) d[e[0]][e[1]] = d[e[1]][e[0]] = e[2];
    for (int k = 0; k < n; k++)
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) d[i][j] = Math.min(d[i][j], d[i][k] + d[k][j]);
    int best = -1, fewest = Integer.MAX_VALUE;
    for (int i = 0; i < n; i++) {
        int count = 0;
        for (int j = 0; j < n; j++) if (d[i][j] <= distanceThreshold) count++;
        if (count <= fewest) { fewest = count; best = i; }
    }
    return best;
}
```

*Time O(n³), space O(n²).* Floyd–Warshall: after processing k, `d[i][j]` is the shortest path using only intermediate nodes 0..k. The "infinity" of 10⁹ leaves room so that adding two doesn't overflow `int`.

**699. Number of Ways to Arrive at Destination**  
Count shortest paths from 0 to n−1, mod 1e9+7.

```java
public int countPaths(int n, int[][] roads) {
    final int MOD = 1_000_000_007;
    List<List<long[]>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (int[] r : roads) { adj.get(r[0]).add(new long[]{r[1], r[2]}); adj.get(r[1]).add(new long[]{r[0], r[2]}); }
    long[] dist = new long[n];
    int[] ways = new int[n];
    Arrays.fill(dist, Long.MAX_VALUE);
    dist[0] = 0;
    ways[0] = 1;
    PriorityQueue<long[]> heap = new PriorityQueue<>(Comparator.comparingLong(a -> a[1]));
    heap.add(new long[]{0, 0});
    while (!heap.isEmpty()) {
        long[] top = heap.poll();
        int u = (int) top[0];
        if (top[1] > dist[u]) continue;
        for (long[] e : adj.get(u)) {
            int v = (int) e[0];
            long nd = top[1] + e[1];
            if (nd < dist[v]) { dist[v] = nd; ways[v] = ways[u]; heap.add(new long[]{v, nd}); }
            else if (nd == dist[v]) ways[v] = (ways[v] + ways[u]) % MOD;     // another shortest route
        }
    }
    return ways[n - 1];
}
```

*Time O((V + E) log V), space O(V + E).* Dijkstra settles nodes in order of distance, so by the time a node is popped, every shortest route into it has been counted.

**700. Minimum Cost to Make at Least One Valid Path in a Grid**  
Each cell points in a direction; changing a sign costs 1. Minimum cost to reach the bottom-right.

```java
public int minCost(int[][] grid) {
    int m = grid.length, n = grid[0].length;
    int[][] dirs = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};       // signs 1..4: right, left, down, up
    int[][] cost = new int[m][n];
    for (int[] row : cost) Arrays.fill(row, Integer.MAX_VALUE);
    cost[0][0] = 0;
    Deque<int[]> dq = new ArrayDeque<>(List.<int[]>of(new int[]{0, 0}));
    while (!dq.isEmpty()) {
        int[] s = dq.pollFirst();
        for (int k = 0; k < 4; k++) {
            int r = s[0] + dirs[k][0], c = s[1] + dirs[k][1];
            if (r < 0 || c < 0 || r >= m || c >= n) continue;
            int w = grid[s[0]][s[1]] == k + 1 ? 0 : 1;
            if (cost[s[0]][s[1]] + w < cost[r][c]) {
                cost[r][c] = cost[s[0]][s[1]] + w;
                if (w == 0) dq.addFirst(new int[]{r, c}); else dq.addLast(new int[]{r, c});
            }
        }
    }
    return cost[m - 1][n - 1];
}
```

*Time O(m·n), space O(m·n).* 0-1 BFS: following the arrow costs 0 (push to the front), any other move costs 1 (push to the back). The deque stays sorted by distance like Dijkstra's heap, without the log factor.

**701. Minimum Obstacle Removal to Reach Corner**  
Grid of 0 (empty) and 1 (obstacle); minimum obstacles to remove on a path.

```java
public int minimumObstacles(int[][] grid) {
    int m = grid.length, n = grid[0].length;
    int[][] dist = new int[m][n];
    for (int[] row : dist) Arrays.fill(row, Integer.MAX_VALUE);
    dist[0][0] = 0;
    Deque<int[]> dq = new ArrayDeque<>(List.<int[]>of(new int[]{0, 0}));
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!dq.isEmpty()) {
        int[] s = dq.pollFirst();
        for (int[] d : dirs) {
            int r = s[0] + d[0], c = s[1] + d[1];
            if (r < 0 || c < 0 || r >= m || c >= n) continue;
            int nd = dist[s[0]][s[1]] + grid[r][c];
            if (nd < dist[r][c]) {
                dist[r][c] = nd;
                if (grid[r][c] == 0) dq.addFirst(new int[]{r, c}); else dq.addLast(new int[]{r, c});
            }
        }
    }
    return dist[m - 1][n - 1];
}
```

*Time O(m·n), space O(m·n).* Another 0-1 BFS: entering an obstacle costs 1.

**702. Second Minimum Time to Reach Destination**  
Traffic signals switch every `change` minutes; each edge takes `time`. Second-smallest strictly larger arrival time at node n.

```java
public int secondMinimum(int n, int[][] edges, int time, int change) {
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
    for (int[] e : edges) { adj.get(e[0]).add(e[1]); adj.get(e[1]).add(e[0]); }
    int[] first = new int[n + 1], second = new int[n + 1];      // fewest edges and second-fewest (strictly more)
    Arrays.fill(first, -1);
    Arrays.fill(second, -1);
    Queue<int[]> q = new ArrayDeque<>(List.of(new int[]{1, 0}));
    first[1] = 0;
    while (!q.isEmpty()) {
        int[] s = q.poll();
        for (int v : adj.get(s[0])) {
            int d = s[1] + 1;
            if (first[v] == -1) { first[v] = d; q.add(new int[]{v, d}); }
            else if (second[v] == -1 && d > first[v]) { second[v] = d; q.add(new int[]{v, d}); }
        }
    }
    int t = 0;
    for (int i = 0; i < second[n]; i++) {
        if ((t / change) % 2 == 1) t = (t / change + 1) * change;  // red: wait for green
        t += time;
    }
    return t;
}
```

*Time O(V + E), space O(V + E).* All edges take the same time, so arrival time depends only on the number of edges. BFS that records the two smallest distinct edge counts per node gives the answer, then the signal schedule is simulated.

**703. The Maze II**  
The ball rolls until it hits a wall; shortest distance (cells travelled) to stop at the destination.

```java
public int shortestDistance(int[][] maze, int[] start, int[] destination) {
    int m = maze.length, n = maze[0].length;
    int[][] dist = new int[m][n];
    for (int[] row : dist) Arrays.fill(row, Integer.MAX_VALUE);
    dist[start[0]][start[1]] = 0;
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[2]));
    heap.add(new int[]{start[0], start[1], 0});
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!heap.isEmpty()) {
        int[] s = heap.poll();
        if (s[2] > dist[s[0]][s[1]]) continue;
        for (int[] d : dirs) {
            int r = s[0], c = s[1], steps = 0;
            while (r + d[0] >= 0 && c + d[1] >= 0 && r + d[0] < m && c + d[1] < n && maze[r + d[0]][c + d[1]] == 0) { r += d[0]; c += d[1]; steps++; }
            if (s[2] + steps < dist[r][c]) { dist[r][c] = s[2] + steps; heap.add(new int[]{r, c, dist[r][c]}); }
        }
    }
    int d = dist[destination[0]][destination[1]];
    return d == Integer.MAX_VALUE ? -1 : d;
}
```

*Time O(m·n·(m + n)·log(m·n)), space O(m·n).* Rolls have different lengths, so BFS no longer gives shortest paths and Dijkstra is needed.

**704. Minimum Weighted Subgraph With the Required Paths**  
Minimum total weight of a subgraph where both `src1` and `src2` can reach `dest`.

```java
public long minimumWeight(int n, int[][] edges, int src1, int src2, int dest) {
    List<List<int[]>> fwd = new ArrayList<>(), rev = new ArrayList<>();
    for (int i = 0; i < n; i++) { fwd.add(new ArrayList<>()); rev.add(new ArrayList<>()); }
    for (int[] e : edges) { fwd.get(e[0]).add(new int[]{e[1], e[2]}); rev.get(e[1]).add(new int[]{e[0], e[2]}); }
    long[] a = dijkstra(fwd, src1), b = dijkstra(fwd, src2), c = dijkstra(rev, dest);
    long best = Long.MAX_VALUE;
    for (int meet = 0; meet < n; meet++)                      // paths merge at some node and share the rest
        if (a[meet] != Long.MAX_VALUE && b[meet] != Long.MAX_VALUE && c[meet] != Long.MAX_VALUE)
            best = Math.min(best, a[meet] + b[meet] + c[meet]);
    return best == Long.MAX_VALUE ? -1 : best;
}

private long[] dijkstra(List<List<int[]>> adj, int src) {
    long[] dist = new long[adj.size()];
    Arrays.fill(dist, Long.MAX_VALUE);
    dist[src] = 0;
    PriorityQueue<long[]> heap = new PriorityQueue<>(Comparator.comparingLong(x -> x[1]));
    heap.add(new long[]{src, 0});
    while (!heap.isEmpty()) {
        long[] top = heap.poll();
        int u = (int) top[0];
        if (top[1] > dist[u]) continue;
        for (int[] e : adj.get(u)) if (top[1] + e[1] < dist[e[0]]) { dist[e[0]] = top[1] + e[1]; heap.add(new long[]{e[0], dist[e[0]]}); }
    }
    return dist;
}
```

*Time O((V + E) log V), space O(V + E).* The optimal subgraph is two paths that merge at some node and continue together. Three Dijkstra runs (the third on reversed edges from `dest`) give all three pieces for every possible meeting node.

**705. Find the Safest Path in a Grid**  
Maximise the minimum Manhattan distance to any thief along a path from top-left to bottom-right.

```java
public int maximumSafenessFactor(List<List<Integer>> grid) {
    int n = grid.size();
    int[][] safe = new int[n][n];
    for (int[] row : safe) Arrays.fill(row, -1);
    Queue<int[]> q = new ArrayDeque<>();
    for (int r = 0; r < n; r++) for (int c = 0; c < n; c++) if (grid.get(r).get(c) == 1) { safe[r][c] = 0; q.add(new int[]{r, c}); }
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!q.isEmpty()) {                                     // multi-source BFS: distance to nearest thief
        int[] s = q.poll();
        for (int[] d : dirs) {
            int r = s[0] + d[0], c = s[1] + d[1];
            if (r >= 0 && c >= 0 && r < n && c < n && safe[r][c] == -1) { safe[r][c] = safe[s[0]][s[1]] + 1; q.add(new int[]{r, c}); }
        }
    }
    boolean[][] seen = new boolean[n][n];
    PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> b[2] - a[2]);    // max-heap on bottleneck
    heap.add(new int[]{0, 0, safe[0][0]});
    seen[0][0] = true;
    while (!heap.isEmpty()) {
        int[] s = heap.poll();
        if (s[0] == n - 1 && s[1] == n - 1) return s[2];
        for (int[] d : dirs) {
            int r = s[0] + d[0], c = s[1] + d[1];
            if (r < 0 || c < 0 || r >= n || c >= n || seen[r][c]) continue;
            seen[r][c] = true;
            heap.add(new int[]{r, c, Math.min(s[2], safe[r][c])});
        }
    }
    return 0;
}
```

*Time O(n² log n), space O(n²).* Multi-source BFS computes each cell's safeness; then a "maximise the minimum" Dijkstra finds the best path.

**706. Minimum Time to Visit a Cell In a Grid**  
You can enter a cell only at time ≥ its value, and must move every second. Earliest arrival at the bottom-right.

```java
public int minimumTime(int[][] grid) {
    if (grid[0][1] > 1 && grid[1][0] > 1) return -1;           // stuck at the start
    int m = grid.length, n = grid[0].length;
    int[][] best = new int[m][n];
    for (int[] row : best) Arrays.fill(row, Integer.MAX_VALUE);
    best[0][0] = 0;
    PriorityQueue<int[]> heap = new PriorityQueue<>(Comparator.comparingInt(a -> a[2]));
    heap.add(new int[]{0, 0, 0});
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!heap.isEmpty()) {
        int[] s = heap.poll();
        if (s[0] == m - 1 && s[1] == n - 1) return s[2];
        if (s[2] > best[s[0]][s[1]]) continue;
        for (int[] d : dirs) {
            int r = s[0] + d[0], c = s[1] + d[1];
            if (r < 0 || c < 0 || r >= m || c >= n) continue;
            int t = s[2] + 1;
            if (t < grid[r][c]) t = grid[r][c] + ((grid[r][c] - t) % 2);   // wait by stepping back and forth
            if (t < best[r][c]) { best[r][c] = t; heap.add(new int[]{r, c, t}); }
        }
    }
    return -1;
}
```

*Time O(m·n log(m·n)), space O(m·n).* Once you can move at all, you can "wait" by bouncing between two cells, which costs 2 seconds per round, hence the parity adjustment. Then it's Dijkstra on arrival time.

**707. Min Cost to Connect All Points**  
Minimum total Manhattan distance to connect all points.

```java
public int minCostConnectPoints(int[][] points) {
    int n = points.length, total = 0;
    int[] dist = new int[n];
    Arrays.fill(dist, Integer.MAX_VALUE);
    boolean[] inTree = new boolean[n];
    dist[0] = 0;
    for (int added = 0; added < n; added++) {
        int u = -1;
        for (int i = 0; i < n; i++) if (!inTree[i] && (u == -1 || dist[i] < dist[u])) u = i;   // closest outside point
        inTree[u] = true;
        total += dist[u];
        for (int v = 0; v < n; v++) {
            int d = Math.abs(points[u][0] - points[v][0]) + Math.abs(points[u][1] - points[v][1]);
            if (!inTree[v] && d < dist[v]) dist[v] = d;
        }
    }
    return total;
}
```

*Time O(n²), space O(n).* Prim's algorithm with an array instead of a heap. For a complete graph (E = n²), scanning the array is O(n) per step and beats a heap's O(E log n) = O(n² log n).

**708. Connecting Cities With Minimum Cost**  
Minimum cost to connect all n cities, or -1.

```java
public int minimumCost(int n, int[][] connections) {
    Arrays.sort(connections, Comparator.comparingInt(c -> c[2]));
    int[] parent = new int[n + 1];
    for (int i = 0; i <= n; i++) parent[i] = i;
    int cost = 0, used = 0;
    for (int[] c : connections) {
        int a = find(parent, c[0]), b = find(parent, c[1]);
        if (a == b) continue;                                  // would form a cycle
        parent[a] = b;
        cost += c[2];
        if (++used == n - 1) return cost;
    }
    return -1;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O(E log E), space O(V).* Kruskal's algorithm: take edges from cheapest, skipping any that would close a cycle. The cut property guarantees the cheapest edge across any cut is in some MST.

**709. Optimize Water Distribution in a Village**  
Each house can build a well (cost `wells[i]`) or pipe water from another house. Minimum total cost.

```java
public int minCostToSupplyWater(int n, int[] wells, int[][] pipes) {
    List<int[]> edges = new ArrayList<>(Arrays.asList(pipes));
    for (int i = 0; i < n; i++) edges.add(new int[]{0, i + 1, wells[i]});    // virtual node 0 = "the ground"
    edges.sort(Comparator.comparingInt(e -> e[2]));
    int[] parent = new int[n + 1];
    for (int i = 0; i <= n; i++) parent[i] = i;
    int cost = 0;
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (a != b) { parent[a] = b; cost += e[2]; }
    }
    return cost;
}

private int find(int[] p, int x) { while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; } return x; }
```

*Time O((n + p) log(n + p)), space O(n + p).* Modelling a well as an edge to a virtual water source turns the problem into a plain MST.

**710. Reconstruct Itinerary**  
Use every ticket once, starting at "JFK", lexicographically smallest itinerary.

```java
public List<String> findItinerary(List<List<String>> tickets) {
    Map<String, PriorityQueue<String>> flights = new HashMap<>();
    for (List<String> t : tickets) flights.computeIfAbsent(t.get(0), k -> new PriorityQueue<>()).add(t.get(1));
    LinkedList<String> route = new LinkedList<>();
    Deque<String> stack = new ArrayDeque<>(List.of("JFK"));
    while (!stack.isEmpty()) {
        PriorityQueue<String> out = flights.get(stack.peek());
        if (out != null && !out.isEmpty()) stack.push(out.poll());
        else route.addFirst(stack.pop());                       // dead end: it goes at the end of what's left
    }
    return route;
}
```

*Time O(E log E), space O(E).* Hierholzer's algorithm for an Eulerian path: walk greedily, and when stuck, append the airport to the front of the answer. Detours that get stuck are spliced in correctly because they're emitted before the earlier part of the walk.

**711. Cracking the Safe**  
Shortest string containing every n-digit password over digits 0..k−1.

```java
public String crackSafe(int n, int k) {
    if (n == 1) { StringBuilder sb = new StringBuilder(); for (int d = 0; d < k; d++) sb.append(d); return sb.toString(); }
    int mod = (int) Math.pow(k, n - 1);
    int[] nextDigit = new int[mod];                           // for each (n-1)-digit node, next edge to try
    StringBuilder sb = new StringBuilder();
    Deque<Integer> stack = new ArrayDeque<>(List.of(0)), edge = new ArrayDeque<>();
    while (!stack.isEmpty()) {
        int node = stack.peek();
        if (nextDigit[node] < k) {
            int d = nextDigit[node]++;
            stack.push((node * k + d) % mod);
            edge.push(d);
        } else {
            stack.pop();
            if (!edge.isEmpty()) sb.append(edge.pop());
        }
    }
    sb.append("0".repeat(n - 1));                             // the starting node's digits
    return sb.reverse().toString();
}
```

*Time O(kⁿ), space O(kⁿ).* De Bruijn sequence: nodes are (n−1)-digit strings and each password is an edge; an Eulerian circuit uses every edge once, giving length kⁿ + n − 1. Iterative Hierholzer avoids deep recursion.

**712. Critical Connections in a Network**  
All bridges: edges whose removal disconnects the graph.

```java
private int timer;

public List<List<Integer>> criticalConnections(int n, List<List<Integer>> connections) {
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (List<Integer> c : connections) { adj.get(c.get(0)).add(c.get(1)); adj.get(c.get(1)).add(c.get(0)); }
    int[] disc = new int[n], low = new int[n];
    Arrays.fill(disc, -1);
    List<List<Integer>> bridges = new ArrayList<>();
    timer = 0;
    tarjan(0, -1, adj, disc, low, bridges);
    return bridges;
}

private void tarjan(int u, int parent, List<List<Integer>> adj, int[] disc, int[] low, List<List<Integer>> bridges) {
    disc[u] = low[u] = timer++;
    for (int v : adj.get(u)) {
        if (v == parent) continue;
        if (disc[v] == -1) {
            tarjan(v, u, adj, disc, low, bridges);
            low[u] = Math.min(low[u], low[v]);
            if (low[v] > disc[u]) bridges.add(List.of(u, v));    // v's subtree can't reach u or above without this edge
        } else low[u] = Math.min(low[u], disc[v]);               // back edge
    }
}
```

*Time O(V + E), space O(V + E).* Tarjan's algorithm: `low[v]` is the earliest discovery time reachable from v's subtree with one back edge. If it's later than u's discovery time, the tree edge u–v is the only link. The recursion depth can reach V, so very large graphs need an iterative version or a bigger thread stack.

## Dynamic Programming: One-Dimensional

### How the Pattern Works

Dynamic programming solves a problem by combining answers to smaller versions of it, storing each sub-answer so it's computed once. It applies when the problem has **overlapping subproblems** (the same sub-question comes up again and again) and **optimal substructure** (the best answer is built from best sub-answers). The work is in defining the state:

1. **State:** what `dp[i]` means, in words. "The maximum loot from the first i houses." Getting this sentence right is most of the problem.
2. **Transition:** how `dp[i]` follows from smaller states. "Either rob house i and add `dp[i-2]`, or skip it and take `dp[i-1]`."
3. **Base cases** and **the answer's location** (`dp[n]`, or the max over all `dp[i]`).
4. **Order:** compute states so every dependency is ready (bottom-up), or recurse with a memo (top-down). Both have the same complexity.
5. **Space optimisation:** if `dp[i]` only looks back a fixed distance, keep a few variables instead of the array.

**Signals:** "number of ways", "minimum/maximum cost", "longest/shortest … such that", "can you reach / make", choices at each step whose effects add up, and a brute force that recomputes the same sub-question exponentially often.

**Why the complexity is what it is:** time = (number of states) × (work per transition). One index with O(1) work per state is O(n); a state that loops over all earlier states (LIS) is O(n²); knapsack has n × capacity states. Space is the number of states stored, which a rolling array often cuts by one dimension. Memoised recursion adds O(depth) stack.

```java
// Template: bottom-up, then the rolling-variable version
public int maxDeliveryValue(int[] stopValues) {      // can't serve two adjacent stops
    int prev2 = 0, prev1 = 0;                       // dp[i-2], dp[i-1]
    for (int v : stopValues) {
        int cur = Math.max(prev1, prev2 + v);       // skip this stop, or serve it
        prev2 = prev1;
        prev1 = cur;
    }
    return prev1;
}
```

### Problems

**713. Climbing Stairs**  
Ways to climb n stairs taking 1 or 2 steps at a time.

```java
public int climbStairs(int n) {
    int a = 1, b = 1;                                 // ways to reach step i-2 and i-1
    for (int i = 2; i <= n; i++) { int c = a + b; a = b; b = c; }
    return b;
}
```

*Time O(n), space O(1).* `ways(i) = ways(i-1) + ways(i-2)`, since the last move was either 1 or 2 steps. The plain recursion is O(2ⁿ) because it recomputes the same steps; storing two values removes that.

**714. Min Cost Climbing Stairs**  
Pay `cost[i]` to step off stair i (1 or 2 steps); start at stair 0 or 1. Minimum cost to reach the top.

```java
public int minCostClimbingStairs(int[] cost) {
    int a = 0, b = 0;                                 // min cost to stand on i-2 and i-1
    for (int i = 2; i <= cost.length; i++) { int c = Math.min(b + cost[i - 1], a + cost[i - 2]); a = b; b = c; }
    return b;
}
```

*Time O(n), space O(1).*

**715. Fibonacci Number**  
F(n).

```java
public int fib(int n) {
    int a = 0, b = 1;
    for (int i = 0; i < n; i++) { int c = a + b; a = b; b = c; }
    return a;
}
```

*Time O(n), space O(1).* Matrix exponentiation gives O(log n) for huge n.

**716. N-th Tribonacci Number**  
T(n) = T(n−1) + T(n−2) + T(n−3).

```java
public int tribonacci(int n) {
    int a = 0, b = 1, c = 1;
    if (n == 0) return 0;
    for (int i = 3; i <= n; i++) { int d = a + b + c; a = b; b = c; c = d; }
    return c;
}
```

*Time O(n), space O(1).*

**717. House Robber**  
Max sum of non-adjacent elements.

```java
public int rob(int[] nums) {
    int prev2 = 0, prev1 = 0;
    for (int x : nums) { int cur = Math.max(prev1, prev2 + x); prev2 = prev1; prev1 = cur; }
    return prev1;
}
```

*Time O(n), space O(1).* `dp[i] = max(dp[i-1], dp[i-2] + nums[i])`: skip the house, or rob it and give up its neighbour.

**718. House Robber II**  
Houses are in a circle.

```java
public int robCircle(int[] nums) {
    if (nums.length == 1) return nums[0];
    return Math.max(robRange(nums, 0, nums.length - 2), robRange(nums, 1, nums.length - 1));
}

private int robRange(int[] nums, int lo, int hi) {
    int prev2 = 0, prev1 = 0;
    for (int i = lo; i <= hi; i++) { int cur = Math.max(prev1, prev2 + nums[i]); prev2 = prev1; prev1 = cur; }
    return prev1;
}
```

*Time O(n), space O(1).* The first and last houses can't both be robbed, so solve the line without the last house and without the first, and take the better.

**719. Delete and Earn**  
Taking value x earns x and deletes all x−1 and x+1. Maximise earnings.

```java
public int deleteAndEarn(int[] nums) {
    int max = Arrays.stream(nums).max().getAsInt();
    int[] points = new int[max + 1];
    for (int x : nums) points[x] += x;                  // taking x once means taking every copy
    int prev2 = 0, prev1 = 0;
    for (int p : points) { int cur = Math.max(prev1, prev2 + p); prev2 = prev1; prev1 = cur; }
    return prev1;
}
```

*Time O(n + M), space O(M).* Bucketing by value turns it into House Robber over values: neighbouring values can't both be taken.

**720. Maximum Subarray**  
Largest sum of a contiguous subarray.

```java
public int maxSubArray(int[] nums) {
    int best = nums[0], cur = nums[0];
    for (int i = 1; i < nums.length; i++) {
        cur = Math.max(nums[i], cur + nums[i]);         // extend, or start fresh here
        best = Math.max(best, cur);
    }
    return best;
}
```

*Time O(n), space O(1).* Kadane's algorithm: the best subarray ending at i either extends the best one ending at i−1 or starts at i (when that one is negative).

**721. Maximum Product Subarray**  
Largest product of a contiguous subarray.

```java
public int maxProduct(int[] nums) {
    int max = nums[0], min = nums[0], best = nums[0];
    for (int i = 1; i < nums.length; i++) {
        int x = nums[i];
        if (x < 0) { int t = max; max = min; min = t; }   // a negative swaps the roles
        max = Math.max(x, max * x);
        min = Math.min(x, min * x);
        best = Math.max(best, max);
    }
    return best;
}
```

*Time O(n), space O(1).* A negative number turns the smallest product into the largest, so track both.

**722. Maximum Sum Circular Subarray**  
Max subarray sum in a circular array.

```java
public int maxSubarraySumCircular(int[] nums) {
    int total = 0, curMax = 0, bestMax = Integer.MIN_VALUE, curMin = 0, bestMin = Integer.MAX_VALUE;
    for (int x : nums) {
        curMax = Math.max(x, curMax + x); bestMax = Math.max(bestMax, curMax);
        curMin = Math.min(x, curMin + x); bestMin = Math.min(bestMin, curMin);
        total += x;
    }
    return bestMax < 0 ? bestMax : Math.max(bestMax, total - bestMin);   // all negative: can't take "everything minus all"
}
```

*Time O(n), space O(1).* A wrapping subarray is the whole array minus a middle subarray, so its best value is `total − minSubarray`.

**723. Decode Ways**  
Ways to decode digits where 'A' = 1 … 'Z' = 26.

```java
public int numDecodings(String s) {
    int prev2 = 1, prev1 = s.charAt(0) == '0' ? 0 : 1;   // ways for prefixes of length i-2 and i-1
    for (int i = 2; i <= s.length(); i++) {
        int cur = 0, one = s.charAt(i - 1) - '0', two = Integer.parseInt(s.substring(i - 2, i));
        if (one != 0) cur += prev1;
        if (two >= 10 && two <= 26) cur += prev2;
        prev2 = prev1;
        prev1 = cur;
    }
    return prev1;
}
```

*Time O(n), space O(1).* The last letter used one digit (if it isn't '0') or two (if they form 10–26).

**724. Word Break**  
Can `s` be split into dictionary words?

```java
public boolean wordBreak(String s, List<String> wordDict) {
    Set<String> dict = new HashSet<>(wordDict);
    int maxLen = 0;
    for (String w : wordDict) maxLen = Math.max(maxLen, w.length());
    boolean[] can = new boolean[s.length() + 1];
    can[0] = true;
    for (int i = 1; i <= s.length(); i++)
        for (int j = Math.max(0, i - maxLen); j < i && !can[i]; j++)
            can[i] = can[j] && dict.contains(s.substring(j, i));
    return can[s.length()];
}
```

*Time O(n·L·L), space O(n)* for longest word L. `can[i]` is true if some dictionary word ends at i and the prefix before it is breakable; limiting j to the last L positions skips impossible splits.

**725. Coin Change**  
Fewest coins to make `amount`.

```java
public int coinChange(int[] coins, int amount) {
    int[] dp = new int[amount + 1];
    Arrays.fill(dp, amount + 1);                      // "infinity" that can't overflow
    dp[0] = 0;
    for (int a = 1; a <= amount; a++)
        for (int c : coins) if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);
    return dp[amount] > amount ? -1 : dp[amount];
}
```

*Time O(amount·k), space O(amount)* for k coin types. Each amount tries every coin as the last one used. Greedy fails for coins like [1, 3, 4] and amount 6 (greedy 4+1+1, best 3+3).

**726. Coin Change II**  
Number of combinations that make `amount`.

```java
public int change(int amount, int[] coins) {
    int[] ways = new int[amount + 1];
    ways[0] = 1;
    for (int c : coins)                              // coins outer: each combination counted once
        for (int a = c; a <= amount; a++) ways[a] += ways[a - c];
    return ways[amount];
}
```

*Time O(amount·k), space O(amount).* Unbounded knapsack. Putting coins in the outer loop fixes the order in which coins are used, so {1, 2} and {2, 1} aren't counted twice; swapping the loops counts permutations instead (Combination Sum IV).

**727. Combination Sum IV**  
Number of ordered sequences of `nums` summing to `target`.

```java
public int combinationSum4(int[] nums, int target) {
    int[] ways = new int[target + 1];
    ways[0] = 1;
    for (int t = 1; t <= target; t++)                // target outer: order matters
        for (int x : nums) if (x <= t) ways[t] += ways[t - x];
    return ways[target];
}
```

*Time O(target·n), space O(target).* The last number in the sequence can be any element, hence the loop order.

**728. Perfect Squares**  
Fewest perfect squares summing to n.

```java
public int numSquares(int n) {
    int[] dp = new int[n + 1];
    Arrays.fill(dp, Integer.MAX_VALUE);
    dp[0] = 0;
    for (int i = 1; i <= n; i++)
        for (int s = 1; s * s <= i; s++) dp[i] = Math.min(dp[i], dp[i - s * s] + 1);
    return dp[n];
}
```

*Time O(n√n), space O(n).* Coin change with the squares as coins. (Lagrange's four-square theorem says the answer is never more than 4, which gives an O(√n) math solution.)

**729. Longest Increasing Subsequence**  
Length of the longest strictly increasing subsequence.

```java
public int lengthOfLIS(int[] nums) {
    int[] tails = new int[nums.length];               // tails[k] = smallest tail of an increasing run of length k+1
    int len = 0;
    for (int x : nums) {
        int lo = 0, hi = len;
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (tails[mid] < x) lo = mid + 1; else hi = mid; }
        tails[lo] = x;
        if (lo == len) len++;
    }
    return len;
}
```

*Time O(n log n), space O(n).* Patience sorting: keep, for each length, the smallest possible tail. `tails` is always sorted, so each element finds its place by binary search. The textbook DP (`dp[i] = 1 + max dp[j]` over smaller earlier `j`) is O(n²).

**730. Number of Longest Increasing Subsequence**  
How many LIS are there?

```java
public int findNumberOfLIS(int[] nums) {
    int n = nums.length, bestLen = 0, total = 0;
    int[] len = new int[n], count = new int[n];
    for (int i = 0; i < n; i++) {
        len[i] = count[i] = 1;
        for (int j = 0; j < i; j++) {
            if (nums[j] >= nums[i]) continue;
            if (len[j] + 1 > len[i]) { len[i] = len[j] + 1; count[i] = count[j]; }
            else if (len[j] + 1 == len[i]) count[i] += count[j];
        }
        if (len[i] > bestLen) { bestLen = len[i]; total = count[i]; }
        else if (len[i] == bestLen) total += count[i];
    }
    return total;
}
```

*Time O(n²), space O(n).* Alongside the length of the best run ending at i, count how many runs achieve it.

**731. Russian Doll Envelopes**  
Max envelopes nested inside each other (both dimensions strictly larger).

```java
public int maxEnvelopes(int[][] envelopes) {
    Arrays.sort(envelopes, (a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(b[1], a[1]));
    int[] tails = new int[envelopes.length];
    int len = 0;
    for (int[] e : envelopes) {
        int lo = 0, hi = len;
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (tails[mid] < e[1]) lo = mid + 1; else hi = mid; }
        tails[lo] = e[1];
        if (lo == len) len++;
    }
    return len;
}
```

*Time O(n log n), space O(n).* Sort by width, and by height **descending** for equal widths so two envelopes of the same width can't both be picked; then it's LIS on heights.

**732. Largest Divisible Subset**  
Largest subset where every pair divides one way or the other.

```java
public List<Integer> largestDivisibleSubset(int[] nums) {
    Arrays.sort(nums);
    int n = nums.length, bestEnd = 0;
    int[] len = new int[n], prev = new int[n];
    for (int i = 0; i < n; i++) {
        len[i] = 1;
        prev[i] = -1;
        for (int j = 0; j < i; j++)
            if (nums[i] % nums[j] == 0 && len[j] + 1 > len[i]) { len[i] = len[j] + 1; prev[i] = j; }
        if (len[i] > len[bestEnd]) bestEnd = i;
    }
    LinkedList<Integer> res = new LinkedList<>();
    for (int i = bestEnd; i >= 0; i = prev[i]) res.addFirst(nums[i]);
    return res;
}
```

*Time O(n²), space O(n).* After sorting, divisibility is transitive along a chain, so it's LIS with "divides" instead of "less than"; `prev` pointers rebuild the subset.

**733. Longest String Chain**  
Longest chain where each word is the previous plus one inserted letter.

```java
public int longestStrChain(String[] words) {
    Arrays.sort(words, Comparator.comparingInt(String::length));
    Map<String, Integer> chain = new HashMap<>();
    int best = 0;
    for (String w : words) {
        int len = 1;
        for (int i = 0; i < w.length(); i++) {
            String shorter = w.substring(0, i) + w.substring(i + 1);   // remove one letter
            len = Math.max(len, chain.getOrDefault(shorter, 0) + 1);
        }
        chain.put(w, len);
        best = Math.max(best, len);
    }
    return best;
}
```

*Time O(n log n + n·L²), space O(n·L).* Processing short words first, each word looks up its L possible predecessors.

**734. Jump Game**  
Can you reach the last index (each value is the max jump length)?

```java
public boolean canJump(int[] nums) {
    int reach = 0;
    for (int i = 0; i < nums.length && i <= reach; i++) reach = Math.max(reach, i + nums[i]);
    return reach >= nums.length - 1;
}
```

*Time O(n), space O(1).* The DP "can I reach i" collapses into one number: the furthest index reachable so far.

**735. Partition Equal Subset Sum**  
Can the array be split into two subsets with equal sums?

```java
public boolean canPartition(int[] nums) {
    int sum = Arrays.stream(nums).sum();
    if (sum % 2 == 1) return false;
    boolean[] can = new boolean[sum / 2 + 1];
    can[0] = true;
    for (int x : nums)
        for (int s = sum / 2; s >= x; s--) can[s] |= can[s - x];   // backwards: each number used once
    return can[sum / 2];
}
```

*Time O(n·S), space O(S)* for S = sum/2. 0/1 knapsack: is some subset summing to S? Iterating the capacity downwards ensures `can[s - x]` still reflects the state before x was considered. (A `BitSet` shifted by x does the same, 64 sums at a time.)

**736. Target Sum**  
Assign + or − to each number to reach `target`; count ways.

```java
public int findTargetSumWays(int[] nums, int target) {
    int sum = Arrays.stream(nums).sum();
    if (Math.abs(target) > sum || (sum + target) % 2 != 0) return 0;
    int positive = (sum + target) / 2;                // P - N = target, P + N = sum
    int[] ways = new int[positive + 1];
    ways[0] = 1;
    for (int x : nums)
        for (int s = positive; s >= x; s--) ways[s] += ways[s - x];
    return ways[positive];
}
```

*Time O(n·P), space O(P).* Algebra turns it into "count subsets summing to (sum + target) / 2", a 0/1 knapsack count.

**737. Last Stone Weight II**  
Smash stones pairwise (difference remains); smallest possible final weight.

```java
public int lastStoneWeightII(int[] stones) {
    int sum = Arrays.stream(stones).sum(), half = sum / 2;
    boolean[] can = new boolean[half + 1];
    can[0] = true;
    for (int s : stones)
        for (int w = half; w >= s; w--) can[w] |= can[w - s];
    for (int w = half; ; w--) if (can[w]) return sum - 2 * w;
}
```

*Time O(n·S), space O(S).* Any sequence of smashes amounts to splitting stones into two groups and subtracting; the best split is the subset sum closest to half.

**738. Ones and Zeroes**  
Largest subset of binary strings with at most `m` zeros and `n` ones.

```java
public int findMaxForm(String[] strs, int m, int n) {
    int[][] dp = new int[m + 1][n + 1];
    for (String s : strs) {
        int zeros = (int) s.chars().filter(c -> c == '0').count(), ones = s.length() - zeros;
        for (int z = m; z >= zeros; z--)
            for (int o = n; o >= ones; o--) dp[z][o] = Math.max(dp[z][o], dp[z - zeros][o - ones] + 1);
    }
    return dp[m][n];
}
```

*Time O(k·m·n + total length), space O(m·n).* 0/1 knapsack with two capacities, both iterated downwards.

**739. Profitable Schemes**  
Count schemes using at most `n` members with profit at least `minProfit`.

```java
public int profitableSchemes(int n, int minProfit, int[] group, int[] profit) {
    final int MOD = 1_000_000_007;
    int[][] dp = new int[n + 1][minProfit + 1];      // dp[members][profit capped at minProfit]
    dp[0][0] = 1;
    for (int k = 0; k < group.length; k++)
        for (int m = n; m >= group[k]; m--)
            for (int p = minProfit; p >= 0; p--) {
                int from = Math.max(0, p - profit[k]);
                dp[m][p] = (dp[m][p] + dp[m - group[k]][from]) % MOD;
            }
    int total = 0;
    for (int m = 0; m <= n; m++) total = (total + dp[m][minProfit]) % MOD;
    return total;
}
```

*Time O(k·n·P), space O(n·P).* Profit beyond `minProfit` doesn't matter, so it's capped, which keeps the table small.

**740. Integer Break**  
Split n into at least two positive integers maximising their product.

```java
public int integerBreak(int n) {
    int[] dp = new int[n + 1];
    dp[1] = 1;
    for (int i = 2; i <= n; i++)
        for (int j = 1; j < i; j++) dp[i] = Math.max(dp[i], Math.max(j, dp[j]) * (i - j));   // keep j whole or split it
    return dp[n];
}
```

*Time O(n²), space O(n).* The math shortcut is to use as many 3s as possible, giving O(log n).

**741. Unique Binary Search Trees**  
Number of structurally unique BSTs with n nodes.

```java
public int numTrees(int n) {
    int[] dp = new int[n + 1];
    dp[0] = 1;
    for (int nodes = 1; nodes <= n; nodes++)
        for (int root = 1; root <= nodes; root++) dp[nodes] += dp[root - 1] * dp[nodes - root];
    return dp[n];
}
```

*Time O(n²), space O(n).* Choosing a root splits the rest into independent left and right subtrees; these are the Catalan numbers.

**742. Arithmetic Slices**  
Count arithmetic subarrays of length ≥ 3.

```java
public int numberOfArithmeticSlices(int[] nums) {
    int total = 0, run = 0;
    for (int i = 2; i < nums.length; i++) {
        run = nums[i] - nums[i - 1] == nums[i - 1] - nums[i - 2] ? run + 1 : 0;   // slices ending at i
        total += run;
    }
    return total;
}
```

*Time O(n), space O(1).* If the run continues, every slice ending at i−1 extends, plus one new length-3 slice.

**743. Longest Arithmetic Subsequence**  
Length of the longest arithmetic subsequence.

```java
public int longestArithSeqLength(int[] nums) {
    int n = nums.length, best = 2;
    int[][] dp = new int[n][1001];                    // dp[i][diff + 500]: length ending at i with this difference
    for (int i = 1; i < n; i++)
        for (int j = 0; j < i; j++) {
            int d = nums[i] - nums[j] + 500;
            dp[i][d] = Math.max(dp[i][d], (dp[j][d] == 0 ? 1 : dp[j][d]) + 1);
            best = Math.max(best, dp[i][d]);
        }
    return best;
}
```

*Time O(n²), space O(n·D)* for the difference range D (values are 0..500 here). Each pair (j, i) extends the sequence with that difference ending at j.

**744. Longest Arithmetic Subsequence of Given Difference**  
Longest subsequence with constant difference `difference`.

```java
public int longestSubsequence(int[] arr, int difference) {
    Map<Integer, Integer> endingAt = new HashMap<>();
    int best = 0;
    for (int x : arr) {
        int len = endingAt.getOrDefault(x - difference, 0) + 1;
        endingAt.put(x, len);
        best = Math.max(best, len);
    }
    return best;
}
```

*Time O(n), space O(n).* With the difference fixed, the predecessor of x must be exactly `x − difference`, so a map lookup replaces the inner loop.

**745. Wiggle Subsequence**  
Longest subsequence whose differences strictly alternate in sign.

```java
public int wiggleMaxLength(int[] nums) {
    int up = 1, down = 1;                              // longest ending with a rise / a fall
    for (int i = 1; i < nums.length; i++) {
        if (nums[i] > nums[i - 1]) up = down + 1;
        else if (nums[i] < nums[i - 1]) down = up + 1;
    }
    return Math.max(up, down);
}
```

*Time O(n), space O(1).* Two states: the last difference was positive or negative.

**746. Domino and Tromino Tiling**  
Ways to tile a 2×n board with dominoes and L-trominoes (mod 1e9+7).

```java
public int numTilings(int n) {
    final long MOD = 1_000_000_007;
    if (n <= 2) return n;
    long[] dp = new long[n + 1];
    dp[0] = 1; dp[1] = 1; dp[2] = 2;
    for (int i = 3; i <= n; i++) dp[i] = (2 * dp[i - 1] + dp[i - 3]) % MOD;
    return (int) dp[n];
}
```

*Time O(n), space O(n).* Writing the full and half-filled states and simplifying the recurrences gives `dp[n] = 2·dp[n−1] + dp[n−3]`.

**747. Knight Dialer**  
Distinct n-digit numbers a chess knight can dial on a phone keypad (mod 1e9+7).

```java
public int knightDialer(int n) {
    final int MOD = 1_000_000_007;
    int[][] jumps = {{4, 6}, {6, 8}, {7, 9}, {4, 8}, {0, 3, 9}, {}, {0, 1, 7}, {2, 6}, {1, 3}, {2, 4}};
    long[] ways = new long[10];
    Arrays.fill(ways, 1);
    for (int step = 1; step < n; step++) {
        long[] next = new long[10];
        for (int d = 0; d < 10; d++) for (int to : jumps[d]) next[to] = (next[to] + ways[d]) % MOD;
        ways = next;
    }
    long total = 0;
    for (long w : ways) total = (total + w) % MOD;
    return (int) total;
}
```

*Time O(n), space O(1).* State: the digit you're on. Ten states with at most three moves each.

**748. Count Vowels Permutation**  
Strings of length n following vowel-successor rules (mod 1e9+7).

```java
public int countVowelPermutation(int n) {
    final long MOD = 1_000_000_007;
    long a = 1, e = 1, i = 1, o = 1, u = 1;
    for (int k = 1; k < n; k++) {
        long na = (e + i + u) % MOD;                    // which vowels may precede 'a'
        long ne = (a + i) % MOD;
        long ni = (e + o) % MOD;
        long no = i;
        long nu = (i + o) % MOD;
        a = na; e = ne; i = ni; o = no; u = nu;
    }
    return (int) ((a + e + i + o + u) % MOD);
}
```

*Time O(n), space O(1).* The rules ('a' may only be followed by 'e', etc.) are inverted into "who can come before each vowel".

**749. Solving Questions With Brainpower**  
Solving question i earns points but skips the next `brainpower[i]` questions. Maximise points.

```java
public long mostPoints(int[][] questions) {
    int n = questions.length;
    long[] dp = new long[n + 1];                      // dp[i]: best from question i onward
    for (int i = n - 1; i >= 0; i--) {
        int next = Math.min(n, i + questions[i][1] + 1);
        dp[i] = Math.max(dp[i + 1], questions[i][0] + dp[next]);
    }
    return dp[0];
}
```

*Time O(n), space O(n).* Filling from the right makes "skip ahead" a simple index.

**750. Minimum Cost For Tickets**  
1-, 7- and 30-day passes; minimum cost to travel on all the given days.

```java
public int mincostTickets(int[] days, int[] costs) {
    int last = days[days.length - 1];
    boolean[] travel = new boolean[last + 1];
    for (int d : days) travel[d] = true;
    int[] dp = new int[last + 1];
    for (int d = 1; d <= last; d++) {
        if (!travel[d]) { dp[d] = dp[d - 1]; continue; }
        dp[d] = Math.min(dp[d - 1] + costs[0], Math.min(dp[Math.max(0, d - 7)] + costs[1], dp[Math.max(0, d - 30)] + costs[2]));
    }
    return dp[last];
}
```

*Time O(D), space O(D)* for the last travel day D ≤ 365. A pass bought to cover day d started 1, 7 or 30 days back.

**751. Number of Dice Rolls With Target Sum**  
Ways to roll n dice with k faces summing to `target` (mod 1e9+7).

```java
public int numRollsToTarget(int n, int k, int target) {
    final int MOD = 1_000_000_007;
    int[] ways = new int[target + 1];
    ways[0] = 1;
    for (int dice = 1; dice <= n; dice++) {
        int[] next = new int[target + 1];
        for (int s = 1; s <= target; s++)
            for (int f = 1; f <= k && f <= s; f++) next[s] = (next[s] + ways[s - f]) % MOD;
        ways = next;
    }
    return ways[target];
}
```

*Time O(n·target·k), space O(target).* A sliding-window sum over `ways` brings it to O(n·target).

**752. Count Ways To Build Good Strings**  
Append `zero` zeros or `one` ones repeatedly; count strings with length in `[low, high]`.

```java
public int countGoodStrings(int low, int high, int zero, int one) {
    final int MOD = 1_000_000_007;
    int[] dp = new int[high + 1];
    dp[0] = 1;
    int total = 0;
    for (int len = 1; len <= high; len++) {
        if (len >= zero) dp[len] = (dp[len] + dp[len - zero]) % MOD;
        if (len >= one) dp[len] = (dp[len] + dp[len - one]) % MOD;
        if (len >= low) total = (total + dp[len]) % MOD;
    }
    return total;
}
```

*Time O(high), space O(high).* Climbing Stairs with step sizes `zero` and `one`.

**753. Paint House**  
Paint houses red/blue/green with costs; neighbours differ. Minimum cost.

```java
public int minCostPaint(int[][] costs) {
    int r = 0, g = 0, b = 0;
    for (int[] c : costs) {
        int nr = c[0] + Math.min(g, b), ng = c[1] + Math.min(r, b), nb = c[2] + Math.min(r, g);
        r = nr; g = ng; b = nb;
    }
    return Math.min(r, Math.min(g, b));
}
```

*Time O(n), space O(1).*

**754. Paint House II**  
k colours instead of 3.

```java
public int minCostII(int[][] costs) {
    int min1 = 0, min2 = 0, minColor = -1;            // best and second best totals so far, colour of the best
    for (int[] c : costs) {
        int n1 = Integer.MAX_VALUE, n2 = Integer.MAX_VALUE, nColor = -1;
        for (int col = 0; col < c.length; col++) {
            int cost = c[col] + (col == minColor ? min2 : min1);
            if (cost < n1) { n2 = n1; n1 = cost; nColor = col; }
            else if (cost < n2) n2 = cost;
        }
        min1 = n1; min2 = n2; minColor = nColor;
    }
    return min1;
}
```

*Time O(n·k), space O(1).* Each colour needs "the best previous total with a different colour", which is the overall best unless that best used the same colour, in which case it's the second best. Tracking two minima avoids an O(k²) inner loop.

**755. Paint Fence**  
n posts, k colours, no three consecutive posts the same colour. Count ways.

```java
public int numWays(int n, int k) {
    if (n == 1) return k;
    int same = k, diff = k * (k - 1);                  // last two posts equal / different
    for (int i = 3; i <= n; i++) {
        int newSame = diff;                            // repeat the last colour only after a change
        int newDiff = (same + diff) * (k - 1);
        same = newSame;
        diff = newDiff;
    }
    return same + diff;
}
```

*Time O(n), space O(1).*

**756. Maximum Alternating Subsequence Sum**  
Max of `a0 − a1 + a2 − …` over subsequences.

```java
public long maxAlternatingSum(int[] nums) {
    long even = 0, odd = 0;                            // best sum with an even / odd number of elements taken
    for (int x : nums) {
        long newEven = Math.max(even, odd - x);
        long newOdd = Math.max(odd, even + x);
        even = newEven;
        odd = newOdd;
    }
    return odd;
}
```

*Time O(n), space O(1).* The next element is added or subtracted depending on the parity of the count taken so far.

**757. Filling Bookcase Shelves**  
Place books in order on shelves of width `shelfWidth`; minimise total height.

```java
public int minHeightShelves(int[][] books, int shelfWidth) {
    int n = books.length;
    int[] dp = new int[n + 1];                         // dp[i]: min height for the first i books
    for (int i = 1; i <= n; i++) {
        int width = 0, height = 0;
        dp[i] = Integer.MAX_VALUE;
        for (int j = i; j >= 1; j--) {                 // books j..i on the last shelf
            width += books[j - 1][0];
            if (width > shelfWidth) break;
            height = Math.max(height, books[j - 1][1]);
            dp[i] = Math.min(dp[i], dp[j - 1] + height);
        }
    }
    return dp[n];
}
```

*Time O(n²), space O(n).* The last shelf holds some suffix of the books placed so far.

**758. Partition Array for Maximum Sum**  
Partition into subarrays of length ≤ k; each becomes its max. Maximise the sum.

```java
public int maxSumAfterPartitioning(int[] arr, int k) {
    int n = arr.length;
    int[] dp = new int[n + 1];
    for (int i = 1; i <= n; i++) {
        int max = 0;
        for (int len = 1; len <= k && len <= i; len++) {
            max = Math.max(max, arr[i - len]);
            dp[i] = Math.max(dp[i], dp[i - len] + max * len);
        }
    }
    return dp[n];
}
```

*Time O(n·k), space O(n).*

**759. Minimum Number of Removals to Make Mountain Array**  
Fewest removals so the array strictly rises then strictly falls.

```java
public int minimumMountainRemovals(int[] nums) {
    int n = nums.length;
    int[] inc = new int[n], dec = new int[n];
    for (int i = 0; i < n; i++) {
        inc[i] = 1;
        for (int j = 0; j < i; j++) if (nums[j] < nums[i]) inc[i] = Math.max(inc[i], inc[j] + 1);
    }
    for (int i = n - 1; i >= 0; i--) {
        dec[i] = 1;
        for (int j = n - 1; j > i; j--) if (nums[j] < nums[i]) dec[i] = Math.max(dec[i], dec[j] + 1);
    }
    int best = 0;
    for (int i = 1; i < n - 1; i++) if (inc[i] > 1 && dec[i] > 1) best = Math.max(best, inc[i] + dec[i] - 1);
    return n - best;
}
```

*Time O(n²), space O(n).* For each peak, the longest increasing run ending there plus the longest decreasing run starting there. (The O(n log n) LIS speeds both passes up.)

**760. Maximum Subarray Sum with One Deletion**  
Max subarray sum when you may delete at most one element (result non-empty).

```java
public int maximumSum(int[] arr) {
    int keep = arr[0], deleted = 0, best = arr[0];   // best ending here with no deletion / with one deletion
    for (int i = 1; i < arr.length; i++) {
        deleted = Math.max(keep, deleted + arr[i]);   // delete arr[i], or extend a run that already deleted
        keep = Math.max(keep + arr[i], arr[i]);
        best = Math.max(best, Math.max(keep, deleted));
    }
    return best;
}
```

*Time O(n), space O(1).* Kadane with an extra state for "one deletion used". The deletion state is updated first so it reads the previous `keep`.

**761. Best Sightseeing Pair**  
Maximise `values[i] + values[j] + i − j` for `i < j`.

```java
public int maxScoreSightseeingPair(int[] values) {
    int bestLeft = values[0], best = 0;                // best values[i] + i so far
    for (int j = 1; j < values.length; j++) {
        best = Math.max(best, bestLeft + values[j] - j);
        bestLeft = Math.max(bestLeft, values[j] + j);
    }
    return best;
}
```

*Time O(n), space O(1).* Splitting the score into `(values[i] + i) + (values[j] − j)` means only the best left part so far matters.

**762. 2 Keys Keyboard**  
Starting with one 'A', using Copy All and Paste, minimum operations to get n 'A's.

```java
public int minSteps(int n) {
    int steps = 0;
    for (int f = 2; f <= n; f++)
        while (n % f == 0) { steps += f; n /= f; }    // copy once, paste f-1 times
    return steps;
}
```

*Time O(√n) to O(n), space O(1).* The DP `dp[i] = min over divisors d of dp[d] + i/d` simplifies to the sum of prime factors, since multiplying by a composite factor is never better than by its primes.

**763. Stone Game**  
Alice and Bob take from either end of an even-length row of piles; does Alice win with optimal play?

```java
public boolean stoneGame(int[] piles) {
    int n = piles.length;
    int[] dp = new int[n];                             // dp[i] for the current length: best (me - opponent) on piles[i..j]
    for (int i = 0; i < n; i++) dp[i] = piles[i];
    for (int len = 2; len <= n; len++)
        for (int i = 0; i + len - 1 < n; i++) {
            int j = i + len - 1;
            dp[i] = Math.max(piles[i] - dp[i + 1], piles[j] - dp[i]);
        }
    return dp[0] > 0;
}
```

*Time O(n²), space O(n).* Minimax as "my score minus the opponent's": taking an end leaves the opponent the same game on the rest, whose value is subtracted. (With an even number of piles and an odd total, Alice always wins, so `return true` is also correct.)

**764. Stone Game II**  
Take all piles from the first X, where `1 ≤ X ≤ 2M`; M becomes max(M, X). Max Alice can get.

```java
public int stoneGameII(int[] piles) {
    int n = piles.length;
    int[] suffix = new int[n + 1];
    for (int i = n - 1; i >= 0; i--) suffix[i] = suffix[i + 1] + piles[i];
    int[][] dp = new int[n + 1][n + 1];                // dp[i][m]: best for the player to move from i with M = m
    for (int i = n - 1; i >= 0; i--)
        for (int m = 1; m <= n; m++) {
            if (i + 2 * m >= n) { dp[i][m] = suffix[i]; continue; }       // take everything
            for (int x = 1; x <= 2 * m; x++) dp[i][m] = Math.max(dp[i][m], suffix[i] - dp[i + x][Math.max(m, x)]);
        }
    return dp[0][1];
}
```

*Time O(n³), space O(n²).* Whatever the opponent gets from the rest, you get the remaining stones (`suffix − opponent's best`).

**765. Stone Game III**  
Take 1, 2 or 3 stones from the front each turn; who wins?

```java
public String stoneGameIII(int[] stoneValue) {
    int n = stoneValue.length;
    int[] dp = new int[n + 3];                         // dp[i]: best (me - opponent) from i
    for (int i = n - 1; i >= 0; i--) {
        dp[i] = Integer.MIN_VALUE;
        for (int take = 1, sum = 0; take <= 3 && i + take <= n; take++) {
            sum += stoneValue[i + take - 1];
            dp[i] = Math.max(dp[i], sum - dp[i + take]);
        }
    }
    return dp[0] > 0 ? "Alice" : dp[0] < 0 ? "Bob" : "Tie";
}
```

*Time O(n), space O(n).*

**766. Predict the Winner**  
Can player 1 score at least as much as player 2 when both take from either end?

```java
public boolean predictTheWinner(int[] nums) {
    int n = nums.length;
    int[] dp = nums.clone();
    for (int len = 2; len <= n; len++)
        for (int i = 0; i + len - 1 < n; i++) dp[i] = Math.max(nums[i] - dp[i + 1], nums[i + len - 1] - dp[i]);
    return dp[0] >= 0;
}
```

*Time O(n²), space O(n).* Same recurrence as Stone Game, without the guarantee that player 1 wins.

**767. Number of Ways to Stay in the Same Place After Some Steps**  
Move left, right or stay for `steps` steps in an array; ways to end at index 0.

```java
public int numWaysStay(int steps, int arrLen) {
    final int MOD = 1_000_000_007;
    int width = Math.min(arrLen, steps / 2 + 1);       // can't go further and still come back
    int[] ways = new int[width];
    ways[0] = 1;
    for (int s = 0; s < steps; s++) {
        int[] next = new int[width];
        for (int i = 0; i < width; i++) {
            long w = ways[i];
            if (i > 0) w += ways[i - 1];
            if (i + 1 < width) w += ways[i + 1];
            next[i] = (int) (w % MOD);
        }
        ways = next;
    }
    return ways[0];
}
```

*Time O(steps·min(arrLen, steps)), space O(min(arrLen, steps)).* Positions beyond steps/2 can't return to 0 in time, which caps the width.

**768. Extra Characters in a String**  
Split `s` into dictionary words, minimising leftover characters.

```java
public int minExtraChar(String s, String[] dictionary) {
    Set<String> dict = new HashSet<>(Arrays.asList(dictionary));
    int n = s.length();
    int[] dp = new int[n + 1];                         // dp[i]: min extras for the first i characters
    for (int i = 1; i <= n; i++) {
        dp[i] = dp[i - 1] + 1;                         // s[i-1] is extra
        for (int j = 0; j < i; j++) if (dict.contains(s.substring(j, i))) dp[i] = Math.min(dp[i], dp[j]);
    }
    return dp[n];
}
```

*Time O(n³), space O(n).* O(n²) (j, i) pairs, each building a substring in O(n). A trie walked from each start lowers it to O(n²).

**769. Maximum Profit in Job Scheduling**  
Non-overlapping jobs `[start, end, profit]`; maximise profit.

```java
public int jobScheduling(int[] startTime, int[] endTime, int[] profit) {
    int n = startTime.length;
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, Comparator.comparingInt(i -> endTime[i]));
    int[] ends = new int[n], dp = new int[n + 1];       // dp[k]: best using the first k jobs by end time
    for (int k = 0; k < n; k++) ends[k] = endTime[order[k]];
    for (int k = 1; k <= n; k++) {
        int job = order[k - 1], lo = 0, hi = k - 1;   // count jobs (among the first k-1) ending by this start
        while (lo < hi) { int mid = (lo + hi) >>> 1; if (ends[mid] <= startTime[job]) lo = mid + 1; else hi = mid; }
        dp[k] = Math.max(dp[k - 1], dp[lo] + profit[job]);
    }
    return dp[n];
}
```

*Time O(n log n), space O(n).* Weighted interval scheduling: sort by end time; for each job, either skip it or take it plus the best set of jobs that end before it starts, found by binary search.

**770. Minimum Swaps To Make Sequences Increasing**  
Swap `a[i]` and `b[i]` at chosen indices so both arrays strictly increase; minimum swaps.

```java
public int minSwap(int[] a, int[] b) {
    int keep = 0, swap = 1;                            // min swaps with index i-1 not swapped / swapped
    for (int i = 1; i < a.length; i++) {
        int nk = Integer.MAX_VALUE, ns = Integer.MAX_VALUE;
        if (a[i] > a[i - 1] && b[i] > b[i - 1]) { nk = Math.min(nk, keep); ns = Math.min(ns, swap + 1); }
        if (a[i] > b[i - 1] && b[i] > a[i - 1]) { nk = Math.min(nk, swap); ns = Math.min(ns, keep + 1); }
        keep = nk;
        swap = ns;
    }
    return Math.min(keep, swap);
}
```

*Time O(n), space O(1).* Two states per index (swapped or not); each transition checks whether the pair stays increasing.

**771. Greatest Sum Divisible by Three**  
Max sum of a subset that is divisible by 3.

```java
public int maxSumDivThree(int[] nums) {
    int[] best = {0, Integer.MIN_VALUE, Integer.MIN_VALUE};   // best sum with each remainder
    for (int x : nums) {
        int[] next = best.clone();
        for (int r = 0; r < 3; r++)
            if (best[r] != Integer.MIN_VALUE) next[(r + x) % 3] = Math.max(next[(r + x) % 3], best[r] + x);
        best = next;
    }
    return best[0];
}
```

*Time O(n), space O(1).* Only the remainder of the sum matters for the future, so three states suffice.

**772. Student Attendance Record II**  
Count attendance strings of length n with fewer than 2 'A's and no 3 consecutive 'L's (mod 1e9+7).

```java
public int checkRecord(int n) {
    final long MOD = 1_000_000_007;
    long[][] dp = new long[2][3];                      // [absences used][trailing lates]
    dp[0][0] = 1;
    for (int day = 0; day < n; day++) {
        long[][] next = new long[2][3];
        for (int a = 0; a < 2; a++)
            for (int l = 0; l < 3; l++) {
                long w = dp[a][l];
                if (w == 0) continue;
                next[a][0] = (next[a][0] + w) % MOD;                          // P
                if (a == 0) next[1][0] = (next[1][0] + w) % MOD;              // A
                if (l < 2) next[a][l + 1] = (next[a][l + 1] + w) % MOD;       // L
            }
        dp = next;
    }
    long total = 0;
    for (long[] row : dp) for (long w : row) total = (total + w) % MOD;
    return (int) total;
}
```

*Time O(n), space O(1).* Six states: absences so far (0 or 1) × current run of lates (0–2).

**773. Frog Jump**  
Stones at given positions; a jump of k is followed by k−1, k or k+1. Can the frog reach the last stone?

```java
public boolean canCross(int[] stones) {
    Map<Integer, Set<Integer>> jumps = new HashMap<>();   // stone -> jump sizes that can land on it
    for (int s : stones) jumps.put(s, new HashSet<>());
    jumps.get(stones[0]).add(0);
    for (int s : stones)
        for (int k : jumps.get(s))
            for (int next = k - 1; next <= k + 1; next++) {
                if (next <= 0) continue;
                Set<Integer> target = jumps.get(s + next);
                if (target != null) target.add(next);
            }
    return !jumps.get(stones[stones.length - 1]).isEmpty();
}
```

*Time O(n²), space O(n²).* A stone can be reached with at most O(n) different jump sizes, and each spawns three candidates.

**774. Video Stitching**  
Minimum clips to cover `[0, time]`.

```java
public int videoStitching(int[][] clips, int time) {
    int[] furthest = new int[time + 1];               // furthest end of a clip starting at each second
    for (int[] c : clips) if (c[0] <= time) furthest[c[0]] = Math.max(furthest[c[0]], c[1]);
    int count = 0, curEnd = 0, nextEnd = 0;
    for (int t = 0; t < time; t++) {
        nextEnd = Math.max(nextEnd, furthest[t]);
        if (t == curEnd) {                             // must start another clip here
            if (nextEnd <= t) return -1;
            count++;
            curEnd = nextEnd;
        }
    }
    return count;
}
```

*Time O(n + T), space O(T).* The DP "min clips to cover [0, t]" reduces to the greedy range expansion used in Jump Game II.

## Dynamic Programming: Grids, Strings, Intervals and State Machines

### How the Pattern Works

Most hard DP problems fall into a handful of state shapes. Recognising the shape tells you the state, the transition and the complexity before you write anything:

| Shape | State | Typical transition | Time |
|---|---|---|---|
| Grid paths | `dp[r][c]` = best way to reach cell (r, c) | from the cell above and the cell to the left | O(m·n) |
| Two strings | `dp[i][j]` = answer for prefixes `a[0..i)` and `b[0..j)` | match the last characters, or drop one of them | O(m·n) |
| One string, substrings | `dp[i][j]` = answer for `s[i..j]` | shrink from either end | O(n²) |
| Interval / "last action" | `dp[i][j]` = best for the range, choosing the split `k` | `dp[i][k] + dp[k][j] + cost` | O(n³) |
| State machine | `dp[i][state]` (holding stock, cooling down…) | a small fixed set of moves between states | O(n·S) |
| Bitmask | `dp[mask]` = best using exactly the items in `mask` | add one more item | O(2ⁿ·n) |
| Digits | `dp[pos][tight][...]` counting numbers ≤ N | choose the next digit | O(digits × states × 10) |
| Trees | `dp[node][state]` returned from children | combine the children's results | O(n) |

**Signals:** two strings to compare or transform; "palindromic substring/subsequence"; a grid with moves only right/down; "burst", "merge", "cut" (the order of operations matters); stock buying and selling with rules; n ≤ 20 with "all subsets/orders" (bitmask); "count numbers up to N with property P" (digit DP).

**Why the complexity is what it is:** it's always states × transition cost. Two-string DP has (m+1)(n+1) states with O(1) transitions; interval DP has O(n²) ranges each trying O(n) split points; bitmask DP has 2ⁿ masks with O(n) choices. Space can usually drop one dimension: a grid or two-string DP only reads the previous row, so a single row of length n is enough.

### Problems

**775. Unique Paths**  
Paths from top-left to bottom-right of an m×n grid moving only right or down.

```java
public int uniquePaths(int m, int n) {
    int[] row = new int[n];
    Arrays.fill(row, 1);
    for (int r = 1; r < m; r++)
        for (int c = 1; c < n; c++) row[c] += row[c - 1];       // from above (old row[c]) + from the left
    return row[n - 1];
}
```

*Time O(m·n), space O(n).* `paths(r, c) = paths(r−1, c) + paths(r, c−1)`, kept in one rolling row. The closed form is C(m+n−2, m−1).

**776. Unique Paths II**  
Same with obstacles.

```java
public int uniquePathsWithObstacles(int[][] grid) {
    int n = grid[0].length;
    int[] row = new int[n];
    row[0] = grid[0][0] == 0 ? 1 : 0;
    for (int[] cells : grid)
        for (int c = 0; c < n; c++) {
            if (cells[c] == 1) row[c] = 0;
            else if (c > 0) row[c] += row[c - 1];
        }
    return row[n - 1];
}
```

*Time O(m·n), space O(n).* An obstacle cell has zero paths through it.

**777. Minimum Path Sum**  
Minimum sum path from top-left to bottom-right (right/down moves).

```java
public int minPathSum(int[][] grid) {
    int m = grid.length, n = grid[0].length;
    int[] row = new int[n];
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++) {
            if (r == 0 && c == 0) row[c] = grid[0][0];
            else if (r == 0) row[c] = row[c - 1] + grid[r][c];
            else if (c == 0) row[c] += grid[r][c];
            else row[c] = Math.min(row[c], row[c - 1]) + grid[r][c];
        }
    return row[n - 1];
}
```

*Time O(m·n), space O(n).*

**778. Triangle**  
Minimum path sum from top to bottom of a triangle.

```java
public int minimumTotal(List<List<Integer>> triangle) {
    int n = triangle.size();
    int[] dp = new int[n + 1];
    for (int r = n - 1; r >= 0; r--)                          // bottom-up: no edge cases
        for (int c = 0; c <= r; c++) dp[c] = triangle.get(r).get(c) + Math.min(dp[c], dp[c + 1]);
    return dp[0];
}
```

*Time O(n²), space O(n).* Working upward, each cell chooses the better of its two children, and the answer collects at the apex.

**779. Minimum Falling Path Sum**  
Min sum falling path through an n×n matrix (down, down-left, down-right).

```java
public int minFallingPathSum(int[][] matrix) {
    int n = matrix.length;
    int[] prev = matrix[0].clone();
    for (int r = 1; r < n; r++) {
        int[] cur = new int[n];
        for (int c = 0; c < n; c++) {
            int best = prev[c];
            if (c > 0) best = Math.min(best, prev[c - 1]);
            if (c + 1 < n) best = Math.min(best, prev[c + 1]);
            cur[c] = matrix[r][c] + best;
        }
        prev = cur;
    }
    return Arrays.stream(prev).min().getAsInt();
}
```

*Time O(n²), space O(n).*

**780. Maximal Square**  
Largest square of 1s.

```java
public int maximalSquare(char[][] matrix) {
    int n = matrix[0].length, best = 0;
    int[] dp = new int[n + 1];
    for (char[] row : matrix) {
        int diag = 0;                                          // dp[r-1][c-1]
        for (int c = 1; c <= n; c++) {
            int above = dp[c];
            dp[c] = row[c - 1] == '1' ? 1 + Math.min(diag, Math.min(above, dp[c - 1])) : 0;
            best = Math.max(best, dp[c]);
            diag = above;
        }
    }
    return best * best;
}
```

*Time O(m·n), space O(n).* The square ending at (r, c) is limited by the squares ending above, to the left and diagonally; it's one more than their minimum.

**781. Count Square Submatrices with All Ones**  
Count all square submatrices of 1s.

```java
public int countSquares(int[][] matrix) {
    int total = 0;
    for (int r = 0; r < matrix.length; r++)
        for (int c = 0; c < matrix[0].length; c++) {
            if (matrix[r][c] == 1 && r > 0 && c > 0)
                matrix[r][c] = 1 + Math.min(matrix[r - 1][c - 1], Math.min(matrix[r - 1][c], matrix[r][c - 1]));
            total += matrix[r][c];                             // squares of size 1..k end here
        }
    return total;
}
```

*Time O(m·n), space O(1).* If the largest square ending at a cell has side k, so do squares of sides 1..k: that cell contributes k.

**782. Dungeon Game**  
Minimum starting health to reach the princess (health must stay ≥ 1).

```java
public int calculateMinimumHP(int[][] dungeon) {
    int m = dungeon.length, n = dungeon[0].length;
    int[] need = new int[n + 1];
    Arrays.fill(need, Integer.MAX_VALUE);
    need[n - 1] = 1;                                           // sentinel: health 1 needed after the princess
    for (int r = m - 1; r >= 0; r--)
        for (int c = n - 1; c >= 0; c--)
            need[c] = Math.max(1, Math.min(need[c], need[c + 1]) - dungeon[r][c]);
    return need[0];
}
```

*Time O(m·n), space O(n).* Going forward fails because the right choice depends on future rooms. Going backward, `need[r][c]` is the health required on entering (r, c), which only depends on the cells after it.

**783. Cherry Pickup II**  
Two robots start at the top corners moving down; maximise cherries collected (shared cells count once).

```java
public int cherryPickup(int[][] grid) {
    int m = grid.length, n = grid[0].length;
    int[][] dp = new int[n][n];
    for (int[] row : dp) Arrays.fill(row, -1);
    dp[0][n - 1] = grid[0][0] + grid[0][n - 1];
    for (int r = 1; r < m; r++) {
        int[][] next = new int[n][n];
        for (int[] row : next) Arrays.fill(row, -1);
        for (int a = 0; a < n; a++)
            for (int b = 0; b < n; b++) {
                if (dp[a][b] < 0) continue;
                for (int da = -1; da <= 1; da++)
                    for (int db = -1; db <= 1; db++) {
                        int na = a + da, nb = b + db;
                        if (na < 0 || nb < 0 || na >= n || nb >= n) continue;
                        int gain = grid[r][na] + (na == nb ? 0 : grid[r][nb]);
                        next[na][nb] = Math.max(next[na][nb], dp[a][b] + gain);
                    }
            }
        dp = next;
    }
    int best = 0;
    for (int[] row : dp) for (int v : row) best = Math.max(best, v);
    return best;
}
```

*Time O(m·n²·9), space O(n²).* Both robots are always on the same row, so the state is the pair of columns; each step has 3×3 move combinations.

**784. Longest Increasing Path in a Matrix**  
Longest strictly increasing path moving in four directions.

```java
public int longestIncreasingPath(int[][] matrix) {
    int m = matrix.length, n = matrix[0].length, best = 0;
    int[][] memo = new int[m][n];
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) best = Math.max(best, climb(matrix, r, c, memo));
    return best;
}

private int climb(int[][] g, int r, int c, int[][] memo) {
    if (memo[r][c] != 0) return memo[r][c];
    int best = 1;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int[] d : dirs) {
        int nr = r + d[0], nc = c + d[1];
        if (nr >= 0 && nc >= 0 && nr < g.length && nc < g[0].length && g[nr][nc] > g[r][c])
            best = Math.max(best, 1 + climb(g, nr, nc, memo));
    }
    return memo[r][c] = best;
}
```

*Time O(m·n), space O(m·n).* "Strictly increasing" makes the move graph a DAG, so memoised DFS computes each cell's answer once. No visited set is needed because a path can never return to a cell.

**785. Out of Boundary Paths**  
Ways to move the ball out of the grid in at most `maxMove` moves (mod 1e9+7).

```java
public int findPaths(int m, int n, int maxMove, int startRow, int startColumn) {
    final int MOD = 1_000_000_007;
    int[][] ways = new int[m][n];
    ways[startRow][startColumn] = 1;
    long out = 0;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int move = 0; move < maxMove; move++) {
        int[][] next = new int[m][n];
        for (int r = 0; r < m; r++)
            for (int c = 0; c < n; c++) {
                if (ways[r][c] == 0) continue;
                for (int[] d : dirs) {
                    int nr = r + d[0], nc = c + d[1];
                    if (nr < 0 || nc < 0 || nr >= m || nc >= n) out = (out + ways[r][c]) % MOD;
                    else next[nr][nc] = (next[nr][nc] + ways[r][c]) % MOD;
                }
            }
        ways = next;
    }
    return (int) out;
}
```

*Time O(maxMove·m·n), space O(m·n).*

**786. Knight Probability in Chessboard**  
Probability that a knight stays on the board after k random moves.

```java
public double knightProbability(int n, int k, int row, int column) {
    int[][] moves = {{1, 2}, {2, 1}, {2, -1}, {1, -2}, {-1, -2}, {-2, -1}, {-2, 1}, {-1, 2}};
    double[][] p = new double[n][n];
    p[row][column] = 1;
    for (int step = 0; step < k; step++) {
        double[][] next = new double[n][n];
        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++) {
                if (p[r][c] == 0) continue;
                for (int[] mv : moves) {
                    int nr = r + mv[0], nc = c + mv[1];
                    if (nr >= 0 && nc >= 0 && nr < n && nc < n) next[nr][nc] += p[r][c] / 8;
                }
            }
        p = next;
    }
    double total = 0;
    for (double[] rowP : p) for (double v : rowP) total += v;
    return total;
}
```

*Time O(k·n²·8), space O(n²).* Probability mass flows to the 8 targets each step; mass falling off the board is simply lost.

**787. Maximum Number of Points with Cost**  
Pick one cell per row; lose `|c1 − c2|` between consecutive rows. Maximise points.

```java
public long maxPoints(int[][] points) {
    int n = points[0].length;
    long[] prev = new long[n];
    for (int c = 0; c < n; c++) prev[c] = points[0][c];
    for (int r = 1; r < points.length; r++) {
        long[] left = new long[n], right = new long[n], cur = new long[n];
        left[0] = prev[0];
        for (int c = 1; c < n; c++) left[c] = Math.max(left[c - 1] - 1, prev[c]);        // best from the left, paying distance
        right[n - 1] = prev[n - 1];
        for (int c = n - 2; c >= 0; c--) right[c] = Math.max(right[c + 1] - 1, prev[c]);
        for (int c = 0; c < n; c++) cur[c] = points[r][c] + Math.max(left[c], right[c]);
        prev = cur;
    }
    return Arrays.stream(prev).max().getAsLong();
}
```

*Time O(m·n), space O(n).* The naive transition looks at every previous column (O(n²) per row). Sweeping left-to-right and right-to-left, subtracting 1 per step, gives the best `prev[k] − |k − c|` for every c in O(n).

**788. Paths in Matrix Whose Sum Is Divisible by K**  
Count right/down paths whose sum is divisible by k.

```java
public int numberOfPaths(int[][] grid, int k) {
    final int MOD = 1_000_000_007;
    int m = grid.length, n = grid[0].length;
    int[][][] dp = new int[m][n][k];
    dp[0][0][grid[0][0] % k] = 1;
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++)
            for (int rem = 0; rem < k; rem++) {
                int nr = (rem + grid[r][c]) % k;
                if (r > 0) dp[r][c][nr] = (dp[r][c][nr] + dp[r - 1][c][rem]) % MOD;
                if (c > 0) dp[r][c][nr] = (dp[r][c][nr] + dp[r][c - 1][rem]) % MOD;
            }
    return dp[m - 1][n - 1][0];
}
```

*Time O(m·n·k), space O(m·n·k).* Add the path sum's remainder to the state.

**789. Number of Increasing Paths in a Grid**  
Count strictly increasing paths of any length (mod 1e9+7).

```java
private static final int MOD = 1_000_000_007;

public int countPaths(int[][] grid) {
    int m = grid.length, n = grid[0].length;
    long[][] memo = new long[m][n];
    long total = 0;
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) total = (total + paths(grid, r, c, memo)) % MOD;
    return (int) total;
}

private long paths(int[][] g, int r, int c, long[][] memo) {     // increasing paths starting at (r, c)
    if (memo[r][c] != 0) return memo[r][c];
    long count = 1;
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    for (int[] d : dirs) {
        int nr = r + d[0], nc = c + d[1];
        if (nr >= 0 && nc >= 0 && nr < g.length && nc < g[0].length && g[nr][nc] > g[r][c]) count += paths(g, nr, nc, memo);
    }
    return memo[r][c] = count % MOD;
}
```

*Time O(m·n), space O(m·n).* Same DAG argument as the longest increasing path, counting instead of maximising.

**790. Longest Common Subsequence**  
Length of the LCS of two strings.

```java
public int longestCommonSubsequence(String a, String b) {
    int n = b.length();
    int[] dp = new int[n + 1];
    for (int i = 1; i <= a.length(); i++) {
        int diag = 0;                                          // dp[i-1][j-1]
        for (int j = 1; j <= n; j++) {
            int above = dp[j];
            dp[j] = a.charAt(i - 1) == b.charAt(j - 1) ? diag + 1 : Math.max(dp[j], dp[j - 1]);
            diag = above;
        }
    }
    return dp[n];
}
```

*Time O(m·n), space O(n).* If the last characters match they're in some LCS; otherwise drop one of them. The rolling row keeps the diagonal value in a variable.

**791. Edit Distance**  
Minimum inserts, deletes and replaces to turn `a` into `b`.

```java
public int minDistance(String a, String b) {
    int m = a.length(), n = b.length();
    int[] dp = new int[n + 1];
    for (int j = 0; j <= n; j++) dp[j] = j;                    // turning "" into b[0..j)
    for (int i = 1; i <= m; i++) {
        int diag = dp[0];
        dp[0] = i;
        for (int j = 1; j <= n; j++) {
            int above = dp[j];
            dp[j] = a.charAt(i - 1) == b.charAt(j - 1) ? diag
                  : 1 + Math.min(diag, Math.min(above, dp[j - 1]));   // replace, delete, insert
            diag = above;
        }
    }
    return dp[n];
}
```

*Time O(m·n), space O(n).* Levenshtein distance: the last character is matched, replaced, deleted or inserted.

**792. Distinct Subsequences**  
Number of distinct subsequences of `s` equal to `t`.

```java
public int numDistinct(String s, String t) {
    int n = t.length();
    long[] dp = new long[n + 1];                               // dp[j]: ways to form t[0..j)
    dp[0] = 1;
    for (int i = 0; i < s.length(); i++)
        for (int j = n; j >= 1; j--)                           // backwards: each s char used once per way
            if (s.charAt(i) == t.charAt(j - 1)) dp[j] += dp[j - 1];
    return (int) dp[n];
}
```

*Time O(m·n), space O(n).* Each character of s can either be used to match t[j−1] or skipped.

**793. Interleaving String**  
Is `s3` an interleaving of `s1` and `s2`?

```java
public boolean isInterleave(String s1, String s2, String s3) {
    int m = s1.length(), n = s2.length();
    if (m + n != s3.length()) return false;
    boolean[] dp = new boolean[n + 1];
    for (int i = 0; i <= m; i++)
        for (int j = 0; j <= n; j++) {
            if (i == 0 && j == 0) { dp[0] = true; continue; }
            boolean fromS1 = i > 0 && dp[j] && s1.charAt(i - 1) == s3.charAt(i + j - 1);
            boolean fromS2 = j > 0 && dp[j - 1] && s2.charAt(j - 1) == s3.charAt(i + j - 1);
            dp[j] = fromS1 || fromS2;
        }
    return dp[n];
}
```

*Time O(m·n), space O(n).* `dp[i][j]`: can the first i of s1 and j of s2 form the first i + j of s3. The last character came from one of them.

**794. Longest Palindromic Substring**  
The longest palindromic substring.

```java
public String longestPalindrome(String s) {
    int start = 0, len = 0;
    for (int center = 0; center < s.length(); center++) {
        for (int odd = 0; odd <= 1; odd++) {                   // centres on a char and between chars
            int l = center, r = center + odd;
            while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) { l--; r++; }
            if (r - l - 1 > len) { len = r - l - 1; start = l + 1; }
        }
    }
    return s.substring(start, start + len);
}
```

*Time O(n²), space O(1).* Expanding from each of the 2n − 1 centres is simpler and lighter than the O(n²)-space table. Manacher's algorithm does it in O(n).

**795. Palindromic Substrings**  
Count palindromic substrings.

```java
public int countSubstrings(String s) {
    int count = 0;
    for (int center = 0; center < 2 * s.length() - 1; center++) {
        int l = center / 2, r = l + center % 2;
        while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) { count++; l--; r++; }
    }
    return count;
}
```

*Time O(n²), space O(1).* Every palindrome is found exactly once by expanding from its centre.

**796. Longest Palindromic Subsequence**  
Length of the longest palindromic subsequence.

```java
public int longestPalindromeSubseq(String s) {
    int n = s.length();
    int[] dp = new int[n];                                     // dp[j] = answer for s[i..j] for the current i
    for (int i = n - 1; i >= 0; i--) {
        dp[i] = 1;
        int diag = 0;                                          // dp[i+1][j-1]
        for (int j = i + 1; j < n; j++) {
            int old = dp[j];
            dp[j] = s.charAt(i) == s.charAt(j) ? diag + 2 : Math.max(dp[j], dp[j - 1]);
            diag = old;
        }
    }
    return dp[n - 1];
}
```

*Time O(n²), space O(n).* Equal ends wrap the best inner answer; otherwise drop one end. (It's also the LCS of s and its reverse.)

**797. Palindrome Partitioning II**  
Minimum cuts to split a string into palindromes.

```java
public int minCut(String s) {
    int n = s.length();
    int[] cuts = new int[n + 1];                               // cuts[i]: min cuts for s[0..i) minus one
    for (int i = 0; i <= n; i++) cuts[i] = i - 1;
    for (int center = 0; center < n; center++)
        for (int odd = 0; odd <= 1; odd++)
            for (int l = center, r = center + odd; l >= 0 && r < n && s.charAt(l) == s.charAt(r); l--, r++)
                cuts[r + 1] = Math.min(cuts[r + 1], cuts[l] + 1);   // s[l..r] is a palindrome piece
    return cuts[n];
}
```

*Time O(n²), space O(n).* Expanding palindromes from each centre gives every palindrome `s[l..r]`, and each one offers `cuts[l] + 1` as a candidate for `cuts[r + 1]`.

**798. Minimum Insertion Steps to Make a String Palindrome**  
Fewest insertions to make `s` a palindrome.

```java
public int minInsertions(String s) {
    int n = s.length();
    int[] dp = new int[n];
    for (int i = n - 1; i >= 0; i--) {
        int diag = 0;
        for (int j = i + 1; j < n; j++) {
            int old = dp[j];
            dp[j] = s.charAt(i) == s.charAt(j) ? diag : 1 + Math.min(dp[j], dp[j - 1]);
            diag = old;
        }
    }
    return n == 0 ? 0 : dp[n - 1];
}
```

*Time O(n²), space O(n).* Equals n minus the longest palindromic subsequence; computed directly here.

**799. Regular Expression Matching**  
Match with `.` (any char) and `*` (zero or more of the previous element).

```java
public boolean isMatch(String s, String p) {
    int m = s.length(), n = p.length();
    boolean[][] dp = new boolean[m + 1][n + 1];
    dp[0][0] = true;
    for (int j = 2; j <= n; j++) dp[0][j] = p.charAt(j - 1) == '*' && dp[0][j - 2];   // "a*b*" matches ""
    for (int i = 1; i <= m; i++)
        for (int j = 1; j <= n; j++) {
            char pc = p.charAt(j - 1);
            if (pc == '*') {
                boolean zero = dp[i][j - 2];
                boolean more = (p.charAt(j - 2) == '.' || p.charAt(j - 2) == s.charAt(i - 1)) && dp[i - 1][j];
                dp[i][j] = zero || more;
            } else dp[i][j] = (pc == '.' || pc == s.charAt(i - 1)) && dp[i - 1][j - 1];
        }
    return dp[m][n];
}
```

*Time O(m·n), space O(m·n).* `x*` either matches nothing (drop two pattern chars) or eats one more text char while staying on the same pattern position.

**800. Wildcard Matching**  
Match with `?` (one char) and `*` (any sequence).

```java
public boolean isWildcardMatch(String s, String p) {
    int i = 0, j = 0, starJ = -1, starI = 0;
    while (i < s.length()) {
        if (j < p.length() && (p.charAt(j) == '?' || p.charAt(j) == s.charAt(i))) { i++; j++; }
        else if (j < p.length() && p.charAt(j) == '*') { starJ = j++; starI = i; }     // try matching empty first
        else if (starJ >= 0) { j = starJ + 1; i = ++starI; }                            // let the last * eat one more
        else return false;
    }
    while (j < p.length() && p.charAt(j) == '*') j++;
    return j == p.length();
}
```

*Time O(m·n) worst case, O(m + n) typical; space O(1).* Greedy backtracking to the last `*` is enough: an earlier `*` never needs to absorb more, because the later one can take up any slack. The DP table version is O(m·n) time and space.

**801. Delete Operation for Two Strings**  
Minimum deletions to make two strings equal.

```java
public int minDistanceDelete(String a, String b) {
    int n = b.length();
    int[] dp = new int[n + 1];
    for (int i = 1; i <= a.length(); i++) {
        int diag = 0;
        for (int j = 1; j <= n; j++) {
            int above = dp[j];
            dp[j] = a.charAt(i - 1) == b.charAt(j - 1) ? diag + 1 : Math.max(dp[j], dp[j - 1]);
            diag = above;
        }
    }
    return a.length() + b.length() - 2 * dp[n];
}
```

*Time O(m·n), space O(n).* Keep the LCS, delete everything else.

**802. Minimum ASCII Delete Sum for Two Strings**  
Minimum total ASCII value of deleted characters to make two strings equal.

```java
public int minimumDeleteSum(String a, String b) {
    int m = a.length(), n = b.length();
    int[] dp = new int[n + 1];
    for (int j = 1; j <= n; j++) dp[j] = dp[j - 1] + b.charAt(j - 1);
    for (int i = 1; i <= m; i++) {
        int diag = dp[0];
        dp[0] += a.charAt(i - 1);
        for (int j = 1; j <= n; j++) {
            int above = dp[j];
            dp[j] = a.charAt(i - 1) == b.charAt(j - 1) ? diag
                  : Math.min(above + a.charAt(i - 1), dp[j - 1] + b.charAt(j - 1));
            diag = above;
        }
    }
    return dp[n];
}
```

*Time O(m·n), space O(n).* Edit distance with deletion costs equal to the character codes and no replacement.

**803. Shortest Common Supersequence**  
Shortest string having both `a` and `b` as subsequences.

```java
public String shortestCommonSupersequence(String a, String b) {
    int m = a.length(), n = b.length();
    int[][] lcs = new int[m + 1][n + 1];
    for (int i = 1; i <= m; i++)
        for (int j = 1; j <= n; j++)
            lcs[i][j] = a.charAt(i - 1) == b.charAt(j - 1) ? lcs[i - 1][j - 1] + 1 : Math.max(lcs[i - 1][j], lcs[i][j - 1]);
    StringBuilder sb = new StringBuilder();
    int i = m, j = n;
    while (i > 0 && j > 0) {                                   // walk back, emitting shared chars once
        if (a.charAt(i - 1) == b.charAt(j - 1)) { sb.append(a.charAt(--i)); j--; }
        else if (lcs[i - 1][j] >= lcs[i][j - 1]) sb.append(a.charAt(--i));
        else sb.append(b.charAt(--j));
    }
    while (i > 0) sb.append(a.charAt(--i));
    while (j > 0) sb.append(b.charAt(--j));
    return sb.reverse().toString();
}
```

*Time O(m·n), space O(m·n).* The full table is kept because reconstruction walks back through it. Length = m + n − LCS.

**804. Uncrossed Lines**  
Max non-crossing lines connecting equal numbers in two arrays.

```java
public int maxUncrossedLines(int[] a, int[] b) {
    int n = b.length;
    int[] dp = new int[n + 1];
    for (int x : a) {
        int diag = 0;
        for (int j = 1; j <= n; j++) {
            int above = dp[j];
            dp[j] = x == b[j - 1] ? diag + 1 : Math.max(dp[j], dp[j - 1]);
            diag = above;
        }
    }
    return dp[n];
}
```

*Time O(m·n), space O(n).* Non-crossing lines between equal values are exactly a common subsequence: LCS in disguise.

**805. Maximum Length of Repeated Subarray**  
Longest subarray present in both arrays.

```java
public int findLength(int[] a, int[] b) {
    int n = b.length, best = 0;
    int[] dp = new int[n + 1];                                 // dp[j]: common suffix length ending at a[i-1], b[j-1]
    for (int i = 1; i <= a.length; i++)
        for (int j = n; j >= 1; j--) {                         // backwards so dp[j-1] is still the previous row
            dp[j] = a[i - 1] == b[j - 1] ? dp[j - 1] + 1 : 0;
            best = Math.max(best, dp[j]);
        }
    return best;
}
```

*Time O(m·n), space O(n).* Unlike LCS, a mismatch resets to 0 because the subarray must be contiguous. Binary search with rolling hashes gives O((m + n) log min(m, n)).

**806. Burst Balloons**  
Bursting balloon i earns `left × i × right`; maximise total coins.

```java
public int maxCoins(int[] nums) {
    int n = nums.length;
    int[] v = new int[n + 2];
    v[0] = v[n + 1] = 1;
    for (int i = 0; i < n; i++) v[i + 1] = nums[i];
    int[][] dp = new int[n + 2][n + 2];                        // dp[l][r]: best for balloons strictly between l and r
    for (int len = 2; len <= n + 1; len++)
        for (int l = 0; l + len <= n + 1; l++) {
            int r = l + len;
            for (int k = l + 1; k < r; k++)                    // k is the LAST balloon burst between l and r
                dp[l][r] = Math.max(dp[l][r], dp[l][k] + v[l] * v[k] * v[r] + dp[k][r]);
        }
    return dp[0][n + 1];
}
```

*Time O(n³), space O(n²).* Choosing the first balloon to burst makes the subproblems depend on each other; choosing the last one doesn't, because its neighbours at that moment are the fixed range ends.

**807. Minimum Cost to Cut a Stick**  
Each cut costs the current stick length; minimum total cost for all cuts.

```java
public int minCostCut(int n, int[] cuts) {
    int[] c = new int[cuts.length + 2];
    System.arraycopy(cuts, 0, c, 1, cuts.length);
    c[c.length - 1] = n;
    Arrays.sort(c);
    int k = c.length;
    int[][] dp = new int[k][k];
    for (int len = 2; len < k; len++)
        for (int i = 0; i + len < k; i++) {
            int j = i + len;
            dp[i][j] = Integer.MAX_VALUE;
            for (int m = i + 1; m < j; m++) dp[i][j] = Math.min(dp[i][j], dp[i][m] + dp[m][j]);
            dp[i][j] += c[j] - c[i];                           // the first cut in this piece costs its length
        }
    return dp[0][k - 1];
}
```

*Time O(m³), space O(m²)* for m cuts. Interval DP over cut positions (not stick length): the first cut inside a piece costs its full length and splits it into two independent pieces.

**808. Minimum Score Triangulation of Polygon**  
Triangulate a convex polygon; each triangle costs the product of its vertices. Minimise total.

```java
public int minScoreTriangulation(int[] values) {
    int n = values.length;
    int[][] dp = new int[n][n];
    for (int len = 2; len < n; len++)
        for (int i = 0; i + len < n; i++) {
            int j = i + len;
            dp[i][j] = Integer.MAX_VALUE;
            for (int k = i + 1; k < j; k++)                    // triangle (i, k, j) sits on edge i-j
                dp[i][j] = Math.min(dp[i][j], dp[i][k] + values[i] * values[k] * values[j] + dp[k][j]);
        }
    return dp[0][n - 1];
}
```

*Time O(n³), space O(n²).* The edge (i, j) belongs to exactly one triangle, whose third vertex k splits the polygon into two smaller ones.

**809. Strange Printer**  
A printer prints runs of one character over any range; minimum turns to print `s`.

```java
public int strangePrinter(String s) {
    int n = s.length();
    int[][] dp = new int[n][n];
    for (int i = n - 1; i >= 0; i--) {
        dp[i][i] = 1;
        for (int j = i + 1; j < n; j++) {
            dp[i][j] = dp[i][j - 1] + 1;                       // print s[j] on its own
            for (int k = i; k < j; k++)
                if (s.charAt(k) == s.charAt(j))                // s[j] can ride along with the print that made s[k]
                    dp[i][j] = Math.min(dp[i][j], dp[i][k] + (k + 1 <= j - 1 ? dp[k + 1][j - 1] : 0));
        }
    }
    return dp[0][n - 1];
}
```

*Time O(n³), space O(n²).* When `s[k] == s[j]`, the turn that printed `s[k]` can extend over to j for free, leaving the middle part to be printed on top.

**810. Guess Number Higher or Lower II**  
Guessing x costs x dollars; minimum money that guarantees a win for 1..n.

```java
public int getMoneyAmount(int n) {
    int[][] dp = new int[n + 2][n + 2];
    for (int len = 2; len <= n; len++)
        for (int lo = 1; lo + len - 1 <= n; lo++) {
            int hi = lo + len - 1;
            dp[lo][hi] = Integer.MAX_VALUE;
            for (int g = lo; g <= hi; g++)                     // worst case of guessing g, then best g
                dp[lo][hi] = Math.min(dp[lo][hi], g + Math.max(dp[lo][g - 1], dp[g + 1][hi]));
        }
    return dp[1][n];
}
```

*Time O(n³), space O(n²).* Minimax: you choose the guess, the adversary chooses the worse side.

**811. Best Time to Buy and Sell Stock II**  
Unlimited transactions (hold at most one share).

```java
public int maxProfitII(int[] prices) {
    int profit = 0;
    for (int i = 1; i < prices.length; i++) profit += Math.max(0, prices[i] - prices[i - 1]);
    return profit;
}
```

*Time O(n), space O(1).* Any rising stretch can be split into daily rises; collecting every positive day-to-day difference is the same as the two-state DP (`hold`, `cash`).

**812. Best Time to Buy and Sell Stock III**  
At most two transactions.

```java
public int maxProfitIII(int[] prices) {
    int buy1 = Integer.MIN_VALUE, sell1 = 0, buy2 = Integer.MIN_VALUE, sell2 = 0;
    for (int p : prices) {
        buy1 = Math.max(buy1, -p);                             // best balance after the first buy
        sell1 = Math.max(sell1, buy1 + p);
        buy2 = Math.max(buy2, sell1 - p);                      // second buy uses the first profit
        sell2 = Math.max(sell2, buy2 + p);
    }
    return sell2;
}
```

*Time O(n), space O(1).* A state machine with four states; updating them in this order is safe because using the same day twice (buy and sell same day) adds zero profit.

**813. Best Time to Buy and Sell Stock IV**  
At most k transactions.

```java
public int maxProfitIV(int k, int[] prices) {
    int[] buy = new int[k + 1], sell = new int[k + 1];
    Arrays.fill(buy, Integer.MIN_VALUE);
    for (int p : prices)
        for (int t = 1; t <= k; t++) {
            buy[t] = Math.max(buy[t], sell[t - 1] - p);
            sell[t] = Math.max(sell[t], buy[t] + p);
        }
    return sell[k];
}
```

*Time O(n·k), space O(k).* The two-transaction machine generalised. When k ≥ n/2 the limit can't bind, and the unlimited greedy is faster.

**814. Best Time to Buy and Sell Stock with Cooldown**  
Unlimited transactions, but after selling you must wait a day.

```java
public int maxProfitCooldown(int[] prices) {
    int hold = Integer.MIN_VALUE, sold = 0, rest = 0;
    for (int p : prices) {
        int prevSold = sold;
        sold = hold + p;                                       // sell today
        hold = Math.max(hold, rest - p);                       // buy only from a rested state
        rest = Math.max(rest, prevSold);                       // cooldown after selling
    }
    return Math.max(sold, rest);
}
```

*Time O(n), space O(1).* Three states: holding, just sold, resting. The cooldown is the rule "you can only buy from resting".

**815. Best Time to Buy and Sell Stock with Transaction Fee**  
Unlimited transactions; each sale pays a fee.

```java
public int maxProfitFee(int[] prices, int fee) {
    int cash = 0, hold = -prices[0];
    for (int i = 1; i < prices.length; i++) {
        cash = Math.max(cash, hold + prices[i] - fee);
        hold = Math.max(hold, cash - prices[i]);
    }
    return cash;
}
```

*Time O(n), space O(1).* Two states. Using the updated `cash` in `hold` is fine: it would mean selling and rebuying on the same day, which only loses the fee.

**816. Can I Win**  
Players pick unused numbers 1..max adding to a running total; whoever reaches `desiredTotal` wins. Can player 1 force a win?

```java
public boolean canIWin(int maxChoosable, int desiredTotal) {
    if (desiredTotal <= 0) return true;
    if (maxChoosable * (maxChoosable + 1) / 2 < desiredTotal) return false;
    return wins(maxChoosable, desiredTotal, 0, new Boolean[1 << maxChoosable]);
}

private boolean wins(int max, int remaining, int used, Boolean[] memo) {
    if (memo[used] != null) return memo[used];
    for (int x = 1; x <= max; x++) {
        int bit = 1 << (x - 1);
        if ((used & bit) != 0) continue;
        if (x >= remaining || !wins(max, remaining - x, used | bit, memo)) return memo[used] = true;
    }
    return memo[used] = false;
}
```

*Time O(2ᵐ·m), space O(2ᵐ)* for m = maxChoosable ≤ 20. The set of used numbers determines the remaining total, so the mask alone is the state; a position is winning if some move leads to a losing one.

**817. Minimum XOR Sum of Two Arrays**  
Rearrange `b` to minimise `sum(a[i] XOR b[i])`.

```java
public int minimumXORSum(int[] a, int[] b) {
    int n = a.length;
    int[] dp = new int[1 << n];                                // dp[mask]: best pairing of a[0..k) with the b's in mask
    Arrays.fill(dp, Integer.MAX_VALUE);
    dp[0] = 0;
    for (int mask = 0; mask < 1 << n; mask++) {
        if (dp[mask] == Integer.MAX_VALUE) continue;
        int i = Integer.bitCount(mask);                        // next element of a to pair
        if (i == n) continue;
        for (int j = 0; j < n; j++)
            if ((mask >> j & 1) == 0) dp[mask | 1 << j] = Math.min(dp[mask | 1 << j], dp[mask] + (a[i] ^ b[j]));
    }
    return dp[(1 << n) - 1];
}
```

*Time O(n·2ⁿ), space O(2ⁿ).* An assignment problem for n ≤ 14: pairing `a` in order means the mask of used `b` elements is the whole state, instead of trying all n! permutations.

**818. Minimum Number of Work Sessions to Finish the Tasks**  
Tasks fit into sessions of length `sessionTime`; minimum sessions.

```java
public int minSessions(int[] tasks, int sessionTime) {
    int n = tasks.length, full = (1 << n) - 1;
    int[] sessions = new int[1 << n], last = new int[1 << n];   // fewest sessions, then least time in the last one
    Arrays.fill(sessions, Integer.MAX_VALUE);
    sessions[0] = 1;
    for (int mask = 0; mask <= full; mask++) {
        if (sessions[mask] == Integer.MAX_VALUE) continue;
        for (int i = 0; i < n; i++) {
            if ((mask >> i & 1) == 1) continue;
            int next = mask | 1 << i, s = sessions[mask], t = last[mask] + tasks[i];
            if (t > sessionTime) { s++; t = tasks[i]; }         // start a new session
            if (s < sessions[next] || (s == sessions[next] && t < last[next])) { sessions[next] = s; last[next] = t; }
        }
    }
    return sessions[full];
}
```

*Time O(n·2ⁿ), space O(2ⁿ).* For each subset, the best state is (fewest sessions, least time used in the current one), compared lexicographically.

**819. Smallest Sufficient Team**  
Smallest team covering all required skills.

```java
public int[] smallestSufficientTeam(String[] reqSkills, List<List<String>> people) {
    int m = reqSkills.length;
    Map<String, Integer> bit = new HashMap<>();
    for (int i = 0; i < m; i++) bit.put(reqSkills[i], i);
    int[] skills = new int[people.size()];
    for (int p = 0; p < skills.length; p++) for (String s : people.get(p)) skills[p] |= 1 << bit.get(s);
    long[] team = new long[1 << m];                            // bitmask of people (at most 60)
    int[] size = new int[1 << m];
    Arrays.fill(size, Integer.MAX_VALUE);
    size[0] = 0;
    for (int mask = 0; mask < 1 << m; mask++) {
        if (size[mask] == Integer.MAX_VALUE) continue;
        for (int p = 0; p < skills.length; p++) {
            int next = mask | skills[p];
            if (size[mask] + 1 < size[next]) { size[next] = size[mask] + 1; team[next] = team[mask] | 1L << p; }
        }
    }
    long chosen = team[(1 << m) - 1];
    return java.util.stream.IntStream.range(0, 60).filter(p -> (chosen >> p & 1) == 1).toArray();
}
```

*Time O(2ᵐ·p), space O(2ᵐ)* for m ≤ 16 skills and p ≤ 60 people. The mask is over skills (small), not people (large), and a `long` records which people make up each best team.

**820. Campus Bikes II**  
Assign bikes to workers (one each) minimising total Manhattan distance.

```java
public int assignBikes(int[][] workers, int[][] bikes) {
    int m = bikes.length;
    int[] dp = new int[1 << m];
    Arrays.fill(dp, Integer.MAX_VALUE);
    dp[0] = 0;
    int best = Integer.MAX_VALUE;
    for (int mask = 0; mask < 1 << m; mask++) {
        if (dp[mask] == Integer.MAX_VALUE) continue;
        int w = Integer.bitCount(mask);                        // the next worker to assign
        if (w == workers.length) { best = Math.min(best, dp[mask]); continue; }
        for (int b = 0; b < m; b++) {
            if ((mask >> b & 1) == 1) continue;
            int d = Math.abs(workers[w][0] - bikes[b][0]) + Math.abs(workers[w][1] - bikes[b][1]);
            dp[mask | 1 << b] = Math.min(dp[mask | 1 << b], dp[mask] + d);
        }
    }
    return best;
}
```

*Time O(2ᵐ·m), space O(2ᵐ).* Workers are assigned in order, so the number of used bikes tells you which worker is next; the mask of used bikes is the whole state.

**821. Count Numbers with Unique Digits**  
Count x with `0 ≤ x < 10ⁿ` and all digits distinct.

```java
public int countNumbersWithUniqueDigits(int n) {
    int total = 1, choices = 9;                                // "0", then by length
    for (int len = 1; len <= Math.min(n, 10); len++) {
        total += choices;
        choices *= 10 - len;                                   // next digit: what's left of 0-9
    }
    return total;
}
```

*Time O(1), space O(1).* For length L: 9 choices for the first digit (no leading zero), then 9, 8, 7, … for the rest.

**822. Numbers At Most N Given Digit Set**  
Count positive integers ≤ n using only the given digits.

```java
public int atMostNGivenDigitSet(String[] digits, int n) {
    String s = String.valueOf(n);
    int k = s.length(), d = digits.length, total = 0;
    for (int len = 1; len < k; len++) total += (int) Math.pow(d, len);      // all shorter numbers
    for (int i = 0; i < k; i++) {                                           // same length, digit by digit ("tight")
        boolean equal = false;
        for (String dig : digits) {
            if (dig.charAt(0) < s.charAt(i)) total += (int) Math.pow(d, k - i - 1);
            else if (dig.charAt(0) == s.charAt(i)) equal = true;
        }
        if (!equal) return total;
    }
    return total + 1;                                                       // n itself
}
```

*Time O(log n · |digits|), space O(1).* Digit DP: once a digit is smaller than n's digit, every completion is allowed; equal keeps the bound tight for the next position.

**823. Number of Digit One**  
Total count of digit 1 in all numbers from 0 to n.

```java
public int countDigitOne(int n) {
    long count = 0;
    for (long place = 1; place <= n; place *= 10) {
        long high = n / (place * 10), cur = n / place % 10, low = n % place;
        if (cur == 0) count += high * place;
        else if (cur == 1) count += high * place + low + 1;
        else count += (high + 1) * place;
    }
    return (int) count;
}
```

*Time O(log n), space O(1).* For each decimal place, count how often a 1 appears there by looking at the digits above (full cycles) and below (a partial cycle).

**824. Non-negative Integers without Consecutive Ones**  
Count `0..n` whose binary form has no two adjacent 1s.

```java
public int findIntegers(int n) {
    int[] fib = new int[32];                                   // binary strings of length i without "11"
    fib[0] = 1; fib[1] = 2;
    for (int i = 2; i < 32; i++) fib[i] = fib[i - 1] + fib[i - 2];
    int count = 0, prevBit = 0;
    for (int b = 30; b >= 0; b--) {
        if ((n >> b & 1) == 0) { prevBit = 0; continue; }
        count += fib[b];                                       // put 0 here: any valid b-bit suffix works
        if (prevBit == 1) return count;                        // n has "11": stop, n itself is invalid
        prevBit = 1;
    }
    return count + 1;                                          // n itself is valid
}
```

*Time O(log n), space O(1).* Binary digit DP. Strings of length i with no "11" follow the Fibonacci numbers, which count every free suffix at once.

**825. Numbers With Repeated Digits**  
Count `1..n` with at least one repeated digit.

```java
public int numDupDigitsAtMostN(int n) {
    String s = String.valueOf(n + 1);                          // count unique-digit numbers < n + 1
    int k = s.length(), unique = 0;
    for (int len = 1; len < k; len++) unique += 9 * perm(9, len - 1);
    boolean[] used = new boolean[10];
    for (int i = 0; i < k; i++) {
        int digit = s.charAt(i) - '0';
        for (int d = i == 0 ? 1 : 0; d < digit; d++) if (!used[d]) unique += perm(9 - i, k - i - 1);
        if (used[digit]) break;
        used[digit] = true;
    }
    return n - unique;
}

private int perm(int m, int r) { int p = 1; for (int i = 0; i < r; i++) p *= m - i; return p; }
```

*Time O(log n · 10), space O(1).* Count the complement (all digits distinct) with permutations: shorter lengths freely, then the same length digit by digit under the tight bound.

**826. House Robber III**  
Houses form a binary tree; can't rob a parent and child together.

```java
public int robTree(TreeNode root) {
    int[] r = loot(root);
    return Math.max(r[0], r[1]);
}

private int[] loot(TreeNode n) {                               // {best if n is skipped, best if n is robbed}
    if (n == null) return new int[2];
    int[] l = loot(n.left), r = loot(n.right);
    int skip = Math.max(l[0], l[1]) + Math.max(r[0], r[1]);
    int take = n.val + l[0] + r[0];
    return new int[]{skip, take};
}
```

*Time O(n), space O(h).* Each node returns two states; the parent combines them. A memo on "rob or not" without the pair recomputes grandchildren and is much slower.

**827. Binary Tree Cameras**  
Minimum cameras so every node is watched (a camera covers itself, its parent and children).

```java
private int cameras;

public int minCameraCover(TreeNode root) {
    cameras = 0;
    return cover(root) == 0 ? cameras + 1 : cameras;
}

private int cover(TreeNode n) {        // 0 = not covered, 1 = covered without camera, 2 = has camera
    if (n == null) return 1;
    int l = cover(n.left), r = cover(n.right);
    if (l == 0 || r == 0) { cameras++; return 2; }             // a child needs us
    return l == 2 || r == 2 ? 1 : 0;
}
```

*Time O(n), space O(h).* Greedy from the leaves up: never put a camera on a leaf when its parent covers more. Three states per node capture everything the parent needs.

**828. Sum of Distances in Tree**  
For every node, the sum of distances to all other nodes.

```java
public int[] sumOfDistancesInTree(int n, int[][] edges) {
    List<List<Integer>> adj = new ArrayList<>();
    for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
    for (int[] e : edges) { adj.get(e[0]).add(e[1]); adj.get(e[1]).add(e[0]); }
    int[] size = new int[n], parent = new int[n], order = new int[n];
    int[] answer = new int[n];
    Arrays.fill(parent, -1);
    // iterative DFS order from root 0
    int head = 0, tail = 0;
    order[tail++] = 0;
    boolean[] seen = new boolean[n];
    seen[0] = true;
    while (head < tail) {
        int u = order[head++];
        for (int v : adj.get(u)) if (!seen[v]) { seen[v] = true; parent[v] = u; order[tail++] = v; }
    }
    for (int i = n - 1; i >= 0; i--) {                         // post-order: subtree sizes and root's answer
        int u = order[i];
        size[u]++;
        if (parent[u] >= 0) { size[parent[u]] += size[u]; answer[0] += size[u]; }   // each edge is crossed by size[u] nodes
    }
    for (int i = 1; i < n; i++) {                              // pre-order: reroot from parent to child
        int u = order[i];
        answer[u] = answer[parent[u]] - size[u] + (n - size[u]);
    }
    return answer;
}
```

*Time O(n), space O(n).* Rerooting: moving the root from parent p to child u brings `size[u]` nodes one step closer and the other `n − size[u]` one step further. One pass computes the root's answer, a second derives all others in O(1) each. A BFS order replaces recursion to avoid stack overflow on long chains.

**829. Longest Path With Different Adjacent Characters**  
Tree rooted at 0 with a letter per node; longest path where adjacent nodes have different letters.

```java
public int longestPath(int[] parent, String s) {
    int n = parent.length, best = 1;
    int[] childCount = new int[n], down = new int[n], top1 = new int[n], top2 = new int[n];
    for (int i = 1; i < n; i++) childCount[parent[i]]++;
    Deque<Integer> leaves = new ArrayDeque<>();
    for (int i = 0; i < n; i++) if (childCount[i] == 0) leaves.add(i);
    while (!leaves.isEmpty()) {                                // process children before parents
        int u = leaves.poll();
        down[u] = 1 + top1[u];                                 // longest valid downward chain from u
        best = Math.max(best, 1 + top1[u] + top2[u]);
        int p = u == 0 ? -1 : parent[u];
        if (p < 0) continue;
        if (s.charAt(p) != s.charAt(u)) {
            if (down[u] > top1[p]) { top2[p] = top1[p]; top1[p] = down[u]; }
            else if (down[u] > top2[p]) top2[p] = down[u];
        }
        if (--childCount[p] == 0) leaves.add(p);
    }
    return best;
}
```

*Time O(n), space O(n).* Diameter-style tree DP: a node's best path joins its two longest valid child chains. Peeling leaves upward (Kahn's algorithm on the parent array) avoids deep recursion for n = 10⁵.

**830. Maximum Value of K Coins From Piles**  
Take coins from the tops of piles; maximise the total of exactly k coins.

```java
public int maxValueOfCoins(List<List<Integer>> piles, int k) {
    int[] dp = new int[k + 1];                                 // dp[c]: best with c coins from piles so far
    for (List<Integer> pile : piles) {
        for (int c = k; c >= 1; c--) {                         // backwards: each pile used once
            int sum = 0;
            for (int take = 1; take <= Math.min(c, pile.size()); take++) {
                sum += pile.get(take - 1);
                dp[c] = Math.max(dp[c], dp[c - take] + sum);
            }
        }
    }
    return dp[k];
}
```

*Time O(k·total coins), space O(k).* Group knapsack: from each pile you choose one "item", a prefix of length 0..size.

## Greedy

### How the Pattern Works

A greedy algorithm makes the choice that looks best right now and never revisits it. It's correct only when you can show that some optimal solution agrees with the greedy choice, usually with an **exchange argument**: take any optimal solution that differs from the greedy one, swap in the greedy choice, and show that the result is no worse. If you can't sketch that argument, the problem probably needs DP.

Common greedy shapes:

- **Sort, then sweep:** sort by the key that makes the local choice safe (end time for interval scheduling, cost difference for assignments), then take items in order.
- **Track a frontier:** keep one number, such as the furthest index reachable or the largest sum you can form, and extend it (Jump Game, Patching Array).
- **Two passes:** satisfy the constraint from the left, then from the right, keeping the larger requirement (Candy).
- **Match extremes:** pair the largest with the smallest, or the strongest with the weakest it can beat (Boats to Save People, Advantage Shuffle).

**Signals:** "minimum number of …" or "maximum number of …" where items can be ordered naturally, a problem that looks like DP but where every state has one obviously best move, and constraints too large for O(n²) DP.

**Why the complexity is what it is:** most greedy solutions are a sort (O(n log n)) followed by a linear sweep (O(n)). When the values are small integers, counting sort makes the whole thing O(n + range). Space is O(1) beyond the sort, or O(n) when the original indices must be kept.

```java
// Template: sort by the key that makes the local choice safe, then sweep
public int maxNonOverlappingBookings(int[][] bookings) {     // [start, end)
    Arrays.sort(bookings, Comparator.comparingInt(b -> b[1]));  // earliest finish leaves the most room
    int count = 0, freeFrom = Integer.MIN_VALUE;
    for (int[] b : bookings)
        if (b[0] >= freeFrom) { count++; freeFrom = b[1]; }
    return count;
}
```

### Problems

**831. Candy**  
Each child gets at least one candy; a child with a higher rating than a neighbour gets more than that neighbour. Minimum candies.

```java
public int candy(int[] ratings) {
    int n = ratings.length;
    int[] candies = new int[n];
    Arrays.fill(candies, 1);
    for (int i = 1; i < n; i++)                                // satisfy left neighbours
        if (ratings[i] > ratings[i - 1]) candies[i] = candies[i - 1] + 1;
    for (int i = n - 2; i >= 0; i--)                           // satisfy right neighbours, keep both
        if (ratings[i] > ratings[i + 1]) candies[i] = Math.max(candies[i], candies[i + 1] + 1);
    int total = 0;
    for (int c : candies) total += c;
    return total;
}
```

*Time O(n), space O(n).* Each pass enforces one direction with the smallest possible values. Taking the maximum of the two keeps both rules satisfied and stays minimal.

**832. Hand of Straights**  
Can the cards be split into groups of `groupSize` consecutive values?

```java
public boolean isNStraightHand(int[] hand, int groupSize) {
    if (hand.length % groupSize != 0) return false;
    TreeMap<Integer, Integer> count = new TreeMap<>();
    for (int card : hand) count.merge(card, 1, Integer::sum);
    while (!count.isEmpty()) {
        int first = count.firstKey();                          // the smallest card must start a group
        for (int v = first; v < first + groupSize; v++) {
            Integer c = count.get(v);
            if (c == null) return false;
            if (c == 1) count.remove(v); else count.put(v, c - 1);
        }
    }
    return true;
}
```

*Time O(n log n), space O(n).* The smallest remaining card can't be in the middle of a group (nothing smaller is left), so it has to start one. That leaves no choice to get wrong.

**833. Can Place Flowers**  
Can `n` new flowers be planted without two being adjacent?

```java
public boolean canPlaceFlowers(int[] flowerbed, int n) {
    for (int i = 0; i < flowerbed.length && n > 0; i++) {
        boolean leftFree = i == 0 || flowerbed[i - 1] == 0;
        boolean rightFree = i == flowerbed.length - 1 || flowerbed[i + 1] == 0;
        if (flowerbed[i] == 0 && leftFree && rightFree) { flowerbed[i] = 1; n--; }   // modifies the input
    }
    return n <= 0;
}
```

*Time O(n), space O(1).* Planting at the first legal spot never blocks more than planting later would.

**834. Minimum Number of Taps to Open to Water a Garden**  
Tap i waters `[i − ranges[i], i + ranges[i]]`. Fewest taps to water `[0, n]`.

```java
public int minTaps(int n, int[] ranges) {
    int[] furthest = new int[n + 1];                           // furthest point reachable from each start
    for (int i = 0; i <= n; i++) {
        int left = Math.max(0, i - ranges[i]), right = Math.min(n, i + ranges[i]);
        furthest[left] = Math.max(furthest[left], right);
    }
    int taps = 0, curEnd = 0, nextEnd = 0;
    for (int i = 0; i < n; i++) {
        nextEnd = Math.max(nextEnd, furthest[i]);
        if (i == curEnd) {                                     // current coverage ends: open the best tap seen
            if (nextEnd <= i) return -1;
            taps++;
            curEnd = nextEnd;
        }
    }
    return taps;
}
```

*Time O(n), space O(n).* Interval covering reduced to Jump Game II: from each covered stretch, open the tap that reaches furthest.

**835. Assign Cookies**  
Child i is content with a cookie of size ≥ `g[i]`. Maximise content children.

```java
public int findContentChildren(int[] g, int[] s) {
    Arrays.sort(g);
    Arrays.sort(s);
    int child = 0;
    for (int cookie = 0; cookie < s.length && child < g.length; cookie++)
        if (s[cookie] >= g[child]) child++;                    // smallest cookie that works for the least greedy child
    return child;
}
```

*Time O(n log n + m log m), space O(1)* besides sorting. Giving the least greedy child the smallest cookie that satisfies them saves bigger cookies for greedier children.

**836. Lemonade Change**  
Lemonade costs $5; customers pay with $5, $10 or $20. Can you always give change?

```java
public boolean lemonadeChange(int[] bills) {
    int fives = 0, tens = 0;
    for (int b : bills) {
        if (b == 5) fives++;
        else if (b == 10) { if (fives-- == 0) return false; tens++; }
        else if (tens > 0 && fives > 0) { tens--; fives--; }   // prefer giving a $10: fives are more flexible
        else if (fives >= 3) fives -= 3;
        else return false;
    }
    return true;
}
```

*Time O(n), space O(1).*

**837. Two City Scheduling**  
Send exactly n of 2n people to each city, minimising total cost.

```java
public int twoCitySchedCost(int[][] costs) {
    Arrays.sort(costs, Comparator.comparingInt(c -> c[0] - c[1]));   // most to gain by choosing A first
    int total = 0, n = costs.length / 2;
    for (int i = 0; i < costs.length; i++) total += i < n ? costs[i][0] : costs[i][1];
    return total;
}
```

*Time O(n log n), space O(1)* besides sorting. Start by sending everyone to B; switching person i to A changes the cost by `costA − costB`. Pick the n most negative changes.

**838. Maximum Units on a Truck**  
Box types `[count, unitsPerBox]`; the truck holds `truckSize` boxes. Maximise units.

```java
public int maximumUnits(int[][] boxTypes, int truckSize) {
    Arrays.sort(boxTypes, (a, b) -> Integer.compare(b[1], a[1]));
    int units = 0;
    for (int[] type : boxTypes) {
        int take = Math.min(truckSize, type[0]);
        units += take * type[1];
        if ((truckSize -= take) == 0) break;
    }
    return units;
}
```

*Time O(n log n), space O(1).* A fractional-knapsack-style choice: all boxes weigh the same, so take the most valuable first.

**839. Broken Calculator**  
From `startValue`, double or subtract one. Fewest operations to reach `target`.

```java
public int brokenCalc(int startValue, int target) {
    int ops = 0;
    while (target > startValue) {                              // work backwards: halve or add one
        target = target % 2 == 0 ? target / 2 : target + 1;
        ops++;
    }
    return ops + startValue - target;                          // then only subtractions are left
}
```

*Time O(log target), space O(1).* Going forwards, it's unclear when to double. Going backwards, halving an even number is always at least as good as adding first, so every step is forced.

**840. Monotone Increasing Digits**  
Largest number ≤ n whose digits never decrease.

```java
public int monotoneIncreasingDigits(int n) {
    char[] d = String.valueOf(n).toCharArray();
    int fillFrom = d.length;
    for (int i = d.length - 1; i > 0; i--)
        if (d[i - 1] > d[i]) { d[i - 1]--; fillFrom = i; }    // a drop: lower the left digit
    for (int i = fillFrom; i < d.length; i++) d[i] = '9';      // everything after becomes 9
    return Integer.parseInt(new String(d));
}
```

*Time O(d), space O(d)* for d digits. Scanning from the right handles chains such as 332 → 299, where lowering one digit creates a new drop to its left.

**841. Minimum Domino Rotations For Equal Row**  
Fewest rotations to make all tops or all bottoms the same value.

```java
public int minDominoRotations(int[] tops, int[] bottoms) {
    int best = Math.min(rotations(tops[0], tops, bottoms), rotations(bottoms[0], tops, bottoms));
    return best == Integer.MAX_VALUE ? -1 : best;
}

private int rotations(int target, int[] tops, int[] bottoms) {
    int toTop = 0, toBottom = 0;
    for (int i = 0; i < tops.length; i++) {
        if (tops[i] != target && bottoms[i] != target) return Integer.MAX_VALUE;
        if (tops[i] != target) toTop++;
        else if (bottoms[i] != target) toBottom++;
    }
    return Math.min(toTop, toBottom);
}
```

*Time O(n), space O(1).* The common value must appear on the first domino, so there are only two candidates to test.

**842. Score After Flipping Matrix**  
Flip rows or columns of a 0/1 matrix to maximise the sum of rows read as binary numbers.

```java
public int matrixScore(int[][] grid) {
    int m = grid.length, n = grid[0].length;
    int score = m * (1 << (n - 1));                            // every row is flipped to lead with 1
    for (int c = 1; c < n; c++) {
        int ones = 0;
        for (int[] row : grid) if (row[c] == row[0]) ones++;   // after the row flip, this cell is 1
        score += Math.max(ones, m - ones) * (1 << (n - 1 - c));   // flip the column if that helps
    }
    return score;
}
```

*Time O(m·n), space O(1).* The leading bit is worth more than all the bits after it combined, so every row should start with 1. After that, each column is independent: flip it if that gives more 1s.

**843. Advantage Shuffle**  
Permute `nums1` to maximise the count of `nums1[i] > nums2[i]`.

```java
public int[] advantageCount(int[] nums1, int[] nums2) {
    int n = nums1.length;
    int[] sorted = nums1.clone();
    Arrays.sort(sorted);
    Integer[] order = new Integer[n];
    for (int i = 0; i < n; i++) order[i] = i;
    Arrays.sort(order, (a, b) -> Integer.compare(nums2[b], nums2[a]));   // strongest opponent first
    int[] result = new int[n];
    int lo = 0, hi = n - 1;
    for (int i : order) result[i] = sorted[hi] > nums2[i] ? sorted[hi--] : sorted[lo++];
    return result;
}
```

*Time O(n log n), space O(n).* Against the strongest remaining opponent, use your best card if it wins; otherwise sacrifice your weakest card, which wouldn't beat anything left anyway. (Tian Ji's horse racing strategy.)

**844. Maximum Swap**  
Swap two digits at most once to get the largest number.

```java
public int maximumSwap(int num) {
    char[] d = String.valueOf(num).toCharArray();
    int[] last = new int[10];                                  // last position of each digit
    for (int i = 0; i < d.length; i++) last[d[i] - '0'] = i;
    for (int i = 0; i < d.length; i++)
        for (int k = 9; k > d[i] - '0'; k--)
            if (last[k] > i) {                                 // a bigger digit appears later: swap with its last copy
                char t = d[i]; d[i] = d[last[k]]; d[last[k]] = t;
                return Integer.parseInt(new String(d));
            }
    return num;
}
```

*Time O(d), space O(1)* (10 × digits). Improve the leftmost position you can, with the largest digit to its right; take the last copy of that digit so a smaller digit moves to the least significant spot.

**845. Increasing Triplet Subsequence**  
Is there `i < j < k` with `nums[i] < nums[j] < nums[k]`?

```java
public boolean increasingTriplet(int[] nums) {
    int first = Integer.MAX_VALUE, second = Integer.MAX_VALUE;
    for (int x : nums) {
        if (x <= first) first = x;                             // smallest so far
        else if (x <= second) second = x;                      // smallest value with something smaller before it
        else return true;
    }
    return false;
}
```

*Time O(n), space O(1).* The LIS `tails` array, capped at length 3. When `first` is updated after `second`, `second` still had a smaller value before it, so the logic stays correct.

**846. Patching Array**  
Fewest numbers to add to a sorted array so that every value in `[1, n]` is a subset sum.

```java
public int minPatches(int[] nums, int n) {
    long reach = 0;                                            // every sum in [1, reach] is formable
    int patches = 0, i = 0;
    while (reach < n) {
        if (i < nums.length && nums[i] <= reach + 1) reach += nums[i++];
        else { reach += reach + 1; patches++; }                // add reach + 1: the best possible patch
    }
    return patches;
}
```

*Time O(m + log n), space O(1).* If every sum up to `reach` is possible, adding x ≤ reach + 1 extends that to `reach + x`. The best patch is `reach + 1` (any bigger leaves a gap), and it roughly doubles the reach, so there are at most O(log n) patches.

**847. Minimum Deletions to Make Character Frequencies Unique**  
Fewest deletions so no two letters have the same count.

```java
public int minDeletions(String s) {
    int[] freq = new int[26];
    for (char c : s.toCharArray()) freq[c - 'a']++;
    Arrays.sort(freq);
    int deletions = 0, allowed = Integer.MAX_VALUE;            // the highest count still free
    for (int i = 25; i >= 0 && freq[i] > 0; i--) {
        int keep = Math.min(freq[i], allowed);
        deletions += freq[i] - keep;
        allowed = Math.max(0, keep - 1);
    }
    return deletions;
}
```

*Time O(n), space O(1).* Processing counts from largest down, each letter takes the highest count not yet used, which deletes as little as possible.

**848. Maximum Length of Pair Chain**  
Longest chain of pairs where `b < c` for consecutive `(a, b), (c, d)`.

```java
public int findLongestChain(int[][] pairs) {
    Arrays.sort(pairs, Comparator.comparingInt(p -> p[1]));
    int chain = 0, end = Integer.MIN_VALUE;
    for (int[] p : pairs) if (p[0] > end) { chain++; end = p[1]; }
    return chain;
}
```

*Time O(n log n), space O(1).* Interval scheduling: the pair that ends first leaves the most room for the rest.

**849. Dota2 Senate**  
Senators in turn ban an opponent; which party wins?

```java
public String predictPartyVictory(String senate) {
    Deque<Integer> radiant = new ArrayDeque<>(), dire = new ArrayDeque<>();
    int n = senate.length();
    for (int i = 0; i < n; i++) (senate.charAt(i) == 'R' ? radiant : dire).add(i);
    while (!radiant.isEmpty() && !dire.isEmpty()) {
        int r = radiant.poll(), d = dire.poll();
        if (r < d) radiant.add(r + n);                         // r acts first and bans d; r returns next round
        else dire.add(d + n);
    }
    return radiant.isEmpty() ? "Dire" : "Radiant";
}
```

*Time O(n), space O(n).* The best move is always to ban the next opponent due to act. Each loop iteration removes one senator for good.

**850. Minimum Cost to Move Chips to The Same Position**  
Moving 2 is free, moving 1 costs 1. Minimum cost to gather all chips.

```java
public int minCostToMoveChips(int[] position) {
    int even = 0, odd = 0;
    for (int p : position) if (p % 2 == 0) even++; else odd++;
    return Math.min(even, odd);
}
```

*Time O(n), space O(1).* Every chip can reach any position of the same parity for free, so the only cost is moving the smaller parity group by one.

**851. Split a String in Balanced Strings**  
Maximum number of balanced ('L' count = 'R' count) pieces.

```java
public int balancedStringSplit(String s) {
    int balance = 0, pieces = 0;
    for (char c : s.toCharArray()) {
        balance += c == 'L' ? 1 : -1;
        if (balance == 0) pieces++;                            // cut as soon as possible
    }
    return pieces;
}
```

*Time O(n), space O(1).*

**852. Valid Parenthesis String**  
`(`, `)` and `*` (any of the two or empty). Is it valid?

```java
public boolean checkValidString(String s) {
    int lo = 0, hi = 0;                                        // range of possible open-bracket counts
    for (char c : s.toCharArray()) {
        if (c == '(') { lo++; hi++; }
        else if (c == ')') { lo--; hi--; }
        else { lo--; hi++; }
        if (hi < 0) return false;                              // too many ')' whatever the stars are
        lo = Math.max(lo, 0);
    }
    return lo == 0;
}
```

*Time O(n), space O(1).* Instead of trying each meaning of every star (3ⁿ), keep the range of open counts that some choice could produce.

**853. Maximize Sum Of Array After K Negations**  
Negate elements exactly k times (repeats allowed) to maximise the sum.

```java
public int largestSumAfterKNegations(int[] nums, int k) {
    Arrays.sort(nums);
    for (int i = 0; i < nums.length && k > 0 && nums[i] < 0; i++, k--) nums[i] = -nums[i];   // most negative first
    int sum = 0, minAbs = Integer.MAX_VALUE;
    for (int x : nums) { sum += x; minAbs = Math.min(minAbs, Math.abs(x)); }
    return k % 2 == 0 ? sum : sum - 2 * minAbs;               // spend leftover flips on the smallest value
}
```

*Time O(n log n), space O(1).* An even number of leftover flips cancels out on any element.

**854. Largest Perimeter Triangle**  
Largest perimeter of a non-degenerate triangle from three sides.

```java
public int largestPerimeter(int[] nums) {
    Arrays.sort(nums);
    for (int i = nums.length - 1; i >= 2; i--)
        if (nums[i - 2] + nums[i - 1] > nums[i]) return nums[i - 2] + nums[i - 1] + nums[i];
    return 0;
}
```

*Time O(n log n), space O(1).* For a longest side c, the best chance is the two next-largest sides. If they fail, no smaller pair can work with c.

**855. Array Partition**  
Pair up 2n numbers to maximise the sum of the pair minimums.

```java
public int arrayPairSum(int[] nums) {
    Arrays.sort(nums);
    int sum = 0;
    for (int i = 0; i < nums.length; i += 2) sum += nums[i];
    return sum;
}
```

*Time O(n log n), space O(1).* The smallest number is a minimum whatever it's paired with, so pair it with the next smallest to waste as little as possible. Counting sort makes it O(n + range).

**856. Minimum Moves to Equal Array Elements II**  
Fewest ±1 moves to make all elements equal.

```java
public int minMoves2(int[] nums) {
    Arrays.sort(nums);
    int median = nums[nums.length / 2], moves = 0;
    for (int x : nums) moves += Math.abs(x - median);
    return moves;
}
```

*Time O(n log n), space O(1).* The median minimises the sum of absolute distances: moving the target away from it brings more elements further away than closer. Quickselect finds the median in O(n) on average.

**857. Find Valid Matrix Given Row and Column Sums**  
Build a non-negative matrix with the given row and column sums.

```java
public int[][] restoreMatrix(int[] rowSum, int[] colSum) {
    int m = rowSum.length, n = colSum.length;
    int[][] grid = new int[m][n];
    for (int i = 0, j = 0; i < m && j < n; ) {
        int v = Math.min(rowSum[i], colSum[j]);                // fill as much as both allow
        grid[i][j] = v;
        rowSum[i] -= v;
        colSum[j] -= v;
        if (rowSum[i] == 0) i++; else j++;
    }
    return grid;
}
```

*Time O(m·n)* for allocating the matrix (the fill itself is O(m + n)), *space O(m·n)* for the output. Placing `min(rowSum, colSum)` exhausts a row or a column at every step, the northwest corner rule from transportation problems.

**858. Maximum Ice Cream Bars**  
Buy as many bars as possible with `coins`.

```java
public int maxIceCream(int[] costs, int coins) {
    int max = 0;
    for (int c : costs) max = Math.max(max, c);
    int[] count = new int[max + 1];
    for (int c : costs) count[c]++;
    int bars = 0;
    for (int price = 1; price <= max && coins >= price; price++) {
        int take = Math.min(count[price], coins / price);
        bars += take;
        coins -= take * price;
    }
    return bars;
}
```

*Time O(n + M), space O(M)* for the maximum cost M. Cheapest first is obviously optimal; counting sort avoids the O(n log n) sort because costs are bounded.

**859. Eliminate Maximum Number of Monsters**  
One shot per minute starting at minute 0; a monster that arrives when the gun is ready still wins. How many can you kill?

```java
public int eliminateMaximum(int[] dist, int[] speed) {
    int n = dist.length;
    int[] arrival = new int[n];
    for (int i = 0; i < n; i++) arrival[i] = (dist[i] + speed[i] - 1) / speed[i];   // ceil(dist / speed)
    Arrays.sort(arrival);
    for (int i = 0; i < n; i++) if (arrival[i] <= i) return i;   // shot i happens at minute i: too late
    return n;
}
```

*Time O(n log n), space O(n).* Shoot monsters in order of arrival. The i-th shot is at minute i, so it fails as soon as a monster arrives at or before then. (Counting arrivals in buckets gives O(n).)

**860. Optimal Partition of String**  
Fewest substrings so that no letter repeats within a substring.

```java
public int partitionString(String s) {
    int parts = 1, seen = 0;
    for (char c : s.toCharArray()) {
        int bit = 1 << (c - 'a');
        if ((seen & bit) != 0) { parts++; seen = 0; }          // repeat: start a new substring
        seen |= bit;
    }
    return parts;
}
```

*Time O(n), space O(1).* Extending the current substring as long as possible never hurts the rest.

**861. Minimum Rounds to Complete All Tasks**  
Each round completes 2 or 3 tasks of the same difficulty. Fewest rounds, or −1.

```java
public int minimumRounds(int[] tasks) {
    Map<Integer, Integer> count = new HashMap<>();
    for (int t : tasks) count.merge(t, 1, Integer::sum);
    int rounds = 0;
    for (int c : count.values()) {
        if (c == 1) return -1;
        rounds += (c + 2) / 3;                                 // ceil(c / 3)
    }
    return rounds;
}
```

*Time O(n), space O(n).* Using as many 3s as possible gives ⌈c/3⌉. A remainder of 1 is handled by turning one 3 into two 2s, and a remainder of 2 is one extra round; both still total ⌈c/3⌉.

**862. Maximum Score From Removing Substrings**  
Removing "ab" scores x and "ba" scores y. Maximise the score.

```java
private int gained;

public int maximumGain(String s, int x, int y) {
    gained = 0;
    if (x >= y) strip(strip(s, 'a', 'b', x), 'b', 'a', y);    // remove the higher-value pair first
    else strip(strip(s, 'b', 'a', y), 'a', 'b', x);
    return gained;
}

private String strip(String s, char first, char second, int points) {
    StringBuilder stack = new StringBuilder();
    for (char c : s.toCharArray()) {
        int top = stack.length() - 1;
        if (c == second && top >= 0 && stack.charAt(top) == first) { stack.setLength(top); gained += points; }
        else stack.append(c);
    }
    return stack.toString();
}
```

*Time O(n), space O(n).* Within a run of a's and b's, the number of pairs removed in total is fixed; taking as many of the more valuable pair as possible first is therefore optimal. The stack removes pairs as they form.

**863. Minimum Time to Make Rope Colorful**  
Remove balloons so no two neighbours share a colour, minimising the total removal time.

```java
public int minCost(String colors, int[] neededTime) {
    int total = 0, groupMax = 0;
    for (int i = 0; i < colors.length(); i++) {
        if (i > 0 && colors.charAt(i) != colors.charAt(i - 1)) groupMax = 0;
        total += Math.min(groupMax, neededTime[i]);            // remove the cheaper of the two
        groupMax = Math.max(groupMax, neededTime[i]);
    }
    return total;
}
```

*Time O(n), space O(1).* In each run of one colour, keep the most expensive balloon and remove the rest: the run's sum minus its max.

**864. Break a Palindrome**  
Change one character so the string is not a palindrome and is lexicographically smallest.

```java
public String breakPalindrome(String palindrome) {
    if (palindrome.length() == 1) return "";
    char[] c = palindrome.toCharArray();
    for (int i = 0; i < c.length / 2; i++)
        if (c[i] != 'a') { c[i] = 'a'; return new String(c); }   // earliest non-'a' in the first half
    c[c.length - 1] = 'b';                                       // all 'a's: change the last one
    return new String(c);
}
```

*Time O(n), space O(n).* Only the first half is checked: changing the middle character of an odd-length palindrome leaves it a palindrome.

**865. Smallest String With A Given Numeric Value**  
Smallest string of length n whose letter values (a = 1 … z = 26) sum to k.

```java
public String getSmallestString(int n, int k) {
    char[] res = new char[n];
    for (int i = n - 1; i >= 0; i--) {
        int v = Math.min(26, k - i);                           // leave at least 1 for each earlier position
        res[i] = (char) ('a' + v - 1);
        k -= v;
    }
    return new String(res);
}
```

*Time O(n), space O(n).* Putting the big letters as far right as possible keeps the front small.

**866. Minimum Swaps to Make Strings Equal**  
Strings of 'x' and 'y'; swap `s1[i]` with `s2[j]`. Fewest swaps to make them equal.

```java
public int minimumSwap(String s1, String s2) {
    int xy = 0, yx = 0;
    for (int i = 0; i < s1.length(); i++) {
        if (s1.charAt(i) == 'x' && s2.charAt(i) == 'y') xy++;
        else if (s1.charAt(i) == 'y' && s2.charAt(i) == 'x') yx++;
    }
    if ((xy + yx) % 2 == 1) return -1;
    return xy / 2 + yx / 2 + 2 * (xy % 2);                     // same-type pairs: 1 swap; one mixed pair: 2
}
```

*Time O(n), space O(1).* Two "xy" mismatches are fixed with one swap, as are two "yx". One leftover of each type needs two swaps.

**867. Maximum Number of Coins You Can Get**  
Each round, from three piles, Alice takes the largest, you take the second, Bob the third. Maximise your coins.

```java
public int maxCoins(int[] piles) {
    Arrays.sort(piles);
    int total = 0;
    for (int i = piles.length / 3; i < piles.length; i += 2) total += piles[i];
    return total;
}
```

*Time O(n log n), space O(1).* Give Bob the n/3 smallest piles. Pair the rest from the top: Alice takes the largest, you take the next, and so on.

**868. Minimum Number of Increments on Subarrays to Form a Target Array**  
From zeros, increment any subarray by 1 per operation. Fewest operations to reach `target`.

```java
public int minNumberOperations(int[] target) {
    int ops = target[0];
    for (int i = 1; i < target.length; i++) ops += Math.max(0, target[i] - target[i - 1]);
    return ops;
}
```

*Time O(n), space O(1).* When the height goes down, the existing operations can simply end earlier. Only a rise needs new operations, exactly as many as the rise.

**869. Remove Colored Pieces if Both Neighbors are the Same Color**  
Alice removes an 'A' with two 'A' neighbours, Bob a 'B' likewise; Alice starts. Does she win?

```java
public boolean winnerOfGame(String colors) {
    int alice = 0, bob = 0;
    for (int i = 1; i + 1 < colors.length(); i++) {
        char c = colors.charAt(i);
        if (c == colors.charAt(i - 1) && c == colors.charAt(i + 1)) {
            if (c == 'A') alice++; else bob++;
        }
    }
    return alice > bob;
}
```

*Time O(n), space O(1).* A move by one player never creates or destroys moves for the other, so each player's move count is fixed from the start. Alice wins if she has strictly more.

## Bit Manipulation

### How the Pattern Works

Bit tricks treat an int as 32 booleans that can be processed in a single machine instruction. The identities worth knowing:

| Expression | Meaning |
|---|---|
| `x & 1` | lowest bit (odd or even) |
| `x & (x - 1)` | x with its lowest set bit cleared; zero iff x is a power of two |
| `x & -x` | only the lowest set bit of x |
| `a ^ a = 0`, `a ^ 0 = a` | XOR cancels pairs, which finds the odd one out |
| `x >> k & 1` | bit k of x |
| `x \| (1 << k)`, `x & ~(1 << k)` | set / clear bit k |
| `Integer.bitCount(x)` | number of set bits (one CPU instruction on most hardware) |
| `>>>` vs `>>` | unsigned vs sign-extending right shift in Java |

**Signals:** "every element appears twice except one", "without using + or −", "power of two", subsets of a small set (bitmasks), XOR of ranges, and O(1) extra space on problems that seem to need a hash set.

**Why the complexity is what it is:** an operation on an int is O(1) because the word size is fixed. Loops over the bits of a number are O(32) = O(1), or O(log n) if you count the bits n needs. Counting set bits with `x &= x - 1` loops once per set bit.

```java
// Template: XOR cancels pairs, leaving the unpaired value
public int unmatchedOrderId(int[] events) {          // every order id appears twice (placed, shipped) except one
    int x = 0;
    for (int id : events) x ^= id;
    return x;
}
```

### Problems

**870. Single Number**  
Every element appears twice except one. Find it.

```java
public int singleNumber(int[] nums) {
    int x = 0;
    for (int n : nums) x ^= n;
    return x;
}
```

*Time O(n), space O(1).* XOR is commutative and `a ^ a = 0`, so every pair cancels.

**871. Single Number II**  
Every element appears three times except one.

```java
public int singleNumberII(int[] nums) {
    int ones = 0, twos = 0;                                    // bits seen once / twice (mod 3)
    for (int x : nums) {
        ones = (ones ^ x) & ~twos;
        twos = (twos ^ x) & ~ones;
    }
    return ones;
}
```

*Time O(n), space O(1).* Each bit position counts its occurrences mod 3, with the two variables as a 2-bit counter: 00 → 01 → 10 → 00. The easier version counts each of the 32 bits separately and takes `count % 3`.

**872. Single Number III**  
Exactly two elements appear once; the rest twice. Find both.

```java
public int[] singleNumberIII(int[] nums) {
    int xor = 0;
    for (int x : nums) xor ^= x;                               // a ^ b
    int bit = xor & -xor;                                      // a bit where a and b differ
    int a = 0;
    for (int x : nums) if ((x & bit) != 0) a ^= x;             // XOR one side of the split
    return new int[]{a, xor ^ a};
}
```

*Time O(n), space O(1).* The differing bit splits the array into two groups, each containing one of the singles plus complete pairs.

**873. Missing Number**  
Numbers `0..n` with one missing.

```java
public int missingNumber(int[] nums) {
    int x = nums.length;
    for (int i = 0; i < nums.length; i++) x ^= i ^ nums[i];
    return x;
}
```

*Time O(n), space O(1).* XOR all indices and values together; everything appears twice except the missing number. (The sum formula `n(n+1)/2 − sum` also works.)

**874. Number of 1 Bits**  
Count the set bits of an integer.

```java
public int hammingWeight(int n) {
    int count = 0;
    while (n != 0) { n &= n - 1; count++; }                    // clears the lowest set bit
    return count;
}
```

*Time O(number of set bits) ≤ O(32), space O(1).* `Integer.bitCount(n)` does the same with a single intrinsic.

**875. Counting Bits**  
Set-bit counts for every number from 0 to n.

```java
public int[] countBits(int n) {
    int[] bits = new int[n + 1];
    for (int i = 1; i <= n; i++) bits[i] = bits[i >> 1] + (i & 1);
    return bits;
}
```

*Time O(n), space O(n)* for the output. DP on bits: i has the same bits as i/2 plus its lowest bit.

**876. Reverse Bits**  
Reverse the bits of a 32-bit unsigned integer.

```java
public int reverseBits(int n) {
    int r = 0;
    for (int i = 0; i < 32; i++) {
        r = (r << 1) | (n & 1);
        n >>>= 1;                                              // unsigned shift
    }
    return r;
}
```

*Time O(1), space O(1).* `Integer.reverse(n)` is the library version.

**877. Sum of Two Integers**  
Add without using + or −.

```java
public int getSum(int a, int b) {
    while (b != 0) {
        int carry = (a & b) << 1;                              // positions that carry
        a ^= b;                                                // sum without carry
        b = carry;
    }
    return a;
}
```

*Time O(1)* (at most 32 iterations, as the carry moves left each round), *space O(1).* Two's complement makes negative numbers work unchanged.

**878. Power of Two**  
Is n a power of two?

```java
public boolean isPowerOfTwo(int n) {
    return n > 0 && (n & (n - 1)) == 0;
}
```

*Time O(1), space O(1).* A power of two has exactly one set bit, which `n & (n − 1)` clears.

**879. Power of Four**  
Is n a power of four?

```java
public boolean isPowerOfFour(int n) {
    return n > 0 && (n & (n - 1)) == 0 && (n & 0x55555555) != 0;   // the single bit is at an even position
}
```

*Time O(1), space O(1).* Powers of four are powers of two whose bit is at position 0, 2, 4…; `0x55555555` masks those positions.

**880. Hamming Distance**  
Number of bit positions where x and y differ.

```java
public int hammingDistance(int x, int y) {
    return Integer.bitCount(x ^ y);
}
```

*Time O(1), space O(1).*

**881. Total Hamming Distance**  
Sum of Hamming distances over all pairs.

```java
public int totalHammingDistance(int[] nums) {
    int total = 0, n = nums.length;
    for (int bit = 0; bit < 32; bit++) {
        int ones = 0;
        for (int x : nums) ones += x >> bit & 1;
        total += ones * (n - ones);                            // pairs that differ at this bit
    }
    return total;
}
```

*Time O(32·n), space O(1).* Each bit contributes independently: a pair differs there when one has a 1 and the other a 0. That gives O(n) instead of O(n²) pairs.

**882. Bitwise AND of Numbers Range**  
AND of all numbers in `[left, right]`.

```java
public int rangeBitwiseAnd(int left, int right) {
    int shift = 0;
    while (left != right) { left >>= 1; right >>= 1; shift++; }
    return left << shift;                                      // the common prefix
}
```

*Time O(log n), space O(1).* Below the highest bit where left and right differ, every bit takes both values somewhere in the range, so the AND keeps only the common prefix.

**883. UTF-8 Validation**  
Is the byte sequence valid UTF-8?

```java
public boolean validUtf8(int[] data) {
    int remaining = 0;                                         // continuation bytes still expected
    for (int b : data) {
        b &= 0xFF;
        if (remaining > 0) {
            if (b >> 6 != 0b10) return false;
            remaining--;
        } else if (b >> 7 == 0) remaining = 0;                 // 0xxxxxxx
        else if (b >> 5 == 0b110) remaining = 1;               // 110xxxxx
        else if (b >> 4 == 0b1110) remaining = 2;              // 1110xxxx
        else if (b >> 3 == 0b11110) remaining = 3;             // 11110xxx
        else return false;
    }
    return remaining == 0;
}
```

*Time O(n), space O(1).* The leading bits of each start byte say how many `10xxxxxx` continuation bytes must follow.

**884. Maximum Product of Word Lengths**  
Max `len(a) × len(b)` over pairs of words with no common letters.

```java
public int maxProduct(String[] words) {
    int n = words.length, best = 0;
    int[] masks = new int[n];
    for (int i = 0; i < n; i++) for (char c : words[i].toCharArray()) masks[i] |= 1 << (c - 'a');
    for (int i = 0; i < n; i++)
        for (int j = i + 1; j < n; j++)
            if ((masks[i] & masks[j]) == 0) best = Math.max(best, words[i].length() * words[j].length());
    return best;
}
```

*Time O(n² + total length), space O(n).* Each word's letters fit in a 26-bit mask, so "no common letters" is one AND instead of a set intersection.

**885. Number Complement**  
Flip all bits of a positive number (no leading zeros).

```java
public int findComplement(int num) {
    int mask = Integer.highestOneBit(num) * 2 - 1;             // all ones up to the top bit
    return ~num & mask;
}
```

*Time O(1), space O(1).* For a number with bit 30 set, `highestOneBit × 2` overflows to `Integer.MIN_VALUE`, and subtracting 1 gives `0x7FFFFFFF`: still the right mask.

**886. Minimum Flips to Make a OR b Equal to c**  
Fewest bit flips in a and b so that `a | b == c`.

```java
public int minFlips(int a, int b, int c) {
    return Integer.bitCount((a | b) ^ c) + Integer.bitCount(a & b & ~c);
}
```

*Time O(1), space O(1).* Wherever `a | b` differs from c, one flip is needed. The exception is a 0 in c where both a and b are 1, which needs two; the second term adds the extra flip.

**887. Decode XORed Array**  
`encoded[i] = arr[i] ^ arr[i + 1]`; given `first = arr[0]`, recover arr.

```java
public int[] decode(int[] encoded, int first) {
    int[] arr = new int[encoded.length + 1];
    arr[0] = first;
    for (int i = 0; i < encoded.length; i++) arr[i + 1] = arr[i] ^ encoded[i];
    return arr;
}
```

*Time O(n), space O(n).* XOR is its own inverse: `arr[i] ^ (arr[i] ^ arr[i + 1]) = arr[i + 1]`.

**888. Concatenation of Consecutive Binary Numbers**  
Decimal value (mod 1e9+7) of the binary strings of 1..n concatenated.

```java
public int concatenatedBinary(int n) {
    final long MOD = 1_000_000_007;
    long result = 0;
    int bits = 0;
    for (int i = 1; i <= n; i++) {
        if ((i & (i - 1)) == 0) bits++;                        // a power of two needs one more bit
        result = ((result << bits) | i) % MOD;
    }
    return (int) result;
}
```

*Time O(n), space O(1).* Shifting left by i's length makes room for it. `result` stays below 2³⁰ after the mod, and n ≤ 10⁵ needs at most 17 bits, so the shift fits in a `long`.

**889. Divide Two Integers**  
Integer division without `*`, `/` or `%`, truncating toward zero.

```java
public int divide(int dividend, int divisor) {
    if (dividend == Integer.MIN_VALUE && divisor == -1) return Integer.MAX_VALUE;   // the only overflow
    long a = Math.abs((long) dividend), b = Math.abs((long) divisor), quotient = 0;
    for (int shift = 31; shift >= 0; shift--)
        if ((a >> shift) >= b) {                               // b * 2^shift fits into what's left
            a -= b << shift;
            quotient += 1L << shift;
        }
    return (int) ((dividend < 0) ^ (divisor < 0) ? -quotient : quotient);
}
```

*Time O(32), space O(1).* Long division in binary: subtract the largest shifted divisor that fits, from the top bit down. (Using `long` dodges the `Math.abs(Integer.MIN_VALUE)` trap; a strict 32-bit version works with negative numbers instead.)

**890. Binary Watch**  
All times a binary watch can show with `turnedOn` LEDs lit (4 hour bits, 6 minute bits).

```java
public List<String> readBinaryWatch(int turnedOn) {
    List<String> times = new ArrayList<>();
    for (int h = 0; h < 12; h++)
        for (int m = 0; m < 60; m++)
            if (Integer.bitCount(h) + Integer.bitCount(m) == turnedOn) times.add(String.format("%d:%02d", h, m));
    return times;
}
```

*Time O(1)* (720 candidate times), *space O(1)* besides the output. Enumerating the valid times is simpler than choosing which LEDs to light and filtering out impossible ones.

**891. Sort Integers by The Number of 1 Bits**  
Sort by set-bit count, then by value.

```java
public int[] sortByBits(int[] arr) {
    return Arrays.stream(arr).boxed()
            .sorted(Comparator.comparingInt(Integer::bitCount).thenComparingInt(x -> x))
            .mapToInt(Integer::intValue).toArray();
}
```

*Time O(n log n), space O(n).* A packed key (`bitCount × 100001 + value`, as values are ≤ 10⁴) sorts primitives without boxing.

**892. Minimize XOR**  
Find x with the same number of set bits as `num2` that minimises `x XOR num1`.

```java
public int minimizeXor(int num1, int num2) {
    int bits = Integer.bitCount(num2), x = 0;
    for (int b = 31; b >= 0 && bits > 0; b--)                 // cancel num1's highest bits first
        if ((num1 >> b & 1) == 1) { x |= 1 << b; bits--; }
    for (int b = 0; b < 32 && bits > 0; b++)                  // leftover bits go to the lowest free positions
        if ((x >> b & 1) == 0) { x |= 1 << b; bits--; }
    return x;
}
```

*Time O(32), space O(1).* A high bit of the XOR costs more than all the lower bits together. So spend set bits on cancelling num1's highest 1s first, and put any leftover bits where they add the least.

## Math and Number Theory

### How the Pattern Works

These problems look like coding questions but are usually won by a mathematical fact: a formula, an invariant or a number-theory identity. Once you have the fact, the code is short. The toolkit:

- **Fast exponentiation:** `xⁿ` in O(log n) by squaring: `x^(2k) = (x^k)²`.
- **GCD:** `gcd(a, b) = gcd(b, a mod b)`, which runs in O(log min(a, b)) steps. Bézout's identity says `ax + by` can make exactly the multiples of `gcd(a, b)`.
- **Sieve of Eratosthenes:** all primes below n in O(n log log n).
- **Digit manipulation:** `x % 10` and `x / 10`, with overflow checked *before* multiplying by 10.
- **Positional notation:** base conversion, Excel columns (bijective base 26), Roman numerals (greedy over a value table).
- **Grade-school arithmetic on strings:** add or multiply digit by digit with a carry when the numbers don't fit in a `long`.
- **Geometry with integers:** compare slopes as reduced fractions or cross products, not as `double`s, to avoid rounding errors.

**Signals:** huge n (10⁹ or more), where only O(log n) or O(1) can work; "without converting to integer"; answers modulo 1e9+7; problems about divisors, primes, digits or coordinates.

**Why the complexity is what it is:** working digit by digit costs O(number of digits) = O(log₁₀ n). Halving the exponent costs O(log n) multiplications. A sieve crosses off n/p multiples for each prime p, and the sum of 1/p over primes up to n grows like log log n.

```java
// Template: fast modular exponentiation
public long modPow(long base, long exp, long mod) {   // e.g. compounding interest periods mod m
    long result = 1;
    base %= mod;
    while (exp > 0) {
        if ((exp & 1) == 1) result = result * base % mod;
        base = base * base % mod;                       // square for the next bit
        exp >>= 1;
    }
    return result;
}
```

### Problems

**893. Pow(x, n)**  
Compute xⁿ for a double x and int n.

```java
public double myPow(double x, int n) {
    long e = n;                                                // -Integer.MIN_VALUE overflows an int
    if (e < 0) { x = 1 / x; e = -e; }
    double result = 1;
    while (e > 0) {
        if ((e & 1) == 1) result *= x;
        x *= x;
        e >>= 1;
    }
    return result;
}
```

*Time O(log n), space O(1).* Each bit of the exponent decides whether the current square `x^(2^k)` is part of the product.

**894. Max Points on a Line**  
Most points on one straight line.

```java
public int maxPoints(int[][] points) {
    int n = points.length, best = Math.min(n, 2);
    for (int i = 0; i < n; i++) {
        Map<Long, Integer> slopes = new HashMap<>();
        for (int j = i + 1; j < n; j++) {
            int dx = points[j][0] - points[i][0], dy = points[j][1] - points[i][1];
            int g = gcd(dx, dy);
            dx /= g;
            dy /= g;
            if (dx < 0 || (dx == 0 && dy < 0)) { dx = -dx; dy = -dy; }   // one sign convention per direction
            int count = slopes.merge(dx * 40001L + dy, 1, Integer::sum);
            best = Math.max(best, count + 1);
        }
    }
    return best;
}

private int gcd(int a, int b) { return b == 0 ? Math.abs(a) : gcd(b, a % b); }
```

*Time O(n² log C), space O(n).* Fix an anchor point; points on the same line through it have the same direction. Storing the direction as a reduced integer pair avoids the floating-point error a `double` slope would bring. (Coordinates are within ±10⁴, so `dx · 40001 + dy` is a unique key.)

**895. Water and Jug Problem**  
With jugs of x and y litres, can you measure exactly `target` litres?

```java
public boolean canMeasureWater(int x, int y, int target) {
    if (target > x + y) return false;
    return target % gcd(x, y) == 0;
}

private int gcd(int a, int b) { return b == 0 ? a : gcd(b, a % b); }
```

*Time O(log min(x, y)), space O(1)* (recursion depth). Bézout's identity: filling and emptying jugs can produce exactly the multiples of `gcd(x, y)`, up to the total capacity. (A BFS over jug states also works but takes O(x·y).)

**896. Count Primes**  
Number of primes less than n.

```java
public int countPrimes(int n) {
    if (n < 3) return 0;
    boolean[] composite = new boolean[n];
    int count = 1;                                             // the prime 2
    for (int i = 3; i < n; i += 2) {
        if (composite[i]) continue;
        count++;
        for (long j = (long) i * i; j < n; j += 2L * i) composite[(int) j] = true;   // odd multiples only
    }
    return count;
}
```

*Time O(n log log n), space O(n).* Each composite is crossed off by its prime factors. Starting at i² is safe because smaller multiples have a smaller prime factor that already crossed them off.

**897. Excel Sheet Column Number**  
"A" → 1, "Z" → 26, "AA" → 27.

```java
public int titleToNumber(String columnTitle) {
    int n = 0;
    for (char c : columnTitle.toCharArray()) n = n * 26 + (c - 'A' + 1);
    return n;
}
```

*Time O(L), space O(1).*

**898. Excel Sheet Column Title**  
1 → "A", 28 → "AB".

```java
public String convertToTitle(int columnNumber) {
    StringBuilder sb = new StringBuilder();
    while (columnNumber > 0) {
        columnNumber--;                                        // digits run 1..26, not 0..25
        sb.append((char) ('A' + columnNumber % 26));
        columnNumber /= 26;
    }
    return sb.reverse().toString();
}
```

*Time O(log₂₆ n), space O(log n).* This is bijective base 26 (there's no zero digit), which is why each step subtracts 1 first.

**899. Roman to Integer**  
Convert a Roman numeral to an integer.

```java
public int romanToInt(String s) {
    int total = 0;
    for (int i = 0; i < s.length(); i++) {
        int v = value(s.charAt(i));
        if (i + 1 < s.length() && v < value(s.charAt(i + 1))) total -= v;   // IV, IX, XL...
        else total += v;
    }
    return total;
}

private int value(char c) {
    switch (c) {
        case 'I': return 1;   case 'V': return 5;   case 'X': return 10;  case 'L': return 50;
        case 'C': return 100; case 'D': return 500; default: return 1000;
    }
}
```

*Time O(n), space O(1).* A symbol is subtracted when a larger one follows it.

**900. Integer to Roman**  
Convert an integer (1–3999) to a Roman numeral.

```java
public String intToRoman(int num) {
    int[] values = {1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
    String[] symbols = {"M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"};
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < values.length; i++)
        while (num >= values[i]) { sb.append(symbols[i]); num -= values[i]; }
    return sb.toString();
}
```

*Time O(1), space O(1).* The input is at most 3999, so there are at most 15 symbols. Adding the subtractive pairs (CM, CD…) to the table makes greedy work.

**901. Integer to English Words**  
1234567 → "One Million Two Hundred Thirty Four Thousand Five Hundred Sixty Seven".

```java
private static final String[] BELOW_20 = {"", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
        "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"};
private static final String[] TENS = {"", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"};
private static final String[] SCALES = {"", "Thousand", "Million", "Billion"};

public String numberToWords(int num) {
    if (num == 0) return "Zero";
    String result = "";
    for (int i = 0; num > 0; i++, num /= 1000) {
        int chunk = num % 1000;
        if (chunk == 0) continue;
        String words = threeDigits(chunk) + (i > 0 ? " " + SCALES[i] : "");
        result = result.isEmpty() ? words : words + " " + result;
    }
    return result;
}

private String threeDigits(int n) {
    List<String> parts = new ArrayList<>();
    if (n >= 100) { parts.add(BELOW_20[n / 100]); parts.add("Hundred"); n %= 100; }
    if (n >= 20) { parts.add(TENS[n / 10]); n %= 10; }
    if (n > 0) parts.add(BELOW_20[n]);
    return String.join(" ", parts);
}
```

*Time O(1), space O(1)* (at most four groups of three digits). English reads numbers in groups of three digits with a scale word, so the problem reduces to saying a number below 1000.

**902. Multiply Strings**  
Multiply two non-negative numbers given as strings.

```java
public String multiply(String num1, String num2) {
    int m = num1.length(), n = num2.length();
    int[] digits = new int[m + n];
    for (int i = m - 1; i >= 0; i--)
        for (int j = n - 1; j >= 0; j--) {
            int sum = (num1.charAt(i) - '0') * (num2.charAt(j) - '0') + digits[i + j + 1];
            digits[i + j + 1] = sum % 10;
            digits[i + j] += sum / 10;                         // carry into the next position
        }
    StringBuilder sb = new StringBuilder();
    for (int d : digits) if (sb.length() > 0 || d != 0) sb.append(d);
    return sb.length() == 0 ? "0" : sb.toString();
}
```

*Time O(m·n), space O(m + n).* The product of digit i and digit j lands at positions `i + j` and `i + j + 1`, which is long multiplication with the carries folded in as you go.

**903. Add Binary**  
Sum of two binary strings.

```java
public String addBinary(String a, String b) {
    StringBuilder sb = new StringBuilder();
    int i = a.length() - 1, j = b.length() - 1, carry = 0;
    while (i >= 0 || j >= 0 || carry > 0) {
        int sum = carry;
        if (i >= 0) sum += a.charAt(i--) - '0';
        if (j >= 0) sum += b.charAt(j--) - '0';
        sb.append(sum % 2);
        carry = sum / 2;
    }
    return sb.reverse().toString();
}
```

*Time O(max(m, n)), space O(max(m, n)).*

**904. Add Strings**  
Sum of two decimal strings without converting them to integers.

```java
public String addStrings(String a, String b) {
    StringBuilder sb = new StringBuilder();
    int i = a.length() - 1, j = b.length() - 1, carry = 0;
    while (i >= 0 || j >= 0 || carry > 0) {
        int sum = carry;
        if (i >= 0) sum += a.charAt(i--) - '0';
        if (j >= 0) sum += b.charAt(j--) - '0';
        sb.append(sum % 10);
        carry = sum / 10;
    }
    return sb.reverse().toString();
}
```

*Time O(max(m, n)), space O(max(m, n)).*

**905. Factorial Trailing Zeroes**  
Trailing zeros of n!.

```java
public int trailingZeroes(int n) {
    int count = 0;
    while (n > 0) { n /= 5; count += n; }                      // multiples of 5, 25, 125...
    return count;
}
```

*Time O(log₅ n), space O(1).* Each trailing zero needs a factor 10 = 2 × 5, and 2s are plentiful, so count the 5s: one per multiple of 5, one more per multiple of 25, and so on.

**906. Nth Digit**  
The n-th digit of 123456789101112….

```java
public int findNthDigit(int n) {
    long len = 1, count = 9, start = 1;                        // numbers with len digits: count of them from start
    while (n > len * count) {
        n -= len * count;
        len++;
        count *= 10;
        start *= 10;
    }
    long number = start + (n - 1) / len;
    return String.valueOf(number).charAt((int) ((n - 1) % len)) - '0';
}
```

*Time O(log n), space O(1).* Skip whole blocks (9 one-digit numbers, 90 two-digit, 900 three-digit…), then index into the right number.

**907. Super Pow**  
`a^b mod 1337`, where b is a huge number given as an array of digits.

```java
public int superPow(int a, int[] b) {
    int result = 1;
    for (int digit : b) result = powMod(result, 10) * powMod(a, digit) % 1337;   // a^(10x+d) = (a^x)^10 · a^d
    return result;
}

private int powMod(int base, int exp) {
    int r = 1;
    base %= 1337;
    for (int i = 0; i < exp; i++) r = r * base % 1337;
    return r;
}
```

*Time O(L·10), space O(1)* for L digits. Reading the exponent one digit at a time, like Horner's rule, keeps every number below 1337², which fits in an int.

**908. Bulb Switcher**  
n bulbs, round i toggles every i-th bulb. How many are on after n rounds?

```java
public int bulbSwitch(int n) {
    return (int) Math.sqrt(n);
}
```

*Time O(1), space O(1).* Bulb k is toggled once per divisor of k. Divisors come in pairs (d, k/d) except for a perfect square's root, so only perfect squares end up on.

**909. Rectangle Overlap**  
Do two axis-aligned rectangles overlap with positive area?

```java
public boolean isRectangleOverlap(int[] rec1, int[] rec2) {
    return rec1[0] < rec2[2] && rec2[0] < rec1[2]             // x-ranges overlap
        && rec1[1] < rec2[3] && rec2[1] < rec1[3];            // y-ranges overlap
}
```

*Time O(1), space O(1).* Two rectangles overlap exactly when their projections on both axes overlap. Strict inequalities exclude touching edges.

**910. Valid Square**  
Do four points form a square?

```java
public boolean validSquare(int[] p1, int[] p2, int[] p3, int[] p4) {
    long[] d = {dist(p1, p2), dist(p1, p3), dist(p1, p4), dist(p2, p3), dist(p2, p4), dist(p3, p4)};
    Arrays.sort(d);
    return d[0] > 0 && d[0] == d[3] && d[4] == d[5] && d[4] == 2 * d[0];   // 4 equal sides, 2 equal diagonals
}

private long dist(int[] a, int[] b) {
    long dx = a[0] - b[0], dy = a[1] - b[1];
    return dx * dx + dy * dy;                                  // squared: no sqrt, no rounding
}
```

*Time O(1), space O(1).* Of the six pairwise distances, a square has four equal sides and two equal diagonals, each twice the squared side (Pythagoras).

**911. Robot Bounded In Circle**  
Repeating "G", "L", "R" forever, does the robot stay in a circle?

```java
public boolean isRobotBounded(String instructions) {
    int x = 0, y = 0, dir = 0;                                 // 0 = north, 1 = east, 2 = south, 3 = west
    int[][] step = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
    for (char c : instructions.toCharArray()) {
        if (c == 'G') { x += step[dir][0]; y += step[dir][1]; }
        else if (c == 'L') dir = (dir + 3) % 4;
        else dir = (dir + 1) % 4;
    }
    return (x == 0 && y == 0) || dir != 0;
}
```

*Time O(n), space O(1).* After one pass the robot either is back at the origin, or faces a new direction; in that case, four passes (or two) bring it back. It escapes only when it ends away from the start still facing north.

**912. Angle Between Hands of a Clock**  
Smaller angle between the hour and minute hands.

```java
public double angleClock(int hour, int minutes) {
    double minuteAngle = minutes * 6;                          // 360 / 60
    double hourAngle = (hour % 12) * 30 + minutes * 0.5;      // the hour hand moves too
    double diff = Math.abs(hourAngle - minuteAngle);
    return Math.min(diff, 360 - diff);
}
```

*Time O(1), space O(1).*

**913. Fraction to Recurring Decimal**  
`numerator / denominator` as a string, with the repeating part in parentheses.

```java
public String fractionToDecimal(int numerator, int denominator) {
    if (numerator == 0) return "0";
    StringBuilder sb = new StringBuilder();
    if ((numerator < 0) ^ (denominator < 0)) sb.append('-');
    long num = Math.abs((long) numerator), den = Math.abs((long) denominator);
    sb.append(num / den);
    long rem = num % den;
    if (rem == 0) return sb.toString();
    sb.append('.');
    Map<Long, Integer> seenAt = new HashMap<>();               // remainder -> position in sb
    while (rem != 0) {
        if (seenAt.containsKey(rem)) { sb.insert((int) seenAt.get(rem), '('); sb.append(')'); break; }
        seenAt.put(rem, sb.length());
        rem *= 10;
        sb.append(rem / den);
        rem %= den;
    }
    return sb.toString();
}
```

*Time O(d), space O(d)* for denominator d. Long division repeats once a remainder repeats, and there are fewer than d distinct remainders. Widening to `long` handles `Integer.MIN_VALUE / -1`.

**914. Palindrome Number**  
Is an integer a palindrome (without converting it to a string)?

```java
public boolean isPalindrome(int x) {
    if (x < 0 || (x % 10 == 0 && x != 0)) return false;
    int reversedHalf = 0;
    while (x > reversedHalf) {
        reversedHalf = reversedHalf * 10 + x % 10;
        x /= 10;
    }
    return x == reversedHalf || x == reversedHalf / 10;        // odd length: drop the middle digit
}
```

*Time O(log n), space O(1).* Reversing only half the digits can't overflow and stops in the middle.

**915. Reverse Integer**  
Reverse the digits of a 32-bit integer; return 0 on overflow.

```java
public int reverse(int x) {
    int rev = 0;
    while (x != 0) {
        int digit = x % 10;                                    // keeps the sign
        x /= 10;
        if (rev > Integer.MAX_VALUE / 10 || rev < Integer.MIN_VALUE / 10) return 0;
        rev = rev * 10 + digit;
    }
    return rev;
}
```

*Time O(log n), space O(1).* The check runs before the multiplication. The equality case can't overflow: if `rev` equals `MAX_VALUE / 10` it has nine digits, so the last digit added is x's leading digit, which is at most 2.

**916. String to Integer (atoi)**  
Parse optional spaces, an optional sign and digits, clamping to the int range.

```java
public int myAtoi(String s) {
    int i = 0, n = s.length(), sign = 1, result = 0;
    while (i < n && s.charAt(i) == ' ') i++;
    if (i < n && (s.charAt(i) == '+' || s.charAt(i) == '-')) sign = s.charAt(i++) == '-' ? -1 : 1;
    while (i < n && s.charAt(i) >= '0' && s.charAt(i) <= '9') {
        int digit = s.charAt(i++) - '0';
        if (result > (Integer.MAX_VALUE - digit) / 10)         // result * 10 + digit would overflow
            return sign == 1 ? Integer.MAX_VALUE : Integer.MIN_VALUE;
        result = result * 10 + digit;
    }
    return sign * result;
}
```

*Time O(n), space O(1).* `Character.isDigit` is avoided because it accepts non-ASCII digits too.

**917. Greatest Common Divisor of Strings**  
Largest string x such that both strings are repetitions of x.

```java
public String gcdOfStrings(String str1, String str2) {
    if (!(str1 + str2).equals(str2 + str1)) return "";         // no common base string
    return str1.substring(0, gcd(str1.length(), str2.length()));
}

private int gcd(int a, int b) { return b == 0 ? a : gcd(b, a % b); }
```

*Time O(m + n), space O(m + n).* If both are built from the same base, the two concatenations are equal, and the longest common base has length `gcd(m, n)`.

**918. Mirror Reflection**  
A laser from the corner of a p × p mirrored room hits the east wall at height q first. Which receptor (0, 1 or 2) does it reach?

```java
public int mirrorReflection(int p, int q) {
    int g = gcd(p, q);
    int up = q / g, across = p / g;                            // lcm(p, q) / p and lcm(p, q) / q
    if (up % 2 == 0) return 0;
    return across % 2 == 1 ? 1 : 2;
}

private int gcd(int a, int b) { return b == 0 ? a : gcd(b, a % b); }
```

*Time O(log min(p, q)), space O(1).* Unfold the reflections: the beam travels straight through copies of the room and hits a corner after rising `lcm(p, q)`. The parities of how many rooms it crossed up and across say which corner it is.

**919. Minimum Area Rectangle**  
Minimum area of an axis-aligned rectangle with corners from the points.

```java
public int minAreaRect(int[][] points) {
    Set<Long> set = new HashSet<>();
    for (int[] p : points) set.add(key(p[0], p[1]));
    int best = Integer.MAX_VALUE;
    for (int i = 0; i < points.length; i++)
        for (int j = i + 1; j < points.length; j++) {
            int[] a = points[i], b = points[j];
            if (a[0] == b[0] || a[1] == b[1]) continue;        // need a diagonal pair
            if (set.contains(key(a[0], b[1])) && set.contains(key(b[0], a[1])))
                best = Math.min(best, Math.abs(a[0] - b[0]) * Math.abs(a[1] - b[1]));
        }
    return best == Integer.MAX_VALUE ? 0 : best;
}

private long key(int x, int y) { return (long) x * 40001 + y; }
```

*Time O(n²), space O(n).* Each pair of points is a candidate diagonal; the other two corners are then known and checked in O(1).

## Strings: Parsing, Matching and Hashing

### How the Pattern Works

String problems mostly come down to a few techniques:

- **Careful scanning:** an index walking the string with explicit states (sign seen, digits seen, exponent seen). The hard part is the edge cases, not the algorithm.
- **KMP prefix function:** `lps[i]` is the length of the longest proper prefix of `p[0..i]` that is also a suffix. It finds a pattern in O(n + m) without going back in the text, and it also answers "border" questions: the longest happy prefix, or whether a string is a repeated block.
- **Z-function:** `z[i]` is the length of the longest common prefix of `s` and `s[i..]`. It can answer the same questions.
- **Rolling hash (Rabin–Karp):** a polynomial hash of a window, updated in O(1) when the window slides, so two substrings compare in O(1). Collisions are possible, so verify a match, or use two moduli to make collisions vanishingly rare.

**Signals:** "find the pattern", "repeated", "prefix that is also a suffix", "longest duplicate substring", "parse", "validate", "format".

**Why the complexity is what it is:** naive matching compares up to m characters at each of n positions, which is O(n·m). KMP never moves backwards in the text, and its fallback pointer can only shrink as much as it has grown, so it does O(n + m) work in total. A rolling hash makes each window O(1) after an O(m) start. Java's `String.indexOf` and `contains` use the naive algorithm, which is fast in practice but O(n·m) in the worst case.

```java
// Template: KMP prefix function
public int[] prefixFunction(String pattern) {
    int[] lps = new int[pattern.length()];
    for (int i = 1, k = 0; i < pattern.length(); i++) {
        while (k > 0 && pattern.charAt(i) != pattern.charAt(k)) k = lps[k - 1];   // fall back to a shorter border
        if (pattern.charAt(i) == pattern.charAt(k)) k++;
        lps[i] = k;
    }
    return lps;
}
```

### Problems

**920. Longest Common Prefix**  
Longest common prefix of an array of strings.

```java
public String longestCommonPrefix(String[] strs) {
    for (int i = 0; i < strs[0].length(); i++) {
        char c = strs[0].charAt(i);
        for (String s : strs)
            if (i == s.length() || s.charAt(i) != c) return strs[0].substring(0, i);
    }
    return strs[0];
}
```

*Time O(S), space O(1)* besides the result, for S total characters. Scanning column by column stops at the first mismatch, so the work is bounded by the shortest string times the number of strings.

**921. Find the Index of the First Occurrence in a String**  
First index of `needle` in `haystack`, or −1.

```java
public int strStr(String haystack, String needle) {
    if (needle.isEmpty()) return 0;
    int[] lps = prefixFunction(needle);
    for (int i = 0, j = 0; i < haystack.length(); i++) {
        while (j > 0 && haystack.charAt(i) != needle.charAt(j)) j = lps[j - 1];
        if (haystack.charAt(i) == needle.charAt(j)) j++;
        if (j == needle.length()) return i - j + 1;
    }
    return -1;
}

private int[] prefixFunction(String p) {
    int[] lps = new int[p.length()];
    for (int i = 1, k = 0; i < p.length(); i++) {
        while (k > 0 && p.charAt(i) != p.charAt(k)) k = lps[k - 1];
        if (p.charAt(i) == p.charAt(k)) k++;
        lps[i] = k;
    }
    return lps;
}
```

*Time O(n + m), space O(m).* On a mismatch, KMP keeps the part of the needle it already matched (the longest border) instead of restarting, so the text index never goes back.

**922. Repeated Substring Pattern**  
Is `s` some substring repeated more than once?

```java
public boolean repeatedSubstringPattern(String s) {
    int n = s.length();
    int[] lps = new int[n];
    for (int i = 1, k = 0; i < n; i++) {
        while (k > 0 && s.charAt(i) != s.charAt(k)) k = lps[k - 1];
        if (s.charAt(i) == s.charAt(k)) k++;
        lps[i] = k;
    }
    int border = lps[n - 1];
    return border > 0 && n % (n - border) == 0;                // the period divides the length
}
```

*Time O(n), space O(n).* `n − border` is the smallest period of the string; it's made of repeats exactly when that period divides n. (The one-liner `(s + s).substring(1, 2n − 1).contains(s)` is correct too, but O(n²) in the worst case with Java's naive search.)

**923. Shortest Palindrome**  
Add characters in front of `s` to make the shortest palindrome.

```java
public String shortestPalindrome(String s) {
    String rev = new StringBuilder(s).reverse().toString();
    String combined = s + "#" + rev;                           // '#' stops borders crossing over
    int[] lps = new int[combined.length()];
    for (int i = 1, k = 0; i < combined.length(); i++) {
        while (k > 0 && combined.charAt(i) != combined.charAt(k)) k = lps[k - 1];
        if (combined.charAt(i) == combined.charAt(k)) k++;
        lps[i] = k;
    }
    int palPrefix = lps[combined.length() - 1];                // longest palindromic prefix of s
    return rev.substring(0, s.length() - palPrefix) + s;
}
```

*Time O(n), space O(n).* The answer keeps the longest palindromic prefix and mirrors the rest in front. That prefix is the longest border of `s + "#" + reverse(s)`.

**924. Longest Happy Prefix**  
Longest proper prefix that is also a suffix.

```java
public String longestPrefix(String s) {
    int[] lps = new int[s.length()];
    for (int i = 1, k = 0; i < s.length(); i++) {
        while (k > 0 && s.charAt(i) != s.charAt(k)) k = lps[k - 1];
        if (s.charAt(i) == s.charAt(k)) k++;
        lps[i] = k;
    }
    return s.substring(0, lps[s.length() - 1]);
}
```

*Time O(n), space O(n).* The definition of the prefix function, read off at the last position.

**925. Rotate String**  
Can `s` become `goal` by repeatedly moving its first character to the end?

```java
public boolean rotateString(String s, String goal) {
    return s.length() == goal.length() && (s + s).contains(goal);
}
```

*Time O(n²) worst case with `contains` (O(n) with KMP), space O(n).* Every rotation of s is a substring of `s + s`.

**926. Repeated String Match**  
Fewest repetitions of `a` so that `b` is a substring of the result.

```java
public int repeatedStringMatch(String a, String b) {
    StringBuilder sb = new StringBuilder(a);
    int count = 1;
    while (sb.length() < b.length()) { sb.append(a); count++; }
    if (sb.indexOf(b) >= 0) return count;
    if (sb.append(a).indexOf(b) >= 0) return count + 1;       // b may start partway into a copy
    return -1;
}
```

*Time O((m + n)·n) with `indexOf` (O(m + n) with KMP), space O(m + n).* If b fits at all, it starts inside the first copy of a, so a string just long enough plus one more copy covers every starting offset.

**927. Text Justification**  
Fully justify words into lines of width `maxWidth`.

```java
public List<String> fullJustify(String[] words, int maxWidth) {
    List<String> lines = new ArrayList<>();
    int i = 0;
    while (i < words.length) {
        int j = i, letters = 0;
        while (j < words.length && letters + words[j].length() + (j - i) <= maxWidth) letters += words[j++].length();
        StringBuilder line = new StringBuilder();
        int gaps = j - i - 1;
        if (j == words.length || gaps == 0) {                  // last line or a single word: left-justify
            for (int k = i; k < j; k++) { if (k > i) line.append(' '); line.append(words[k]); }
            while (line.length() < maxWidth) line.append(' ');
        } else {
            int spaces = maxWidth - letters, each = spaces / gaps, extra = spaces % gaps;
            for (int k = i; k < j; k++) {
                line.append(words[k]);
                if (k < j - 1) line.append(" ".repeat(each + (k - i < extra ? 1 : 0)));   // leftmost gaps get the extra
            }
        }
        lines.add(line.toString());
        i = j;
    }
    return lines;
}
```

*Time O(S), space O(S)* for total output size S. Greedy line filling, then exact space distribution. (`String.repeat` needs Java 11.)

**928. Zigzag Conversion**  
Write `s` in a zigzag over `numRows` rows, then read row by row.

```java
public String convert(String s, int numRows) {
    if (numRows == 1) return s;
    StringBuilder[] rows = new StringBuilder[numRows];
    for (int i = 0; i < numRows; i++) rows[i] = new StringBuilder();
    int row = 0, step = 1;
    for (char c : s.toCharArray()) {
        rows[row].append(c);
        if (row == 0) step = 1;
        else if (row == numRows - 1) step = -1;
        row += step;
    }
    StringBuilder out = new StringBuilder();
    for (StringBuilder r : rows) out.append(r);
    return out.toString();
}
```

*Time O(n), space O(n).* Simulate the pen moving down and up the rows.

**929. Valid Number**  
Is the string a valid decimal or integer, optionally with an exponent?

```java
public boolean isNumber(String s) {
    boolean digit = false, dot = false, exp = false;
    for (int i = 0; i < s.length(); i++) {
        char c = s.charAt(i);
        if (c >= '0' && c <= '9') digit = true;
        else if (c == '+' || c == '-') {
            if (i > 0 && s.charAt(i - 1) != 'e' && s.charAt(i - 1) != 'E') return false;   // sign only at the start or after e
        } else if (c == 'e' || c == 'E') {
            if (exp || !digit) return false;
            exp = true;
            digit = false;                                     // the exponent needs its own digits
        } else if (c == '.') {
            if (dot || exp) return false;
            dot = true;
        } else return false;
    }
    return digit;
}
```

*Time O(n), space O(1).* Three flags replace a full state machine: they record what has been seen, and each character is checked against them.

**930. Count and Say**  
The n-th term of the look-and-say sequence.

```java
public String countAndSay(int n) {
    String term = "1";
    for (int k = 1; k < n; k++) {
        StringBuilder next = new StringBuilder();
        for (int i = 0; i < term.length(); ) {
            int j = i;
            while (j < term.length() && term.charAt(j) == term.charAt(i)) j++;
            next.append(j - i).append(term.charAt(i));         // run length, then the digit
            i = j;
        }
        term = next.toString();
    }
    return term;
}
```

*Time O(total length of all terms), space O(length of the last term).* Each term is a run-length encoding of the previous one; terms grow by about 30% per step (Conway's constant).

**931. Length of Last Word**  
Length of the last word in a string with spaces.

```java
public int lengthOfLastWord(String s) {
    int i = s.length() - 1, len = 0;
    while (i >= 0 && s.charAt(i) == ' ') i--;                  // skip trailing spaces
    while (i >= 0 && s.charAt(i) != ' ') { len++; i--; }
    return len;
}
```

*Time O(n), space O(1).* Scanning from the end touches only the last word and the spaces after it.

**932. Compare Version Numbers**  
Compare "1.01" and "1.001" revision by revision.

```java
public int compareVersion(String version1, String version2) {
    String[] a = version1.split("\\."), b = version2.split("\\.");
    for (int i = 0; i < Math.max(a.length, b.length); i++) {
        int x = i < a.length ? Integer.parseInt(a[i]) : 0;    // missing revisions count as 0
        int y = i < b.length ? Integer.parseInt(b[i]) : 0;
        if (x != y) return x < y ? -1 : 1;
    }
    return 0;
}
```

*Time O(m + n), space O(m + n).* `split` takes a regex, so the dot has to be escaped.

**933. Longest Duplicate Substring**  
Longest substring that occurs at least twice.

```java
private static final long MOD = 1_000_000_007L, BASE = 131;

public String longestDupSubstring(String s) {
    int lo = 1, hi = s.length() - 1, start = -1, bestLen = 0;
    while (lo <= hi) {                                         // if length L repeats, so does L - 1
        int mid = (lo + hi) >>> 1, found = duplicateOfLength(s, mid);
        if (found >= 0) { start = found; bestLen = mid; lo = mid + 1; }
        else hi = mid - 1;
    }
    return start < 0 ? "" : s.substring(start, start + bestLen);
}

private int duplicateOfLength(String s, int len) {
    long hash = 0, power = 1;
    for (int i = 0; i < len; i++) { hash = (hash * BASE + s.charAt(i)) % MOD; power = power * BASE % MOD; }
    Map<Long, List<Integer>> seen = new HashMap<>();
    seen.computeIfAbsent(hash, k -> new ArrayList<>()).add(0);
    for (int i = 1; i + len <= s.length(); i++) {
        hash = (hash * BASE - s.charAt(i - 1) * power % MOD + MOD) % MOD;   // drop the old first char
        hash = (hash + s.charAt(i + len - 1)) % MOD;                        // add the new last char
        List<Integer> starts = seen.computeIfAbsent(hash, k -> new ArrayList<>());
        for (int j : starts) if (s.regionMatches(j, s, i, len)) return i;   // confirm: hashes can collide
        starts.add(i);
    }
    return -1;
}
```

*Time O(n log n) expected, space O(n).* Binary search on the length (a repeat of length L contains one of length L − 1), and Rabin–Karp finds a repeated window of a given length in expected O(n). Comparing the actual characters whenever two hashes match keeps the answer correct even when hashes collide. (A suffix array solves it in O(n log n) deterministically.)

**934. Distinct Echo Substrings**  
Count distinct non-empty substrings of the form `a + a`.

```java
private static final long M1 = 1_000_000_007L, M2 = 998_244_353L, B = 131;

public int distinctEchoSubstrings(String text) {
    int n = text.length();
    long[] h1 = new long[n + 1], h2 = new long[n + 1], p1 = new long[n + 1], p2 = new long[n + 1];
    p1[0] = p2[0] = 1;
    for (int i = 0; i < n; i++) {
        h1[i + 1] = (h1[i] * B + text.charAt(i)) % M1;
        h2[i + 1] = (h2[i] * B + text.charAt(i)) % M2;
        p1[i + 1] = p1[i] * B % M1;
        p2[i + 1] = p2[i] * B % M2;
    }
    Set<Long> echoes = new HashSet<>();
    for (int len = 1; 2 * len <= n; len++)
        for (int i = 0; i + 2 * len <= n; i++) {
            long a1 = sub(h1, p1, M1, i, i + len), b1 = sub(h1, p1, M1, i + len, i + 2 * len);
            long a2 = sub(h2, p2, M2, i, i + len), b2 = sub(h2, p2, M2, i + len, i + 2 * len);
            if (a1 == b1 && a2 == b2) echoes.add(a1 * M2 + a2);   // identify the half by both hashes
        }
    return echoes.size();
}

private long sub(long[] h, long[] p, long mod, int l, int r) {
    return ((h[r] - h[l] * p[r - l]) % mod + mod) % mod;
}
```

*Time O(n²) expected, space O(n²)* in the worst case for the set. Prefix hashes compare any two substrings in O(1). With one 10⁹ modulus, the million or so stored hashes would collide often (the birthday bound), so two independent moduli are combined into one 60-bit key.

**935. Sum of Scores of Built Strings**  
Sum over every suffix of its longest common prefix with the whole string.

```java
public long sumScores(String s) {
    int n = s.length();
    int[] z = new int[n];
    long total = n;                                            // the whole string matches itself
    for (int i = 1, l = 0, r = 0; i < n; i++) {               // [l, r) is the rightmost match window
        if (i < r) z[i] = Math.min(r - i, z[i - l]);           // reuse what's known inside the window
        while (i + z[i] < n && s.charAt(z[i]) == s.charAt(i + z[i])) z[i]++;
        if (i + z[i] > r) { l = i; r = i + z[i]; }
        total += z[i];
    }
    return total;
}
```

*Time O(n), space O(n).* This is exactly the sum of the Z-function. Each successful comparison in the inner loop pushes r right, so the inner loop totals O(n) over the whole run.

**936. Valid Word Abbreviation**  
Does `abbr` (letters and non-zero-led numbers for skipped lengths) abbreviate `word`?

```java
public boolean validWordAbbreviation(String word, String abbr) {
    int i = 0, j = 0;
    while (i < word.length() && j < abbr.length()) {
        char c = abbr.charAt(j);
        if (Character.isDigit(c)) {
            if (c == '0') return false;                        // no leading zeros
            int skip = 0;
            while (j < abbr.length() && Character.isDigit(abbr.charAt(j))) skip = skip * 10 + (abbr.charAt(j++) - '0');
            i += skip;
        } else if (word.charAt(i++) != abbr.charAt(j++)) return false;
    }
    return i == word.length() && j == abbr.length();
}
```

*Time O(n + m), space O(1).*

**937. One Edit Distance**  
Are s and t exactly one insert, delete or replace apart?

```java
public boolean isOneEditDistance(String s, String t) {
    if (s.length() > t.length()) return isOneEditDistance(t, s);   // make s the shorter one
    if (t.length() - s.length() > 1) return false;
    for (int i = 0; i < s.length(); i++)
        if (s.charAt(i) != t.charAt(i))
            return s.length() == t.length()
                    ? s.substring(i + 1).equals(t.substring(i + 1))    // replace
                    : s.substring(i).equals(t.substring(i + 1));       // insert into s
    return s.length() + 1 == t.length();                       // only difference: t's extra last char
}
```

*Time O(n), space O(n)* for the substrings (index comparisons make it O(1)). The first mismatch decides which edit it must be; everything after it has to match.

**938. Find And Replace in String**  
Apply simultaneous replacements: at `indices[k]`, if `sources[k]` occurs, replace it with `targets[k]`.

```java
public String findReplaceString(String s, int[] indices, String[] sources, String[] targets) {
    int[] op = new int[s.length()];
    Arrays.fill(op, -1);
    for (int k = 0; k < indices.length; k++)
        if (s.startsWith(sources[k], indices[k])) op[indices[k]] = k;   // check against the original string
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < s.length(); ) {
        if (op[i] >= 0) { sb.append(targets[op[i]]); i += sources[op[i]].length(); }
        else sb.append(s.charAt(i++));
    }
    return sb.toString();
}
```

*Time O(n + total source and target length), space O(n).* Recording matches by position first, then rebuilding in one pass, avoids the index shifting that in-place replacement would cause.

**939. Number of Matching Subsequences**  
How many words are subsequences of `s`?

```java
public int numMatchingSubseq(String s, String[] words) {
    List<int[]>[] waiting = new ArrayList[26];                 // words waiting on each letter: {word, next index}
    for (int c = 0; c < 26; c++) waiting[c] = new ArrayList<>();
    for (int w = 0; w < words.length; w++) waiting[words[w].charAt(0) - 'a'].add(new int[]{w, 0});
    int matched = 0;
    for (char c : s.toCharArray()) {
        List<int[]> ready = waiting[c - 'a'];
        waiting[c - 'a'] = new ArrayList<>();
        for (int[] state : ready) {
            if (++state[1] == words[state[0]].length()) matched++;
            else waiting[words[state[0]].charAt(state[1]) - 'a'].add(state);
        }
    }
    return matched;
}
```

*Time O(|s| + Σ|word|), space O(number of words).* Instead of scanning s once per word, scan it once and advance every word waiting on the current letter. Each word letter is processed once.

## Matrix and Simulation

### How the Pattern Works

Matrix problems test index handling more than algorithms. Most of them follow one of these patterns:

- **Boundaries that shrink:** spiral traversals keep `top`, `bottom`, `left` and `right` and move them inwards after each side.
- **Index maps:** rotating 90° clockwise sends `(r, c)` to `(c, n − 1 − r)`, and transposing sends it to `(c, r)`. A clockwise rotation is a transpose followed by reversing each row.
- **Diagonals:** cells on the same diagonal share `r − c`, and cells on the same anti-diagonal share `r + c`.
- **In-place state encoding:** when the next state depends on the current one (Game of Life), store both in one cell using spare bits, or use the first row and column as marker storage (Set Matrix Zeroes).
- **Simulation:** do exactly what the statement says, with a direction array `{{0,1},{1,0},{0,-1},{-1,0}}` and turning as `(dir ± 1) mod 4`.

**Why the complexity is what it is:** every cell is visited a constant number of times, so the cost is O(m·n). In-place tricks reduce extra space from O(m·n) or O(m + n) to O(1).

```java
// Template: rotate an n x n seating chart 90 degrees clockwise, in place
public void rotateSeating(int[][] seats) {
    int n = seats.length;
    for (int r = 0; r < n; r++)
        for (int c = r + 1; c < n; c++) { int t = seats[r][c]; seats[r][c] = seats[c][r]; seats[c][r] = t; }   // transpose
    for (int[] row : seats)
        for (int l = 0, h = n - 1; l < h; l++, h--) { int t = row[l]; row[l] = row[h]; row[h] = t; }           // mirror
}
```

### Problems

**940. Set Matrix Zeroes**  
If a cell is 0, set its row and column to 0, in place.

```java
public void setZeroes(int[][] matrix) {
    int rows = matrix.length, cols = matrix[0].length;
    boolean firstRow = false, firstCol = false;
    for (int c = 0; c < cols; c++) if (matrix[0][c] == 0) firstRow = true;
    for (int r = 0; r < rows; r++) if (matrix[r][0] == 0) firstCol = true;
    for (int r = 1; r < rows; r++)
        for (int c = 1; c < cols; c++)
            if (matrix[r][c] == 0) { matrix[r][0] = 0; matrix[0][c] = 0; }   // markers in row 0 / column 0
    for (int r = 1; r < rows; r++)
        for (int c = 1; c < cols; c++)
            if (matrix[r][0] == 0 || matrix[0][c] == 0) matrix[r][c] = 0;
    if (firstRow) Arrays.fill(matrix[0], 0);
    if (firstCol) for (int r = 0; r < rows; r++) matrix[r][0] = 0;
}
```

*Time O(m·n), space O(1).* The first row and column serve as the "zero this row/column" flags. Their own original state is saved in two booleans before they are overwritten.

**941. Spiral Matrix**  
Return the elements in spiral order.

```java
public List<Integer> spiralOrder(int[][] matrix) {
    List<Integer> out = new ArrayList<>();
    int top = 0, bottom = matrix.length - 1, left = 0, right = matrix[0].length - 1;
    while (top <= bottom && left <= right) {
        for (int c = left; c <= right; c++) out.add(matrix[top][c]);
        top++;
        for (int r = top; r <= bottom; r++) out.add(matrix[r][right]);
        right--;
        if (top <= bottom) { for (int c = right; c >= left; c--) out.add(matrix[bottom][c]); bottom--; }
        if (left <= right) { for (int r = bottom; r >= top; r--) out.add(matrix[r][left]); left++; }
    }
    return out;
}
```

*Time O(m·n), space O(1)* besides the output. The two `if`s stop a single remaining row or column from being read twice.

**942. Spiral Matrix II**  
Fill an n × n matrix with 1..n² in spiral order.

```java
public int[][] generateMatrix(int n) {
    int[][] m = new int[n][n];
    int top = 0, bottom = n - 1, left = 0, right = n - 1, v = 1;
    while (v <= n * n) {
        for (int c = left; c <= right; c++) m[top][c] = v++;
        top++;
        for (int r = top; r <= bottom; r++) m[r][right] = v++;
        right--;
        for (int c = right; c >= left; c--) m[bottom][c] = v++;
        bottom--;
        for (int r = bottom; r >= top; r--) m[r][left] = v++;
        left++;
    }
    return m;
}
```

*Time O(n²), space O(1)* besides the output. For a square the loops never overlap, so no extra guards are needed.

**943. Rotate Image**  
Rotate an n × n matrix 90° clockwise in place.

```java
public void rotate(int[][] matrix) {
    int n = matrix.length;
    for (int r = 0; r < n; r++)
        for (int c = r + 1; c < n; c++) { int t = matrix[r][c]; matrix[r][c] = matrix[c][r]; matrix[c][r] = t; }
    for (int[] row : matrix)
        for (int l = 0, h = n - 1; l < h; l++, h--) { int t = row[l]; row[l] = row[h]; row[h] = t; }
}
```

*Time O(n²), space O(1).* A transpose maps `(r, c) → (c, r)` and a horizontal mirror maps `(c, r) → (c, n − 1 − r)`; together they give the clockwise rotation.

**944. Game of Life**  
Compute the next generation in place.

```java
public void gameOfLife(int[][] board) {
    int m = board.length, n = board[0].length;
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++) {
            int live = 0;
            for (int dr = -1; dr <= 1; dr++)
                for (int dc = -1; dc <= 1; dc++) {
                    int nr = r + dr, nc = c + dc;
                    if ((dr != 0 || dc != 0) && nr >= 0 && nc >= 0 && nr < m && nc < n) live += board[nr][nc] & 1;   // bit 0: current state
                }
            boolean alive = (board[r][c] & 1) == 1;
            if ((alive && (live == 2 || live == 3)) || (!alive && live == 3)) board[r][c] |= 2;   // bit 1: next state
        }
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) board[r][c] >>= 1;
}
```

*Time O(m·n), space O(1).* Every cell must be computed from the old generation; keeping the new state in bit 1 leaves bit 0 untouched until the final shift.

**945. Toeplitz Matrix**  
Does every top-left to bottom-right diagonal have equal elements?

```java
public boolean isToeplitzMatrix(int[][] matrix) {
    for (int r = 1; r < matrix.length; r++)
        for (int c = 1; c < matrix[0].length; c++)
            if (matrix[r][c] != matrix[r - 1][c - 1]) return false;
    return true;
}
```

*Time O(m·n), space O(1).* Comparing each cell with its upper-left neighbour covers every diagonal. It also works when the matrix is streamed one row at a time.

**946. Transpose Matrix**  
Return the transpose of an m × n matrix.

```java
public int[][] transpose(int[][] matrix) {
    int m = matrix.length, n = matrix[0].length;
    int[][] t = new int[n][m];
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) t[c][r] = matrix[r][c];
    return t;
}
```

*Time O(m·n), space O(m·n)* for the output; a non-square matrix can't be transposed in place.

**947. Diagonal Traverse**  
Return the elements in zigzag diagonal order.

```java
public int[] findDiagonalOrder(int[][] mat) {
    int m = mat.length, n = mat[0].length, idx = 0;
    int[] out = new int[m * n];
    for (int d = 0; d < m + n - 1; d++) {                      // cells with r + c == d
        if (d % 2 == 0) {                                      // upward: start at the lowest row
            int r = Math.min(d, m - 1), c = d - r;
            while (r >= 0 && c < n) out[idx++] = mat[r--][c++];
        } else {                                               // downward: start at the rightmost column
            int c = Math.min(d, n - 1), r = d - c;
            while (c >= 0 && r < m) out[idx++] = mat[r++][c--];
        }
    }
    return out;
}
```

*Time O(m·n), space O(1)* besides the output. Anti-diagonals are indexed by `r + c`, and the direction alternates with their parity.

**948. Pascal's Triangle**  
The first `numRows` rows of Pascal's triangle.

```java
public List<List<Integer>> generate(int numRows) {
    List<List<Integer>> rows = new ArrayList<>();
    for (int r = 0; r < numRows; r++) {
        List<Integer> row = new ArrayList<>();
        for (int c = 0; c <= r; c++)
            row.add(c == 0 || c == r ? 1 : rows.get(r - 1).get(c - 1) + rows.get(r - 1).get(c));
        rows.add(row);
    }
    return rows;
}
```

*Time O(n²), space O(n²)* for the output. Each entry is the sum of the two above it.

**949. Pascal's Triangle II**  
Only row `rowIndex`, using O(rowIndex) space.

```java
public List<Integer> getRow(int rowIndex) {
    Integer[] row = new Integer[rowIndex + 1];
    Arrays.fill(row, 1);
    for (int r = 2; r <= rowIndex; r++)
        for (int c = r - 1; c >= 1; c--) row[c] = row[c] + row[c - 1];   // right to left: row[c-1] is still old
    return Arrays.asList(row);
}
```

*Time O(n²), space O(n).* The binomial formula `C(n, k) = C(n, k − 1)·(n − k + 1)/k` gives O(n) time, using `long` to avoid overflow.

**950. Reshape the Matrix**  
Reshape an m × n matrix into r × c, keeping row-major order (or return the original if impossible).

```java
public int[][] matrixReshape(int[][] mat, int r, int c) {
    int m = mat.length, n = mat[0].length;
    if (m * n != r * c) return mat;
    int[][] out = new int[r][c];
    for (int i = 0; i < m * n; i++) out[i / c][i % c] = mat[i / n][i % n];   // same flat index in both shapes
    return out;
}
```

*Time O(m·n), space O(m·n)* for the output.

**951. Sort the Matrix Diagonally**  
Sort each top-left to bottom-right diagonal in ascending order.

```java
public int[][] diagonalSort(int[][] mat) {
    int m = mat.length, n = mat[0].length;
    for (int start = -(m - 1); start <= n - 1; start++) {     // c - r is constant along a diagonal
        int r = Math.max(0, -start), c = r + start;
        List<Integer> vals = new ArrayList<>();
        for (int i = r, j = c; i < m && j < n; i++, j++) vals.add(mat[i][j]);
        Collections.sort(vals);
        for (int i = r, j = c, k = 0; i < m && j < n; i++, j++) mat[i][j] = vals.get(k++);
    }
    return mat;
}
```

*Time O(m·n·log min(m, n)), space O(min(m, n)).* Each diagonal is sorted on its own, and no diagonal is longer than `min(m, n)`. (The values are at most 100, so counting sort gives O(m·n).)

**952. Rotating the Box**  
Stones ('#') fall right against obstacles ('*'); then rotate the box 90° clockwise.

```java
public char[][] rotateTheBox(char[][] box) {
    int m = box.length, n = box[0].length;
    for (int r = 0; r < m; r++) {
        int landing = n - 1;                                   // where the next stone settles
        for (int c = n - 1; c >= 0; c--) {
            if (box[r][c] == '*') landing = c - 1;
            else if (box[r][c] == '#') { box[r][c] = '.'; box[r][landing--] = '#'; }
        }
    }
    char[][] rotated = new char[n][m];
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) rotated[c][m - 1 - r] = box[r][c];
    return rotated;
}
```

*Time O(m·n), space O(m·n)* for the output. Letting the stones fall in the original orientation (to the right) is simpler than letting them fall after rotating. A pointer tracks the next free slot, so each row is a single pass.

**953. Find Winner on a Tic Tac Toe Game**  
Given the moves, return "A", "B", "Draw" or "Pending".

```java
public String tictactoe(int[][] moves) {
    int[] rows = new int[3], cols = new int[3];
    int diag = 0, anti = 0;
    for (int i = 0; i < moves.length; i++) {
        int v = i % 2 == 0 ? 1 : -1, r = moves[i][0], c = moves[i][1];   // A counts +1, B counts -1
        rows[r] += v;
        cols[c] += v;
        if (r == c) diag += v;
        if (r + c == 2) anti += v;
        if (Math.abs(rows[r]) == 3 || Math.abs(cols[c]) == 3 || Math.abs(diag) == 3 || Math.abs(anti) == 3)
            return v == 1 ? "A" : "B";
    }
    return moves.length == 9 ? "Draw" : "Pending";
}
```

*Time O(moves), space O(n)* for an n × n board. A line is won when its counter reaches ±n, so each move is checked in O(1) instead of rescanning the board.

**954. Walking Robot Simulation**  
Follow move and turn commands, stopping at obstacles. Return the max squared distance from the origin reached.

```java
public int robotSim(int[] commands, int[][] obstacles) {
    Set<Long> blocked = new HashSet<>();
    for (int[] o : obstacles) blocked.add(key(o[0], o[1]));
    int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};       // north, east, south, west
    int x = 0, y = 0, d = 0, best = 0;
    for (int cmd : commands) {
        if (cmd == -2) d = (d + 3) % 4;                        // turn left
        else if (cmd == -1) d = (d + 1) % 4;                   // turn right
        else
            for (int k = 0; k < cmd; k++) {
                int nx = x + dirs[d][0], ny = y + dirs[d][1];
                if (blocked.contains(key(nx, ny))) break;
                x = nx;
                y = ny;
                best = Math.max(best, x * x + y * y);
            }
    }
    return best;
}

private long key(int x, int y) { return ((long) x << 32) | (y & 0xFFFFFFFFL); }
```

*Time O(Σ steps + obstacles), space O(obstacles).* A hash set makes each obstacle check O(1). The key packs both coordinates into one `long` without collisions.

## Design: Data Structures from Scratch

### How the Pattern Works

Design questions ask you to build a class whose operations meet stated time bounds. The method is always the same: list the operations, write the target complexity next to each, then combine structures until every operation hits its target.

| Need | Structure |
|---|---|
| O(1) lookup by key | `HashMap` |
| O(1) removal from the middle of an order | doubly linked list with node references stored in a map |
| O(1) random element | `ArrayList` plus a value → index map, removing by swapping with the last element |
| min/max with deletions | `TreeMap` / `TreeSet` (O(log n)), or a heap with lazy deletion |
| fixed-size sliding history | circular array |
| "most recent first" with arbitrary removals | linked list + map, as in an LRU cache |

**Signals:** "design", "implement a class", an operation list with required complexities, "in O(1)".

**Why the complexity is what it is:** each operation costs whatever its slowest underlying structure costs. A HashMap with a doubly linked list gives O(1) everything, because the map finds the node and the list unlinks it without a search. Swapping in a `TreeMap` adds an O(log n) factor but gives ordered access. Space is O(n) for the stored items, plus whatever the indexes duplicate.

```java
// Template: map + doubly linked list = O(1) lookup and O(1) reordering
class RecentSessions {
    private static class Node { final String sessionId; Node prev, next; Node(String id) { sessionId = id; } }
    private final Map<String, Node> byId = new HashMap<>();
    private final Node head = new Node(null), tail = new Node(null);   // sentinels remove edge cases

    RecentSessions() { head.next = tail; tail.prev = head; }

    void touch(String id) {                      // move or insert at the front
        Node n = byId.computeIfAbsent(id, Node::new);
        if (n.prev != null) { n.prev.next = n.next; n.next.prev = n.prev; }
        n.next = head.next; n.prev = head; head.next.prev = n; head.next = n;
    }
}
```

### Problems

**955. LRU Cache**  
`get` and `put` in O(1); evict the least recently used key when full.

```java
class LRUCache {
    private static class Node {
        int key, value;
        Node prev, next;
        Node(int k, int v) { key = k; value = v; }
    }

    private final int capacity;
    private final Map<Integer, Node> map = new HashMap<>();
    private final Node head = new Node(0, 0), tail = new Node(0, 0);   // head.next = most recent

    public LRUCache(int capacity) {
        this.capacity = capacity;
        head.next = tail;
        tail.prev = head;
    }

    public int get(int key) {
        Node n = map.get(key);
        if (n == null) return -1;
        unlink(n);
        addFront(n);
        return n.value;
    }

    public void put(int key, int value) {
        Node n = map.get(key);
        if (n != null) { n.value = value; unlink(n); addFront(n); return; }
        if (map.size() == capacity) { Node lru = tail.prev; unlink(lru); map.remove(lru.key); }
        n = new Node(key, value);
        map.put(key, n);
        addFront(n);
    }

    private void unlink(Node n) { n.prev.next = n.next; n.next.prev = n.prev; }
    private void addFront(Node n) { n.next = head.next; n.prev = head; head.next.prev = n; head.next = n; }
}
```

*Every operation O(1), space O(capacity).* The map finds a node, and the list moves it to the front without searching. The node stores its key so eviction can remove it from the map. In production Java, a `LinkedHashMap` with `accessOrder = true` that overrides `removeEldestEntry` is the same structure, already built.

**956. LFU Cache**  
Evict the least frequently used key, breaking ties by least recently used. O(1) per operation.

```java
class LFUCache {
    private final int capacity;
    private int minFreq;
    private final Map<Integer, int[]> entries = new HashMap<>();                    // key -> {value, freq}
    private final Map<Integer, LinkedHashSet<Integer>> byFreq = new HashMap<>();   // freq -> keys, oldest first

    public LFUCache(int capacity) { this.capacity = capacity; }

    public int get(int key) {
        int[] e = entries.get(key);
        if (e == null) return -1;
        touch(key, e);
        return e[0];
    }

    public void put(int key, int value) {
        if (capacity == 0) return;
        int[] e = entries.get(key);
        if (e != null) { e[0] = value; touch(key, e); return; }
        if (entries.size() == capacity) {
            LinkedHashSet<Integer> keys = byFreq.get(minFreq);
            int evict = keys.iterator().next();                // least recent among the least frequent
            keys.remove(evict);
            if (keys.isEmpty()) byFreq.remove(minFreq);
            entries.remove(evict);
        }
        entries.put(key, new int[]{value, 1});
        byFreq.computeIfAbsent(1, f -> new LinkedHashSet<>()).add(key);
        minFreq = 1;                                           // a new key always has the lowest frequency
    }

    private void touch(int key, int[] e) {
        LinkedHashSet<Integer> keys = byFreq.get(e[1]);
        keys.remove(key);
        if (keys.isEmpty()) {
            byFreq.remove(e[1]);
            if (minFreq == e[1]) minFreq++;
        }
        e[1]++;
        byFreq.computeIfAbsent(e[1], f -> new LinkedHashSet<>()).add(key);
    }
}
```

*Every operation O(1) on average, space O(capacity).* A frequency only ever increases by one, so `minFreq` can be maintained without searching. Each frequency's `LinkedHashSet` keeps its keys in recency order and removes any of them in O(1).

**957. Insert Delete GetRandom O(1)**  
A set with O(1) average `insert`, `remove` and uniform `getRandom`.

```java
class RandomizedSet {
    private final Map<Integer, Integer> index = new HashMap<>();   // value -> position in values
    private final List<Integer> values = new ArrayList<>();
    private final Random random = new Random();

    public boolean insert(int val) {
        if (index.containsKey(val)) return false;
        index.put(val, values.size());
        values.add(val);
        return true;
    }

    public boolean remove(int val) {
        Integer i = index.remove(val);
        if (i == null) return false;
        int last = values.remove(values.size() - 1);           // removing the tail is O(1)
        if (i < values.size()) { values.set(i, last); index.put(last, i); }   // fill the hole with the old tail
        return true;
    }

    public int getRandom() { return values.get(random.nextInt(values.size())); }
}
```

*Every operation O(1) on average, space O(n).* An array gives O(1) random access but O(n) removal from the middle. Moving the last element into the hole avoids shifting, and the map keeps every element's position up to date.

**958. Insert Delete GetRandom O(1) - Duplicates allowed**  
Same, as a multiset.

```java
class RandomizedCollection {
    private final Map<Integer, Set<Integer>> positions = new HashMap<>();
    private final List<Integer> values = new ArrayList<>();
    private final Random random = new Random();

    public boolean insert(int val) {
        Set<Integer> pos = positions.computeIfAbsent(val, k -> new HashSet<>());
        pos.add(values.size());
        values.add(val);
        return pos.size() == 1;
    }

    public boolean remove(int val) {
        Set<Integer> pos = positions.get(val);
        if (pos == null) return false;
        int i = pos.iterator().next();
        pos.remove(i);
        int lastIdx = values.size() - 1, last = values.get(lastIdx);
        if (i != lastIdx) {                                    // move the tail into the hole
            values.set(i, last);
            Set<Integer> lastPos = positions.get(last);
            lastPos.remove(lastIdx);
            lastPos.add(i);
        }
        values.remove(lastIdx);
        if (pos.isEmpty()) positions.remove(val);
        return true;
    }

    public int getRandom() { return values.get(random.nextInt(values.size())); }
}
```

*Every operation O(1) on average, space O(n).* Each value maps to the set of its positions. `getRandom` is still uniform over the copies, so a value with three copies is returned three times as often.

**959. Design HashMap**  
Implement `put`, `get` and `remove` without the built-in hash tables.

```java
class MyHashMap {
    private static class Entry {
        final int key;
        int value;
        Entry next;
        Entry(int key, int value, Entry next) { this.key = key; this.value = value; this.next = next; }
    }

    private final Entry[] buckets = new Entry[10_007];         // a prime spreads keys evenly

    private int bucket(int key) { return key % buckets.length; }   // keys are non-negative

    public void put(int key, int value) {
        int b = bucket(key);
        for (Entry e = buckets[b]; e != null; e = e.next) if (e.key == key) { e.value = value; return; }
        buckets[b] = new Entry(key, value, buckets[b]);
    }

    public int get(int key) {
        for (Entry e = buckets[bucket(key)]; e != null; e = e.next) if (e.key == key) return e.value;
        return -1;
    }

    public void remove(int key) {
        int b = bucket(key);
        Entry dummy = new Entry(0, 0, buckets[b]);
        for (Entry p = dummy; p.next != null; p = p.next)
            if (p.next.key == key) { p.next = p.next.next; break; }
        buckets[b] = dummy.next;
    }
}
```

*O(1 + n/B) per operation on average, space O(n + B)* for B buckets. Separate chaining: a bucket holds a short linked list. With at most 10⁴ keys, the chains stay short; a general-purpose map resizes when n/B exceeds a load factor (0.75 for `java.util.HashMap`), which keeps operations O(1) amortised.

**960. Design HashSet**  
Implement `add`, `remove` and `contains` for keys in `[0, 10⁶]`.

```java
class MyHashSet {
    private final long[] bits = new long[(1_000_000 >> 6) + 1];   // one bit per possible key

    public void add(int key) { bits[key >> 6] |= 1L << key; }   // a long shift uses only the low 6 bits
    public void remove(int key) { bits[key >> 6] &= ~(1L << key); }
    public boolean contains(int key) { return (bits[key >> 6] & (1L << key)) != 0; }
}
```

*Every operation O(1), space O(U/64)* for the key universe U. With a small key range, a bitset (direct addressing) beats hashing: about 122 KB for a million keys, no collisions. For an unbounded key range, use chaining as in the HashMap above.

**961. Design Twitter**  
Post tweets, follow and unfollow, and get the 10 most recent tweets from a user and the people they follow.

```java
class Twitter {
    private int clock = 0;
    private final Map<Integer, List<int[]>> tweets = new HashMap<>();       // user -> {time, tweetId}, oldest first
    private final Map<Integer, Set<Integer>> following = new HashMap<>();

    public void postTweet(int userId, int tweetId) {
        tweets.computeIfAbsent(userId, k -> new ArrayList<>()).add(new int[]{clock++, tweetId});
    }

    public List<Integer> getNewsFeed(int userId) {
        Set<Integer> sources = new HashSet<>(following.getOrDefault(userId, Set.of()));
        sources.add(userId);
        PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> Integer.compare(b[0], a[0]));   // {time, tweetId, user, index}
        for (int u : sources) {
            List<int[]> list = tweets.get(u);
            if (list == null || list.isEmpty()) continue;
            int i = list.size() - 1;
            heap.add(new int[]{list.get(i)[0], list.get(i)[1], u, i});
        }
        List<Integer> feed = new ArrayList<>();
        while (!heap.isEmpty() && feed.size() < 10) {
            int[] top = heap.poll();
            feed.add(top[1]);
            int i = top[3] - 1;                                 // that user's next older tweet
            if (i >= 0) { int[] t = tweets.get(top[2]).get(i); heap.add(new int[]{t[0], t[1], top[2], i}); }
        }
        return feed;
    }

    public void follow(int followerId, int followeeId) {
        if (followerId != followeeId) following.computeIfAbsent(followerId, k -> new HashSet<>()).add(followeeId);
    }

    public void unfollow(int followerId, int followeeId) {
        Set<Integer> s = following.get(followerId);
        if (s != null) s.remove(followeeId);
    }
}
```

*`getNewsFeed` O(F + 10 log F) for F followees; other operations O(1).* Each user's tweets are already sorted by time, so the feed is a k-way merge that stops after 10 tweets. This is pull-on-read ("fan-out on read"); real systems often push tweets into followers' feeds on write instead.

**962. Max Stack**  
A stack that also supports `peekMax` and `popMax` (removing the top-most maximum).

```java
class MaxStack {
    private static class Node {
        final int val;
        Node prev, next;
        Node(int v) { val = v; }
    }

    private final Node head = new Node(0), tail = new Node(0);        // tail.prev is the top
    private final TreeMap<Integer, Deque<Node>> byValue = new TreeMap<>();   // value -> its nodes, newest first

    public MaxStack() { head.next = tail; tail.prev = head; }

    public void push(int x) {
        Node n = new Node(x);
        n.prev = tail.prev; n.next = tail; tail.prev.next = n; tail.prev = n;
        byValue.computeIfAbsent(x, k -> new ArrayDeque<>()).push(n);
    }

    public int pop() { return remove(tail.prev); }
    public int top() { return tail.prev.val; }
    public int peekMax() { return byValue.lastKey(); }
    public int popMax() { return remove(byValue.lastEntry().getValue().peek()); }

    private int remove(Node n) {
        n.prev.next = n.next;
        n.next.prev = n.prev;
        Deque<Node> same = byValue.get(n.val);
        same.pop();                                            // n is always the newest node with its value
        if (same.isEmpty()) byValue.remove(n.val);
        return n.val;
    }
}
```

*`push`, `pop`, `popMax`, `peekMax` O(log n); `top` O(1); space O(n).* The linked list keeps stack order and allows O(1) removal from the middle, and the `TreeMap` finds the maximum. Both kinds of removal take the newest node of a value (the stack top, or the top-most maximum), so each value's deque only ever loses its head.

**963. Design Linked List**  
A singly linked list with `get`, `addAtHead`, `addAtTail`, `addAtIndex` and `deleteAtIndex`.

```java
class MyLinkedList {
    private static class Node {
        int val;
        Node next;
        Node(int v, Node n) { val = v; next = n; }
    }

    private final Node sentinel = new Node(0, null);           // a dummy before the first node
    private int size;

    public int get(int index) {
        if (index < 0 || index >= size) return -1;
        Node n = sentinel.next;
        for (int i = 0; i < index; i++) n = n.next;
        return n.val;
    }

    public void addAtHead(int val) { addAtIndex(0, val); }
    public void addAtTail(int val) { addAtIndex(size, val); }

    public void addAtIndex(int index, int val) {
        if (index > size) return;
        Node prev = sentinel;
        for (int i = 0; i < Math.max(0, index); i++) prev = prev.next;
        prev.next = new Node(val, prev.next);
        size++;
    }

    public void deleteAtIndex(int index) {
        if (index < 0 || index >= size) return;
        Node prev = sentinel;
        for (int i = 0; i < index; i++) prev = prev.next;
        prev.next = prev.next.next;
        size--;
    }
}
```

*Head operations O(1); index-based ones O(index); space O(n).* The sentinel means inserting or deleting at position 0 needs no special case. A tail pointer (or a doubly linked list) would make `addAtTail` O(1).

**964. Two Sum III - Data structure design**  
`add(number)` and `find(value)`: is there a pair summing to value?

```java
class TwoSum {
    private final Map<Integer, Integer> count = new HashMap<>();

    public void add(int number) { count.merge(number, 1, Integer::sum); }

    public boolean find(int value) {
        for (Map.Entry<Integer, Integer> e : count.entrySet()) {
            long need = (long) value - e.getKey();
            if (need != (int) need) continue;                  // outside the int range: can't have been added
            if (need == e.getKey() ? e.getValue() > 1 : count.containsKey((int) need)) return true;
        }
        return false;
    }
}
```

*`add` O(1), `find` O(n) for n distinct numbers; space O(n).* The trade-off goes the other way if `find` is far more common: store every pairwise sum on `add` (O(n)) and make `find` an O(1) lookup.

**965. Design Circular Queue**  
A fixed-capacity FIFO queue on a ring buffer.

```java
class MyCircularQueue {
    private final int[] data;
    private int head, size;

    public MyCircularQueue(int k) { data = new int[k]; }

    public boolean enQueue(int value) {
        if (isFull()) return false;
        data[(head + size) % data.length] = value;
        size++;
        return true;
    }

    public boolean deQueue() {
        if (isEmpty()) return false;
        head = (head + 1) % data.length;
        size--;
        return true;
    }

    public int Front() { return isEmpty() ? -1 : data[head]; }
    public int Rear() { return isEmpty() ? -1 : data[(head + size - 1) % data.length]; }
    public boolean isEmpty() { return size == 0; }
    public boolean isFull() { return size == data.length; }
}
```

*Every operation O(1), space O(k).* Keeping `size` next to `head` makes "full" and "empty" unambiguous, where a head/tail pair alone would look the same in both states. (`Front` and `Rear` are capitalised to match the problem's interface.)

**966. Design Circular Deque**  
A fixed-capacity double-ended queue.

```java
class MyCircularDeque {
    private final int[] data;
    private int head, size;

    public MyCircularDeque(int k) { data = new int[k]; }

    public boolean insertFront(int value) {
        if (isFull()) return false;
        head = (head - 1 + data.length) % data.length;          // step back, wrapping around
        data[head] = value;
        size++;
        return true;
    }

    public boolean insertLast(int value) {
        if (isFull()) return false;
        data[(head + size) % data.length] = value;
        size++;
        return true;
    }

    public boolean deleteFront() {
        if (isEmpty()) return false;
        head = (head + 1) % data.length;
        size--;
        return true;
    }

    public boolean deleteLast() {
        if (isEmpty()) return false;
        size--;
        return true;
    }

    public int getFront() { return isEmpty() ? -1 : data[head]; }
    public int getRear() { return isEmpty() ? -1 : data[(head + size - 1) % data.length]; }
    public boolean isEmpty() { return size == 0; }
    public boolean isFull() { return size == data.length; }
}
```

*Every operation O(1), space O(k).* This is how `java.util.ArrayDeque` works inside, except that it grows its array instead of refusing inserts.

**967. Design Browser History**  
`visit(url)`, `back(steps)` and `forward(steps)`.

```java
class BrowserHistory {
    private final List<String> pages = new ArrayList<>();
    private int current = 0, last = 0;                         // pages[0..last] is the live history

    public BrowserHistory(String homepage) { pages.add(homepage); }

    public void visit(String url) {
        current++;
        if (current == pages.size()) pages.add(url); else pages.set(current, url);
        last = current;                                        // forward history is discarded
    }

    public String back(int steps) { current = Math.max(0, current - steps); return pages.get(current); }
    public String forward(int steps) { current = Math.min(last, current + steps); return pages.get(current); }
}
```

*Every operation O(1), space O(n).* An array with a cursor beats two stacks here: `back(steps)` jumps directly instead of popping `steps` times. Old forward entries are overwritten in place, not deleted.

**968. Logger Rate Limiter**  
Print a message only if it wasn't printed in the last 10 seconds.

```java
class Logger {
    private final Map<String, Integer> nextAllowed = new HashMap<>();

    public boolean shouldPrintMessage(int timestamp, String message) {
        Integer next = nextAllowed.get(message);
        if (next != null && timestamp < next) return false;
        nextAllowed.put(message, timestamp + 10);
        return true;
    }
}
```

*O(1) per call, space O(distinct messages).* The map grows without bound. A long-running service would also evict entries older than 10 seconds, for example with a queue of (time, message) pairs.

**969. Design Hit Counter**  
Count hits in the past 5 minutes (300 seconds), with non-decreasing timestamps.

```java
class HitCounter {
    private final int[] times = new int[300], hits = new int[300];   // one slot per second of the window

    public void hit(int timestamp) {
        int i = timestamp % 300;
        if (times[i] != timestamp) { times[i] = timestamp; hits[i] = 0; }   // the slot held an older second
        hits[i]++;
    }

    public int getHits(int timestamp) {
        int total = 0;
        for (int i = 0; i < 300; i++) if (timestamp - times[i] < 300) total += hits[i];
        return total;
    }
}
```

*`hit` O(1), `getHits` O(300) = O(1); space O(300).* Memory is fixed however many hits arrive, unlike a queue of timestamps. That matters when one second can bring millions of hits.

**970. Moving Average from Data Stream**  
Average of the last `size` values.

```java
class MovingAverage {
    private final int[] window;
    private int count, pos;
    private long sum;

    public MovingAverage(int size) { window = new int[size]; }

    public double next(int val) {
        if (count < window.length) count++;
        else sum -= window[pos];                               // the oldest value leaves
        window[pos] = val;
        sum += val;
        pos = (pos + 1) % window.length;
        return (double) sum / count;
    }
}
```

*O(1) per call, space O(size).* A running sum over a ring buffer. A `long` sum avoids overflow over a large window.

**971. Design Underground System**  
Record check-ins and check-outs; report average travel time between two stations.

```java
class UndergroundSystem {
    private final Map<Integer, String> fromStation = new HashMap<>();
    private final Map<Integer, Integer> fromTime = new HashMap<>();
    private final Map<String, long[]> routes = new HashMap<>();       // "A,B" -> {total time, trips}

    public void checkIn(int id, String stationName, int t) {
        fromStation.put(id, stationName);
        fromTime.put(id, t);
    }

    public void checkOut(int id, String stationName, int t) {
        long[] stats = routes.computeIfAbsent(fromStation.remove(id) + "," + stationName, k -> new long[2]);
        stats[0] += t - fromTime.remove(id);
        stats[1]++;
    }

    public double getAverageTime(String startStation, String endStation) {
        long[] stats = routes.get(startStation + "," + endStation);
        return (double) stats[0] / stats[1];
    }
}
```

*Every operation O(1) on average (plus the station-name length for the key), space O(riders + routes).* Each route keeps only a running total and a count, not every trip. The comma is a safe separator because station names are letters and digits.

**972. All O`one Data Structure**  
`inc(key)`, `dec(key)`, `getMaxKey()`, `getMinKey()`, all O(1).

```java
class AllOne {
    private static class Bucket {
        final int count;
        final Set<String> keys = new LinkedHashSet<>();
        Bucket prev, next;
        Bucket(int c) { count = c; }
    }

    private final Bucket head = new Bucket(0), tail = new Bucket(0);   // counts increase from head to tail
    private final Map<String, Bucket> where = new HashMap<>();

    public AllOne() { head.next = tail; tail.prev = head; }

    public void inc(String key) {
        Bucket cur = where.getOrDefault(key, head);
        Bucket next = cur.next;
        if (next == tail || next.count != cur.count + 1) next = insertAfter(cur, cur.count + 1);
        next.keys.add(key);
        where.put(key, next);
        if (cur != head) removeKey(cur, key);
    }

    public void dec(String key) {
        Bucket cur = where.get(key);
        if (cur.count == 1) where.remove(key);
        else {
            Bucket prev = cur.prev;
            if (prev == head || prev.count != cur.count - 1) prev = insertAfter(cur.prev, cur.count - 1);
            prev.keys.add(key);
            where.put(key, prev);
        }
        removeKey(cur, key);
    }

    public String getMaxKey() { return tail.prev == head ? "" : tail.prev.keys.iterator().next(); }
    public String getMinKey() { return head.next == tail ? "" : head.next.keys.iterator().next(); }

    private Bucket insertAfter(Bucket b, int count) {
        Bucket n = new Bucket(count);
        n.prev = b; n.next = b.next; b.next.prev = n; b.next = n;
        return n;
    }

    private void removeKey(Bucket b, String key) {
        b.keys.remove(key);
        if (b.keys.isEmpty()) { b.prev.next = b.next; b.next.prev = b.prev; }
    }
}
```

*Every operation O(1) on average, space O(n).* A count changes by exactly one, so a key only moves to a neighbouring bucket, which is created if it doesn't exist. The list of buckets stays sorted by count, so the min and max are at its two ends. `LinkedHashSet` makes `iterator().next()` O(1), where a `HashSet` may scan empty table slots.

**973. Design Skiplist**  
`search`, `add` and `erase` in O(log n) expected, without library structures.

```java
class Skiplist {
    private static final int MAX_LEVEL = 16;

    private static class Node {
        final int val;
        final Node[] next;
        Node(int v, int levels) { val = v; next = new Node[levels]; }
    }

    private final Node head = new Node(-1, MAX_LEVEL);
    private final Random random = new Random();

    public boolean search(int target) {
        Node cur = head;
        for (int l = MAX_LEVEL - 1; l >= 0; l--)
            while (cur.next[l] != null && cur.next[l].val < target) cur = cur.next[l];   // go right, then down
        cur = cur.next[0];
        return cur != null && cur.val == target;
    }

    public void add(int num) {
        Node[] update = predecessors(num);
        int levels = 1;
        while (levels < MAX_LEVEL && random.nextBoolean()) levels++;   // each extra level with probability 1/2
        Node n = new Node(num, levels);
        for (int l = 0; l < levels; l++) { n.next[l] = update[l].next[l]; update[l].next[l] = n; }
    }

    public boolean erase(int num) {
        Node[] update = predecessors(num);
        Node target = update[0].next[0];
        if (target == null || target.val != num) return false;
        for (int l = 0; l < target.next.length; l++) update[l].next[l] = target.next[l];
        return true;
    }

    private Node[] predecessors(int num) {                     // last node < num on every level
        Node[] update = new Node[MAX_LEVEL];
        Node cur = head;
        for (int l = MAX_LEVEL - 1; l >= 0; l--) {
            while (cur.next[l] != null && cur.next[l].val < num) cur = cur.next[l];
            update[l] = cur;
        }
        return update;
    }
}
```

*O(log n) expected per operation, space O(n) expected.* Each level holds about half the nodes of the level below, so a search drops down O(log n) levels and moves right O(1) times per level on average. It works like a balanced tree without rotations, which is why `ConcurrentSkipListMap` uses it: concurrent updates are simpler than rebalancing a tree.

**974. Design Tic-Tac-Toe**  
`move(row, col, player)` on an n × n board returns the winner, if any, in O(1).

```java
class TicTacToe {
    private final int n;
    private final int[] rows, cols;
    private int diag, anti;

    public TicTacToe(int n) { this.n = n; rows = new int[n]; cols = new int[n]; }

    public int move(int row, int col, int player) {
        int v = player == 1 ? 1 : -1;                          // player 1 adds, player 2 subtracts
        rows[row] += v;
        cols[col] += v;
        if (row == col) diag += v;
        if (row + col == n - 1) anti += v;
        boolean won = Math.abs(rows[row]) == n || Math.abs(cols[col]) == n || Math.abs(diag) == n || Math.abs(anti) == n;
        return won ? player : 0;
    }
}
```

*O(1) per move, space O(n).* A line can only reach ±n when every cell in it belongs to the same player. Storing the board is unnecessary, because moves are guaranteed valid.

**975. Design Snake Game**  
Move the snake on a grid, growing when it eats food; return the score or −1 on game over.

```java
class SnakeGame {
    private final int width, height;
    private final int[][] food;
    private int foodIndex, score;
    private final Deque<Integer> body = new ArrayDeque<>();    // cells as r * width + c, head first
    private final Set<Integer> occupied = new HashSet<>();

    public SnakeGame(int width, int height, int[][] food) {
        this.width = width;
        this.height = height;
        this.food = food;
        body.add(0);
        occupied.add(0);
    }

    public int move(String direction) {
        int head = body.peekFirst(), r = head / width, c = head % width;
        switch (direction) {
            case "U": r--; break;
            case "D": r++; break;
            case "L": c--; break;
            default: c++;
        }
        if (r < 0 || c < 0 || r >= height || c >= width) return -1;
        boolean eats = foodIndex < food.length && food[foodIndex][0] == r && food[foodIndex][1] == c;
        if (eats) { foodIndex++; score++; }
        else occupied.remove(body.pollLast());                 // the tail moves out of the way first
        int next = r * width + c;
        if (occupied.contains(next)) return -1;
        body.addFirst(next);
        occupied.add(next);
        return score;
    }
}
```

*O(1) per move, space O(length of the snake).* The deque handles the head and tail movement, and the set answers "did it hit itself?" in O(1). The tail is removed before the collision check because the head may move into the cell the tail just left.

**976. Stock Price Fluctuation**  
Prices arrive out of order and may be corrected. Report the latest, maximum and minimum price.

```java
class StockPrice {
    private final Map<Integer, Integer> priceAt = new HashMap<>();
    private final TreeMap<Integer, Integer> priceCount = new TreeMap<>();   // price -> how many timestamps have it
    private int latest;

    public void update(int timestamp, int price) {
        Integer old = priceAt.put(timestamp, price);
        if (old != null && priceCount.merge(old, -1, Integer::sum) == 0) priceCount.remove(old);   // the correction replaces it
        priceCount.merge(price, 1, Integer::sum);
        latest = Math.max(latest, timestamp);
    }

    public int current() { return priceAt.get(latest); }
    public int maximum() { return priceCount.lastKey(); }
    public int minimum() { return priceCount.firstKey(); }
}
```

*`update` O(log n), queries O(log n) (`current` O(1)), space O(n).* Corrections must remove the old price, and a heap can't delete from the middle cheaply. A counted `TreeMap` can. (The alternative is a heap with lazy deletion: skip tops whose price no longer matches `priceAt`.)

**977. Design a Food Rating System**  
Change ratings and return the highest-rated food of a cuisine (ties broken by name).

```java
class FoodRatings {
    private final Map<String, String> cuisineOf = new HashMap<>();
    private final Map<String, Integer> ratingOf = new HashMap<>();
    private final Map<String, TreeSet<String>> byCuisine = new HashMap<>();
    private final Comparator<String> order = (a, b) -> {
        int cmp = Integer.compare(ratingOf.get(b), ratingOf.get(a));   // higher rating first
        return cmp != 0 ? cmp : a.compareTo(b);
    };

    public FoodRatings(String[] foods, String[] cuisines, int[] ratings) {
        for (int i = 0; i < foods.length; i++) {
            cuisineOf.put(foods[i], cuisines[i]);
            ratingOf.put(foods[i], ratings[i]);
            byCuisine.computeIfAbsent(cuisines[i], k -> new TreeSet<>(order)).add(foods[i]);
        }
    }

    public void changeRating(String food, int newRating) {
        TreeSet<String> set = byCuisine.get(cuisineOf.get(food));
        set.remove(food);                                      // remove while the old rating is still in place
        ratingOf.put(food, newRating);
        set.add(food);
    }

    public String highestRated(String cuisine) { return byCuisine.get(cuisine).first(); }
}
```

*`changeRating` O(log n), `highestRated` O(log n); space O(n).* The comparator reads the current rating. Changing a rating while the food is still in the set breaks the tree's ordering, and the `remove` then fails, which is a classic bug. So remove first, update, then re-insert.

**978. Design a Number Container System**  
`change(index, number)` and `find(number)`: the smallest index holding that number.

```java
class NumberContainers {
    private final Map<Integer, Integer> numberAt = new HashMap<>();
    private final Map<Integer, TreeSet<Integer>> indicesOf = new HashMap<>();

    public void change(int index, int number) {
        Integer old = numberAt.put(index, number);
        if (old != null) indicesOf.get(old).remove(index);
        indicesOf.computeIfAbsent(number, k -> new TreeSet<>()).add(index);
    }

    public int find(int number) {
        TreeSet<Integer> s = indicesOf.get(number);
        return s == null || s.isEmpty() ? -1 : s.first();
    }
}
```

*`change` O(log n), `find` O(1) to O(log n); space O(n).* Two maps keep each other in sync: index → number for overwrites, number → sorted indices for queries.

**979. Peeking Iterator**  
Wrap an iterator to add `peek()`.

```java
class PeekingIterator implements Iterator<Integer> {
    private final Iterator<Integer> it;
    private Integer peeked;                                    // the element read ahead, if any

    public PeekingIterator(Iterator<Integer> iterator) { it = iterator; }

    public Integer peek() {
        if (peeked == null) peeked = it.next();
        return peeked;
    }

    @Override
    public Integer next() {
        if (peeked == null) return it.next();
        Integer v = peeked;
        peeked = null;
        return v;
    }

    @Override
    public boolean hasNext() { return peeked != null || it.hasNext(); }
}
```

*Every operation O(1), space O(1).* Cache one element of look-ahead. If the iterator can return `null` elements, a separate boolean flag must replace the null check.

**980. Shuffle an Array**  
`reset()` returns the original array; `shuffle()` returns a uniformly random permutation.

```java
class Solution {
    private final int[] original;
    private final Random random = new Random();

    public Solution(int[] nums) { original = nums.clone(); }

    public int[] reset() { return original.clone(); }

    public int[] shuffle() {
        int[] a = original.clone();
        for (int i = a.length - 1; i > 0; i--) {
            int j = random.nextInt(i + 1);                     // 0..i inclusive
            int t = a[i]; a[i] = a[j]; a[j] = t;
        }
        return a;
    }
}
```

*O(n) per call, space O(n).* Fisher–Yates: position i receives a uniformly chosen element from those not yet placed, which makes all n! orders equally likely. Choosing j from the whole array (`nextInt(n)`) is a common bug that biases the result.

**981. Encode and Decode TinyURL**  
Shorten a URL and expand it back.

```java
class Codec {
    private static final String ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
    private final Map<String, String> longByCode = new HashMap<>(), codeByLong = new HashMap<>();
    private final Random random = new Random();

    public String encode(String longUrl) {
        String code = codeByLong.get(longUrl);
        if (code == null) {
            do {
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < 6; i++) sb.append(ALPHABET.charAt(random.nextInt(ALPHABET.length())));
                code = sb.toString();
            } while (longByCode.containsKey(code));            // retry on a collision
            longByCode.put(code, longUrl);
            codeByLong.put(longUrl, code);
        }
        return "http://tinyurl.com/" + code;
    }

    public String decode(String shortUrl) {
        return longByCode.get(shortUrl.substring(shortUrl.lastIndexOf('/') + 1));
    }
}
```

*O(L) per call for URL length L, space O(total URLs).* Six base-62 characters give 62⁶ ≈ 5.7 × 10¹⁰ codes. Random codes can't be guessed in sequence, unlike a plain counter. The reverse map returns the same code for a repeated URL.

**982. Design a Stack With Increment Operation**  
A bounded stack with `increment(k, val)`: add val to the bottom k elements.

```java
class CustomStack {
    private final int[] stack, pending;                        // pending[i]: increment owed to elements 0..i
    private int size;

    public CustomStack(int maxSize) { stack = new int[maxSize]; pending = new int[maxSize]; }

    public void push(int x) {
        if (size == stack.length) return;
        stack[size] = x;
        pending[size] = 0;
        size++;
    }

    public int pop() {
        if (size == 0) return -1;
        int i = --size, add = pending[i];
        if (i > 0) pending[i - 1] += add;                      // pass the increment down to the rest
        return stack[i] + add;
    }

    public void increment(int k, int val) {
        if (size > 0) pending[Math.min(k, size) - 1] += val;
    }
}
```

*Every operation O(1), space O(maxSize).* Instead of touching k elements, record the increment once at the highest affected index. When that element is popped, it collects the increment and hands it down, which is lazy propagation on a stack.

**983. Product of the Last K Numbers**  
`add(num)` and `getProduct(k)`: the product of the last k numbers.

```java
class ProductOfNumbers {
    private final List<Integer> prefix = new ArrayList<>(List.of(1));   // prefix products since the last zero

    public void add(int num) {
        if (num == 0) { prefix.clear(); prefix.add(1); }       // any window containing the zero is 0
        else prefix.add(prefix.get(prefix.size() - 1) * num);
    }

    public int getProduct(int k) {
        int n = prefix.size();
        return k >= n ? 0 : prefix.get(n - 1) / prefix.get(n - 1 - k);
    }
}
```

*Both operations O(1), space O(n).* Prefix products work like prefix sums, with division in place of subtraction. Zeros would break the division, so the list restarts at each zero. A window reaching back past the restart contains that zero, so its product is 0. (The problem guarantees that products fit in an int.)

**984. Range Module**  
Track half-open ranges with `addRange`, `removeRange` and `queryRange`.

```java
class RangeModule {
    private final TreeMap<Integer, Integer> ranges = new TreeMap<>();   // disjoint [start, end), keyed by start

    public void addRange(int left, int right) {
        Map.Entry<Integer, Integer> e = ranges.floorEntry(left);
        if (e != null && e.getValue() >= left) { left = e.getKey(); right = Math.max(right, e.getValue()); }
        Map.Entry<Integer, Integer> next;
        while ((next = ranges.ceilingEntry(left)) != null && next.getKey() <= right) {   // absorb overlaps
            right = Math.max(right, next.getValue());
            ranges.remove(next.getKey());
        }
        ranges.put(left, right);
    }

    public boolean queryRange(int left, int right) {
        Map.Entry<Integer, Integer> e = ranges.floorEntry(left);
        return e != null && e.getValue() >= right;
    }

    public void removeRange(int left, int right) {
        Map.Entry<Integer, Integer> e = ranges.lowerEntry(left);
        if (e != null && e.getValue() > left) {                // a range straddling left: keep its left part
            int end = e.getValue();
            ranges.put(e.getKey(), left);
            if (end > right) ranges.put(right, end);           // ...and its right part, if it straddles both
        }
        Map.Entry<Integer, Integer> next;
        while ((next = ranges.ceilingEntry(left)) != null && next.getKey() < right) {
            ranges.remove(next.getKey());
            if (next.getValue() > right) ranges.put(right, next.getValue());
        }
    }
}
```

*O(log n) amortised per update, O(log n) per query; space O(n).* Each range is inserted once and removed at most once, so the loops do amortised constant work per call. Keeping ranges disjoint and merged makes a query one `floorEntry` lookup.

## Segment Trees, Fenwick Trees and Merge-Sort Counting

### How the Pattern Works

When an array changes *and* you need range answers (sums, minimums, counts of smaller elements), prefix sums stop working, because each update would cost O(n). These structures make both updates and queries O(log n):

- **Fenwick tree (binary indexed tree):** `tree[i]` stores the sum of a block of length `i & -i` ending at i. A prefix query walks `i -= i & -i`; an update walks `i += i & -i`. Each walk takes O(log n) steps. It's the shortest code for prefix sums with point updates, and with coordinate compression it counts "how many earlier values are smaller than x".
- **Segment tree:** a binary tree over index ranges, each node storing the answer for its range. It handles any associative operation (sum, min, max, gcd). With **lazy propagation**, a range update only tags the O(log n) nodes that cover the range and pushes the tags down when needed.
- **Merge-sort counting:** to count pairs `i < j` that satisfy a condition on values (inversions, reverse pairs), count across the two sorted halves with two pointers during the merge.

**Signals:** "update and query" mixed together, "count smaller/larger elements to the right", "number of inversions", range updates with range queries, values up to 10⁹ (compress them first).

**Why the complexity is what it is:** a Fenwick walk adds or removes the lowest set bit each step, so it takes at most log₂ n steps. A segment tree splits any query range into at most about 2 log n canonical nodes. Merge-sort counting adds O(n) work per level of the O(n log n) sort. Space is O(n) for a Fenwick tree and up to 4n for a recursive segment tree.

```java
// Template: Fenwick tree over 1-based positions
class OrderVolumeIndex {
    private final long[] tree;
    OrderVolumeIndex(int n) { tree = new long[n + 1]; }
    void add(int i, long delta) { for (; i < tree.length; i += i & -i) tree[i] += delta; }
    long prefix(int i) { long s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; }
    long range(int l, int r) { return prefix(r) - prefix(l - 1); }   // inclusive, 1-based
}
```

### Problems

**985. Range Sum Query - Mutable**  
`update(index, val)` and `sumRange(left, right)`.

```java
class NumArray {
    private final int[] nums, tree;

    public NumArray(int[] nums) {
        this.nums = nums.clone();
        tree = new int[nums.length + 1];
        for (int i = 0; i < nums.length; i++) add(i + 1, nums[i]);
    }

    public void update(int index, int val) {
        add(index + 1, val - nums[index]);                     // Fenwick trees store deltas
        nums[index] = val;
    }

    public int sumRange(int left, int right) { return prefix(right + 1) - prefix(left); }

    private void add(int i, int delta) { for (; i < tree.length; i += i & -i) tree[i] += delta; }
    private int prefix(int i) { int s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; }
}
```

*Construction O(n log n), update and query O(log n); space O(n).* A plain array has O(1) updates and O(n) queries, and prefix sums have the reverse. The Fenwick tree makes both O(log n). (It can also be built in O(n) by adding each `tree[i]` into its parent `tree[i + (i & -i)]`.)

**986. Range Sum Query 2D - Mutable**  
Point updates and rectangle sums on a matrix.

```java
class NumMatrix {
    private final int m, n;
    private final int[][] tree, grid;

    public NumMatrix(int[][] matrix) {
        m = matrix.length;
        n = matrix[0].length;
        tree = new int[m + 1][n + 1];
        grid = new int[m][n];
        for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) update(r, c, matrix[r][c]);
    }

    public void update(int row, int col, int val) {
        int delta = val - grid[row][col];
        grid[row][col] = val;
        for (int i = row + 1; i <= m; i += i & -i)
            for (int j = col + 1; j <= n; j += j & -j) tree[i][j] += delta;
    }

    public int sumRegion(int r1, int c1, int r2, int c2) {
        return prefix(r2 + 1, c2 + 1) - prefix(r1, c2 + 1) - prefix(r2 + 1, c1) + prefix(r1, c1);
    }

    private int prefix(int r, int c) {
        int s = 0;
        for (int i = r; i > 0; i -= i & -i) for (int j = c; j > 0; j -= j & -j) s += tree[i][j];
        return s;
    }
}
```

*Update and query O(log m · log n), space O(m·n).* A Fenwick tree of Fenwick trees. The rectangle sum uses the same inclusion–exclusion as the immutable 2D prefix sum.

**987. Count of Smaller Numbers After Self**  
For each element, count the smaller elements to its right.

```java
public List<Integer> countSmaller(int[] nums) {
    int[] sorted = Arrays.stream(nums).distinct().sorted().toArray();   // coordinate compression
    int[] tree = new int[sorted.length + 1];
    Integer[] result = new Integer[nums.length];
    for (int i = nums.length - 1; i >= 0; i--) {               // right to left: the tree holds the suffix
        int rank = Arrays.binarySearch(sorted, nums[i]) + 1;
        int smaller = 0;
        for (int j = rank - 1; j > 0; j -= j & -j) smaller += tree[j];
        result[i] = smaller;
        for (int j = rank; j < tree.length; j += j & -j) tree[j]++;
    }
    return Arrays.asList(result);
}
```

*Time O(n log n), space O(n).* Values are mapped to ranks so the tree size depends on n, not on the value range (which includes negatives). Scanning right to left, the tree counts the values already seen, so the prefix up to `rank − 1` gives the smaller elements to the right.

**988. Reverse Pairs**  
Count pairs `i < j` with `nums[i] > 2 · nums[j]`.

```java
public int reversePairs(int[] nums) {
    return sortAndCount(nums, new int[nums.length], 0, nums.length - 1);
}

private int sortAndCount(int[] a, int[] buf, int lo, int hi) {
    if (lo >= hi) return 0;
    int mid = (lo + hi) >>> 1;
    int count = sortAndCount(a, buf, lo, mid) + sortAndCount(a, buf, mid + 1, hi);
    for (int i = lo, j = mid + 1; i <= mid; i++) {            // both halves sorted: j only moves forward
        while (j <= hi && a[i] > 2L * a[j]) j++;
        count += j - (mid + 1);
    }
    int i = lo, j = mid + 1, k = lo;
    while (i <= mid && j <= hi) buf[k++] = a[i] <= a[j] ? a[i++] : a[j++];
    while (i <= mid) buf[k++] = a[i++];
    while (j <= hi) buf[k++] = a[j++];
    System.arraycopy(buf, lo, a, lo, hi - lo + 1);
    return count;
}
```

*Time O(n log n), space O(n).* Every pair `i < j` is split by exactly one merge step, with i on the left and j on the right. At that point both halves are sorted, so a single forward-moving pointer counts all the pairs for each i. `2L *` avoids overflow.

**989. Count of Range Sum**  
Count subarrays whose sum lies in `[lower, upper]`.

```java
public int countRangeSum(int[] nums, int lower, int upper) {
    long[] prefix = new long[nums.length + 1];
    for (int i = 0; i < nums.length; i++) prefix[i + 1] = prefix[i] + nums[i];
    return count(prefix, new long[prefix.length], 0, prefix.length - 1, lower, upper);
}

private int count(long[] p, long[] buf, int lo, int hi, int lower, int upper) {
    if (lo >= hi) return 0;
    int mid = (lo + hi) >>> 1;
    int total = count(p, buf, lo, mid, lower, upper) + count(p, buf, mid + 1, hi, lower, upper);
    for (int i = lo, a = mid + 1, b = mid + 1; i <= mid; i++) {   // right prefixes j with lower <= p[j] - p[i] <= upper
        while (a <= hi && p[a] - p[i] < lower) a++;
        while (b <= hi && p[b] - p[i] <= upper) b++;
        total += b - a;
    }
    int i = lo, j = mid + 1, k = lo;
    while (i <= mid && j <= hi) buf[k++] = p[i] <= p[j] ? p[i++] : p[j++];
    while (i <= mid) buf[k++] = p[i++];
    while (j <= hi) buf[k++] = p[j++];
    System.arraycopy(buf, lo, p, lo, hi - lo + 1);
    return total;
}
```

*Time O(n log n), space O(n).* A subarray sum is `p[j] − p[i]` with `i < j`. During the merge, both pointers into the sorted right half only move forward as `p[i]` grows, so the window `[a, b)` slides instead of being searched.

**990. Create Sorted Array through Instructions**  
Insert values one by one; each insertion costs `min(# smaller, # larger)` already present. Total cost mod 1e9+7.

```java
public int createSortedArray(int[] instructions) {
    int max = 0;
    for (int x : instructions) max = Math.max(max, x);
    int[] tree = new int[max + 1];
    long cost = 0;
    for (int i = 0; i < instructions.length; i++) {
        int x = instructions[i];
        int less = prefix(tree, x - 1), greater = i - prefix(tree, x);   // i values inserted so far
        cost += Math.min(less, greater);
        for (int j = x; j <= max; j += j & -j) tree[j]++;
    }
    return (int) (cost % 1_000_000_007);
}

private int prefix(int[] tree, int i) { int s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; }
```

*Time O(n log M), space O(M)* for maximum value M ≤ 10⁵. A Fenwick tree indexed by value answers "how many inserted values are ≤ x".

**991. Queries on a Permutation With Key**  
P = [1..m]. For each query, report its position in P, then move it to the front.

```java
public int[] processQueries(int[] queries, int m) {
    int n = queries.length;
    int[] tree = new int[n + m + 1], pos = new int[m + 1];
    for (int v = 1; v <= m; v++) { pos[v] = n + v; add(tree, pos[v], 1); }   // leave n free slots in front
    int[] result = new int[n];
    for (int i = 0; i < n; i++) {
        int v = queries[i];
        result[i] = prefix(tree, pos[v]) - 1;                  // occupied slots before v
        add(tree, pos[v], -1);
        pos[v] = n - i;                                        // next free slot at the front
        add(tree, pos[v], 1);
    }
    return result;
}

private void add(int[] tree, int i, int d) { for (; i < tree.length; i += i & -i) tree[i] += d; }
private int prefix(int[] tree, int i) { int s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; }
```

*Time O((n + m) log(n + m)), space O(n + m).* Instead of shifting elements, give each one a slot. Moving to the front takes a fresh slot before every existing one, and the position is the number of occupied slots before it.

**992. Falling Squares**  
Squares drop onto a line and stack. After each drop, report the tallest stack.

```java
private int[] tree, lazy;

public List<Integer> fallingSquares(int[][] positions) {
    TreeSet<Integer> edges = new TreeSet<>();
    for (int[] p : positions) { edges.add(p[0]); edges.add(p[0] + p[1]); }
    Map<Integer, Integer> index = new HashMap<>();
    for (int e : edges) index.put(e, index.size());            // segment i = [edge i, edge i+1)
    int n = edges.size();
    tree = new int[4 * n];
    lazy = new int[4 * n];
    List<Integer> result = new ArrayList<>();
    int best = 0;
    for (int[] p : positions) {
        int l = index.get(p[0]), r = index.get(p[0] + p[1]) - 1;
        int height = query(1, 0, n - 1, l, r) + p[1];          // lands on the tallest point below it
        raise(1, 0, n - 1, l, r, height);
        best = Math.max(best, height);
        result.add(best);
    }
    return result;
}

private int query(int node, int lo, int hi, int l, int r) {
    if (r < lo || hi < l) return 0;
    if (l <= lo && hi <= r) return tree[node];
    push(node);
    int mid = (lo + hi) >>> 1;
    return Math.max(query(2 * node, lo, mid, l, r), query(2 * node + 1, mid + 1, hi, l, r));
}

private void raise(int node, int lo, int hi, int l, int r, int h) {
    if (r < lo || hi < l) return;
    if (l <= lo && hi <= r) { tree[node] = Math.max(tree[node], h); lazy[node] = Math.max(lazy[node], h); return; }
    push(node);
    int mid = (lo + hi) >>> 1;
    raise(2 * node, lo, mid, l, r, h);
    raise(2 * node + 1, mid + 1, hi, l, r, h);
    tree[node] = Math.max(tree[2 * node], tree[2 * node + 1]);
}

private void push(int node) {                                  // hand a pending "raise to" down to the children
    for (int child = 2 * node; child <= 2 * node + 1; child++) {
        tree[child] = Math.max(tree[child], lazy[node]);
        lazy[child] = Math.max(lazy[child], lazy[node]);
    }
    lazy[node] = 0;
}
```

*Time O(n log n), space O(n).* Coordinates go up to 10⁸, so they're compressed to the 2n square edges. The new height is at least everything under the square, so "set the range to h" is the same as "raise the range to at least h". That tag combines easily under lazy propagation. (For n ≤ 1000, comparing every pair of squares in O(n²) also passes.)

**993. My Calendar III**  
After each booking, return the maximum number of overlapping bookings.

```java
class MyCalendarThree {
    private static class Node {
        int max, tag;                                          // tag: +1s that apply to this whole range
        Node left, right;
    }

    private final Node root = new Node();

    public int book(int startTime, int endTime) {
        add(root, 0, 1_000_000_000, startTime, endTime - 1);
        return root.max;
    }

    private void add(Node node, int lo, int hi, int l, int r) {
        if (r < lo || hi < l) return;
        if (l <= lo && hi <= r) { node.max++; node.tag++; return; }
        int mid = lo + (hi - lo) / 2;
        if (node.left == null) node.left = new Node();         // create children only when needed
        if (node.right == null) node.right = new Node();
        add(node.left, lo, mid, l, r);
        add(node.right, mid + 1, hi, l, r);
        node.max = node.tag + Math.max(node.left.max, node.right.max);
    }
}
```

*O(log C) per booking for coordinate range C = 10⁹; space O(n log C).* A sparse ("dynamic") segment tree creates only the nodes it visits. Tags are never pushed down: a node's max is its own tag plus the larger child max, which works because "add" commutes. (A `TreeMap` sweep adding +1/−1 is the O(n)-per-booking alternative.)

**994. Rectangle Area II**  
Total area covered by axis-aligned rectangles (mod 1e9+7).

```java
private int[] coverCount;
private long[] coveredLen;
private int[] ys;

public int rectangleArea(int[][] rectangles) {
    TreeSet<Integer> ySet = new TreeSet<>();
    for (int[] r : rectangles) { ySet.add(r[1]); ySet.add(r[3]); }
    ys = ySet.stream().mapToInt(Integer::intValue).toArray();
    if (ys.length < 2) return 0;
    Map<Integer, Integer> yIndex = new HashMap<>();
    for (int i = 0; i < ys.length; i++) yIndex.put(ys[i], i);
    List<int[]> events = new ArrayList<>();                    // {x, +1 open / -1 close, y1, y2}
    for (int[] r : rectangles) {
        if (r[1] == r[3] || r[0] == r[2]) continue;            // zero area
        events.add(new int[]{r[0], 1, r[1], r[3]});
        events.add(new int[]{r[2], -1, r[1], r[3]});
    }
    if (events.isEmpty()) return 0;
    events.sort(Comparator.comparingInt(e -> e[0]));
    int segments = ys.length - 1;                              // segment i = [ys[i], ys[i+1])
    coverCount = new int[4 * segments];
    coveredLen = new long[4 * segments];
    long area = 0;
    int prevX = events.get(0)[0];
    for (int[] e : events) {
        area = (area + coveredLen[1] * (e[0] - prevX)) % 1_000_000_007;   // strip since the last event
        prevX = e[0];
        update(1, 0, segments - 1, yIndex.get(e[2]), yIndex.get(e[3]) - 1, e[1]);
    }
    return (int) area;
}

private void update(int node, int lo, int hi, int l, int r, int delta) {
    if (r < lo || hi < l) return;
    if (l <= lo && hi <= r) coverCount[node] += delta;
    else {
        int mid = (lo + hi) >>> 1;
        update(2 * node, lo, mid, l, r, delta);
        update(2 * node + 1, mid + 1, hi, l, r, delta);
    }
    if (coverCount[node] > 0) coveredLen[node] = ys[hi + 1] - ys[lo];   // fully covered
    else coveredLen[node] = lo == hi ? 0 : coveredLen[2 * node] + coveredLen[2 * node + 1];
}
```

*Time O(n log n), space O(n).* Sweep a vertical line across x; between two events, the covered area is (covered y-length) × (x distance). The segment tree keeps the covered y-length. An open/close pair always applies the same range, so counts never need pushing down: a node is fully covered while its count is positive, and otherwise reports its children.

**995. Count Good Triplets in an Array**  
Two permutations of 0..n−1. Count triplets of values that appear in the same order in both.

```java
public long goodTriplets(int[] nums1, int[] nums2) {
    int n = nums1.length;
    int[] posIn2 = new int[n];
    for (int i = 0; i < n; i++) posIn2[nums2[i]] = i;
    int[] tree = new int[n + 1];
    long total = 0;
    for (int i = 0; i < n; i++) {                              // the value nums1[i] as the middle element
        int p = posIn2[nums1[i]];
        int leftSmaller = 0;
        for (int j = p; j > 0; j -= j & -j) leftSmaller += tree[j];   // earlier in nums1 and earlier in nums2
        int rightLarger = (n - 1 - p) - (i - leftSmaller);    // later in both
        total += (long) leftSmaller * rightLarger;
        for (int j = p + 1; j <= n; j += j & -j) tree[j]++;
    }
    return total;
}
```

*Time O(n log n), space O(n).* Relabelling each value by its position in nums2 turns it into counting increasing triplets in one array. For each middle element, multiply (smaller on its left) by (larger on its right).

**996. Longest Increasing Subsequence II**  
Longest strictly increasing subsequence where adjacent elements differ by at most k.

```java
private int[] tree;
private int size;

public int lengthOfLIS(int[] nums, int k) {
    int max = 0;
    for (int x : nums) max = Math.max(max, x);
    size = 1;
    while (size <= max) size <<= 1;
    tree = new int[2 * size];                                  // leaf v: best length ending at value v
    int best = 0;
    for (int x : nums) {
        int len = 1 + query(Math.max(0, x - k), x - 1);         // best run ending at a value in [x - k, x - 1]
        update(x, len);
        best = Math.max(best, len);
    }
    return best;
}

private void update(int i, int v) {
    i += size;
    tree[i] = Math.max(tree[i], v);
    for (i >>= 1; i >= 1; i >>= 1) tree[i] = Math.max(tree[2 * i], tree[2 * i + 1]);
}

private int query(int l, int r) {                              // max over values l..r inclusive
    int res = 0;
    for (l += size, r += size + 1; l < r; l >>= 1, r >>= 1) {
        if ((l & 1) == 1) res = Math.max(res, tree[l++]);
        if ((r & 1) == 1) res = Math.max(res, tree[--r]);
    }
    return res;
}
```

*Time O(n log M), space O(M)* for maximum value M. The gap limit breaks the patience-sorting trick, so go back to the DP `dp[x] = 1 + max dp[v]` over `v ∈ [x − k, x − 1]`. A segment tree indexed by value answers that range maximum in O(log M). This iterative bottom-up segment tree avoids recursion entirely.

**997. Count Number of Teams**  
Count triplets `i < j < k` with strictly increasing or strictly decreasing ratings.

```java
public int numTeams(int[] rating) {
    int max = 0;
    for (int r : rating) max = Math.max(max, r);
    int[] left = new int[max + 1], right = new int[max + 1];
    for (int r : rating) add(right, r, 1);
    int teams = 0;
    for (int r : rating) {                                     // r as the middle soldier
        add(right, r, -1);
        int leftLess = prefix(left, r - 1), leftMore = prefix(left, max) - prefix(left, r);
        int rightLess = prefix(right, r - 1), rightMore = prefix(right, max) - prefix(right, r);
        teams += leftLess * rightMore + leftMore * rightLess;
        add(left, r, 1);
    }
    return teams;
}

private void add(int[] tree, int i, int d) { for (; i < tree.length; i += i & -i) tree[i] += d; }
private int prefix(int[] tree, int i) { int s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; }
```

*Time O(n log M), space O(M).* Fix the middle soldier; each smaller one on the left can combine with each larger one on the right, and the same for the decreasing direction. Two Fenwick trees count each side. Counting with plain loops instead is O(n²), which also passes for n ≤ 1000.

**998. Peaks in Array**  
Point updates and queries for the number of peaks strictly inside `[l, r]`.

```java
public List<Integer> countOfPeaks(int[] nums, int[][] queries) {
    int n = nums.length;
    int[] tree = new int[n + 1];                               // tree position i + 1 marks a peak at i
    for (int i = 1; i < n - 1; i++) if (isPeak(nums, i)) add(tree, i + 1, 1);
    List<Integer> result = new ArrayList<>();
    for (int[] q : queries) {
        if (q[0] == 1) {
            int l = q[1], r = q[2];                            // the ends can't be peaks of the subarray
            result.add(r - l < 2 ? 0 : prefix(tree, r) - prefix(tree, l + 1));
        } else {
            int idx = q[1], from = Math.max(1, idx - 1), to = Math.min(n - 2, idx + 1);
            for (int i = from; i <= to; i++) if (isPeak(nums, i)) add(tree, i + 1, -1);
            nums[idx] = q[2];
            for (int i = from; i <= to; i++) if (isPeak(nums, i)) add(tree, i + 1, 1);
        }
    }
    return result;
}

private boolean isPeak(int[] a, int i) { return a[i] > a[i - 1] && a[i] > a[i + 1]; }
private void add(int[] tree, int i, int d) { for (; i < tree.length; i += i & -i) tree[i] += d; }
private int prefix(int[] tree, int i) { int s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; }
```

*O(log n) per query and update, O(n log n) to build; space O(n).* A change at idx can only alter the peak status of idx − 1, idx and idx + 1. So an update removes their old flags, applies the change and adds the new flags.

**999. Handling Sum Queries After Update**  
Flip a range of a 0/1 array `nums1`; add `p · nums1[i]` to every `nums2[i]`; report the sum of nums2.

```java
private int[] ones;
private boolean[] flipped;

public long[] handleQuery(int[] nums1, int[] nums2, int[][] queries) {
    int n = nums1.length;
    ones = new int[4 * n];
    flipped = new boolean[4 * n];
    build(1, 0, n - 1, nums1);
    long sum = 0;
    for (int x : nums2) sum += x;
    List<Long> out = new ArrayList<>();
    for (int[] q : queries) {
        if (q[0] == 1) toggle(1, 0, n - 1, q[1], q[2]);
        else if (q[0] == 2) sum += (long) q[1] * ones[1];      // only the total of nums2 is ever asked for
        else out.add(sum);
    }
    return out.stream().mapToLong(Long::longValue).toArray();
}

private void build(int node, int lo, int hi, int[] a) {
    if (lo == hi) { ones[node] = a[lo]; return; }
    int mid = (lo + hi) >>> 1;
    build(2 * node, lo, mid, a);
    build(2 * node + 1, mid + 1, hi, a);
    ones[node] = ones[2 * node] + ones[2 * node + 1];
}

private void apply(int node, int lo, int hi) {                 // flip a whole range: ones become zeros
    ones[node] = (hi - lo + 1) - ones[node];
    flipped[node] = !flipped[node];
}

private void toggle(int node, int lo, int hi, int l, int r) {
    if (r < lo || hi < l) return;
    if (l <= lo && hi <= r) { apply(node, lo, hi); return; }
    int mid = (lo + hi) >>> 1;
    if (flipped[node]) { apply(2 * node, lo, mid); apply(2 * node + 1, mid + 1, hi); flipped[node] = false; }
    toggle(2 * node, lo, mid, l, r);
    toggle(2 * node + 1, mid + 1, hi, l, r);
    ones[node] = ones[2 * node] + ones[2 * node + 1];
}
```

*O(log n) per flip, O(1) per type-2 and type-3 query; space O(n).* Type-2 queries add `p × (number of ones)` to the total, so the only thing to maintain is the count of ones under range flips. A flip tag is lazy propagation in its simplest form: flipping twice cancels, and a node's count becomes its length minus the count.

**1000. Number of Pairs Satisfying Inequality**  
Count `i < j` with `nums1[i] − nums1[j] ≤ nums2[i] − nums2[j] + diff`.

```java
public long numberOfPairs(int[] nums1, int[] nums2, int diff) {
    final int OFFSET = 30_001;                                 // shifts values in [-30000, 30000] to positive indices
    int[] tree = new int[60_004];
    long pairs = 0;
    for (int j = 0; j < nums1.length; j++) {
        int d = nums1[j] - nums2[j];
        for (int i = d + diff + OFFSET; i > 0; i -= i & -i) pairs += tree[i];   // earlier d[i] <= d[j] + diff
        for (int i = d + OFFSET; i < tree.length; i += i & -i) tree[i]++;
    }
    return pairs;
}
```

*Time O(n log V), space O(V)* for the value range V. Moving the terms around gives `d[i] ≤ d[j] + diff`, where `d = nums1 − nums2`, which is "count earlier values at most x": one Fenwick query and one update per element. The values are bounded (±2·10⁴ for d, ±10⁴ for diff), so an offset replaces coordinate compression.

## Conclusion

A thousand problems sounds like a thousand things to memorise. It isn't: it's 29 patterns, each applied a few dozen times. After the first ten problems in a section, the next ten feel like variations, because they are. The goal of the practice is that moment of recognition: reading "the longest substring such that..." and thinking "sliding window" before you've finished the sentence.

A study plan that works for most people:

1. **Weeks 1–2: the foundations.** Arrays and Hashing, Two Pointers, Sliding Window, Binary Search, Prefix Sums. These show up inside almost every other pattern, so get them fluent first.
2. **Weeks 3–4: linear structures.** Linked Lists, Stacks, Monotonic Stack and Queue, Intervals, Heaps.
3. **Weeks 5–6: trees and graphs.** Tree DFS and BFS, BSTs, Tries, then graph BFS/DFS, Topological Sort, Union-Find and Shortest Paths.
4. **Weeks 7–8: search and optimisation.** Backtracking, then both Dynamic Programming sections, then Greedy. Write the brute-force recursion before the DP table each time; the table is just that recursion with its answers saved.
5. **Week 9: the specialists.** Bit Manipulation, Math, String matching, Matrix simulation, Design and Segment/Fenwick Trees.
6. **After that: mixed practice.** Pick problems at random so the pattern isn't given away by the section heading, and time yourself.

For every problem, say the complexity out loud and explain where it comes from: which loop, which data structure, how deep the recursion goes. An interviewer who hears "O(n log n) because each of the n elements is pushed and popped from a heap of size up to n" knows you understand the solution rather than recall it.

## Sources

- [LeetCode Problem Set](https://leetcode.com/problemset/): the full problem statements, constraints and examples for every problem named here
- [Java SE 17 API: HashMap](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/HashMap.html)
- [Java SE 17 API: TreeMap](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/TreeMap.html)
- [Java SE 17 API: PriorityQueue](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/PriorityQueue.html)
- [Java SE 17 API: ArrayDeque](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/ArrayDeque.html)
- [Java SE 17 API: Arrays](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Arrays.html)
- [cp-algorithms: Prefix function and Knuth-Morris-Pratt](https://cp-algorithms.com/string/prefix-function.html)
- [cp-algorithms: Z-function](https://cp-algorithms.com/string/z-function.html)
- [cp-algorithms: Disjoint Set Union](https://cp-algorithms.com/data_structures/disjoint_set_union.html)
- [cp-algorithms: Segment Tree](https://cp-algorithms.com/data_structures/segment_tree.html)
- [cp-algorithms: Fenwick Tree](https://cp-algorithms.com/data_structures/fenwick.html)
- [cp-algorithms: Dijkstra's algorithm](https://cp-algorithms.com/graph/dijkstra.html)
