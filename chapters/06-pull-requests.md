# Chapter 6: Pull Requests: Review, Merge Commit vs Squash

> 🧭 **You are here:** Chapter 6 of 15 · [⬅ Chapter 5](05-remotes.md) · [Chapter 7 ➡](07-rebase.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟢 Linus (PR #1 author) · 🟣 Ada (reviewer, then PR #2 author) · 🟢 Linus (reviewer)  
> 🧰 **Commands you'll learn:** `git switch -c` + `git push -u` · `git diff main...branch` · `git log main..branch` · `git merge --no-ff` · `git merge --squash` · `git push origin --delete` · `git fetch --prune`  
> 🔁 **Start from the right place:** `bash story/replay.sh 5` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s36) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…main after Ch5"
  branch "feature/validation"
  checkout "feature/validation"
  commit id: "Linus: Reject empty titles"
  commit id: "Linus: Cap title length"
  commit id: "Linus: Trim whitespace"
  checkout main
  merge "feature/validation" id: "Ada: Merge PR #1"
  branch "feature/ui-polish"
  checkout "feature/ui-polish"
  commit id: "Ada: wip"
  commit id: "Ada: fix spacing"
  commit id: "Ada: polish placeholder"
  checkout main
  commit id: "Linus: UI polish (#2) squash"
```

## 📖 Story beat

Nobody pushes straight to `main` anymore. Linus builds input validation on a branch and opens **PR #1** (pull request). Ada reviews it, asks for one change, Linus pushes a follow-up commit, and Ada merges with a **merge commit** that preserves the whole story.
Then Ada's own PR #2 ("UI polish") arrives with three messy commits named *wip*, *fix spacing*, *polish placeholder*. Nobody wants those on `main` forever, so Linus **squashes** them into one.

## 💡 Concept

A **pull request** isn't a git feature — it's GitHub/GitLab's *conversation around a branch*: "please merge `feature/x` into `main`; here's the diff; discuss". Git's part is simple: push a branch, review it, merge it.

| Merge style | Command | History afterwards | Use when |
|---|---|---|---|
| **Merge commit** | `git merge --no-ff` | every commit kept + a merge bubble | each commit is meaningful |
| **Squash** | `git merge --squash` + `git commit` | one tidy commit, branch commits dropped | the branch is full of "wip" |

Review helpers: `git log main..branch` = *commits the PR adds*; `git diff main...branch` (three dots) = *the PR's changes only*, ignoring what `main` did meanwhile.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟢 Linus: Linus: branch, two commits, push (PR #1)

[▶ watch this step animated](../story.html#s37)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

On GitHub he would now click **Compare & pull request** and write a title and description. The code is on the server — that's all git needs.

**Commands**

```bash
cd "$STORY/linus"
git switch -c feature/validation
perl -0pi -e 's|(\t\t\tjson.NewDecoder\(r.Body\).Decode\(&t\)\n)|$1\t\t\tif t.Title == "" {\n\t\t\t\thttp.Error(w, "title required", http.StatusBadRequest)\n\t\t\t\treturn\n\t\t\t}\n|' backend/handlers.go
git commit -am "Reject empty task titles"
perl -0pi -e 's|(http.StatusBadRequest\)\n\t\t\t\treturn\n\t\t\t\}\n)|$1\t\t\tif len(t.Title) > 200 {\n\t\t\t\thttp.Error(w, "title too long", http.StatusBadRequest)\n\t\t\t\treturn\n\t\t\t}\n|' backend/handlers.go
git commit -am "Cap task titles at 200 characters"
git push -u origin feature/validation
```

**Expected output**

```text
$ git switch -c feature/validation
Switched to a new branch 'feature/validation'

$ git commit -am "Reject empty task titles"
[feature/validation 6885c07] Reject empty task titles
 1 file changed, 4 insertions(+)

$ git commit -am "Cap task titles at 200 characters"
[feature/validation e817812] Cap task titles at 200 characters
 1 file changed, 4 insertions(+)

$ git push -u origin feature/validation
To ../github.git
 * [new branch]      feature/validation -> feature/validation
branch 'feature/validation' set up to track 'origin/feature/validation'.
```

> 🟢 **Authored by Linus — commit `e817812`: “Cap task titles at 200 characters”.** Exactly what it contains (`git show e817812`):

```diff
diff --git a/backend/handlers.go b/backend/handlers.go
index cfa8778..e390cb1 100644
--- a/backend/handlers.go
+++ b/backend/handlers.go
@@ -38,6 +38,10 @@ func listOrCreate(db *sql.DB) http.HandlerFunc {
 				http.Error(w, "title required", http.StatusBadRequest)
 				return
 			}
+			if len(t.Title) > 200 {
+				http.Error(w, "title too long", http.StatusBadRequest)
+				return
+			}
 			db.QueryRow("INSERT INTO tasks(title) VALUES($1) RETURNING id", t.Title).Scan(&t.ID)
 			w.WriteHeader(http.StatusCreated)
 			json.NewEncoder(w).Encode(t)
```

### Step 2 — 🟣 Ada: Ada: review PR #1 locally

[▶ watch this step animated](../story.html#s38)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git switch <name>` on a branch that only exists on the remote creates a local branch that tracks it. Ada reads the PR's diff. Her review comment on GitHub: *"Titles like `   ` (spaces only) will pass — please trim first."*

**Commands**

```bash
cd "$STORY/ada"
git fetch origin
git switch feature/validation
git log --oneline main..feature/validation
git diff main...feature/validation
```

**Expected output**

```text
$ git fetch origin
From ../github
 * [new branch]      feature/validation -> origin/feature/validation

$ git switch feature/validation
Switched to a new branch 'feature/validation'
branch 'feature/validation' set up to track 'origin/feature/validation'.

$ git log --oneline main..feature/validation
e817812 Cap task titles at 200 characters
6885c07 Reject empty task titles
```

**Expected output** — `git diff main...feature/validation`  
> 🟢 **Code written by Linus** (`+` green = added, `-` red = removed)

```diff
diff --git a/backend/handlers.go b/backend/handlers.go
index f2a4d06..e390cb1 100644
--- a/backend/handlers.go
+++ b/backend/handlers.go
@@ -34,6 +34,14 @@ func listOrCreate(db *sql.DB) http.HandlerFunc {
 		case http.MethodPost:
 			var t Task
 			json.NewDecoder(r.Body).Decode(&t)
+			if t.Title == "" {
+				http.Error(w, "title required", http.StatusBadRequest)
+				return
+			}
+			if len(t.Title) > 200 {
+				http.Error(w, "title too long", http.StatusBadRequest)
+				return
+			}
 			db.QueryRow("INSERT INTO tasks(title) VALUES($1) RETURNING id", t.Title).Scan(&t.ID)
 			w.WriteHeader(http.StatusCreated)
 			json.NewEncoder(w).Encode(t)
```

### Step 3 — 🟢 Linus: Linus: address the review

[▶ watch this step animated](../story.html#s39)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

Follow-up commits on the same branch update the open PR automatically.

**Commands**

```bash
cd "$STORY/linus"
perl -pi -e 's|^(\t\t\tif t.Title == "")|\t\t\tt.Title = strings.TrimSpace(t.Title)\n$1|' backend/handlers.go
git commit -am "Trim whitespace before validating (review feedback)"
git push
```

**Expected output**

```text
$ git commit -am "Trim whitespace before validating (review feedback)"
[feature/validation 25c5161] Trim whitespace before validating (review feedback)
 1 file changed, 1 insertion(+)

$ git push
To ../github.git
   e817812..25c5161  feature/validation -> feature/validation
```

> 🟢 **Authored by Linus — commit `25c5161`: “Trim whitespace before validating (review feedback)”.** Exactly what it contains (`git show 25c5161`):

```diff
diff --git a/backend/handlers.go b/backend/handlers.go
index e390cb1..91c7587 100644
--- a/backend/handlers.go
+++ b/backend/handlers.go
@@ -34,6 +34,7 @@ func listOrCreate(db *sql.DB) http.HandlerFunc {
 		case http.MethodPost:
 			var t Task
 			json.NewDecoder(r.Body).Decode(&t)
+			t.Title = strings.TrimSpace(t.Title)
 			if t.Title == "" {
 				http.Error(w, "title required", http.StatusBadRequest)
 				return
```

### Step 4 — 🟣 Ada: Ada: approve and merge with a merge commit

[▶ watch this step animated](../story.html#s40)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`--no-ff` forces a merge commit even when a fast-forward was possible, so the PR stays visible in history as a bubble. Afterwards the branch is deleted on the server (`push origin --delete`) and locally (`branch -d`).

**Commands**

```bash
cd "$STORY/ada"
git fetch origin
git switch main
git merge --no-ff origin/feature/validation -m "Merge PR #1: validate task titles"
git push
git push origin --delete feature/validation
git branch -d feature/validation
git lg --all
```

**Expected output**

```text
$ git fetch origin
From ../github
   e817812..25c5161  feature/validation -> origin/feature/validation

$ git switch main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.

$ git merge --no-ff origin/feature/validation -m "Merge PR #1: validate task titles"
Merge made by the 'ort' strategy.
 backend/handlers.go | 9 +++++++++
 1 file changed, 9 insertions(+)

$ git push
To ../github.git
   479e3b7..c20b77d  main -> main

$ git push origin --delete feature/validation
To ../github.git
 - [deleted]         feature/validation

$ git branch -d feature/validation
Deleted branch feature/validation (was e817812).

$ git lg --all
*   c20b77d Ada    Merge PR #1: validate task titles (HEAD -> main, origin/main)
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

### Step 5 — 🟣 Ada: Ada: opens PR #2 with messy commits

[▶ watch this step animated](../story.html#s41)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

**Commands**

```bash
cd "$STORY/ada"
git switch -c feature/ui-polish
cat >> frontend/src/style.css <<'EOF'
h1 { letter-spacing: -0.5px; }
EOF
git commit -am "wip"
cat >> frontend/src/style.css <<'EOF'
li { padding: 10px 0; }
EOF
git commit -am "fix spacing"
perl -pi -e 's/What needs doing\?/What needs doing today?/' frontend/src/App.jsx
git commit -am "polish placeholder"
git push -u origin feature/ui-polish
git log --oneline main..feature/ui-polish
```

**Expected output**

```text
$ git switch -c feature/ui-polish
Switched to a new branch 'feature/ui-polish'

$ git commit -am "wip"
[feature/ui-polish 7a6c9d9] wip
 1 file changed, 1 insertion(+)

$ git commit -am "fix spacing"
[feature/ui-polish 71e1b0f] fix spacing
 1 file changed, 1 insertion(+)

$ git commit -am "polish placeholder"
[feature/ui-polish 7ee0bd1] polish placeholder
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git push -u origin feature/ui-polish
To ../github.git
 * [new branch]      feature/ui-polish -> feature/ui-polish
branch 'feature/ui-polish' set up to track 'origin/feature/ui-polish'.

$ git log --oneline main..feature/ui-polish
7ee0bd1 polish placeholder
71e1b0f fix spacing
7a6c9d9 wip
```

### Step 6 — 🟢 Linus: Linus: reviews PR #2 and squash-merges it

[▶ watch this step animated](../story.html#s42)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

First Linus tidies up PR #1 on his side (`fetch --prune` forgets deleted remote branches; `pull` catches up). Then `merge --squash` stages the *combined* result of all three commits **without committing**; he commits it once. Because Linus typed the commit, git records him as author — the `Co-authored-by:` trailer is how GitHub credits Ada.

**Commands**

```bash
cd "$STORY/linus"
git fetch --prune
git switch main
git pull
git branch -d feature/validation
git merge --squash origin/feature/ui-polish
git status -s
git commit -m "UI polish (#2)" -m "Co-authored-by: Ada <ada@example.com>"
git push
git lg --all
```

**Expected output**

```text
$ git fetch --prune
From ../github
 - [deleted]         (none)            -> origin/feature/validation
 * [new branch]      feature/ui-polish -> origin/feature/ui-polish
   479e3b7..c20b77d  main              -> origin/main

$ git switch main
Switched to branch 'main'
Your branch is behind 'origin/main' by 4 commits, and can be fast-forwarded.
  (use "git pull" to update your local branch)

$ git pull
Updating 479e3b7..c20b77d
Fast-forward
 backend/handlers.go | 9 +++++++++
 1 file changed, 9 insertions(+)

$ git branch -d feature/validation
Deleted branch feature/validation (was 25c5161).

$ git merge --squash origin/feature/ui-polish
Updating c20b77d..7ee0bd1
Fast-forward
Squash commit -- not updating HEAD
 frontend/src/App.jsx   | 2 +-
 frontend/src/style.css | 2 ++
 2 files changed, 3 insertions(+), 1 deletion(-)

$ git status -s
M  frontend/src/App.jsx
M  frontend/src/style.css

$ git commit -m "UI polish (#2)" -m "Co-authored-by: Ada <ada@example.com>"
[main a750bcc] UI polish (#2)
 2 files changed, 3 insertions(+), 1 deletion(-)

$ git push
To ../github.git
   c20b77d..a750bcc  main -> main

$ git lg --all
* a750bcc Linus  UI polish (#2) (HEAD -> main, origin/main)
| * 7ee0bd1 Ada    polish placeholder (origin/feature/ui-polish)
| * 71e1b0f Ada    fix spacing
| * 7a6c9d9 Ada    wip
|/  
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

> 🟢 **Authored by Linus — commit `a750bcc`: “UI polish (#2)”.** Exactly what it contains (`git show a750bcc`):

```diff
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 47d5c1c..3f3eca2 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -23,7 +23,7 @@ export default function App() {
       <Banner />
       <h1>Task Tracker</h1>
       <form onSubmit={submit}>
-        <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="What needs doing?" />
+        <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="What needs doing today?" />
         <button>Add</button>
       </form>
       <ul>
diff --git a/frontend/src/style.css b/frontend/src/style.css
index 6c0ccb9..64c3c27 100644
--- a/frontend/src/style.css
+++ b/frontend/src/style.css
@@ -25,3 +25,5 @@ li:last-child { border-bottom:0; }
 li.done label { text-decoration:line-through; opacity:.55; }
 .empty { color: #6b6785; font-style: italic; }
 footer { margin-top: 24px; color: #8b87a3; font-size: 13px; }
+h1 { letter-spacing: -0.5px; }
+li { padding: 10px 0; }
```

### Step 7 — 🟣 Ada: Ada: clean up after the squash

[▶ watch this step animated](../story.html#s43)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Once the server's copy is deleted, `-d` refuses: after a squash git can't *see* that her three commits were merged (the squashed commit has a different hash), so it thinks they're unmerged. Ada knows the work is safe on `main`, so she forces with `-D`. This is the classic squash side-effect.

**Commands**

```bash
cd "$STORY/ada"
git fetch origin
git switch main
git pull
git push origin --delete feature/ui-polish
git branch -d feature/ui-polish       # (fails on purpose)
git branch -D feature/ui-polish
git lg --all
```

**Expected output**

```text
$ git fetch origin
From ../github
   c20b77d..a750bcc  main       -> origin/main

$ git switch main
Switched to branch 'main'
Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
  (use "git pull" to update your local branch)

$ git pull
Updating c20b77d..a750bcc
Fast-forward
 frontend/src/App.jsx   | 2 +-
 frontend/src/style.css | 2 ++
 2 files changed, 3 insertions(+), 1 deletion(-)

$ git push origin --delete feature/ui-polish
To ../github.git
 - [deleted]         feature/ui-polish

$ git branch -d feature/ui-polish
error: the branch 'feature/ui-polish' is not fully merged.
If you are sure you want to delete it, run 'git branch -D feature/ui-polish'

$ git branch -D feature/ui-polish
Deleted branch feature/ui-polish (was 7ee0bd1).

$ git lg --all
* a750bcc Linus  UI polish (#2) (HEAD -> main, origin/main)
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

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
*   479e3b7 Ada    Merge branch 'main' of ../github (HEAD -> main, origin/main)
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
* a750bcc Linus  UI polish (#2) (HEAD -> main, origin/main)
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

- run the PR loop in plain git: branch → push → review (`log main..x`, `diff main...x`) → follow-up commit → merge;
- choose between `--no-ff` merge commits and `--squash`, and explain what each leaves in history;
- delete finished branches locally, on the remote, and prune stale remote-tracking refs;

## 🛟 Recovery

- Merged a PR by mistake? If **not pushed**: `git reset --hard ORIG_HEAD`. If pushed: `git revert -m 1 <merge-commit>` (Chapter 10).
- Squash left the branch "unmerged"? That is expected; `git branch -D` is the right tool *after* you've confirmed the squash commit is on `main`.
- `error: pathspec 'feature/x' did not match` → run `git fetch` first so the remote branch exists locally.

**Nuclear option (always works):** `bash story/replay.sh 5` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 6` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 5](05-remotes.md) · [Chapter 7 ➡](07-rebase.md)
