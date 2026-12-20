#!/usr/bin/env python3
"""Compile and run every complete Java program in a Markdown article.

A complete program is a ```java block that declares `public class X` and a
`main` method. Each one is written to its own directory as X.java, compiled
with javac and run with `java -cp . X`, using the newest JDK found on the
machine (or --java-home).

Usage: check_java_snippets.py <article.md> [--java-home <path>] [--workdir <dir>] [--timeout 30]
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile
import textwrap


def java_version(home):
    exe = os.path.join(home, "bin", "java")
    if not os.access(exe, os.X_OK):
        return None
    try:
        out = subprocess.run([exe, "-version"], capture_output=True, text=True, timeout=20).stderr
    except Exception:
        return None
    m = re.search(r'version "([^"]+)"', out)
    if not m:
        return None
    parts = m.group(1).split(".")
    try:
        major = int(parts[1]) if parts[0] == "1" else int(re.match(r"\d+", parts[0]).group())
    except (ValueError, AttributeError, IndexError):
        return None
    return major, m.group(1)


def candidate_homes():
    homes = []
    if os.environ.get("JAVA_HOME"):
        homes.append(os.environ["JAVA_HOME"])
    try:
        out = subprocess.run(["/usr/libexec/java_home", "-V"], capture_output=True, text=True, timeout=20)
        homes += re.findall(r"(/\S+/Contents/Home)\s*$", out.stderr + out.stdout, re.M)
    except Exception:
        pass
    for pattern in [
        "/opt/homebrew/Cellar/openjdk*/*/libexec/openjdk.jdk/Contents/Home",
        "/usr/local/Cellar/openjdk*/*/libexec/openjdk.jdk/Contents/Home",
        "/Library/Java/JavaVirtualMachines/*/Contents/Home",
        os.path.expanduser("~/Library/Java/JavaVirtualMachines/*/Contents/Home"),
        os.path.expanduser("~/.sdkman/candidates/java/*"),
        "/usr/lib/jvm/*",
    ]:
        homes += glob.glob(pattern)
    for rc in ["~/.zshrc", "~/.zprofile", "~/.zshenv", "~/.bashrc", "~/.bash_profile"]:
        rc = os.path.expanduser(rc)
        if os.path.isfile(rc):
            for m in re.finditer(r'^\s*export\s+JAVA_HOME="?([^"\n$`]+)"?\s*$', open(rc).read(), re.M):
                homes.append(m.group(1).strip())
    seen, unique = set(), []
    for h in homes:
        real = os.path.realpath(h)
        if real not in seen:
            seen.add(real)
            unique.append(h)
    return unique


def pick_jdk(forced):
    if forced:
        v = java_version(forced)
        if not v:
            sys.exit(f"--java-home {forced} has no working bin/java")
        return forced, v
    found = [(java_version(h), h) for h in candidate_homes()]
    found = [(v, h) for v, h in found if v]
    if not found:
        sys.exit("No JDK found. Pass --java-home.")
    found.sort(key=lambda x: x[0][0], reverse=True)
    print("JDKs found: " + ", ".join(f"{v[1]} ({h})" for v, h in found))
    (v, h) = found[0]
    return h, v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("article")
    ap.add_argument("--java-home")
    ap.add_argument("--workdir")
    ap.add_argument("--timeout", type=int, default=30, help="seconds per program run")
    args = ap.parse_args()

    text = open(args.article, encoding="utf-8").read()
    blocks = [textwrap.dedent(b) for b in
              re.findall(r"^[ \t]*```java[^\n]*\n(.*?)^[ \t]*```", text, re.S | re.M)]
    programs, fragments = [], 0
    for b in blocks:
        m = re.search(r"\bpublic\s+(?:final\s+)?class\s+(\w+)", b)
        if m and re.search(r"\bstatic\s+void\s+main\s*\(", b):
            programs.append((m.group(1), b))
        else:
            fragments += 1

    home, (major, full) = pick_jdk(args.java_home)
    print(f"Using JDK {full} at {home}")
    print(f"{len(blocks)} java blocks: {len(programs)} complete programs, {fragments} fragments (check fragments by hand)\n")

    workdir = args.workdir or tempfile.mkdtemp(prefix="java-snippets-")
    javac = os.path.join(home, "bin", "javac")
    java = os.path.join(home, "bin", "java")
    failures = 0
    names = {}
    for name, code in programs:
        names[name] = names.get(name, 0) + 1
        d = os.path.join(workdir, name if names[name] == 1 else f"{name}_{names[name]}")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, name + ".java"), "w", encoding="utf-8").write(code)
        print(f"=== {name}")
        c = subprocess.run([javac, "-Xlint:none", "-d", ".", name + ".java"], cwd=d, capture_output=True, text=True)
        if c.returncode != 0:
            failures += 1
            print("COMPILE FAILED\n" + c.stdout + c.stderr)
            continue
        try:
            r = subprocess.run([java, "-cp", ".", name], cwd=d, capture_output=True, text=True, timeout=args.timeout)
            print(r.stdout.rstrip())
            if r.returncode != 0:
                failures += 1
                print(f"EXIT {r.returncode}\n{r.stderr.rstrip()}")
        except subprocess.TimeoutExpired:
            failures += 1
            print(f"TIMED OUT after {args.timeout}s")
        print()

    print(f"Sources kept in {workdir}")
    print(f"{len(programs) - failures}/{len(programs)} programs compiled and ran cleanly")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
