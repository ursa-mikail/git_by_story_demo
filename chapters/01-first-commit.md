# Chapter 1: The First Commit

> 🧭 **You are here:** Chapter 1 of 15 · [⬅ Start here](00-start-here.md) · [Chapter 2 ➡](02-ignore-and-stage.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada starts the project · 🟢 Linus joins by cloning  
> 🧰 **Commands you'll learn:** `git init` · `git status` · `git add` · `git commit` · `git log` · `git diff` · `git clone`  
> 🔁 **Start from the right place:** `bash story/replay.sh 0` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s1) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "Ada: Add README"
  commit id: "Ada: Add Go backend"
  commit id: "Ada: Add React frontend"
  commit id: "Ada: Document how to run"
```

## 📖 Story beat

Ada has an idea for a tiny task tracker: a list you can add to, tick off, and delete from. She has a folder, a laptop and a rule: *no more `final_v2_REALLY_final` folders.* She wants every change recorded so she can always go back.
Her friend Linus will write the Go + Postgres backend. Before he can, he needs his own copy of her work.
Ada creates the repository, saves her work in three snapshots (README, backend, frontend), checks her history, edits the README, and Linus clones the project.

## 💡 Concept

A **repository** is a folder plus a hidden `.git/` directory that stores every snapshot (**commit**) you have ever saved. Git moves your work through three places:

| Place | What it is | Command that moves things |
|---|---|---|
| **Working tree** | the files you see and edit | – |
| **Index (staging area)** | the *next* commit, being assembled | `git add` |
| **Repository** | permanent history | `git commit` |

`git status` tells you where every file currently is. `git diff` shows what changed. `git clone` copies an entire repository, history included.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: Create the repository

[▶ watch this step animated](../story.html#s2)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git init` turns an ordinary folder into a repository. The two `git config` lines tell git *who you are* — every commit is stamped with this name (that's how we'll tell Ada's code from Linus's code all story long).

**Commands**

```bash
mkdir -p "$STORY/ada"
cd "$STORY/ada"
git init
git config user.name "Ada"
git config user.email "ada@example.com"
git status
```

**Expected output**

```text
$ git init
Initialized empty Git repository in /path/to/git-story/sandbox/ada/.git/

$ git status
On branch main

No commits yet

nothing to commit (create/copy files and use "git add" to track)
```

### Step 2 — 🟣 Ada: Stage and commit the README

[▶ watch this step animated](../story.html#s3)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Watch `git status` change its mind: first the file is **untracked** (git sees it but doesn't care), after `git add` it is **staged** ("Changes to be committed"), after `git commit` it is safe in history.

**Commands**

```bash
cd "$STORY/ada"
cat > README.md <<'EOF'
# Task Tracker
A tiny task list. Ada does the frontend, Linus does the backend.
EOF
git status
git add README.md
git status
git commit -m "Add README"
```

**Expected output**

```text
$ git status
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	README.md

nothing added to commit but untracked files present (use "git add" to track)

$ git status
On branch main

No commits yet

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   README.md

$ git commit -m "Add README"
[main (root-commit) cf7082c] Add README
 1 file changed, 2 insertions(+)
 create mode 100644 README.md
```

> 🟣 **Authored by Ada — commit `cf7082c`: “Add README”.** Exactly what it contains (`git show cf7082c`):

```diff
diff --git a/README.md b/README.md
new file mode 100644
index 0000000..1fa4b19
--- /dev/null
+++ b/README.md
@@ -0,0 +1,2 @@
+# Task Tracker
+A tiny task list. Ada does the frontend, Linus does the backend.
```

### Step 3 — 🟣 Ada: Commit the backend

[▶ watch this step animated](../story.html#s4)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`$ROOT/app/backend` is the real Go code from this tutorial's demo app. `git status -s` is the short format: `??` means untracked.

**Commands**

```bash
cd "$STORY/ada"
cp -R "$ROOT/app/backend" .
git status -s
git add backend
git commit -m "Add Go backend: list, create, toggle, delete tasks"
```

**Expected output**

```text
$ git status -s
?? backend/

$ git commit -m "Add Go backend: list, create, toggle, delete tasks"
[main 18eec7c] Add Go backend: list, create, toggle, delete tasks
 5 files changed, 142 insertions(+)
 create mode 100644 backend/Dockerfile
 create mode 100755 backend/check_toggle.sh
 create mode 100644 backend/go.mod
 create mode 100644 backend/handlers.go
 create mode 100644 backend/main.go
```

### Step 4 — 🟣 Ada: Commit the frontend

[▶ watch this step animated](../story.html#s5)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

**Commands**

```bash
cd "$STORY/ada"
cp -R "$ROOT/app/frontend" .
git add frontend
git commit -m "Add React frontend"
```

**Expected output**

```text
$ git commit -m "Add React frontend"
[main b673484] Add React frontend
 9 files changed, 156 insertions(+)
 create mode 100644 frontend/Dockerfile
 create mode 100644 frontend/index.html
 create mode 100644 frontend/package.json
 create mode 100644 frontend/src/App.jsx
 create mode 100644 frontend/src/Banner.jsx
 create mode 100644 frontend/src/api.js
 create mode 100644 frontend/src/main.jsx
 create mode 100644 frontend/src/style.css
 create mode 100644 frontend/vite.config.js
```

### Step 5 — 🟣 Ada: Read the history

[▶ watch this step animated](../story.html#s6)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git log` is the full story, `--oneline` is the headline version, and `git lg` is a helper alias pre-installed in the sandbox (it prints the author next to every commit; Chapter 15 shows how it's built).

**Commands**

```bash
cd "$STORY/ada"
git log -2
git log --oneline
git lg
```

**Expected output**

```text
$ git log -2
commit b6734848018f6ba0c58c0314b930d7d389d0f217
Author: Ada <ada@example.com>
Date:   <date>

    Add React frontend

commit 18eec7c038056abc1526a806293366f213470fe3
Author: Ada <ada@example.com>
Date:   <date>

    Add Go backend: list, create, toggle, delete tasks

$ git log --oneline
b673484 Add React frontend
18eec7c Add Go backend: list, create, toggle, delete tasks
cf7082c Add README

$ git lg
* b673484 Ada    Add React frontend (HEAD -> main)
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

### Step 6 — 🟣 Ada: Edit a file and look at the change

[▶ watch this step animated](../story.html#s7)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git diff` shows *working tree vs. last commit*. The `-a` in `commit -am` means "stage every already-tracked file for me" — a shortcut; Chapter 2 explains what it skips.

**Commands**

```bash
cd "$STORY/ada"
cat >> README.md <<'EOF'

## Run it
    make up
EOF
git diff
git commit -am "Document how to run the demo"
```

**Expected output** — `git diff`  
> 🟣 **Code written by Ada** (`+` green = added, `-` red = removed)

```diff
diff --git a/README.md b/README.md
index 1fa4b19..b408f97 100644
--- a/README.md
+++ b/README.md
@@ -1,2 +1,5 @@
 # Task Tracker
 A tiny task list. Ada does the frontend, Linus does the backend.
+
+## Run it
+    make up
```

**Expected output**

```text
$ git commit -am "Document how to run the demo"
[main 4aa9e27] Document how to run the demo
 1 file changed, 3 insertions(+)
```

### Step 7 — 🟢 Linus: Linus clones the project

[▶ watch this step animated](../story.html#s8)

> 🟢 **Linus's terminal** · working folder: `$STORY`

`git clone <where> <folder>` copies everything, history included. Linus sets *his own* identity in *his* copy. `git remote -v` shows git remembered where the copy came from (it calls that place **origin**) — Chapter 5 builds on this.

**Commands**

```bash
cd "$STORY"
git clone ada linus
cd linus
git config user.name "Linus"
git config user.email "linus@example.com"
git lg
git remote -v
```

**Expected output**

```text
$ git clone ada linus
Cloning into 'linus'...
done.

$ git lg
* 4aa9e27 Ada    Document how to run the demo (HEAD -> main, origin/main, origin/HEAD)
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README

$ git remote -v
origin	/path/to/git-story/sandbox/ada (fetch)
origin	/path/to/git-story/sandbox/ada (push)
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
(no repository yet)
```

**After this chapter**

```text
* 4aa9e27 Ada    Document how to run the demo (HEAD -> main)
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

## ✅ Checkpoint

You should now be able to:

- explain the working tree → index → repository flow in one sentence;
- read `git status` and know whether a file is untracked, modified or staged;
- create a repo with `init`, record work with `add` + `commit`, and browse it with `log` / `diff`;

## 🛟 Recovery

- Typed a wrong commit message *just now*? `git commit --amend -m "Better message"` rewrites the last commit (safe while it is still only on your machine).
- `fatal: not a git repository` → you are in the wrong folder. Run `cd "$STORY/ada"`.
- `$STORY` is empty → you forgot `source story/start.sh` in this terminal.
- Anything else: `bash story/replay.sh 0` wipes the sandbox, then start Chapter 1 again.

**Nuclear option (always works):** `bash story/replay.sh 0` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 1` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Start here](00-start-here.md) · [Chapter 2 ➡](02-ignore-and-stage.md)
