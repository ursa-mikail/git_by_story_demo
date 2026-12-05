# Chapter 11: Reflog: Bringing Back the 'Lost' Work

> 🧭 **You are here:** Chapter 11 of 15 · [⬅ Chapter 10](10-undo.md) · [Chapter 12 ➡](12-tags-and-release.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada  
> 🧰 **Commands you'll learn:** `git reflog` · `git log -g` · `git branch <name> <hash>` · `git reset --hard 'HEAD@{1}'` · `git branch -D`  
> 🔁 **Start from the right place:** `bash story/replay.sh 10` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s72) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…main"
  branch "feature/filter"
  checkout "feature/filter"
  commit id: "Ada: Add filter component"
  commit id: "Ada: Style the filter bar"
  commit id: "Ada: Experiment: cache (recovered)"
  checkout main
  commit id: "…Ada: Revert DEBUG"
  merge "feature/filter" id: "Ada: Merge feature/filter"
```

## 📖 Story beat

Two days later, Ada realises the "dead-end" cache idea had one useful line. She hard-reset it away in Chapter 10 — so is it gone?
Not quite. Git keeps a private diary called the **reflog** of every place `HEAD` has pointed. The commit is orphaned (no branch reaches it) but still in the database. Ada finds it, rescues it onto a branch, brings it back, and then — because she's tired — hard-resets again by accident and undoes *that* too.

## 💡 Concept

The **reflog** records every move of `HEAD` and branch tips **in your local repo only**: commits, checkouts, resets, rebases, merges. Entries are numbered `HEAD@{0}` (now), `HEAD@{1}` (one move ago), …

A commit nobody points to is **unreachable**, but git only deletes unreachable objects after ~30–90 days (garbage collection). In that window you can resurrect anything:

1. `git reflog` → find the entry (or `git log -g --grep=…` to search by message).
2. Point a branch at it: `git branch rescue <hash>` — now it's safe.

**Instant undo of the last move:** `git reset --hard 'HEAD@{1}'` (quote it so your shell doesn't eat the braces).

What the reflog can **not** save: changes that were never committed.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: Find the lost commit

[▶ watch this step animated](../story.html#s73)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

The reflog still lists the commit (`commit: Experiment: cache tasks in memory`) right before the `reset: moving to HEAD~1` line. `git log -g` walks the reflog like a normal log, so `--grep` can search it.

**Commands**

```bash
cd "$STORY/ada"
git reflog -6
git log -g --grep='Experiment' --format='%h  %gd  %s'
```

**Expected output**

```text
$ git reflog -6
ba53739 HEAD@{0}: checkout: moving from main to feature/filter
c3d50f5 HEAD@{1}: revert: Revert "DEBUG: print auth token"
d506fa4 HEAD@{2}: pull: Fast-forward
b14dec7 HEAD@{3}: checkout: moving from feature/filter to main
ba53739 HEAD@{4}: reset: moving to HEAD~1
d2ee740 HEAD@{5}: commit: Experiment: cache tasks in memory

$ git log -g --grep='Experiment' --format='%h  %gd  %s'
d2ee740  HEAD@{5}  Experiment: cache tasks in memory
```

### Step 2 — 🟣 Ada: Rescue it onto a branch

[▶ watch this step animated](../story.html#s74)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git branch rescue <hash>` gives the orphan a name — it's reachable again, so it can no longer be garbage-collected. (The `$(…)` inserts the hash so the block is copy-pasteable; normally you'd paste it from the reflog.)

**Commands**

```bash
cd "$STORY/ada"
git branch rescue $(git log -g --grep='Experiment' --format=%H -1)
git lg --all
```

**Expected output**

```text
$ git lg --all
* c3d50f5 Ada    Revert "DEBUG: print auth token" (origin/main, main)
* d506fa4 Linus  DEBUG: print auth token
* b14dec7 Ada    Mention Docker in the README
| * d2ee740 Ada    Experiment: cache tasks in memory (rescue)
| * ba53739 Ada    Style the filter bar (HEAD -> feature/filter)
| * 29d004d Ada    Add filter state and Filter component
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
| *   6173754 Ada    Merge feature/due-dates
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

### Step 3 — 🟣 Ada: Bring the one useful line back

[▶ watch this step animated](../story.html#s75)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Cherry-pick (Chapter 8) copies the commit onto `feature/filter`. The temporary `rescue` label has done its job, so she deletes it (`-D`, because the cherry-pick has a different hash and git can't tell it's "merged").

**Commands**

```bash
cd "$STORY/ada"
git cherry-pick rescue
git branch -D rescue
git lg -4
```

**Expected output**

```text
$ git cherry-pick rescue
[feature/filter 8c355f2] Experiment: cache tasks in memory
 Date: Sat Dec 5 22:43:11 2026 +0000
 1 file changed, 1 insertion(+)

$ git branch -D rescue
Deleted branch rescue (was d2ee740).

$ git lg -4
* 8c355f2 Ada    Experiment: cache tasks in memory (HEAD -> feature/filter)
* ba53739 Ada    Style the filter bar
* 29d004d Ada    Add filter state and Filter component
*   c3b0c71 Ada    Merge PR #3: bearer-token auth
|\  
```

### Step 4 — 🟣 Ada: Oops again — and undo the undo

[▶ watch this step animated](../story.html#s76)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

She hard-resets by accident. `HEAD@{1}` means *where HEAD was one move ago* — i.e. right before the mistake. One command and the branch is exactly as it was.

**Commands**

```bash
cd "$STORY/ada"
git reset --hard HEAD~1
git reflog -3
git reset --hard 'HEAD@{1}'
git lg -3
```

**Expected output**

```text
$ git reset --hard HEAD~1
HEAD is now at ba53739 Style the filter bar

$ git reflog -3
ba53739 HEAD@{0}: reset: moving to HEAD~1
8c355f2 HEAD@{1}: cherry-pick: Experiment: cache tasks in memory
ba53739 HEAD@{2}: checkout: moving from main to feature/filter

$ git reset --hard 'HEAD@{1}'
HEAD is now at 8c355f2 Experiment: cache tasks in memory

$ git lg -3
* 8c355f2 Ada    Experiment: cache tasks in memory (HEAD -> feature/filter)
* ba53739 Ada    Style the filter bar
* 29d004d Ada    Add filter state and Filter component
```

### Step 5 — 🟣 Ada: Ship the feature

[▶ watch this step animated](../story.html#s77)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Finally the feature merges into `main` — the 1.0 release is within reach.

**Commands**

```bash
cd "$STORY/ada"
git push -u origin feature/filter
git switch main
git pull
git merge feature/filter -m "Merge feature/filter"
git push
git push origin --delete feature/filter
git branch -d feature/filter
git lg -8
```

**Expected output**

```text
$ git push -u origin feature/filter
To ../github.git
 * [new branch]      feature/filter -> feature/filter
branch 'feature/filter' set up to track 'origin/feature/filter'.

$ git switch main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.

$ git pull
Already up to date.

$ git merge feature/filter -m "Merge feature/filter"
Merge made by the 'ort' strategy.
 frontend/src/App.jsx    | 1 +
 frontend/src/Filter.jsx | 9 +++++++++
 frontend/src/api.js     | 1 +
 frontend/src/style.css  | 1 +
 4 files changed, 12 insertions(+)
 create mode 100644 frontend/src/Filter.jsx

$ git push
To ../github.git
   c3d50f5..8857cf8  main -> main

$ git push origin --delete feature/filter
To ../github.git
 - [deleted]         feature/filter

$ git branch -d feature/filter
Deleted branch feature/filter (was 8c355f2).

$ git lg -8
*   8857cf8 Ada    Merge feature/filter (HEAD -> main, origin/main)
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
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* ba53739 Ada    Style the filter bar (HEAD -> feature/filter)
* 29d004d Ada    Add filter state and Filter component
| * c3d50f5 Ada    Revert "DEBUG: print auth token" (origin/main, main)
| * d506fa4 Linus  DEBUG: print auth token
| * b14dec7 Ada    Mention Docker in the README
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
| *   6173754 Ada    Merge feature/due-dates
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
*   8857cf8 Ada    Merge feature/filter (HEAD -> main, origin/main)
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
| *   6173754 Ada    Merge feature/due-dates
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

- use `git reflog` to find any previous state of `HEAD` and explain why commits survive `reset --hard`;
- rescue an orphaned commit with `git branch <name> <hash>`;
- undo your own last mistake with `git reset --hard 'HEAD@{1}'`;

## 🛟 Recovery

- Reflog is **local**: a fresh clone has none. It also expires (default 90 days for reachable, 30 for unreachable entries).
- Can't find the commit by message? `git reflog --date=relative` shows *when* each move happened — look for the time of your mistake.
- Lost a **stash**? Chapter 9's recovery (`git fsck --no-reflogs --unreachable`) applies here too.
- Dangling commits you forgot to name are collected by `git gc`; run `git branch rescue <hash>` first and you're safe.

**Nuclear option (always works):** `bash story/replay.sh 10` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 11` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 10](10-undo.md) · [Chapter 12 ➡](12-tags-and-release.md)
