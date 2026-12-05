# Chapter 8: Cherry-Pick: The Hotfix on the Wrong Branch

> 🧭 **You are here:** Chapter 8 of 15 · [⬅ Chapter 7](07-rebase.md) · [Chapter 9 ➡](09-stash.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟢 Linus (commits on the wrong branch) · 🟣 Ada (needs it on `main` now)  
> 🧰 **Commands you'll learn:** `git cherry-pick` · `-x` · `git cherry -v` · `git cherry-pick --abort` · `git log -1 --format=fuller`  
> 🔁 **Start from the right place:** `bash story/replay.sh 7` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s51) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…main"
  branch "feature/auth"
  checkout "feature/auth"
  commit id: "Linus: Add auth skeleton"
  commit id: "Linus: Add auth middleware"
  commit id: "Linus: Fix DELETE 404"
  checkout main
  commit id: "Ada: ampersand footer"
  cherry-pick id: "Linus: Fix DELETE 404"
  merge "feature/auth" id: "Ada: Merge PR #3"
```

## 📖 Story beat

While testing his auth work, Linus notices a nasty bug: deleting a task that doesn't exist returns **500** instead of **404**. He fixes it right away — and commits it on `feature/auth`, **by mistake**. That branch won't be reviewed until tomorrow.
Ada is on `main` and users are hitting the bug today. She doesn't want the half-reviewed auth code; she wants *only that one fix*. That is exactly what `git cherry-pick` is for.

## 💡 Concept

`git cherry-pick <commit>` takes the **change** introduced by one commit and re-applies it on your current branch as a **new commit** (new hash, same author, same message).

```text
main:         A──B──C                     main:         A──B──C──F'   ← copy of F
                 \                                          \
feature:          D──E──F                  feature:          D──E──F
```

Things to know:

- It copies a *diff*, not history — it can't bring along earlier commits the fix depends on (you'll see that fail below).
- `-x` appends `(cherry picked from commit …)` to the message — breadcrumbs for later.
- The **author** stays the original person; the **committer** is you. `git log --format=fuller` shows both.
- When the whole branch later merges, git sees both sides made the *same* change and doesn't complain.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟢 Linus: Linus fixes the bug… on the wrong branch

[▶ watch this step animated](../story.html#s52)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`git branch --show-current` prints `feature/auth` — not `main`. Too late: the fix is committed and pushed there.

**Commands**

```bash
cd "$STORY/linus"
git branch --show-current
perl -0pi -e 's|_, err := db.Exec\("DELETE FROM tasks WHERE id = \$1", id\)(.*?\n\t\t\t\}\n)|res, err := db.Exec("DELETE FROM tasks WHERE id = \$1", id)$1\t\t\tif n, _ := res.RowsAffected(); n == 0 {\n\t\t\t\thttp.Error(w, "task not found", http.StatusNotFound)\n\t\t\t\treturn\n\t\t\t}\n|s' backend/handlers.go
git commit -am "Fix: DELETE returns 404 when the task does not exist"
git push
```

**Expected output**

```text
$ git branch --show-current
feature/auth

$ git commit -am "Fix: DELETE returns 404 when the task does not exist"
[feature/auth a413ded] Fix: DELETE returns 404 when the task does not exist
 1 file changed, 5 insertions(+), 1 deletion(-)

$ git push
To ../github.git
   54ff2bd..a413ded  feature/auth -> feature/auth
```

> 🟢 **Authored by Linus — commit `a413ded`: “Fix: DELETE returns 404 when the task does not exist”.** Exactly what it contains (`git show a413ded`):

```diff
diff --git a/backend/handlers.go b/backend/handlers.go
index 91c7587..d0928de 100644
--- a/backend/handlers.go
+++ b/backend/handlers.go
@@ -64,11 +64,15 @@ func toggleOrDelete(db *sql.DB) http.HandlerFunc {
 			db.Exec("UPDATE tasks SET done = NOT done WHERE id = $1", id)
 			w.WriteHeader(http.StatusNoContent)
 		case http.MethodDelete:
-			_, err := db.Exec("DELETE FROM tasks WHERE id = $1", id)
+			res, err := db.Exec("DELETE FROM tasks WHERE id = $1", id)
 			if err != nil {
 				http.Error(w, err.Error(), 500)
 				return
 			}
+			if n, _ := res.RowsAffected(); n == 0 {
+				http.Error(w, "task not found", http.StatusNotFound)
+				return
+			}
 			w.WriteHeader(http.StatusNoContent)
 		default:
 			http.Error(w, "method not allowed", 405)
```

### Step 2 — 🟣 Ada: Ada: find the one commit she wants

[▶ watch this step animated](../story.html#s53)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Three commits live on Linus's branch. `git cherry -v` marks which ones `main` doesn't have yet (`+`). The fix is the **tip** (last one), which we can name as `origin/feature/auth`.

**Commands**

```bash
cd "$STORY/ada"
git fetch origin
git log --oneline main..origin/feature/auth
git cherry -v main origin/feature/auth
```

**Expected output**

```text
$ git fetch origin
From ../github
 * [new branch]      feature/auth -> origin/feature/auth

$ git log --oneline main..origin/feature/auth
a413ded Fix: DELETE returns 404 when the task does not exist
54ff2bd Add bearer-token auth middleware
1b8b6ef Add auth package skeleton

$ git cherry -v main origin/feature/auth
+ 1b8b6efa1cb1c71433d779ecff2a30f81790481f Add auth package skeleton
+ 54ff2bdc3577b9e9f97da2355c7af7f5f4f4405a Add bearer-token auth middleware
+ a413ded5ac852e528d872b1a64f336133292a40f Fix: DELETE returns 404 when the task does not exist
```

### Step 3 — 🟣 Ada: Cherry-pick the fix onto main

[▶ watch this step animated](../story.html#s54)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

A branch name used as a commit means *its tip*, so only the fix is copied. In `--format=fuller` look at **Author: Linus** vs **Commit: Ada** — the credit stays with Linus. The second `git cherry` now shows `-` next to the fix: git recognises it as already applied.

**Commands**

```bash
cd "$STORY/ada"
git switch main
git cherry-pick -x origin/feature/auth
git log -1 --format=fuller
git cherry -v main origin/feature/auth
```

**Expected output**

```text
$ git switch main
Already on 'main'
Your branch is up to date with 'origin/main'.

$ git cherry-pick -x origin/feature/auth
[main 2eba353] Fix: DELETE returns 404 when the task does not exist
 Author: Linus <linus@example.com>
 Date: Sat Dec 5 22:43:09 2026 +0000
 1 file changed, 5 insertions(+), 1 deletion(-)

$ git log -1 --format=fuller
commit 2eba353dfa49449ede019cccfdd03864c611dd56
Author:     Linus <linus@example.com>
AuthorDate:   <date>
Commit:     Ada <ada@example.com>
CommitDate:   <date>

    Fix: DELETE returns 404 when the task does not exist
    
    (cherry picked from commit a413ded5ac852e528d872b1a64f336133292a40f)

$ git cherry -v main origin/feature/auth
+ 1b8b6efa1cb1c71433d779ecff2a30f81790481f Add auth package skeleton
+ 54ff2bdc3577b9e9f97da2355c7af7f5f4f4405a Add bearer-token auth middleware
- a413ded5ac852e528d872b1a64f336133292a40f Fix: DELETE returns 404 when the task does not exist
```

> 🟢 **Authored by Linus — commit `2eba353`: “Fix: DELETE returns 404 when the task does not exist”.** Exactly what it contains (`git show 2eba353`):

```diff
diff --git a/backend/handlers.go b/backend/handlers.go
index 91c7587..d0928de 100644
--- a/backend/handlers.go
+++ b/backend/handlers.go
@@ -64,11 +64,15 @@ func toggleOrDelete(db *sql.DB) http.HandlerFunc {
 			db.Exec("UPDATE tasks SET done = NOT done WHERE id = $1", id)
 			w.WriteHeader(http.StatusNoContent)
 		case http.MethodDelete:
-			_, err := db.Exec("DELETE FROM tasks WHERE id = $1", id)
+			res, err := db.Exec("DELETE FROM tasks WHERE id = $1", id)
 			if err != nil {
 				http.Error(w, err.Error(), 500)
 				return
 			}
+			if n, _ := res.RowsAffected(); n == 0 {
+				http.Error(w, "task not found", http.StatusNotFound)
+				return
+			}
 			w.WriteHeader(http.StatusNoContent)
 		default:
 			http.Error(w, "method not allowed", 405)
```

### Step 4 — 🟣 Ada: A cherry-pick that can't work

[▶ watch this step animated](../story.html#s55)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`~1` = "one commit before the tip" = the middleware commit. It *edits* `auth.go`, but `auth.go` doesn't exist on `main` (it was created by the skeleton commit, which Ada didn't pick). Git can't apply a diff to a file that isn't there: **conflict**. Lesson: cherry-pick copies a diff, not its dependencies. `--abort` rewinds cleanly.

**Commands**

```bash
cd "$STORY/ada"
git cherry-pick origin/feature/auth~1       # (fails on purpose)
git status -s
git cherry-pick --abort
git status -s
```

**Expected output**

```text
$ git cherry-pick origin/feature/auth~1
CONFLICT (modify/delete): backend/auth.go deleted in HEAD and modified in 54ff2bd (Add bearer-token auth middleware).  Version 54ff2bd (Add bearer-token auth middleware) of backend/auth.go left in tree.
error: could not apply 54ff2bd... Add bearer-token auth middleware
hint: After resolving the conflicts, mark them with
hint: "git add/rm <pathspec>", then run
hint: "git cherry-pick --continue".
hint: You can instead skip this commit with "git cherry-pick --skip".
hint: To abort and get back to the state before "git cherry-pick",
hint: run "git cherry-pick --abort".

$ git status -s
M  README.md
DU backend/auth.go
```

### Step 5 — 🟣 Ada: Ship the hotfix, then merge the whole PR

[▶ watch this step animated](../story.html#s56)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Hotfix is live. When PR #3 is later merged, git sees the fix on both sides and merges **cleanly** — no conflict, no duplicate.

**Commands**

```bash
cd "$STORY/ada"
git push
git merge --no-ff origin/feature/auth -m "Merge PR #3: bearer-token auth"
git push
git push origin --delete feature/auth
git lg --all
```

**Expected output**

```text
$ git push
To ../github.git
   65d53bc..2eba353  main -> main

$ git merge --no-ff origin/feature/auth -m "Merge PR #3: bearer-token auth"
Merge made by the 'ort' strategy.
 README.md       |  3 +++
 backend/auth.go | 14 ++++++++++++++
 2 files changed, 17 insertions(+)
 create mode 100644 backend/auth.go

$ git push
To ../github.git
   2eba353..c3b0c71  main -> main

$ git push origin --delete feature/auth
To ../github.git
 - [deleted]         feature/auth

$ git lg --all
*   c3b0c71 Ada    Merge PR #3: bearer-token auth (HEAD -> main, origin/main)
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

### Step 6 — 🟢 Linus: Linus syncs and tidies

[▶ watch this step animated](../story.html#s57)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

He moves to `main`, pulls everything (the cherry-pick, Ada's merge), and deletes his now-merged branch.

**Commands**

```bash
cd "$STORY/linus"
git fetch --prune
git switch main
git pull
git branch -d feature/auth
```

**Expected output**

```text
$ git fetch --prune
From ../github
 - [deleted]         (none)     -> origin/feature/auth
   65d53bc..c3b0c71  main       -> origin/main

$ git switch main
Switched to branch 'main'
Your branch is behind 'origin/main' by 6 commits, and can be fast-forwarded.
  (use "git pull" to update your local branch)

$ git pull
Updating a750bcc..c3b0c71
Fast-forward
 README.md            |  3 +++
 backend/auth.go      | 14 ++++++++++++++
 backend/handlers.go  |  6 +++++-
 frontend/src/App.jsx |  2 +-
 4 files changed, 23 insertions(+), 2 deletions(-)
 create mode 100644 backend/auth.go

$ git branch -d feature/auth
Deleted branch feature/auth (was a413ded).
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* 65d53bc Ada    Use an ampersand in the footer (HEAD -> main, origin/main)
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
*   c3b0c71 Ada    Merge PR #3: bearer-token auth (HEAD -> main, origin/main)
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

- explain cherry-pick as "copy one commit's diff onto here as a new commit";
- use `git cherry -v` to see which commits a branch still has that you lack;
- know when it fails (missing dependencies) and back out with `git cherry-pick --abort`;

## 🛟 Recovery

**Recovery for Chapter 7 (the rebase):** if your branch looks wrong after rewriting, `git reflog` lists every place `HEAD` has been; `git reset --hard 'HEAD@{N}'` returns to the state before the rebase (Chapter 11 trains this properly).

- Cherry-picked onto the wrong branch? `git reset --hard HEAD~1` (if not pushed) or `git revert HEAD` (if pushed).
- Mid-conflict and lost? `git cherry-pick --abort`. Resolved it? `git add <file>` then `git cherry-pick --continue`.
- Picking several commits: `git cherry-pick A B C`, or a range `git cherry-pick A^..C`. Want the change staged but not committed? Add `-n` (`--no-commit`).

**Nuclear option (always works):** `bash story/replay.sh 7` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 8` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 7](07-rebase.md) · [Chapter 9 ➡](09-stash.md)
