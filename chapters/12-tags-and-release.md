# Chapter 12: Tags and the 1.0 Release

> 🧭 **You are here:** Chapter 12 of 15 · [⬅ Chapter 11](11-reflog.md) · [Chapter 13 ➡](13-blame-and-bisect.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟢 Linus (cuts the release) · 🟣 Ada (fetches tags)  
> 🧰 **Commands you'll learn:** `git tag` · `git tag -a` · `git show <tag>` · `git describe` · `git push --tags` · `git tag -d` · `git shortlog` · `git archive`  
> 🔁 **Start from the right place:** `bash story/replay.sh 11` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s78) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…"
  commit id: "Ada: Merge PR #1" tag: "v0.9.0"
  commit id: "…PR #2, PR #3, hotfix, revert"
  commit id: "Ada: Merge feature/filter" tag: "v1.0.0"
```

## 📖 Story beat

Everything the team promised is on `main`. Linus will cut **release 1.0**. Customers need a *name* for "the version that works" — a 40-character hash won't do. He tags the first beta retroactively (`v0.9.0`, the day PR #1 merged), tags the release (`v1.0.0`) with a proper message, writes release notes straight from the log, builds a downloadable archive, and pushes the tags.
Then he makes a typo'd tag — and deletes it, locally and on the server.

## 💡 Concept

A **tag** is a permanent, human-readable name for one commit.

| Kind | Command | Stores |
|---|---|---|
| **Lightweight** | `git tag v0.9.0 <commit>` | just a name → commit |
| **Annotated** ✅ for releases | `git tag -a v1.0.0 -m "…"` | name + tagger + date + message |

Tags are **not** pushed by default: `git push origin --tags` (or `git push origin v1.0.0`). Deleting is two steps: `git tag -d` (local) and `git push origin --delete <tag>` (remote).

Release helpers: `git log v0.9.0..v1.0.0` (what's new), `git shortlog -sn` (commits per author), `git describe` (nearest tag + distance), `git archive` (tarball of a tag, without `.git`).

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟢 Linus: Tag the beta (retroactively) and the release

[▶ watch this step animated](../story.html#s79)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`v0.9.0` is lightweight and points at an *old* commit — you can tag any commit, any time. `v1.0.0` is annotated: `git show` prints the tag's own message, tagger and the commit it points to. `git describe` says `v1.0.0` because HEAD *is* the tag.

**Commands**

```bash
cd "$STORY/linus"
git switch main
git pull
git tag v0.9.0 $(git log -1 --grep='Merge PR #1' --format=%H)
git tag
git tag -a v1.0.0 -m "Task Tracker 1.0: create, complete, delete, filter, auth"
git tag -n
git show --no-patch v1.0.0
git describe
```

**Expected output**

```text
$ git switch main
Already on 'main'
Your branch is up to date with 'origin/main'.

$ git pull
From ../github
   d506fa4..8857cf8  main       -> origin/main
Updating d506fa4..8857cf8
Fast-forward
 backend/main.go         | 1 -
 frontend/src/App.jsx    | 1 +
 frontend/src/Filter.jsx | 9 +++++++++
 frontend/src/api.js     | 1 +
 frontend/src/style.css  | 1 +
 5 files changed, 12 insertions(+), 1 deletion(-)
 create mode 100644 frontend/src/Filter.jsx

$ git tag
v0.9.0

$ git tag -n
v0.9.0          Merge PR #1: validate task titles
v1.0.0          Task Tracker 1.0: create, complete, delete, filter, auth

$ git show --no-patch v1.0.0
tag v1.0.0
Tagger: Linus <linus@example.com>
Date:   <date>

Task Tracker 1.0: create, complete, delete, filter, auth

commit 8857cf8fbaee28141837d1cd16174af865c64b0e
Merge: c3d50f5 8c355f2
Author: Ada <ada@example.com>
Date:   <date>

    Merge feature/filter

$ git describe
v1.0.0
```

### Step 2 — 🟢 Linus: Write release notes from the log

[▶ watch this step animated](../story.html#s80)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`A..B` means "reachable from B but not from A" = everything new in the release. `shortlog -sn` counts commits per **author** — Ada's cherry-picked hotfix is credited to Linus because authorship survives (Chapter 8).

**Commands**

```bash
cd "$STORY/linus"
git log --oneline v0.9.0..v1.0.0
git shortlog -sn v0.9.0..v1.0.0
```

**Expected output**

```text
$ git log --oneline v0.9.0..v1.0.0
8857cf8 Merge feature/filter
8c355f2 Experiment: cache tasks in memory
c3d50f5 Revert "DEBUG: print auth token"
ba53739 Style the filter bar
d506fa4 DEBUG: print auth token
29d004d Add filter state and Filter component
b14dec7 Mention Docker in the README
c3b0c71 Merge PR #3: bearer-token auth
2eba353 Fix: DELETE returns 404 when the task does not exist
a413ded Fix: DELETE returns 404 when the task does not exist
65d53bc Use an ampersand in the footer
54ff2bd Add bearer-token auth middleware
1b8b6ef Add auth package skeleton
a750bcc UI polish (#2)

$ git shortlog -sn v0.9.0..v1.0.0
     8	Ada
     6	Linus
```

### Step 3 — 🟢 Linus: Build the downloadable archive

[▶ watch this step animated](../story.html#s81)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`git archive` exports a tag as a tarball — only tracked files, no `.git/`, nothing ignored.

**Commands**

```bash
cd "$STORY/linus"
git archive --format=tar.gz --prefix=task-tracker-1.0.0/ -o ../task-tracker-1.0.0.tar.gz v1.0.0
tar tzf ../task-tracker-1.0.0.tar.gz | sed -n '1,8p'
```

**Expected output**

```text
$ tar tzf ../task-tracker-1.0.0.tar.gz | sed -n '1,8p'
task-tracker-1.0.0/
task-tracker-1.0.0/.gitignore
task-tracker-1.0.0/README.md
task-tracker-1.0.0/backend/
task-tracker-1.0.0/backend/Dockerfile
task-tracker-1.0.0/backend/auth.go
task-tracker-1.0.0/backend/check_toggle.sh
task-tracker-1.0.0/backend/go.mod
```

### Step 4 — 🟢 Linus: Publish the tags (and fix a typo'd one)

[▶ watch this step animated](../story.html#s82)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

A tag pushed by mistake is removed in two places: `tag -d` locally, `push --delete` on the server.

**Commands**

```bash
cd "$STORY/linus"
git push origin --tags
git tag v1.1.0-oops
git push origin v1.1.0-oops
git tag -d v1.1.0-oops
git push origin --delete v1.1.0-oops
```

**Expected output**

```text
$ git push origin --tags
To ../github.git
 * [new tag]         v0.9.0 -> v0.9.0
 * [new tag]         v1.0.0 -> v1.0.0

$ git push origin v1.1.0-oops
To ../github.git
 * [new tag]         v1.1.0-oops -> v1.1.0-oops

$ git tag -d v1.1.0-oops
Deleted tag 'v1.1.0-oops' (was 8857cf8)

$ git push origin --delete v1.1.0-oops
To ../github.git
 - [deleted]         v1.1.0-oops
```

### Step 5 — 🟣 Ada: Ada fetches the release

[▶ watch this step animated](../story.html#s83)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git fetch --tags` makes sure every tag arrives; `-l` takes a pattern.

**Commands**

```bash
cd "$STORY/ada"
git pull
git fetch --tags
git tag -l 'v1.*'
git tag -l
```

**Expected output**

```text
$ git pull
From ../github
 * [new tag]         v0.9.0     -> v0.9.0
 * [new tag]         v1.0.0     -> v1.0.0
Already up to date.

$ git tag -l 'v1.*'
v1.0.0

$ git tag -l
v0.9.0
v1.0.0
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Linus's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* d506fa4 Linus  DEBUG: print auth token (HEAD -> main, origin/main)
* b14dec7 Ada    Mention Docker in the README
*   c3b0c71 Ada    Merge PR #3: bearer-token auth
|\  
| * a413ded Linus  Fix: DELETE returns 404 when the task does not exist
| * 54ff2bd Linus  Add bearer-token auth middleware
| * 1b8b6ef Linus  Add auth package skeleton
* | 2eba353 Linus  Fix: DELETE returns 404 when the task does not exist
|/  
* 65d53bc Ada    Use an ampersand in the footer
* a750bcc Linus  UI polish (#2)
*   c20b77d Ada    Merge PR #1: validate task titles
|\  
| * 25c5161 Linus  Trim whitespace before validating (review feedback)
| * e817812 Linus  Cap task titles at 200 characters
| * 6885c07 Linus  Reject empty task titles
|/  
*   479e3b7 Ada    Merge branch 'main' of ../github
|\  
| * 0a28299 Linus  Log a friendlier startup line
* | 933e2b2 Ada    Style the footer
|/  
*   77cbe00 Linus  Merge origin/main: keep Ada's env var, default to 127.0.0.1
|\  
| *   6173754 Ada    Merge feature/due-dates (ada/main, ada/HEAD)
| |\  
| | * b8f7a95 Ada    Add due-date formatter
| * | 2474cac Ada    Read API URL from VITE_API_URL
| |/  
| * 4fd2735 Ada    Style the empty state
| * d9083c4 Ada    Add EmptyState component
| * 32ecca2 Ada    Add footer credit
| * ef6a7eb Ada    Rename title to Task Tracker
| * 0299e8f Ada    Ignore dependencies, build output and secrets
* | a60f9da Linus  Use 127.0.0.1: localhost resolves to IPv6 on my machine
|/  
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

**After this chapter**

```text
*   8857cf8 Ada    Merge feature/filter (HEAD -> main, tag: v1.0.0, origin/main)
|\  
| * 8c355f2 Ada    Experiment: cache tasks in memory
| * ba53739 Ada    Style the filter bar
| * 29d004d Ada    Add filter state and Filter component
* | c3d50f5 Ada    Revert "DEBUG: print auth token"
* | d506fa4 Linus  DEBUG: print auth token
* | b14dec7 Ada    Mention Docker in the README
|/  
*   c3b0c71 Ada    Merge PR #3: bearer-token auth
|\  
| * a413ded Linus  Fix: DELETE returns 404 when the task does not exist
| * 54ff2bd Linus  Add bearer-token auth middleware
| * 1b8b6ef Linus  Add auth package skeleton
* | 2eba353 Linus  Fix: DELETE returns 404 when the task does not exist
|/  
* 65d53bc Ada    Use an ampersand in the footer
* a750bcc Linus  UI polish (#2)
*   c20b77d Ada    Merge PR #1: validate task titles (tag: v0.9.0)
|\  
| * 25c5161 Linus  Trim whitespace before validating (review feedback)
| * e817812 Linus  Cap task titles at 200 characters
| * 6885c07 Linus  Reject empty task titles
|/  
*   479e3b7 Ada    Merge branch 'main' of ../github
|\  
| * 0a28299 Linus  Log a friendlier startup line
* | 933e2b2 Ada    Style the footer
|/  
*   77cbe00 Linus  Merge origin/main: keep Ada's env var, default to 127.0.0.1
|\  
| *   6173754 Ada    Merge feature/due-dates (ada/main, ada/HEAD)
| |\  
| | * b8f7a95 Ada    Add due-date formatter
| * | 2474cac Ada    Read API URL from VITE_API_URL
| |/  
| * 4fd2735 Ada    Style the empty state
| * d9083c4 Ada    Add EmptyState component
| * 32ecca2 Ada    Add footer credit
| * ef6a7eb Ada    Rename title to Task Tracker
| * 0299e8f Ada    Ignore dependencies, build output and secrets
* | a60f9da Linus  Use 127.0.0.1: localhost resolves to IPv6 on my machine
|/  
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

## ✅ Checkpoint

You should now be able to:

- create lightweight and annotated tags (even on old commits) and say when to use which;
- push and delete tags on the remote;
- produce release notes with `A..B`, `shortlog`, and a tarball with `git archive`;

## 🛟 Recovery

- Tagged the wrong commit? Locally: `git tag -d v1.0.0`, retag with `git tag -a v1.0.0 -m "…" <right-commit>`. If it was pushed: `git push origin --delete v1.0.0` first. (Moving a published tag confuses everyone who already fetched it — prefer a new tag like `v1.0.1`.)
- `git describe` says `fatal: No names found`? There are no *annotated* tags yet (add `--tags` to include lightweight ones).
- Remember this chapter: Chapter 13 uses `v1.0.0` as the "last known good" version.

**Nuclear option (always works):** `bash story/replay.sh 11` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 12` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 11](11-reflog.md) · [Chapter 13 ➡](13-blame-and-bisect.md)
