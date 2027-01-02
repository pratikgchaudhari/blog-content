#!/usr/bin/env python3
"""Validate a blog-content article: frontmatter, naming, body structure.

Usage: validate_article.py <path/to/slug/slug.md> [--repo <repo-root>] [--today yyyy-mm-dd]

Exits 1 when there are errors. Warnings are printed but don't fail the check.
"""
import argparse
import datetime as dt
import glob
import os
import re
import sys

EXPECTED_ORDER = ["title", "date", "summary", "tag", "draft", "related"]
REQUIRED = ["title", "date", "summary", "tag", "draft"]
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FOOTER_PATTERNS = [
    r"thanks? (you )?for reading",
    r"happy (coding|learning|hacking)",
    r"until next time",
    r"stay tuned",
    r"follow me on",
    r"subscribe to (my|the) newsletter",
    r"if you (liked|enjoyed) this (article|post)",
]
# Prose that points at another post ("my post on ...", "a separate article ...").
REFERENCE_RE = re.compile(
    r"\b(?:my|separate|another|companion|earlier|previous|dedicated) (?:blog )?(?:post|article)s?\b"
    r"|\b(?:the|a) (?:post|article) [\"*]",
    re.I,
)
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)[^)]*\)")


def post_titles(repo):
    """Map slug -> title for every post (<folder>/<slug>.md) in the repo."""
    titles = {}
    for f in glob.glob(os.path.join(repo, "*", "*.md")):
        name = os.path.basename(f)
        if name.upper() in ("README.MD", "CLAUDE.MD", "AGENTS.MD", "SKILL.MD"):
            continue
        m = re.search(r"^title:\s*(.+)$", open(f, encoding="utf-8").read(), re.M)
        titles[os.path.splitext(name)[0]] = m.group(1).strip().strip("\"'") if m else ""
    return titles


def parse_frontmatter(text):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, None, "file must start with a '---' frontmatter line"
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fm_lines = lines[1:i]
            body = "\n".join(lines[i + 1:])
            fields = []
            for ln in fm_lines:
                if not ln.strip():
                    continue
                m = re.match(r"^([A-Za-z_][\w-]*):\s?(.*)$", ln)
                if m:
                    fields.append((m.group(1), m.group(2).strip()))
                else:
                    fields.append((None, ln))
            return fields, body, None
    return None, None, "frontmatter is not closed with a second '---' line"


def strip_code(body):
    """Return body lines with fenced code blocks blanked out, plus fence balance."""
    out, in_fence, fence_count = [], False, 0
    for ln in body.split("\n"):
        if re.match(r"^\s*(```|~~~)", ln):
            fence_count += 1
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else ln)
    return out, fence_count % 2 == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--repo", help="repo root (default: parent of the article's folder)")
    ap.add_argument("--today", help="expected date (default: today's local date)")
    args = ap.parse_args()

    path = os.path.abspath(args.path)
    if os.path.isdir(path):
        path = os.path.join(path, os.path.basename(path) + ".md")
    if not os.path.isfile(path):
        print(f"ERROR: {path} not found")
        return 1

    folder = os.path.dirname(path)
    slug = os.path.basename(folder)
    repo = os.path.abspath(args.repo) if args.repo else os.path.dirname(folder)
    today = args.today or dt.date.today().isoformat()

    errors, warnings = [], []
    err, warn = errors.append, warnings.append

    # ---- naming
    if os.path.splitext(os.path.basename(path))[0] != slug:
        err(f"file name '{os.path.basename(path)}' must match its folder '{slug}' (<slug>/<slug>.md)")
    if not SLUG_RE.match(slug):
        err(f"slug '{slug}' must be lowercase words joined by hyphens")
    same_name = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in files:
            if f == os.path.basename(path) and os.path.join(root, f) != path:
                same_name.append(os.path.relpath(os.path.join(root, f), repo))
    if same_name:
        err(f"another file has the same name and would overwrite it on deploy: {same_name}")

    text = open(path, encoding="utf-8").read()
    fields, body, problem = parse_frontmatter(text)
    if problem:
        err(problem)
        report(path, errors, warnings)
        return 1

    # The deploy flattens folders, so a post's slug on the site is its file name.
    titles = post_titles(repo)

    # ---- frontmatter
    keys = [k for k, _ in fields if k]
    for k, v in fields:
        if k is None:
            err(f"unparseable frontmatter line: {v!r}")
    fm = {}
    for k, v in fields:
        if k:
            if k in fm:
                err(f"duplicate frontmatter key '{k}'")
            fm[k] = v
    for k in REQUIRED:
        if k not in fm:
            err(f"missing frontmatter field '{k}'")
    if "related" not in fm:
        warn("no 'related' field (included by default in recent posts)")
    unknown = [k for k in keys if k not in EXPECTED_ORDER]
    if unknown:
        warn(f"unexpected frontmatter fields: {unknown}")
    known = [k for k in keys if k in EXPECTED_ORDER]
    if known != sorted(known, key=EXPECTED_ORDER.index):
        warn(f"field order is {known}; expected {[k for k in EXPECTED_ORDER if k in known]}")

    title = fm.get("title", "")
    if title:
        quoted = len(title) >= 2 and title[0] == title[-1] and title[0] in "\"'"
        if ": " in title and not quoted:
            err("title contains ': ', which strict YAML parsers reject; wrap it in double quotes")
        if title.startswith(("#", "*", "&", "!", "[", "{", "@", "`")) and not quoted:
            err("title starts with a YAML indicator character (strict parsers reject it); wrap it in double quotes")
    date = fm.get("date", "")
    if date:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            err(f"date '{date}' must be yyyy-mm-dd")
        elif date != today:
            warn(f"date is {date}, today is {today} (fine for an update to an older post)")
    summary = fm.get("summary", "")
    if "summary" in fm and not summary:
        err("summary is empty")
    if "\n" in summary:
        err("summary must be one line")
    tag = fm.get("tag", "")
    if "tag" in fm:
        tags = [t.strip() for t in tag.split(",") if t.strip()]
        if not tags:
            err("tag is empty")
        if len(tags) > 5:
            err(f"{len(tags)} tags; the maximum is five")
        upper = [t for t in tags if t != t.lower()]
        if upper:
            err(f"tags must be lowercase: {upper}")
    if "draft" in fm and fm["draft"] not in ("false", "true"):
        err(f"draft must be true or false, got '{fm['draft']}'")
    elif fm.get("draft") == "true":
        warn("draft: true (the post won't be visible)")
    if "related" in fm:
        rel = fm["related"]
        if " " in rel:
            err("related must be comma-separated with no spaces")
        slugs = [s.strip() for s in rel.split(",") if s.strip()]
        if not slugs:
            err("related is empty")
        if slug in slugs:
            err("related lists the article itself")
        if len(slugs) != len(set(slugs)):
            err("related has duplicates")
        missing = [s for s in slugs if s not in titles]
        if missing:
            err(f"related slugs with no matching post file (<slug>.md) in the repo: {missing}")
        if len(slugs) > 6:
            warn(f"{len(slugs)} related posts; recent posts list 3-6")

    # ---- body
    lines, balanced = strip_code(body)
    if not balanced:
        err("unbalanced code fences (odd number of ``` lines)")
    for i, ln in enumerate(lines):
        if re.match(r"^#\s", ln):
            err(f"body has an H1 heading (the title comes from frontmatter): {ln.strip()!r}")
    headings = [ln for ln in lines if re.match(r"^#{2,6}\s", ln)]
    if not headings:
        warn("body has no ## headings")
    elif headings[0].strip() != "## Introduction":
        warn(f"first heading is {headings[0].strip()!r}; recent posts open with '## Introduction'")
    tail = "\n".join(ln for ln in lines[-40:]).lower()
    for pat in FOOTER_PATTERNS:
        if re.search(pat, tail):
            err(f"looks like a footer/sign-off near the end (matched '{pat}')")
    prose = "\n".join(lines)
    for m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)", prose):
        src = m.group(1)
        prefix = f"/images/posts/{slug}/"
        if src.startswith(prefix):
            if not os.path.isfile(os.path.join(folder, src[len(prefix):])):
                err(f"image {src} has no file in {slug}/")
        elif not src.startswith(("http://", "https://")):
            warn(f"image path {src} doesn't use /images/posts/{slug}/<file>")
    # ---- links to other posts: the site serves a post at /blog/<slug>
    for m in LINK_RE.finditer(prose):
        url = m.group(3)
        # the site renders headings without id attributes and escapes raw HTML, so #fragments never resolve
        if not m.group(1) and (url.startswith("#") or (url.startswith("/blog/") and "#" in url)):
            err(f"link {url} uses a #fragment, but the site gives headings no ids: name the section in text instead")
        if m.group(1) or not url.startswith("/blog/"):
            continue
        target = url[len("/blog/"):].split("#")[0].rstrip("/")
        if target not in titles:
            err(f"link {url} points to no post (no {target}.md in the repo)")
    offset = text[: len(text) - len(body)].count("\n")  # report line numbers of the file, not the body
    for i, ln in enumerate(lines, offset + 1):
        has_post_link = "](/blog/" in ln
        plain = re.sub(r"`[^`]*`", "", LINK_RE.sub("", ln))
        mentioned = []
        for other, t in titles.items():
            if other == slug or not t:
                continue
            names = {t, t.split(" - ")[0], t.split(": ")[0]}
            for name in names:
                # "Title" or *Title*, but not **bold** text that happens to equal a title
                pattern = r'"' + re.escape(name) + r'"|(?<!\*)\*' + re.escape(name) + r'\*(?!\*)'
                if len(name) >= 12 and re.search(pattern, plain, re.I):
                    mentioned.append(f"'{name}' -> /blog/{other}")
                    break
        if mentioned:
            warn(f"body line {i} names another post without linking it: {', '.join(mentioned)}")
        elif not has_post_link and REFERENCE_RE.search(plain):
            warn(f"body line {i} seems to refer to another post without a /blog/ link: {ln.strip()[:100]!r}")
    words = len(re.findall(r"\b\w+\b", body))
    print(f"{os.path.relpath(path, repo)}: ~{words} words, {len(headings)} headings")

    report(path, errors, warnings)
    return 1 if errors else 0


def report(path, errors, warnings):
    for e in errors:
        print(f"ERROR: {e}")
    for w in warnings:
        print(f"WARNING: {w}")
    if not errors:
        print("OK" + (f" ({len(warnings)} warning(s))" if warnings else ""))


if __name__ == "__main__":
    sys.exit(main())
