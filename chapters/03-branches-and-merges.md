# Chapter 3: Branches: Fast-Forward and Three-Way

> 🧭 **You are here:** Chapter 3 of 15 · [⬅ Chapter 2](02-ignore-and-stage.md) · [Chapter 4 ➡](04-the-conflict.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada  
> 🧰 **Commands you'll learn:** `git branch` · `git switch` · `git checkout` · `git merge` (fast-forward & 3-way) · `git branch -d` · detached HEAD  
> 🔁 **Start from the right place:** `bash story/replay.sh 2` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s15) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "Ch2: 7 commits so far"
  commit id: "Ada: EmptyState component"
  commit id: "Ada: Style empty state"
  branch "feature/due-dates"
  checkout "feature/due-dates"
  commit id: "Ada: Due-date formatter"
  checkout main
  commit id: "Ada: Read API URL from env"
  merge "feature/due-dates" id: "Ada: Merge feature/due-dates"
```

## 📖 Story beat

Ada wants to try two ideas — an "empty state" message and due dates — without risking the working app. In git, ideas live on **branches**: cheap, movable pointers to a commit.
The first branch is simple; nothing else happens on `main`, so merging is a formality (a **fast-forward**). The second isn't: while she builds due dates, she also has to fix something on `main`. Now history has genuinely **diverged**, and git has to weave the two lines together with a **merge commit**.

## 💡 Concept

A **branch** is just a name pointing at a commit; **HEAD** is "the branch (or commit) you are standing on". `git switch` moves HEAD.

| Merge kind | When | Result |
|---|---|---|
| **Fast-forward** | `main` hasn't moved since you branched | git just slides the `main` pointer forward — no new commit |
| **Three-way** | both branches have new commits | git creates a **merge commit** with two parents |

`git checkout` is the older, do-everything command; `git switch` (move between branches) and `git restore` (undo file changes) are its modern, safer halves. Both work.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: Branch off and commit twice

[▶ watch this step animated](../story.html#s16)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git switch -c <name>` = create a branch **and** move onto it. `main` is untouched, still one step behind.

**Commands**

```bash
cd "$STORY/ada"
git branch
git switch -c feature/empty-state
cat > frontend/src/EmptyState.jsx <<'EOF'
export default function EmptyState() {
  return <p className="empty">Nothing to do. Enjoy the quiet.</p>;
}
EOF
git add frontend/src/EmptyState.jsx
git commit -m "Add EmptyState component"
cat >> frontend/src/style.css <<'EOF'
.empty { color: #6b6785; font-style: italic; }
EOF
git commit -am "Style the empty state"
git lg --all
```

**Expected output**

```text
$ git branch
* main

$ git switch -c feature/empty-state
Switched to a new branch 'feature/empty-state'

$ git commit -m "Add EmptyState component"
[feature/empty-state d9083c4] Add EmptyState component
 1 file changed, 3 insertions(+)
 create mode 100644 frontend/src/EmptyState.jsx

$ git commit -am "Style the empty state"
[feature/empty-state 4fd2735] Style the empty state
 1 file changed, 1 insertion(+)

$ git lg --all
* 4fd2735 Ada    Style the empty state (HEAD -> feature/empty-state)
* d9083c4 Ada    Add EmptyState component
* 32ecca2 Ada    Add footer credit (main)
* ef6a7eb Ada    Rename title to Task Tracker
* 0299e8f Ada    Ignore dependencies, build output and secrets
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

### Step 2 — 🟣 Ada: Merge #1: fast-forward

[▶ watch this step animated](../story.html#s17)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`main` had no new commits, so git just moved the pointer: **Fast-forward**. `-d` deletes the branch *label* (safe: git refuses if the work isn't merged). The commits stay.

**Commands**

```bash
cd "$STORY/ada"
git checkout main               # same as: git switch main
git merge feature/empty-state
git lg --all
git branch -d feature/empty-state
```

**Expected output**

```text
$ git checkout main
Switched to branch 'main'

$ git merge feature/empty-state
Updating 32ecca2..4fd2735
Fast-forward
 frontend/src/EmptyState.jsx | 3 +++
 frontend/src/style.css      | 1 +
 2 files changed, 4 insertions(+)
 create mode 100644 frontend/src/EmptyState.jsx

$ git lg --all
* 4fd2735 Ada    Style the empty state (HEAD -> main, feature/empty-state)
* d9083c4 Ada    Add EmptyState component
* 32ecca2 Ada    Add footer credit
* ef6a7eb Ada    Rename title to Task Tracker
* 0299e8f Ada    Ignore dependencies, build output and secrets
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README

$ git branch -d feature/empty-state
Deleted branch feature/empty-state (was 4fd2735).
```

### Step 3 — 🟣 Ada: Diverge: a branch and a change on main

[▶ watch this step animated](../story.html#s18)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

While Ada was on `feature/due-dates`, she realised the API address should be configurable, and switched back to `main` to fix it there. The graph now **forks** — remember this one-line change to `api.js`, it comes back in Chapter 4.

**Commands**

```bash
cd "$STORY/ada"
git switch -c feature/due-dates
cat > frontend/src/dates.js <<'EOF'
export const fmtDue = (d) => new Date(d).toLocaleDateString(undefined, { month: "short", day: "numeric" });
EOF
git add frontend/src/dates.js
git commit -m "Add due-date formatter"
git switch main
perl -pi -e 's|export const API = "http://localhost:8080";|export const API = import.meta.env.VITE_API_URL ?? "http://localhost:8080";|' frontend/src/api.js
git diff
git commit -am "Read API URL from VITE_API_URL"
git lg --all
```

**Expected output**

```text
$ git switch -c feature/due-dates
Switched to a new branch 'feature/due-dates'

$ git commit -m "Add due-date formatter"
[feature/due-dates b8f7a95] Add due-date formatter
 1 file changed, 1 insertion(+)
 create mode 100644 frontend/src/dates.js

$ git switch main
Switched to branch 'main'
```

**Expected output** — `git diff`  
> 🟣 **Code written by Ada** (`+` green = added, `-` red = removed)

```diff
diff --git a/frontend/src/api.js b/frontend/src/api.js
index d3ac256..51bf5b7 100644
--- a/frontend/src/api.js
+++ b/frontend/src/api.js
@@ -1,4 +1,4 @@
-export const API = "http://localhost:8080";
+export const API = import.meta.env.VITE_API_URL ?? "http://localhost:8080";
 
 export const getTasks = () => fetch(`${API}/tasks`).then((r) => r.json());
 export const addTask = (title) =>
```

**Expected output**

```text
$ git commit -am "Read API URL from VITE_API_URL"
[main 2474cac] Read API URL from VITE_API_URL
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git lg --all
* b8f7a95 Ada    Add due-date formatter (feature/due-dates)
| * 2474cac Ada    Read API URL from VITE_API_URL (HEAD -> main)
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

### Step 4 — 🟣 Ada: Merge #2: three-way

[▶ watch this step animated](../story.html#s19)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

The two branches touched *different files*, so git combined them automatically and recorded a **merge commit** (two parents, the diamond shape in the graph).

**Commands**

```bash
cd "$STORY/ada"
git merge feature/due-dates -m "Merge feature/due-dates"
git lg --all
git branch -d feature/due-dates
```

**Expected output**

```text
$ git merge feature/due-dates -m "Merge feature/due-dates"
Merge made by the 'ort' strategy.
 frontend/src/dates.js | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 frontend/src/dates.js

$ git lg --all
*   6173754 Ada    Merge feature/due-dates (HEAD -> main)
|\  
| * b8f7a95 Ada    Add due-date formatter (feature/due-dates)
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

$ git branch -d feature/due-dates
Deleted branch feature/due-dates (was b8f7a95).
```

### Step 5 — 🟣 Ada: Peek at the past: detached HEAD

[▶ watch this step animated](../story.html#s20)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

You can stand on *any* commit. That's called a **detached HEAD**: fine for looking around, but commits made here belong to no branch. `git switch main` walks you back.

**Commands**

```bash
cd "$STORY/ada"
git switch --detach HEAD~3
git status
git switch main
```

**Expected output**

```text
$ git switch --detach HEAD~3
HEAD is now at d9083c4 Add EmptyState component

$ git status
HEAD detached at d9083c4
nothing to commit, working tree clean

$ git switch main
Previous HEAD position was d9083c4 Add EmptyState component
Switched to branch 'main'
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* 32ecca2 Ada    Add footer credit (HEAD -> main)
* ef6a7eb Ada    Rename title to Task Tracker
* 0299e8f Ada    Ignore dependencies, build output and secrets
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

**After this chapter**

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

## ✅ Checkpoint

You should now be able to:

- explain a branch as "a movable label on a commit" and HEAD as "where I'm standing";
- predict whether a merge will be fast-forward or three-way, and read the result in `git lg --all`;
- create, switch, delete branches, and get out of a detached HEAD;

## 🛟 Recovery

- On the wrong branch with uncommitted work? `git switch <right-branch>` carries your edits along if they don't clash (Chapter 9's `stash` handles the rest).
- Merged too early? Nothing is pushed yet, so `git reset --hard ORIG_HEAD` undoes the merge (Chapters 10–11 explain exactly why).
- `error: The branch 'x' is not fully merged` → git is protecting unmerged work. Merge it, or use `-D` only if you truly mean to throw it away.

**Nuclear option (always works):** `bash story/replay.sh 2` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 3` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 2](02-ignore-and-stage.md) · [Chapter 4 ➡](04-the-conflict.md)
