# Chapter 5: Sharing: Remote, Push, Pull

> 🧭 **You are here:** Chapter 5 of 15 · [⬅ Chapter 4](04-the-conflict.md) · [Chapter 6 ➡](06-pull-requests.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada · 🟢 Linus  
> 🧰 **Commands you'll learn:** `git remote add/rename/-v` · `git push -u` · `git fetch` · `git pull` · `git branch -vv` · rejected pushes  
> 🔁 **Start from the right place:** `bash story/replay.sh 4` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s27) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…Ada main (Ch3)"
  branch "linus-work"
  checkout "linus-work"
  commit id: "Linus: Use 127.0.0.1"
  checkout main
  merge "linus-work" id: "Linus: Merge origin/main"
  commit id: "Linus: Friendlier startup log"
  commit id: "Ada: Style the footer"
  merge "linus-work" id: "Ada: pull (merge)" 
```

## 📖 Story beat

Up to now Linus and Ada have been swapping work by pointing at each other's folders. That doesn't scale — you can't push into someone's checked-out repo. They agree on a shared "GitHub": a central **bare** repository both can push to and pull from.
Ada publishes first. Linus re-points his clone at the new shared home, pushes his merge, and Ada catches up. Then they collide in the most classic way: both commit, Linus pushes first, and Ada's push is **rejected**.

## 💡 Concept

A **remote** is a named bookmark to another copy of the repo (`origin` by convention). A **bare** repo has no working files — it's a pure storage hub like GitHub.

| Command | Direction | Touches your files? |
|---|---|---|
| `git fetch` | remote → your *remote-tracking* branches (`origin/main`) | ❌ never |
| `git merge origin/main` | remote-tracking → your branch | ✅ |
| `git pull` | **fetch + merge** in one step | ✅ |
| `git push` | your branch → remote | – |

`git push -u origin main` also sets **upstream tracking**: afterwards plain `git push` / `git pull` / `git status` know which remote branch you mean ("ahead 2, behind 1").

If someone pushed first, git rejects your push (`non-fast-forward`): you must integrate their work (`pull`), then push again.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣🟢 Ada & Linus: Create the shared 'GitHub'

[▶ watch this step animated](../story.html#s28)

> 🟣🟢 **Ada & Linus's terminal** · working folder: `$STORY`

`--bare` = no working tree, just the database. This folder plays the role of GitHub/GitLab for the rest of the story. (You'll see extra progress lines such as `Enumerating objects…` on a real terminal; this guide hides them.)

**Commands**

```bash
cd "$STORY"
git init --bare github.git
```

**Expected output**

```text
$ git init --bare github.git
Initialized empty Git repository in /path/to/git-story/sandbox/github.git/
```

### Step 2 — 🟣 Ada: Ada publishes

[▶ watch this step animated](../story.html#s29)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git remote add <name> <url>` registers the bookmark. `-u` links local `main` ⇄ `origin/main`; `git branch -vv` shows that link in square brackets.

**Commands**

```bash
cd "$STORY/ada"
git remote add origin ../github.git
git remote -v
git push -u origin main
git branch -vv
```

**Expected output**

```text
$ git remote -v
origin	../github.git (fetch)
origin	../github.git (push)

$ git push -u origin main
To ../github.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.

$ git branch -vv
* main 6173754 [origin/main] Merge feature/due-dates
```

### Step 3 — 🟢 Linus: Linus re-points his clone

[▶ watch this step animated](../story.html#s30)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

His `origin` still points at **Ada's laptop folder**. He renames that remote to `ada`, adds the real shared one as `origin`, and sets upstream. `git status` says he's *ahead by 2* (his fix + the merge) — so `git push` is a clean fast-forward.

**Commands**

```bash
cd "$STORY/linus"
git remote -v
git remote rename origin ada
git remote add origin ../github.git
git fetch origin
git branch -u origin/main
git status
git push
```

**Expected output**

```text
$ git remote -v
origin	/path/to/git-story/sandbox/ada (fetch)
origin	/path/to/git-story/sandbox/ada (push)

$ git fetch origin
From ../github
 * [new branch]      main       -> origin/main

$ git branch -u origin/main
branch 'main' set up to track 'origin/main'.

$ git status
On branch main
Your branch is ahead of 'origin/main' by 2 commits.
  (use "git push" to publish your local commits)

nothing to commit, working tree clean

$ git push
To ../github.git
   6173754..77cbe00  main -> main
```

### Step 4 — 🟣 Ada: Ada catches up

[▶ watch this step animated](../story.html#s31)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`fetch` only looked; `status` reports *behind by 2, can be fast-forwarded*; `pull` brings the commits in. Both laptops and GitHub now agree.

**Commands**

```bash
cd "$STORY/ada"
git fetch
git status
git pull
git lg --all
```

**Expected output**

```text
$ git fetch
From ../github
   6173754..77cbe00  main       -> origin/main

$ git status
On branch main
Your branch is behind 'origin/main' by 2 commits, and can be fast-forwarded.
  (use "git pull" to update your local branch)

nothing to commit, working tree clean

$ git pull
Updating 6173754..77cbe00
Fast-forward
 frontend/src/api.js | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git lg --all
*   77cbe00 Linus  Merge origin/main: keep Ada's env var, default to 127.0.0.1 (HEAD -> main, origin/main)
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

### Step 5 — 🟢 Linus: Linus pushes first…

[▶ watch this step animated](../story.html#s32)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

**Commands**

```bash
cd "$STORY/linus"
perl -pi -e 's|backend listening on :8080|task-tracker backend listening on :8080|' backend/main.go
git commit -am "Log a friendlier startup line"
git push
```

**Expected output**

```text
$ git commit -am "Log a friendlier startup line"
[main 0a28299] Log a friendlier startup line
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git push
To ../github.git
   77cbe00..0a28299  main -> main
```

> 🟢 **Authored by Linus — commit `0a28299`: “Log a friendlier startup line”.** Exactly what it contains (`git show 0a28299`):

```diff
diff --git a/backend/main.go b/backend/main.go
index 57ac455..6ef1dee 100644
--- a/backend/main.go
+++ b/backend/main.go
@@ -55,6 +55,6 @@ func main() {
 	mux.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) { w.Write([]byte("ok")) })
 	mux.HandleFunc("/tasks", listOrCreate(db))
 	mux.HandleFunc("/tasks/", toggleOrDelete(db))
-	log.Println("backend listening on :8080")
+	log.Println("task-tracker backend listening on :8080")
 	log.Fatal(http.ListenAndServe(":8080", cors(mux)))
 }
```

### Step 6 — 🟣 Ada: …and Ada's push is rejected

[▶ watch this step animated](../story.html#s33)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Ada committed on top of an *older* `main`. GitHub already has Linus's newer commit, so git refuses to overwrite it. Read the hint: **fetch first**.

**Commands**

```bash
cd "$STORY/ada"
cat >> frontend/src/style.css <<'EOF'
footer { margin-top: 24px; color: #8b87a3; font-size: 13px; }
EOF
git commit -am "Style the footer"
git push       # (fails on purpose)
```

**Expected output**

```text
$ git commit -am "Style the footer"
[main 933e2b2] Style the footer
 1 file changed, 1 insertion(+)

$ git push
To ../github.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '../github.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

> 🟣 **Authored by Ada — commit `933e2b2`: “Style the footer”.** Exactly what it contains (`git show 933e2b2`):

```diff
diff --git a/frontend/src/style.css b/frontend/src/style.css
index c186e6b..6c0ccb9 100644
--- a/frontend/src/style.css
+++ b/frontend/src/style.css
@@ -24,3 +24,4 @@ li { display:flex; justify-content:space-between; align-items:center; padding:10
 li:last-child { border-bottom:0; }
 li.done label { text-decoration:line-through; opacity:.55; }
 .empty { color: #6b6785; font-style: italic; }
+footer { margin-top: 24px; color: #8b87a3; font-size: 13px; }
```

### Step 7 — 🟣 Ada: Integrate, then push

[▶ watch this step animated](../story.html#s34)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git pull` = fetch + merge, which creates a merge commit because both people added work. (`--no-edit` accepts git's default merge message.) Chapter 7 shows a tidier alternative: `pull --rebase`.

**Commands**

```bash
cd "$STORY/ada"
git pull --no-edit
git push
git lg --all
```

**Expected output**

```text
$ git pull --no-edit
From ../github
   77cbe00..0a28299  main       -> origin/main
Merge made by the 'ort' strategy.
 backend/main.go | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git push
To ../github.git
   0a28299..479e3b7  main -> main

$ git lg --all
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

### Step 8 — 🟢 Linus: Linus syncs; inspect the remote

[▶ watch this step animated](../story.html#s35)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`git remote show origin` is a handy dashboard: what's tracked, what `push`/`pull` will do. `git branch -a` lists local **and** remote-tracking branches.

**Commands**

```bash
cd "$STORY/linus"
git pull
git remote show origin
git branch -a
```

**Expected output**

```text
$ git pull
From ../github
   0a28299..479e3b7  main       -> origin/main
Updating 0a28299..479e3b7
Fast-forward
 frontend/src/style.css | 1 +
 1 file changed, 1 insertion(+)

$ git remote show origin
* remote origin
  Fetch URL: ../github.git
  Push  URL: ../github.git
  HEAD branch: main
  Remote branch:
    main tracked
  Local branch configured for 'git pull':
    main merges with remote main
  Local ref configured for 'git push':
    main pushes to main (up to date)

$ git branch -a
* main
  remotes/ada/HEAD -> ada/main
  remotes/ada/main
  remotes/origin/main
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
*   6173754 Ada    Merge feature/due-dates (HEAD -> main)
|\  
| * b8f7a95 Ada    Add due-date formatter
* | 2474cac Ada    Read API URL from VITE_API_URL
|/  
* 4fd2735 Ada    Style the empty state
* d9083c4 Ada    Add EmptyState component
* 32ecca2 Ada    Add footer credit
* ef6a7eb Ada    Rename title to Task Tracker
* 0299e8f Ada    Ignore dependencies, build output and secrets
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

**After this chapter**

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

## ✅ Checkpoint

You should now be able to:

- explain the difference between `fetch`, `pull` and `push` — and which one never changes your files;
- set up a remote and upstream tracking, and read `ahead N, behind M` in `git status`;
- recover from a rejected push without panicking (`pull`, then `push`);

## 🛟 Recovery

- `fatal: 'origin' already exists` → you ran `remote add` twice. Check with `git remote -v`; fix with `git remote set-url origin <url>`.
- `has no upstream branch` → `git push -u origin <branch>` once.
- Never "fix" a rejected push with `--force` on a shared branch: you would erase your teammate's commit. Pull, then push (Chapter 7 covers the one safe form of force).

**Nuclear option (always works):** `bash story/replay.sh 4` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 5` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 4](04-the-conflict.md) · [Chapter 6 ➡](06-pull-requests.md)
