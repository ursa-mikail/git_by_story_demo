# Chapter 13: Who Broke It? blame, grep, bisect

> 🧭 **You are here:** Chapter 13 of 15 · [⬅ Chapter 12](12-tags-and-release.md) · [Chapter 14 ➡](14-worktree.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada (investigates) · 🟢🟣 both (a busy week of commits)  
> 🧰 **Commands you'll learn:** `git blame` · `git grep` · `git log -S` · `git bisect start/good/bad/run/reset` · `git revert` (again)  
> 🔁 **Start from the right place:** `bash story/replay.sh 12` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s84) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "v1.0.0 (good)" tag: "v1.0.0"
  commit id: "Linus: Document the API"
  commit id: "Ada: Soften delete button"
  commit id: "Linus: Simplify toggle (BAD)" type: HIGHLIGHT
  commit id: "Ada: Mute empty state"
  commit id: "Linus: Log ready"
  commit id: "Ada: Comment helpers"
  commit id: "Linus: Note Go version"
  commit id: "Ada: Revert Simplify toggle" type: REVERSE
```

## 📖 Story beat

A week passes (we fast-forward it with one script: seven commits, alternating Ada and Linus). Then a tester reports: *"Ticking a task works, but un-ticking it does nothing."* The bug **wasn't there in v1.0.0**. Somewhere in seven commits, one broke it.
Ada could read all seven diffs. Instead she asks git to **binary-search** history: git checks out the middle commit, she (or a script) says good/bad, and in two or three steps the culprit is found. Then she undoes it with a revert.

## 💡 Concept

- `git blame <file>` — for every line, who last changed it and in which commit.
- `git grep <text>` — search tracked files (fast, ignores `node_modules`).
- `git log -S"text"` — the **pickaxe**: commits that *added or removed* that exact text.
- `git bisect` — binary search for the commit that introduced a bug. With *N* commits it needs only about log₂N steps.

```text
 good ──●──●──●──●──●──●──●── bad        bisect tests the middle, discards half, repeats
```

`git bisect run <script>` automates it: the script must exit **0 for good**, **non-zero for bad**. Our script is `backend/check_toggle.sh` (it fails if the toggle logic stops flipping `done`).

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: A week of teamwork passes

[▶ watch this step animated](../story.html#s85)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

The helper script (`story/busy-week.sh`, readable!) makes seven commits as alternating authors. Ada's own repo now has `v1.0.0` plus seven newer commits.

**Commands**

```bash
cd "$STORY/ada"
git switch main
git pull
bash "$ROOT/story/busy-week.sh"
git lg -n 9
```

**Expected output**

```text
$ git switch main
Already on 'main'
Your branch is up to date with 'origin/main'.

$ git pull
Already up to date.

$ bash "$ROOT/story/busy-week.sh"
seven commits added to Ada's main.

$ git lg -n 9
* e488cc2 Linus  Note the Go version (HEAD -> main)
* cee3e03 Ada    Comment the API helpers
* 500da39 Linus  Log when the server is ready
* 4a5926f Ada    Mute the empty-state colour
* 044af32 Linus  Simplify toggle: set done directly
* dfa3ce2 Ada    Soften the delete button
* 03edaa0 Linus  Document the API in README
*   8857cf8 Ada    Merge feature/filter (tag: v1.0.0, origin/main)
|\  
| * 8c355f2 Ada    Experiment: cache tasks in memory
```

### Step 2 — 🟣 Ada: Reproduce the bug with the smoke test

[▶ watch this step animated](../story.html#s86)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Exit code **1** = broken.

**Commands**

```bash
cd "$STORY/ada"
./backend/check_toggle.sh; echo "exit code: $?"
```

**Expected output**

```text
$ ./backend/check_toggle.sh; echo "exit code: $?"
exit code: 1
```

### Step 3 — 🟣 Ada: Three ways to look: grep, blame, pickaxe

[▶ watch this step animated](../story.html#s87)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`blame` already points at a suspect — but blame only shows the *last* change to a line, which isn't always the culprit (e.g. a later reformat hides it). The pickaxe shows both ends of the story: the commit that removed `NOT done` and the original that introduced it. When the cause isn't this obvious, you bisect.

**Commands**

```bash
cd "$STORY/ada"
git grep -n "SET done" -- backend
git blame --date=short -L '/SET done/,+1' backend/handlers.go
git log -S"NOT done" --oneline -- backend/handlers.go
```

**Expected output**

```text
$ git grep -n "SET done" -- backend
backend/check_toggle.sh:3:grep -q 'SET done = NOT done' "$(dirname "$0")/handlers.go"
backend/handlers.go:64:			db.Exec("UPDATE tasks SET done = TRUE WHERE id = $1", id)

$ git blame --date=short -L '/SET done/,+1' backend/handlers.go
044af325 (Linus <date> 64) 			db.Exec("UPDATE tasks SET done = TRUE WHERE id = $1", id)

$ git log -S"NOT done" --oneline -- backend/handlers.go
044af32 Simplify toggle: set done directly
18eec7c Add Go backend: list, create, toggle, delete tasks
```

### Step 4 — 🟣 Ada: Let git find the culprit automatically

[▶ watch this step animated](../story.html#s88)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

We tell git: HEAD is **bad**, `v1.0.0` is **good**, and the script decides for each commit it checks out. Seven commits → only two test runs. `git bisect reset` returns you to `main` — **never forget it**, bisect leaves you on a detached HEAD.

**Commands**

```bash
cd "$STORY/ada"
git bisect start
git bisect bad
git bisect good v1.0.0
git bisect run ./backend/check_toggle.sh
git bisect log
git bisect reset
```

**Expected output**

```text
$ git bisect start
status: waiting for both good and bad commits

$ git bisect bad
status: waiting for good commit(s), bad commit known

$ git bisect good v1.0.0
Bisecting: 3 revisions left to test after this (roughly 2 steps)
[044af3250f5cf92e8785e361bb38f794a3290bc4] Simplify toggle: set done directly

$ git bisect run ./backend/check_toggle.sh
running './backend/check_toggle.sh'
Bisecting: 0 revisions left to test after this (roughly 1 step)
[dfa3ce25c4df56a15a22930683013fa2f270fdba] Soften the delete button
running './backend/check_toggle.sh'
044af3250f5cf92e8785e361bb38f794a3290bc4 is the first bad commit
commit 044af3250f5cf92e8785e361bb38f794a3290bc4
Author: Linus <linus@example.com>
Date:   <date>

    Simplify toggle: set done directly

 backend/handlers.go | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
bisect found first bad commit

$ git bisect log
git bisect start
# status: waiting for both good and bad commits
# bad: [e488cc297370f65a17d592e32edc0b478045d147] Note the Go version
git bisect bad e488cc297370f65a17d592e32edc0b478045d147
# status: waiting for good commit(s), bad commit known
# good: [8857cf8fbaee28141837d1cd16174af865c64b0e] Merge feature/filter
git bisect good 8857cf8fbaee28141837d1cd16174af865c64b0e
# bad: [044af3250f5cf92e8785e361bb38f794a3290bc4] Simplify toggle: set done directly
git bisect bad 044af3250f5cf92e8785e361bb38f794a3290bc4
# good: [dfa3ce25c4df56a15a22930683013fa2f270fdba] Soften the delete button
git bisect good dfa3ce25c4df56a15a22930683013fa2f270fdba
# first bad commit: [044af3250f5cf92e8785e361bb38f794a3290bc4] Simplify toggle: set done directly

$ git bisect reset
Previous HEAD position was dfa3ce2 Soften the delete button
Switched to branch 'main'
Your branch is ahead of 'origin/main' by 7 commits.
  (use "git push" to publish your local commits)
```

### Step 5 — 🟣 Ada: Revert the culprit and ship

[▶ watch this step animated](../story.html#s89)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`$(git log -1 --grep=… --format=%H)` fetches the culprit's hash so the block is copy-pasteable. Revert (Chapter 10) because the commit is shared history.

**Commands**

```bash
cd "$STORY/ada"
git revert --no-edit $(git log -1 --grep='Simplify toggle' --format=%H)
./backend/check_toggle.sh && echo "toggle OK"
git push
git lg -n 10
```

**Expected output**

```text
$ git revert --no-edit $(git log -1 --grep='Simplify toggle' --format=%H)
[main d7015b1] Revert "Simplify toggle: set done directly"
 Date: Sat Dec 5 22:43:14 2026 +0000
 1 file changed, 1 insertion(+), 1 deletion(-)

$ ./backend/check_toggle.sh && echo "toggle OK"
toggle OK

$ git push
To ../github.git
   8857cf8..d7015b1  main -> main

$ git lg -n 10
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
```

> 🟣 **Authored by Ada — commit `d7015b1`: “Revert "Simplify toggle: set done directly"”.** Exactly what it contains (`git show d7015b1`):

```diff
diff --git a/backend/handlers.go b/backend/handlers.go
index f8df4e7..d0928de 100644
--- a/backend/handlers.go
+++ b/backend/handlers.go
@@ -61,7 +61,7 @@ func toggleOrDelete(db *sql.DB) http.HandlerFunc {
 		}
 		switch r.Method {
 		case http.MethodPatch:
-			db.Exec("UPDATE tasks SET done = TRUE WHERE id = $1", id)
+			db.Exec("UPDATE tasks SET done = NOT done WHERE id = $1", id)
 			w.WriteHeader(http.StatusNoContent)
 		case http.MethodDelete:
 			res, err := db.Exec("DELETE FROM tasks WHERE id = $1", id)
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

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

## ✅ Checkpoint

You should now be able to:

- find who/what changed a line with `blame`, `grep`, and `log -S`;
- run a manual or automated `git bisect` with a good and a bad commit, and always `bisect reset` after;
- write a pass/fail script (exit 0/1) that `bisect run` can use;

## 🛟 Recovery

- Stuck "in the middle of a bisect" (`git status` says so)? `git bisect reset`.
- Marked a commit good/bad by mistake? `git bisect log > log.txt`, edit the file, then `git bisect replay log.txt`.
- Commit can't be tested (doesn't build)? `git bisect skip`.
- `bisect run` printed a weird commit? Your script's exit code is the only thing git trusts — run it yourself on that commit.

**Nuclear option (always works):** `bash story/replay.sh 12` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 13` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 12](12-tags-and-release.md) · [Chapter 14 ➡](14-worktree.md)
