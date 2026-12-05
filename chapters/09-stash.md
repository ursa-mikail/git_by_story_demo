# Chapter 9: Stash: Interrupted Mid-Feature

> 🧭 **You are here:** Chapter 9 of 15 · [⬅ Chapter 8](08-cherry-pick.md) · [Chapter 10 ➡](10-undo.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada  
> 🧰 **Commands you'll learn:** `git stash push -u -m` · `git stash list` · `git stash show -p` · `git stash pop` · `git stash apply` · `git stash drop`  
> 🔁 **Start from the right place:** `bash story/replay.sh 8` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s58) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…main after PR #3"
  branch "feature/filter"
  checkout main
  commit id: "Ada: Mention Docker in README"
  checkout "feature/filter"
  commit id: "Ada: Add filter state and component"
```

## 📖 Story beat

Ada is halfway through a filter-buttons feature: one file edited, one new file, nothing that compiles yet. Linus pings her: *"README says nothing about Docker and a customer is confused — can you fix that on `main` right now?"*
She can't commit half-baked code, and she doesn't want to carry it onto `main`. She needs to **put her mess on a shelf**, fix `main`, then pick the mess back up exactly as she left it.

## 💡 Concept

`git stash` saves your uncommitted changes (and resets the working tree to clean) onto a private **stack**. Later you bring them back.

| Command | Does |
|---|---|
| `git stash push -u -m "msg"` | shelve tracked changes **and** untracked files (`-u`), with a label |
| `git stash list` | show the shelf: `stash@{0}` is the newest |
| `git stash show -p` | preview what's on the shelf |
| `git stash pop` | restore the newest stash **and remove it** from the shelf |
| `git stash apply` | restore it but **keep** it on the shelf |
| `git stash drop` | throw a stash away |

Stashes are local only — they are never pushed.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: Ada starts a feature and gets interrupted

[▶ watch this step animated](../story.html#s59)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

One **modified** file (`M`) and one **untracked** file (`??`).

**Commands**

```bash
cd "$STORY/ada"
git switch -c feature/filter
perl -pi -e 's|(const \[title, setTitle\] = useState\(""\);)|$1\n  const [filter, setFilter] = useState("all");|' frontend/src/App.jsx
cat > frontend/src/Filter.jsx <<'EOF'
export default function Filter({ value, onChange }) {
  return (
    <div className="filters">
      {["all", "open", "done"].map((f) => (
        <button key={f} disabled={f === value} onClick={() => onChange(f)}>{f}</button>
      ))}
    </div>
  );
}
EOF
git status -s
```

**Expected output**

```text
$ git switch -c feature/filter
Switched to a new branch 'feature/filter'

$ git status -s
 M frontend/src/App.jsx
?? frontend/src/Filter.jsx
```

### Step 2 — 🟣 Ada: Shelve it

[▶ watch this step animated](../story.html#s60)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`-u` matters: without it the untracked `Filter.jsx` would stay behind. `git status -s` printing nothing means the tree is clean.

**Commands**

```bash
cd "$STORY/ada"
git stash push -u -m "wip: filter buttons"
git status -s
git stash list
git stash show -p --include-untracked
```

**Expected output**

```text
$ git stash push -u -m "wip: filter buttons"
Saved working directory and index state On feature/filter: wip: filter buttons

$ git stash list
stash@{0}: On feature/filter: wip: filter buttons
```

**Expected output** — `git stash show -p --include-untracked`  
> 🟣 **Code written by Ada** (`+` green = added, `-` red = removed)

```diff
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 26acd59..daf43e2 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -5,6 +5,7 @@ import { getTasks, addTask, toggleTask, deleteTask } from "./api.js";
 export default function App() {
   const [tasks, setTasks] = useState([]);
   const [title, setTitle] = useState("");
+  const [filter, setFilter] = useState("all");
 
   const refresh = () => getTasks().then(setTasks);
   useEffect(() => {
diff --git a/frontend/src/Filter.jsx b/frontend/src/Filter.jsx
new file mode 100644
index 0000000..e5272f3
--- /dev/null
+++ b/frontend/src/Filter.jsx
@@ -0,0 +1,9 @@
+export default function Filter({ value, onChange }) {
+  return (
+    <div className="filters">
+      {["all", "open", "done"].map((f) => (
+        <button key={f} disabled={f === value} onClick={() => onChange(f)}>{f}</button>
+      ))}
+    </div>
+  );
+}
```

### Step 3 — 🟣 Ada: Fix main, then come back

[▶ watch this step animated](../story.html#s61)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Hotfix shipped from a clean `main`. Back on her branch, `stash pop` restores both files and drops the stash.

**Commands**

```bash
cd "$STORY/ada"
git switch main
perl -pi -e 's/^## Run it$/## Run it (Docker)/' README.md
git commit -am "Mention Docker in the README"
git push
git switch feature/filter
git stash pop
git status -s
```

**Expected output**

```text
$ git switch main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.

$ git commit -am "Mention Docker in the README"
[main b14dec7] Mention Docker in the README
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git push
To ../github.git
   c3b0c71..b14dec7  main -> main

$ git switch feature/filter
Switched to branch 'feature/filter'

$ git stash pop
On branch feature/filter
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   frontend/src/App.jsx

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	frontend/src/Filter.jsx

no changes added to commit (use "git add" and/or "git commit -a")
Dropped refs/stash@{0} (897213dd1ecd3b192584b11a503c4685472bcb78)

$ git status -s
 M frontend/src/App.jsx
?? frontend/src/Filter.jsx
```

### Step 4 — 🟣 Ada: apply vs pop vs drop

[▶ watch this step animated](../story.html#s62)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`apply` restored the changes but **left** the stash on the shelf (a safety copy); `drop` then discarded it. (The final `git stash list` is empty, so it prints nothing.)

**Commands**

```bash
cd "$STORY/ada"
git stash push -m "checkpoint"
git stash apply
git stash list
git stash drop
git stash list
git status -s
```

**Expected output**

```text
$ git stash push -m "checkpoint"
Saved working directory and index state On feature/filter: checkpoint

$ git stash apply
On branch feature/filter
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   frontend/src/App.jsx

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	frontend/src/Filter.jsx

no changes added to commit (use "git add" and/or "git commit -a")

$ git stash list
stash@{0}: On feature/filter: checkpoint

$ git stash drop
Dropped refs/stash@{0} (b4fbfbabf068e6cedf0bb8461bd7ec8827457eaa)

$ git status -s
 M frontend/src/App.jsx
?? frontend/src/Filter.jsx
```

### Step 5 — 🟣 Ada: Finish the feature

[▶ watch this step animated](../story.html#s63)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

**Commands**

```bash
cd "$STORY/ada"
git add -A
git commit -m "Add filter state and Filter component"
git lg --all
```

**Expected output**

```text
$ git commit -m "Add filter state and Filter component"
[feature/filter 29d004d] Add filter state and Filter component
 2 files changed, 10 insertions(+)
 create mode 100644 frontend/src/Filter.jsx

$ git lg --all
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

> 🟣 **Authored by Ada — commit `29d004d`: “Add filter state and Filter component”.** Exactly what it contains (`git show 29d004d`):

```diff
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 26acd59..daf43e2 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -5,6 +5,7 @@ import { getTasks, addTask, toggleTask, deleteTask } from "./api.js";
 export default function App() {
   const [tasks, setTasks] = useState([]);
   const [title, setTitle] = useState("");
+  const [filter, setFilter] = useState("all");
 
   const refresh = () => getTasks().then(setTasks);
   useEffect(() => {
diff --git a/frontend/src/Filter.jsx b/frontend/src/Filter.jsx
new file mode 100644
index 0000000..e5272f3
--- /dev/null
+++ b/frontend/src/Filter.jsx
@@ -0,0 +1,9 @@
+export default function Filter({ value, onChange }) {
+  return (
+    <div className="filters">
+      {["all", "open", "done"].map((f) => (
+        <button key={f} disabled={f === value} onClick={() => onChange(f)}>{f}</button>
+      ))}
+    </div>
+  );
+}
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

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

**After this chapter**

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

## ✅ Checkpoint

You should now be able to:

- shelve and restore work-in-progress with `stash push -u` / `pop`;
- choose `apply` (keep a copy) or `pop` (move it), and clean up with `drop`;
- explain why a clean `main` fix is better than carrying half-done edits across branches;

## 🛟 Recovery

**`stash drop` and `stash pop` (when it succeeds) delete the shelf entry.** If you dropped something you needed:

1. `git fsck --no-reflogs --unreachable | grep commit` lists orphaned commits (dropped stashes are among them).
2. `git show <hash>` to inspect, then `git stash apply <hash>` to bring it back.

- `stash pop` hit a conflict? The stash is **kept**; resolve the files, `git add` them, then `git stash drop`.
- Forgot what's on the shelf? `git stash list`, then `git stash show -p stash@{1}`.

**Nuclear option (always works):** `bash story/replay.sh 8` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 9` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 8](08-cherry-pick.md) · [Chapter 10 ➡](10-undo.md)
