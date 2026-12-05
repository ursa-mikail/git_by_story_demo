# Chapter 10: Undo: restore, reset, revert

> 🧭 **You are here:** Chapter 10 of 15 · [⬅ Chapter 9](09-stash.md) · [Chapter 11 ➡](11-reflog.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada (local undo) · 🟢 Linus (pushes a debug line) · 🟣 Ada (reverts it)  
> 🧰 **Commands you'll learn:** `git restore` · `git restore --staged` · `git reset --soft / --mixed / --hard` · `git revert`  
> 🔁 **Start from the right place:** `bash story/replay.sh 9` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s64) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…main"
  branch "feature/filter"
  checkout "feature/filter"
  commit id: "Ada: Add filter component"
  commit id: "Ada: Style the filter bar"
  commit id: "Experiment: cache (reset --hard)" type: REVERSE
  checkout main
  commit id: "Linus: DEBUG print auth token"
  commit id: "Ada: Revert DEBUG" type: REVERSE
```

## 📖 Story beat

Ada makes four small mistakes in a row — a stray edit, a commit made too early, a commit with the wrong file, and a speculative "cache" experiment that she decides to bin. Each needs a *different* undo, depending on **how far** the mistake got.
Then something worse happens: Linus pushes a `DEBUG` line that prints an auth token, straight onto `main`. Everyone has pulled it. You can't "un-push" shared history — so Ada **reverts** it with a new commit that cancels the old one.

## 💡 Concept

Pick the undo by asking *"how far did the mistake travel?"*

```text
 working tree ──git add──▶ index ──git commit──▶ repository
      ▲                      ▲                        ▲
 git restore <file>   git restore --staged     git reset --soft / --mixed / --hard
```

| Command | Moves branch pointer? | Index | Working tree | Typical use |
|---|---|---|---|---|
| `git restore <file>` | no | – | file reset to last commit | discard edits to a file |
| `git restore --staged <file>` | no | file unstaged | untouched | oops, wrong `git add` |
| `git reset --soft HEAD~1` | ✅ back 1 | **kept** (staged) | kept | redo the last commit |
| `git reset --mixed HEAD~1` (default) | ✅ back 1 | reset | **kept** | un-commit, re-select |
| `git reset --hard HEAD~1` | ✅ back 1 | reset | **reset** ⚠️ | throw the work away |
| `git revert <commit>` | no — adds a new commit | – | – | undo something **already pushed** |

**Rule of thumb:** local and unpushed → `reset`. Shared → `revert` (history only moves forward).

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: restore: undo a file edit

[▶ watch this step animated](../story.html#s65)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

After `restore` the file is back to the last commit. **There is no undo for this one** — uncommitted edits aren't recorded anywhere.

**Commands**

```bash
cd "$STORY/ada"
echo "oops, a stray edit" >> frontend/src/style.css
git diff --stat
git restore frontend/src/style.css
git status -s
```

**Expected output**

```text
$ git diff --stat
 frontend/src/style.css | 1 +
 1 file changed, 1 insertion(+)
```

### Step 2 — 🟣 Ada: restore --staged: undo a git add

[▶ watch this step animated](../story.html#s66)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`M ` (letter in the *left* column) = staged. After `--staged` it moves to the right column (` M`) = still edited, but no longer in the next commit.

**Commands**

```bash
cd "$STORY/ada"
echo "// also stray" >> frontend/src/api.js
git add frontend/src/api.js
git status -s
git restore --staged frontend/src/api.js
git status -s
git restore frontend/src/api.js
```

**Expected output**

```text
$ git status -s
M  frontend/src/api.js

$ git status -s
 M frontend/src/api.js
```

### Step 3 — 🟣 Ada: reset --soft: redo the commit message

[▶ watch this step animated](../story.html#s67)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`--soft` un-commits but leaves everything **staged**, so a fresh `commit -m` is all you need.

**Commands**

```bash
cd "$STORY/ada"
echo ".filters { display: flex; gap: 8px; }" >> frontend/src/style.css
git commit -am "stuff"
git reset --soft HEAD~1
git status -s
git commit -m "Style the filter bar"
```

**Expected output**

```text
$ git commit -am "stuff"
[feature/filter 95520e5] stuff
 1 file changed, 1 insertion(+)

$ git status -s
M  frontend/src/style.css

$ git commit -m "Style the filter bar"
[feature/filter ba53739] Style the filter bar
 1 file changed, 1 insertion(+)
```

### Step 4 — 🟣 Ada: reset (mixed): wrong file in the commit

[▶ watch this step animated](../story.html#s68)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Plain `git reset` (= `--mixed`) un-commits **and** unstages, leaving the edit in the working tree. Then `restore` discards it.

**Commands**

```bash
cd "$STORY/ada"
echo "TODO: remove before release" >> README.md
git add README.md
git commit -m "oops: wrong file"
git reset HEAD~1
git status -s
git restore README.md
```

**Expected output**

```text
$ git commit -m "oops: wrong file"
[feature/filter a328c35] oops: wrong file
 1 file changed, 1 insertion(+)

$ git reset HEAD~1
Unstaged changes after reset:
M	README.md

$ git status -s
 M README.md
```

### Step 5 — 🟣 Ada: reset --hard: bin the experiment ⚠️

[▶ watch this step animated](../story.html#s69)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

**Destructive.** `--hard` moves the branch back *and* overwrites the working tree. The experiment commit is no longer on any branch. Ada shrugs: "it was a dead end." (Hold that thought — Chapter 11 needs it.)

**Commands**

```bash
cd "$STORY/ada"
echo "export const CACHE_TTL = 30;" >> frontend/src/api.js
git commit -am "Experiment: cache tasks in memory"
git reset --hard HEAD~1
git lg
```

**Expected output**

```text
$ git commit -am "Experiment: cache tasks in memory"
[feature/filter d2ee740] Experiment: cache tasks in memory
 1 file changed, 1 insertion(+)

$ git reset --hard HEAD~1
HEAD is now at ba53739 Style the filter bar

$ git lg
* ba53739 Ada    Style the filter bar (HEAD -> feature/filter)
* 29d004d Ada    Add filter state and Filter component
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

### Step 6 — 🟢 Linus: Linus pushes a DEBUG line to main

[▶ watch this step animated](../story.html#s70)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

**Commands**

```bash
cd "$STORY/linus"
git switch main
git pull
perl -pi -e 's|(log.Println\(".*listening on :8080"\))|$1\n\tlog.Println("DEBUG auth token:", os.Getenv("AUTH_TOKEN"))|' backend/main.go
git commit -am "DEBUG: print auth token"
git push
```

**Expected output**

```text
$ git switch main
Already on 'main'
Your branch is up to date with 'origin/main'.

$ git pull
From ../github
   c3b0c71..b14dec7  main       -> origin/main
Updating c3b0c71..b14dec7
Fast-forward
 README.md | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git commit -am "DEBUG: print auth token"
[main d506fa4] DEBUG: print auth token
 1 file changed, 1 insertion(+)

$ git push
To ../github.git
   b14dec7..d506fa4  main -> main
```

> 🟢 **Authored by Linus — commit `d506fa4`: “DEBUG: print auth token”.** Exactly what it contains (`git show d506fa4`):

```diff
diff --git a/backend/main.go b/backend/main.go
index 6ef1dee..f093a35 100644
--- a/backend/main.go
+++ b/backend/main.go
@@ -56,5 +56,6 @@ func main() {
 	mux.HandleFunc("/tasks", listOrCreate(db))
 	mux.HandleFunc("/tasks/", toggleOrDelete(db))
 	log.Println("task-tracker backend listening on :8080")
+	log.Println("DEBUG auth token:", os.Getenv("AUTH_TOKEN"))
 	log.Fatal(http.ListenAndServe(":8080", cors(mux)))
 }
```

### Step 7 — 🟣 Ada: Ada reverts it (shared history)

[▶ watch this step animated](../story.html#s71)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git revert HEAD` creates a **new commit that does the opposite** of the bad one (the diff below shows the `DEBUG` line — 🟢 Linus's code — being removed by 🟣 Ada's commit). Nobody has to rewrite or re-clone anything; the secret-printing line is gone from now on. (For a *merge* commit you'd add `-m 1`: "revert relative to parent 1".)

**Commands**

```bash
cd "$STORY/ada"
git fetch origin
git switch main
git pull
git revert --no-edit HEAD
git push
git switch feature/filter
git lg --all
```

**Expected output**

```text
$ git fetch origin
From ../github
   b14dec7..d506fa4  main       -> origin/main

$ git switch main
Switched to branch 'main'
Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
  (use "git pull" to update your local branch)

$ git pull
Updating b14dec7..d506fa4
Fast-forward
 backend/main.go | 1 +
 1 file changed, 1 insertion(+)

$ git revert --no-edit HEAD
[main c3d50f5] Revert "DEBUG: print auth token"
 Date: Sat Dec 5 22:43:11 2026 +0000
 1 file changed, 1 deletion(-)

$ git push
To ../github.git
   d506fa4..c3d50f5  main -> main

$ git switch feature/filter
Switched to branch 'feature/filter'

$ git lg --all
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

> 🟣 **Authored by Ada — commit `ba53739`: “Style the filter bar”.** Exactly what it contains (`git show ba53739`):

```diff
diff --git a/frontend/src/style.css b/frontend/src/style.css
index 64c3c27..b2f3820 100644
--- a/frontend/src/style.css
+++ b/frontend/src/style.css
@@ -27,3 +27,4 @@ li.done label { text-decoration:line-through; opacity:.55; }
 footer { margin-top: 24px; color: #8b87a3; font-size: 13px; }
 h1 { letter-spacing: -0.5px; }
 li { padding: 10px 0; }
+.filters { display: flex; gap: 8px; }
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* 29d004d Ada    Add filter state and Filter component (HEAD -> feature/filter)
| * b14dec7 Ada    Mention Docker in the README (origin/main, main)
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

## ✅ Checkpoint

You should now be able to:

- pick the right undo for each stage: `restore`, `restore --staged`, `reset --soft/--mixed/--hard`;
- explain why `reset` is for local work and `revert` is for anything already pushed;
- recognise `reset --hard` as the dangerous one — it can destroy uncommitted work;

## 🛟 Recovery

**`reset --hard` is destructive: Chapter 11 is the antidote.** Even a "lost" commit survives in the reflog for ~90 days.

- Reset *too far* with `--soft`/`--mixed`? Nothing is lost: `git reset <old-hash>` (find it in `git reflog`).
- Reverted by mistake? Revert the revert: `git revert <revert-commit>`.
- **Uncommitted** edits destroyed by `restore` or `reset --hard` are not recoverable by git. Commit (even a throwaway `wip`) *before* experimenting.

**Nuclear option (always works):** `bash story/replay.sh 9` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 10` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 9](09-stash.md) · [Chapter 11 ➡](11-reflog.md)
