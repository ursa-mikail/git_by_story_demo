# Chapter 4: The Conflict

> 🧭 **You are here:** Chapter 4 of 15 · [⬅ Chapter 3](03-branches-and-merges.md) · [Chapter 5 ➡](05-remotes.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟢 Linus (who changed Ada's file) · 🟣 Ada (whose change he collides with)  
> 🧰 **Commands you'll learn:** `git fetch` (preview) · `git merge` conflicts · `git merge --abort` · resolving markers · `git diff --diff-filter=U` · `rerere`  
> 🔁 **Start from the right place:** `bash story/replay.sh 3` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s21) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "Ch1: Document how to run"
  branch "ada/main"
  checkout "ada/main"
  commit id: "Ada: 7 commits from Ch2-3"
  commit id: "Ada: Read API URL from env"
  checkout main
  commit id: "Linus: Use 127.0.0.1"
  merge "ada/main" id: "Linus: Merge, conflict resolved"
```

## 📖 Story beat

Linus cloned Ada's project back in Chapter 1. On his machine `localhost` resolves to IPv6, but his Go server listens on IPv4, so the frontend can't reach it. He fixes it — in **Ada's file** `api.js`, the same line she changed on her side in Chapter 3.
When Linus brings Ada's latest work into his copy, git reaches a line that *both* people rewrote differently. It can't guess who is right, so it stops and asks. This is a **merge conflict**, and it is not an error — it's git asking for a human decision.

## 💡 Concept

A conflict happens when two commits change **the same lines** differently. Git pauses the merge and writes both versions into the file between markers:

```text
<<<<<<< HEAD              ← your side (what's on the branch you're standing on)
...your version...
=======
...their version...
>>>>>>> origin/main       ← the side you are merging in
```

To resolve: edit the file to the final text (delete all three marker lines), `git add` it, then `git commit`. Changed your mind? `git merge --abort` puts everything back exactly as before.

`git fetch` downloads other people's commits **without touching your files** — safe to run any time. (Chapter 5 explains it fully; here it's just the "get Ada's work" step.)

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟢 Linus: Linus fixes his IPv6 problem

[▶ watch this step animated](../story.html#s22)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

This commit exists only on Linus's computer so far.

**Commands**

```bash
cd "$STORY/linus"
perl -pi -e 's|http://localhost:8080|http://127.0.0.1:8080|' frontend/src/api.js
git diff
git commit -am "Use 127.0.0.1: localhost resolves to IPv6 on my machine"
```

**Expected output** — `git diff`  
> 🟢 **Code written by Linus** (`+` green = added, `-` red = removed)

```diff
diff --git a/frontend/src/api.js b/frontend/src/api.js
index d3ac256..e06ce07 100644
--- a/frontend/src/api.js
+++ b/frontend/src/api.js
@@ -1,4 +1,4 @@
-export const API = "http://localhost:8080";
+export const API = "http://127.0.0.1:8080";
 
 export const getTasks = () => fetch(`${API}/tasks`).then((r) => r.json());
 export const addTask = (title) =>
```

**Expected output**

```text
$ git commit -am "Use 127.0.0.1: localhost resolves to IPv6 on my machine"
[main a60f9da] Use 127.0.0.1: localhost resolves to IPv6 on my machine
 1 file changed, 1 insertion(+), 1 deletion(-)
```

### Step 2 — 🟢 Linus: Bring in Ada's work — and collide

[▶ watch this step animated](../story.html#s23)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`git lg --all` shows the two lines of history have diverged. The merge reports `CONFLICT` in exactly one file; everything else merged cleanly by itself. In the file, the part **above** `=======` is 🟢 **Linus's** line (`HEAD` = where he stands); the part **below** is 🟣 **Ada's** line (`origin/main`).

**Commands**

```bash
cd "$STORY/linus"
git fetch origin
git lg --all
git merge origin/main       # (fails on purpose)
git status
git diff --name-only --diff-filter=U
cat frontend/src/api.js
```

**Expected output**

```text
$ git fetch origin
From /path/to/git-story/sandbox/ada
   4aa9e27..6173754  main       -> origin/main

$ git lg --all
* a60f9da Linus  Use 127.0.0.1: localhost resolves to IPv6 on my machine (HEAD -> main)
| *   6173754 Ada    Merge feature/due-dates (origin/main, origin/HEAD)
| |\  
| | * b8f7a95 Ada    Add due-date formatter
| * | 2474cac Ada    Read API URL from VITE_API_URL
| |/  
| * 4fd2735 Ada    Style the empty state
| * d9083c4 Ada    Add EmptyState component
| * 32ecca2 Ada    Add footer credit
| * ef6a7eb Ada    Rename title to Task Tracker
| * 0299e8f Ada    Ignore dependencies, build output and secrets
|/  
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README

$ git merge origin/main
Auto-merging frontend/src/api.js
CONFLICT (content): Merge conflict in frontend/src/api.js
Automatic merge failed; fix conflicts and then commit the result.

$ git status
On branch main
Your branch and 'origin/main' have diverged,
and have 1 and 8 different commits each, respectively.
  (use "git pull" if you want to integrate the remote branch with yours)

You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Changes to be committed:
	new file:   .gitignore
	modified:   frontend/src/App.jsx
	new file:   frontend/src/EmptyState.jsx
	new file:   frontend/src/dates.js
	modified:   frontend/src/style.css

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   frontend/src/api.js

$ git diff --name-only --diff-filter=U
frontend/src/api.js

$ cat frontend/src/api.js
<<<<<<< HEAD
export const API = "http://127.0.0.1:8080";
=======
export const API = import.meta.env.VITE_API_URL ?? "http://localhost:8080";
>>>>>>> origin/main

export const getTasks = () => fetch(`${API}/tasks`).then((r) => r.json());
export const addTask = (title) =>
  fetch(`${API}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
export const toggleTask = (id) => fetch(`${API}/tasks/${id}`, { method: "PATCH" });
export const deleteTask = (id) => fetch(`${API}/tasks/${id}`, { method: "DELETE" });
```

### Step 3 — 🟢 Linus: Panic button: abort, then try again

[▶ watch this step animated](../story.html#s24)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`git merge --abort` rewinds to the moment before the merge — a free undo. Linus aborts to prove it's safe, then merges again for real.

**Commands**

```bash
cd "$STORY/linus"
git merge --abort
git status
git merge origin/main       # (fails on purpose)
```

**Expected output**

```text
$ git status
On branch main
Your branch and 'origin/main' have diverged,
and have 1 and 8 different commits each, respectively.
  (use "git pull" if you want to integrate the remote branch with yours)

nothing to commit, working tree clean

$ git merge origin/main
Auto-merging frontend/src/api.js
CONFLICT (content): Merge conflict in frontend/src/api.js
Automatic merge failed; fix conflicts and then commit the result.
```

### Step 4 — 🟢 Linus: Resolve: keep both ideas

[▶ watch this step animated](../story.html#s25)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

Linus's final line merges both intentions: Ada's configurable `VITE_API_URL` **and** his `127.0.0.1` default. (In a real editor you'd delete the three marker lines by hand. The heredoc here just writes the finished file so you can copy-paste.) `git add` means "this file is resolved"; the commit ends the merge.

**Commands**

```bash
cd "$STORY/linus"
cat > frontend/src/api.js <<'EOF'
export const API = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8080";

export const getTasks = () => fetch(`${API}/tasks`).then((r) => r.json());
export const addTask = (title) =>
  fetch(`${API}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
export const toggleTask = (id) => fetch(`${API}/tasks/${id}`, { method: "PATCH" });
export const deleteTask = (id) => fetch(`${API}/tasks/${id}`, { method: "DELETE" });
EOF
git add frontend/src/api.js
git status
git commit -m "Merge origin/main: keep Ada's env var, default to 127.0.0.1"
git lg --all
```

**Expected output**

```text
$ git status
On branch main
Your branch and 'origin/main' have diverged,
and have 1 and 8 different commits each, respectively.
  (use "git pull" if you want to integrate the remote branch with yours)

All conflicts fixed but you are still merging.
  (use "git commit" to conclude merge)

Changes to be committed:
	new file:   .gitignore
	modified:   frontend/src/App.jsx
	new file:   frontend/src/EmptyState.jsx
	modified:   frontend/src/api.js
	new file:   frontend/src/dates.js
	modified:   frontend/src/style.css

$ git commit -m "Merge origin/main: keep Ada's env var, default to 127.0.0.1"
[main 77cbe00] Merge origin/main: keep Ada's env var, default to 127.0.0.1

$ git lg --all
*   77cbe00 Linus  Merge origin/main: keep Ada's env var, default to 127.0.0.1 (HEAD -> main)
|\  
| *   6173754 Ada    Merge feature/due-dates (origin/main, origin/HEAD)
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

### Step 5 — 🟢 Linus: Make git remember (rerere)

[▶ watch this step animated](../story.html#s26)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

`rerere` ("reuse recorded resolution") makes git remember *how* you resolved a conflict and replay that resolution next time the same conflict appears — a lifesaver during repeated rebases. Off by default; Chapter 15 turns it on globally.

**Commands**

```bash
cd "$STORY/linus"
git config rerere.enabled true
git config --get rerere.enabled
```

**Expected output**

```text
$ git config --get rerere.enabled
true
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Linus's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* 4aa9e27 Ada    Document how to run the demo (HEAD -> main, origin/main, origin/HEAD)
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

**After this chapter**

```text
*   77cbe00 Linus  Merge origin/main: keep Ada's env var, default to 127.0.0.1 (HEAD -> main)
|\  
| *   6173754 Ada    Merge feature/due-dates (origin/main, origin/HEAD)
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

- explain why git stops on a conflict and read the `<<<<<<<` / `=======` / `>>>>>>>` markers;
- resolve a conflict with edit → `git add` → `git commit`, or bail out with `git merge --abort`;
- list the conflicted files with `git diff --name-only --diff-filter=U`;

## 🛟 Recovery

- Resolved it wrong *before committing*? `git checkout --merge frontend/src/api.js` re-creates the conflict markers for that file.
- Resolved it wrong *after committing* (not pushed)? `git reset --hard ORIG_HEAD` undoes the merge commit.
- Want to take one side wholesale? `git checkout --ours <file>` (your side) or `git checkout --theirs <file>`, then `git add <file>`.
- Prefer a visual tool? `git mergetool` opens your configured diff/merge program.

**Nuclear option (always works):** `bash story/replay.sh 3` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 4` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 3](03-branches-and-merges.md) · [Chapter 5 ➡](05-remotes.md)
