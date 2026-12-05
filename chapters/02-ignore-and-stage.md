# Chapter 2: Ignore the Noise, Stage with Care

> 🧭 **You are here:** Chapter 2 of 15 · [⬅ Chapter 1](01-first-commit.md) · [Chapter 3 ➡](03-branches-and-merges.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada  
> 🧰 **Commands you'll learn:** `.gitignore` · `git status --ignored` · `git check-ignore` · `git add -p` · `git diff --staged` · `git commit -a`  
> 🔁 **Start from the right place:** `bash story/replay.sh 1` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s9) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "Ada: Add README"
  commit id: "Ada: Add Go backend"
  commit id: "Ada: Add React frontend"
  commit id: "Ada: Document how to run"
  commit id: "Ada: Ignore deps and secrets"
  commit id: "Ada: Rename title"
  commit id: "Ada: Add footer credit"
```

## 📖 Story beat

Ada runs `npm install` and a test build. Suddenly `git status` lists thousands of files she never wrote, plus a `.env` file with a database password in it. One careless `git add .` and the password would be in history forever.
Then she edits two unrelated spots in `App.jsx` — the title and a footer — and wants them as two separate, honest commits.

## 💡 Concept

**`.gitignore`** lists patterns git should pretend don't exist (dependencies, build output, secrets). It only affects *untracked* files — it can't un-track something already committed.

**Staging** lets you choose exactly what goes into the next commit. `git add -p` goes further: it asks hunk by hunk. Two diffs answer two questions:

| Command | Compares | Answers |
|---|---|---|
| `git diff` | working tree ↔ index | "what have I changed but **not staged**?" |
| `git diff --staged` | index ↔ last commit | "what **will** my next commit contain?" |

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: Create the mess

[▶ watch this step animated](../story.html#s10)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Three things appear that must **never** be committed: dependencies, a secret, and a build artifact.

**Commands**

```bash
cd "$STORY/ada"
mkdir -p frontend/node_modules/react
echo "// pretend this is 4000 files" > frontend/node_modules/react/index.js
echo "DATABASE_URL=postgres://tasks:secret@localhost/tasks" > .env
echo "binary" > backend/server
git status -s
```

**Expected output**

```text
$ git status -s
?? .env
?? backend/server
?? frontend/node_modules/
```

### Step 2 — 🟣 Ada: Write .gitignore

[▶ watch this step animated](../story.html#s11)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git check-ignore -v` tells you *which rule* is hiding a file — the first thing to run when "git won't add my file".

**Commands**

```bash
cd "$STORY/ada"
cat > .gitignore <<'EOF'
node_modules/
dist/
.env
backend/server
EOF
git status -s
git check-ignore -v .env
git status --ignored -s
git add .gitignore
git commit -m "Ignore dependencies, build output and secrets"
```

**Expected output**

```text
$ git status -s
?? .gitignore

$ git check-ignore -v .env
.gitignore:3:.env	.env

$ git status --ignored -s
?? .gitignore
!! .env
!! backend/server
!! frontend/node_modules/

$ git commit -m "Ignore dependencies, build output and secrets"
[main 0299e8f] Ignore dependencies, build output and secrets
 1 file changed, 4 insertions(+)
 create mode 100644 .gitignore
```

> 🟣 **Authored by Ada — commit `0299e8f`: “Ignore dependencies, build output and secrets”.** Exactly what it contains (`git show 0299e8f`):

```diff
diff --git a/.gitignore b/.gitignore
new file mode 100644
index 0000000..a16566c
--- /dev/null
+++ b/.gitignore
@@ -0,0 +1,4 @@
+node_modules/
+dist/
+.env
+backend/server
```

### Step 3 — 🟣 Ada: Two unrelated edits in one file

[▶ watch this step animated](../story.html#s12)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

(`perl -pi -e` is just a portable find-and-replace so you can copy-paste; in real life you'd edit in your editor.) Notice git split the change into **two hunks** (`@@ … @@`).

**Commands**

```bash
cd "$STORY/ada"
perl -pi -e 's|<h1>Tasks</h1>|<h1>Task Tracker</h1>|' frontend/src/App.jsx
perl -0pi -e 's|    </main>|      <footer>Built by Ada and Linus</footer>\n    </main>|' frontend/src/App.jsx
git diff
```

**Expected output** — `git diff`  
> 🟣 **Code written by Ada** (`+` green = added, `-` red = removed)

```diff
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 7ba27e2..47d5c1c 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -21,7 +21,7 @@ export default function App() {
   return (
     <main>
       <Banner />
-      <h1>Tasks</h1>
+      <h1>Task Tracker</h1>
       <form onSubmit={submit}>
         <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="What needs doing?" />
         <button>Add</button>
@@ -37,6 +37,7 @@ export default function App() {
           </li>
         ))}
       </ul>
+      <footer>Built by Ada and Linus</footer>
     </main>
   );
 }
```

### Step 4 — 🟣 Ada: Stage only the first hunk

[▶ watch this step animated](../story.html#s13)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

In real life you run plain `git add -p` and answer each prompt yourself. `MM` in the status means *modified in the index AND modified again in the working tree* — the file is in two states at once. The first diff is the staged title; the second is the still-unstaged footer.

**Commands**

```bash
cd "$STORY/ada"
printf 'y\nn\n' | git add -p frontend/src/App.jsx   # y = stage hunk 1, n = skip hunk 2
git status -s
git diff --staged
git diff
```

**Expected output**

```text
$ printf 'y\nn\n' | git add -p frontend/src/App.jsx
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 7ba27e2..47d5c1c 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -21,7 +21,7 @@ export default function App() {
   return (
     <main>
       <Banner />
-      <h1>Tasks</h1>
+      <h1>Task Tracker</h1>
       <form onSubmit={submit}>
         <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="What needs doing?" />
         <button>Add</button>
(1/2) Stage this hunk [y,n,q,a,d,j,J,g,/,e,?]? @@ -37,6 +37,7 @@ export default function App() {
           </li>
         ))}
       </ul>
+      <footer>Built by Ada and Linus</footer>
     </main>
   );
 }
(2/2) Stage this hunk [y,n,q,a,d,K,g,/,e,?]? 

$ git status -s
MM frontend/src/App.jsx
```

**Expected output** — `git diff --staged`  
> 🟣 **Code written by Ada** (`+` green = added, `-` red = removed)

```diff
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 7ba27e2..719b2fb 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -21,7 +21,7 @@ export default function App() {
   return (
     <main>
       <Banner />
-      <h1>Tasks</h1>
+      <h1>Task Tracker</h1>
       <form onSubmit={submit}>
         <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="What needs doing?" />
         <button>Add</button>
```

**Expected output** — `git diff`  
> 🟣 **Code written by Ada** (`+` green = added, `-` red = removed)

```diff
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 719b2fb..47d5c1c 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -37,6 +37,7 @@ export default function App() {
           </li>
         ))}
       </ul>
+      <footer>Built by Ada and Linus</footer>
     </main>
   );
 }
```

### Step 5 — 🟣 Ada: Commit each change on its own

[▶ watch this step animated](../story.html#s14)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

First commit takes only what was staged (the title). `-a` then stages the remaining tracked change (the footer).

**Commands**

```bash
cd "$STORY/ada"
git commit -m "Rename title to Task Tracker"
git commit -am "Add footer credit"
git lg
```

**Expected output**

```text
$ git commit -m "Rename title to Task Tracker"
[main ef6a7eb] Rename title to Task Tracker
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git commit -am "Add footer credit"
[main 32ecca2] Add footer credit
 1 file changed, 1 insertion(+)

$ git lg
* 32ecca2 Ada    Add footer credit (HEAD -> main)
* ef6a7eb Ada    Rename title to Task Tracker
* 0299e8f Ada    Ignore dependencies, build output and secrets
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* 4aa9e27 Ada    Document how to run the demo (HEAD -> main)
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

**After this chapter**

```text
* 32ecca2 Ada    Add footer credit (HEAD -> main)
* ef6a7eb Ada    Rename title to Task Tracker
* 0299e8f Ada    Ignore dependencies, build output and secrets
* 4aa9e27 Ada    Document how to run the demo
* b673484 Ada    Add React frontend
* 18eec7c Ada    Add Go backend: list, create, toggle, delete tasks
* cf7082c Ada    Add README
```

## ✅ Checkpoint

You should now be able to:

- keep secrets and generated files out of git with `.gitignore`, and debug it with `git check-ignore -v`;
- tell apart `git diff` (unstaged) and `git diff --staged` (about to be committed);
- split one messy working tree into clean, single-purpose commits with `git add -p`;

## 🛟 Recovery

- Staged the wrong thing? `git restore --staged <file>` unstages it without touching your edits.
- **Already committed a secret?** Rotate the password first (treat it as leaked). Then `git rm --cached .env`, add it to `.gitignore`, and commit. The old commit still contains it — removing it from history is a rewrite (Chapter 7's tools) and, if it was pushed, never fully reliable.
- `git add -p` prompt confusing? Type `?` for help, `q` to quit without staging anything.

**Nuclear option (always works):** `bash story/replay.sh 1` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 2` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 1](01-first-commit.md) · [Chapter 3 ➡](03-branches-and-merges.md)
