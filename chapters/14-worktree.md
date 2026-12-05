# Chapter 14: Worktree: Two Branches, Two Folders

> 🧭 **You are here:** Chapter 14 of 15 · [⬅ Chapter 13](13-blame-and-bisect.md) · [Chapter 15 ➡](15-config-and-aliases.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada  
> 🧰 **Commands you'll learn:** `git worktree add / list / remove` (plus a note on `git submodule`)  
> 🔁 **Start from the right place:** `bash story/replay.sh 13` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s90) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…" tag: "v1.0.0"
  branch "hotfix/1.0.1"
  checkout "hotfix/1.0.1"
  commit id: "Ada: Bump version to 1.0.1" tag: "v1.0.1"
  checkout main
  commit id: "…Revert Simplify toggle"
```

## 📖 Story beat

A customer is still on **v1.0.0** and needs a patch release *today*. Ada's main checkout has a half-finished experiment in `App.jsx`. She doesn't want to stash, switch, patch, switch back, unstash (Chapter 9) — and a second `git clone` would duplicate the whole history.
`git worktree` gives her a **second working folder attached to the same repository**, checked out at the old tag. She patches there, tags `v1.0.1`, deletes the folder, and her experiment never moved.

## 💡 Concept

A **worktree** is an extra working directory linked to one repository. All worktrees share the same history, branches and stash; each has its own checked-out branch and its own files.

| Command | Does |
|---|---|
| `git worktree add -b <new> <path> <start>` | new folder on a new branch starting at `<start>` |
| `git worktree list` | show all folders |
| `git worktree remove <path>` | delete the folder (git keeps the commits) |

Git forbids checking out the same branch in two worktrees — that protects you from edit collisions.

> **Submodules, in one paragraph:** `git submodule add <url> <path>` embeds *another repository* at a fixed commit inside yours (a library you don't own). Collaborators run `git clone --recurse-submodules` (or `git submodule update --init`). Worktrees = *one repo, many folders*; submodules = *many repos, one folder*. This project doesn't need submodules, so we only name them here.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: Ada is mid-experiment; open a second folder

[▶ watch this step animated](../story.html#s91)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Her experiment (` M App.jsx`) is untouched. The new folder `ada-hotfix` contains the project exactly as of `v1.0.0`.

**Commands**

```bash
cd "$STORY/ada"
echo "// half-finished idea" >> frontend/src/App.jsx
git status -s
git worktree add -b hotfix/1.0.1 ../ada-hotfix v1.0.0
git worktree list
```

**Expected output**

```text
$ git status -s
 M frontend/src/App.jsx

$ git worktree add -b hotfix/1.0.1 ../ada-hotfix v1.0.0
Preparing worktree (new branch 'hotfix/1.0.1')
HEAD is now at 8857cf8 Merge feature/filter

$ git worktree list
/path/to/git-story/sandbox/ada         d7015b1 [main]
/path/to/git-story/sandbox/ada-hotfix  8857cf8 [hotfix/1.0.1]
```

### Step 2 — 🟣 Ada: Patch and release from the second folder

[▶ watch this step animated](../story.html#s92)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada-hotfix`

Same repository, same identity, same remote. `git lg -3` shows the hotfix branch *beside* `v1.0.0`.

**Commands**

```bash
cd "$STORY/ada-hotfix"
perl -pi -e 's/"version": "0.1.0"/"version": "1.0.1"/' frontend/package.json
git commit -am "Bump version to 1.0.1"
git tag -a v1.0.1 -m "Hotfix release 1.0.1"
git push origin hotfix/1.0.1 v1.0.1
git lg -3
```

**Expected output**

```text
$ git commit -am "Bump version to 1.0.1"
[hotfix/1.0.1 78c7035] Bump version to 1.0.1
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git push origin hotfix/1.0.1 v1.0.1
To ../github.git
 * [new branch]      hotfix/1.0.1 -> hotfix/1.0.1
 * [new tag]         v1.0.1 -> v1.0.1

$ git lg -3
* 78c7035 Ada    Bump version to 1.0.1 (HEAD -> hotfix/1.0.1, tag: v1.0.1, origin/hotfix/1.0.1)
*   8857cf8 Ada    Merge feature/filter (tag: v1.0.0)
|\  
| * 8c355f2 Ada    Experiment: cache tasks in memory
```

> 🟣 **Authored by Ada — commit `78c7035`: “Bump version to 1.0.1”.** Exactly what it contains (`git show 78c7035`):

```diff
diff --git a/frontend/package.json b/frontend/package.json
index c8cfbee..2753756 100644
--- a/frontend/package.json
+++ b/frontend/package.json
@@ -1,7 +1,7 @@
 {
   "name": "task-tracker-frontend",
   "private": true,
-  "version": "0.1.0",
+  "version": "1.0.1",
   "type": "module",
   "scripts": { "dev": "vite --host 0.0.0.0 --port 5173", "build": "vite build" },
   "dependencies": { "react": "^18.3.1", "react-dom": "^18.3.1" },
```

### Step 3 — 🟣 Ada: Remove the extra folder; the experiment is still there

[▶ watch this step animated](../story.html#s93)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`worktree remove` deletes the folder but keeps the branch and tag. Ada then discards her experiment with `restore`, leaving a clean tree for the next chapter.

**Commands**

```bash
cd "$STORY/ada"
git status -s
git worktree remove ../ada-hotfix
git worktree list
git restore frontend/src/App.jsx
```

**Expected output**

```text
$ git status -s
 M frontend/src/App.jsx

$ git worktree list
/path/to/git-story/sandbox/ada  d7015b1 [main]
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* d7015b1 Ada    Revert "Simplify toggle: set done directly" (HEAD -> main, origin/main)
* e488cc2 Linus  Note the Go version
* cee3e03 Ada    Comment the API helpers
* 500da39 Linus  Log when the server is ready
* 4a5926f Ada    Mute the empty-state colour
* 044af32 Linus  Simplify toggle: set done directly
* dfa3ce2 Ada    Soften the delete button
* 03edaa0 Linus  Document the API in README
*   8857cf8 Ada    Merge feature/filter (tag: v1.0.0)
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
* 78c7035 Ada    Bump version to 1.0.1 (tag: v1.0.1, origin/hotfix/1.0.1, hotfix/1.0.1)
| * d7015b1 Ada    Revert "Simplify toggle: set done directly" (HEAD -> main, origin/main)
| * e488cc2 Linus  Note the Go version
| * cee3e03 Ada    Comment the API helpers
| * 500da39 Linus  Log when the server is ready
| * 4a5926f Ada    Mute the empty-state colour
| * 044af32 Linus  Simplify toggle: set done directly
| * dfa3ce2 Ada    Soften the delete button
| * 03edaa0 Linus  Document the API in README
|/  
*   8857cf8 Ada    Merge feature/filter (tag: v1.0.0)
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

- explain a worktree as "another folder, same repository" and when it beats stash or a second clone;
- add, list and remove worktrees;
- say in one sentence what a submodule is and how it differs;

## 🛟 Recovery

- `fatal: 'hotfix/1.0.1' is already checked out at …` → that branch lives in another worktree; `git worktree list` shows where.
- Deleted the folder by hand instead of `worktree remove`? `git worktree prune` cleans the dangling record.
- Folder removed but you need the work? The branch (`hotfix/1.0.1`) and commits are untouched — `git worktree add ../again hotfix/1.0.1`.

**Nuclear option (always works):** `bash story/replay.sh 13` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 14` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 13](13-blame-and-bisect.md) · [Chapter 15 ➡](15-config-and-aliases.md)
