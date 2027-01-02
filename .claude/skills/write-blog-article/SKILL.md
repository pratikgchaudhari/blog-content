---
name: write-blog-article
description: Write, update, verify, commit and publish in-depth technical articles for Pratik's blog, whose posts live in /Users/pratik/projects/personal/blog-content (one folder per post, deployed to the VPS on push to main). Use this skill whenever the user asks for an article, blog post, explainer, deep dive, guide, "top N" list or interview-questions post meant for the blog, even if they don't mention the repo, frontmatter or the skill by name. Also use it for follow-up work on a blog article: adding or fixing frontmatter fields such as related or tags, checking that an article's code examples compile, committing a new or updated article, or pushing it live.
---

# Writing articles for the blog-content repo

The repo at `/Users/pratik/projects/personal/blog-content` is the source of the blog. Each post is one Markdown file with YAML frontmatter. A GitHub Action (`.github/workflows/main.yml`) copies every post file (`<folder>/<post>.md`, one level deep) changed in a push to `main` to the VPS at `/opt/notnullpratik/content/posts`, **flattening the folders**. So a push to `main` publishes. Markdown at the repo root, inside dot-folders (like this skill under `.claude/`), or named `README.md`, `CLAUDE.md`, `AGENTS.md`, `SKILL.md` and similar is not deployed.

## Workflow

1. **Survey the repo first.** List the post folders and read two or three recent posts on nearby topics (`git log --format=%s | head` shows the latest). Look for an existing post on the same subject: the new article should go further than it, not repeat it, and it is a candidate for `related`. Recent posts show the current house style better than any description here.
2. **Pick the slug and location.** Create `<slug>/<slug>.md` in the repo root (see "Files and naming").
3. **Write the article** (see "Frontmatter" and "Body").
4. **Verify it** (see "Verification"). Run `scripts/validate_article.py` and the code checks, and fix what they find.
5. **Report back** with the path, a short outline of what the article covers, and what was verified and how. Name anything you couldn't verify.
6. **Commit only when the user asks, then push right away** (see "Git"). The user has said that asking to commit also authorises the push: don't ask for separate permission to push a commit. A push publishes the post.

## Files and naming

- Folder and file share one slug: `java-collections-framework-explained/java-collections-framework-explained.md`.
- The slug is lowercase words joined by hyphens, derived from the topic (`b-trees-explained`, `concurrent-collections-in-java`, `top-10-java-hashmap-interview-questions`). Keep it short; it doesn't have to repeat the whole title.
- The slug must be unique across the repo: the deploy flattens folders, so two files with the same name overwrite each other on the server.
- Images go in the post's own folder and are referenced by their deployed path: `![Alt text](/images/posts/<slug>/<file>.png)`. Don't invent images; the user adds them (often in a later "Update '...' with <x> image" commit). If a diagram would help and the user wants one, ask or describe it.
- Don't create any other `.md` file in the repo (notes, READMEs, drafts), because the deploy would publish it as a post. Put scratch files in the session's scratchpad.

## Frontmatter

Use this exact shape and field order:

```yaml
---
title: Java Collections Framework Explained - Every Collection Class and When to Use It
date: 2026-12-19
summary: A guide to Java's collection classes, from ArrayList and HashMap to EnumSet, DelayQueue and ConcurrentSkipListMap, with internals, use cases, code examples and pitfalls.
tag: java, collections, data-structures, concurrency, java-collections-framework
draft: false
related: concurrent-collections-in-java,hashtable-vs-hashmap-in-java,top-10-java-hashmap-interview-questions
---
```

- **title**: meaningful and specific. Recent posts use "Topic Explained - Subtopic, Subtopic and Subtopic" or "Topic - A Field Guide to ...". Wrap it in double quotes if it contains a colon (`title: "ZGC: Inside Java's Low-Latency Garbage Collector"`), otherwise YAML breaks.
- **date**: today's date in `yyyy-mm-dd`. Take it from the session's date, not from memory.
- **summary**: one sentence saying what the reader gets.
- **tag**: lowercase, comma-separated, **at most five** (the repo was cleaned up to enforce both rules). Lead with the main technology (`java`, `react`, `spring`, `linux`, `database` ...), then more specific ones.
- **draft**: `false` unless the user says otherwise.
- **related**: include it by default. List 3–6 existing post slugs, separated by commas with **no spaces**, most relevant first. Only list slugs of posts that exist. The slug on the site is the post's file name without `.md`, because the deploy flattens folders; the validator checks this. Choose posts a reader of this article would plausibly read next: same technology, a deeper dive on a subtopic, or an article the body mentions.

If the user supplies a frontmatter template, follow it, and still add `related` unless they ask you not to.

## Body

- **No title and no footer.** The site renders the title from frontmatter, so the body must not contain a `# ` heading. "Footer" means sign-offs: no "Thanks for reading", "Happy coding", author bio, newsletter or share prompts.
- Use `##` for sections and `###` for subsections. Recent posts open with `## Introduction` and close with `## Conclusion`, optionally followed by `## Sources`.
- **"In-depth" or "thorough" means really in-depth.** Readers come for: how the thing works inside, when to use each option and why, realistic code examples, comparison tables, pitfalls with the fix next to the mistake, and a decision guide or cheat sheet. For a survey topic (every collection class, every queue type), give each item the same treatment: what it is, how it behaves, when to use it, code, gotchas. Depth comes from concrete detail, not padding. The collections article ran to about 11,700 words because the topic needed it.
- **Code examples**: realistic domain names (orders, payments, sessions), not `foo` and `bar`. Prefer complete programs where it is reasonable, so they can be compiled and run. State the minimum language version when an API needs it (e.g. "since Java 21"). Comments that show output (`// [a, b, c]`) must match what the code really prints. Where the order isn't guaranteed (HashMap, HashSet), say so in the comment.
- **Facts**: say only what you're confident of: internal thresholds, default capacities, version numbers, JEP numbers. When unsure, either check or phrase it so it stays true. Put only links you know are real in Sources (official docs, JEPs, RFCs, specs). When the user asks for the latest information on a fast-moving topic, search the web rather than rely on memory.
- **Link every reference to another post.** Whenever the body points the reader to another post on the blog ("There is a separate article, *Hashtable vs HashMap in Java*, that compares the two", "see "Load Balancing Explained"", "I've covered that in my post on the most commonly used Git commands"), turn the reference into a Markdown link to `/blog/<slug>`, where `<slug>` is the target post's file name without `.md`. The site serves posts at `notnullpratik.dev/blog/<slug>`, and a root-relative link keeps working in every environment. Keep the surrounding quotes or italics as they are and put the link inside them: `*[Hashtable vs HashMap in Java](/blog/hashtable-vs-hashmap-in-java)*`. When the reference is vague ("in a separate post"), add the title: `in a separate post, [Top 10 React Hooks](/blog/top-10-react-hooks)`. Link only posts that exist; when you mention a post you're not sure of, look it up with `grep -l "^title:" */*.md` and its title rather than guessing the slug. A body link to a post usually belongs in `related` too, which handles the "read next" list.
- **No in-page `#anchor` links.** The site (CommonMark, in the `dev-portfolio` repo) gives headings no `id` and escapes raw HTML, so `[Limits](#limits)`, `/blog/<slug>#section` and `<a id="...">` all go nowhere. To point to another section, name it in text: "see *Limits* below".
- **Updating any post** follows the same rule: if you edit a post that names another post without a link, add the link.

## Verification

Run both checks before reporting the article as done, and fix what they find. The user cares that the code in the article actually works: in a past session they set up a newer JDK specifically so the examples could be tested.

### Structure and frontmatter

```bash
python3 .claude/skills/write-blog-article/scripts/validate_article.py <slug>/<slug>.md
```

It checks the frontmatter fields and order, the date format, the tag count and case, that each `related` slug exists, the slug shape and its uniqueness across the repo, that the body has no H1 heading and no footer phrases, that code fences are balanced, that referenced images exist, and that every `/blog/<slug>` link points to a post that exists (error). It also warns when a line names another post's title in quotes or italics without linking it, or uses a phrase such as "my post on" or "a separate article" with no `/blog/` link on that line: link those references, or ignore the warning when the text isn't a reference to a post. Errors exit non-zero; warnings are for you to judge.

### Java code

```bash
python3 .claude/skills/write-blog-article/scripts/check_java_snippets.py <slug>/<slug>.md
```

It finds the newest JDK on the machine, compiles every complete program in the article (a ```java block with `public class X` and a `main` method) with `javac`, runs each by class name, and prints the output. Compare that output with the comments in the article.

- **Which JDK**: this session's shell may have a stale `JAVA_HOME`. `~/.zshrc` has pointed to a newer Homebrew JDK (`/opt/homebrew/Cellar/openjdk/<version>/libexec/openjdk.jdk/Contents/Home`) while the session still saw Java 17. The script searches `$JAVA_HOME`, `/usr/libexec/java_home -V`, the Homebrew Cellar and the `JAVA_HOME` exports in `~/.zshrc`, and uses the newest. Pass `--java-home <path>` to force one. If no installed JDK is new enough for an API the article uses, say which snippets went untested and why; don't claim they were verified.
- **Fragments**: the script reports how many blocks are not complete programs. Check the ones that matter (anything with a printed result, an exception claim or a newer API) by pasting them into one harness class in the scratchpad and running it. Assert exception claims explicitly, e.g. that `List.of("a").add("b")` really throws `UnsupportedOperationException`.
- **Why javac and not `java File.java`**: single-file launch runs the first top-level class in the file, so an article program that declares a `record` before its `public class` fails to launch even though the code is correct.

### Other languages

Apply the same idea with whatever runs locally: `node` for JavaScript, `npx tsc --noEmit` for TypeScript, `python3` for Python, `bash -n` for shell scripts. Check what's installed first and report what you couldn't run.

## Git

Commit only when the user asks. After every commit, push to `origin main` straight away without asking: the user said (December 2026) that a commit already approves the push, so asking again is unwanted. Pushing publishes, so make sure the verification steps passed before committing, and in the report say plainly that the post went live.

- **Stage only this article's folder** (`git add <slug>/`). The repo often has other untracked post folders that are the user's work in progress; leave them out and mention that you left them.
- **Message format** (from the history):
  - New post: `Add '<exact title from frontmatter>'`
  - Changed post: `Update '<title>' with <what changed>`, for example `Update 'Message Queues - A Field Guide to the Options Out There' with landscape image`
  - Changes across many posts: a plain summary, for example `Update related links across articles`
  - End the message with the attribution trailer the current session's instructions specify.
- Work on `main` and don't open a pull request: this repo publishes from direct pushes to `main`. After pushing, confirm that `git status -sb` shows `main...origin/main` with nothing ahead, and tell the user the push triggers the sync to the VPS.
