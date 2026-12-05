# Chapter 7: Rebase: Rewriting History Before Anyone Reads It

> 🧭 **You are here:** Chapter 7 of 15 · [⬅ Chapter 6](06-pull-requests.md) · [Chapter 8 ➡](08-cherry-pick.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟢 Linus (messy branch) · 🟣 Ada (moves `main` underneath him)  
> 🧰 **Commands you'll learn:** `git rebase <branch>` · `git rebase -i` (pick / reword / squash / fixup / drop) · `git push --force-with-lease` · `git log --reverse`  
> 🔁 **Start from the right place:** `bash story/replay.sh 6` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s44) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "…main after PR #2"
  branch "feature/auth (before)"
  checkout "feature/auth (before)"
  commit id: "skeleton"
  commit id: "oops typo"
  commit id: "DEBUG print token"
  commit id: "add middleware"
  commit id: "add middleware docs"
  checkout main
  branch "feature/auth (after rebase -i)"
  checkout "feature/auth (after rebase -i)"
  commit id: "Add auth package skeleton"
  commit id: "Add bearer-token auth middleware"
```

## 📖 Story beat

Linus starts PR #3, bearer-token authentication, and commits the way real people do: a skeleton, a typo fix, a **DEBUG print that prints secrets**, the actual middleware, and a docs tweak. He pushes it so Ada can see progress.
Meanwhile Ada pushes a change to `main`, so his branch now sits on an out-of-date base. Before asking for review he will (1) **rebase** onto the new `main` and (2) **clean up** the history with an *interactive* rebase: fold the typo fix away, delete the debug commit, reword the middleware commit, squash the docs into it.

## 💡 Concept

**Rebase** replays your commits, one by one, on top of a new base — as *brand-new commits* (new hashes). Same changes, tidier line:

```text
before:   A──B──C  main           after rebase:   A──B──C  main
               \                                         \
                D──E  feature                              D'──E'  feature
```

**Interactive rebase** (`git rebase -i <base>`) opens a to-do list; you change the word in front of each commit:

| Word | Effect |
|---|---|
| `pick` | keep as is |
| `reword` | keep the change, edit the message |
| `squash` | merge into previous commit, combine messages |
| `fixup` | merge into previous commit, discard this message |
| `drop` | delete the commit |

⚠️ **Golden rule:** rebase only commits that nobody else has built on. Because it creates new hashes, a rebased branch that was already pushed must be force-pushed — use `--force-with-lease` (it refuses if someone else pushed in the meantime), never bare `--force`.

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟢 Linus: Linus works the messy, human way

[▶ watch this step animated](../story.html#s45)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

Five commits, one of them embarrassing. He pushes anyway so the team can follow along.

**Commands**

```bash
cd "$STORY/linus"
git fetch --prune
git switch -c feature/auth
cat > backend/auth.go <<'EOF'
package main

import "net/http"

// requireToken wraps a handler with a bearer-token check (skeleten).
func requireToken(next http.Handler) http.Handler { return next }
EOF
git add backend/auth.go
git commit -m "Add auth package skeleton"
perl -pi -e 's/skeleten/skeleton/' backend/auth.go
git commit -am "oops typo"
cat > backend/debug.go <<'EOF'
package main

func debugToken(t string) { println("token:", t) }
EOF
git add backend/debug.go
git commit -m "DEBUG print token"
perl -0pi -e 's|func requireToken\(next http.Handler\) http.Handler \{ return next \}|func requireToken(next http.Handler) http.Handler {\n\treturn http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {\n\t\tif r.Header.Get("Authorization") == "" {\n\t\t\thttp.Error(w, "unauthorized", http.StatusUnauthorized)\n\t\t\treturn\n\t\t}\n\t\tnext.ServeHTTP(w, r)\n\t})\n}|' backend/auth.go
git commit -am "add middleware"
printf '\n## Auth\nSend `Authorization: Bearer <token>` with every request.\n' >> README.md
git commit -am "add middleware docs"
git push -u origin feature/auth
git lg --all
```

**Expected output**

```text
$ git fetch --prune
From ../github
 - [deleted]         (none)     -> origin/feature/ui-polish

$ git switch -c feature/auth
Switched to a new branch 'feature/auth'

$ git commit -m "Add auth package skeleton"
[feature/auth 20eb7e8] Add auth package skeleton
 1 file changed, 6 insertions(+)
 create mode 100644 backend/auth.go

$ git commit -am "oops typo"
[feature/auth 72a0e4b] oops typo
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git commit -m "DEBUG print token"
[feature/auth 7b4ded6] DEBUG print token
 1 file changed, 3 insertions(+)
 create mode 100644 backend/debug.go

$ git commit -am "add middleware"
[feature/auth bfd5086] add middleware
 1 file changed, 9 insertions(+), 1 deletion(-)

$ git commit -am "add middleware docs"
[feature/auth 48c75a4] add middleware docs
 1 file changed, 3 insertions(+)

$ git push -u origin feature/auth
To ../github.git
 * [new branch]      feature/auth -> feature/auth
branch 'feature/auth' set up to track 'origin/feature/auth'.

$ git lg --all
* 48c75a4 Linus  add middleware docs (HEAD -> feature/auth, origin/feature/auth)
* bfd5086 Linus  add middleware
* 7b4ded6 Linus  DEBUG print token
* 72a0e4b Linus  oops typo
* 20eb7e8 Linus  Add auth package skeleton
* a750bcc Linus  UI polish (#2) (origin/main, main)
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

### Step 2 — 🟣 Ada: Ada moves main underneath him

[▶ watch this step animated](../story.html#s46)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

**Commands**

```bash
cd "$STORY/ada"
perl -pi -e 's/Built by Ada and Linus/Built by Ada \& Linus/' frontend/src/App.jsx
git commit -am "Use an ampersand in the footer"
git push
```

**Expected output**

```text
$ git commit -am "Use an ampersand in the footer"
[main 65d53bc] Use an ampersand in the footer
 1 file changed, 1 insertion(+), 1 deletion(-)

$ git push
To ../github.git
   a750bcc..65d53bc  main -> main
```

> 🟣 **Authored by Ada — commit `65d53bc`: “Use an ampersand in the footer”.** Exactly what it contains (`git show 65d53bc`):

```diff
diff --git a/frontend/src/App.jsx b/frontend/src/App.jsx
index 3f3eca2..26acd59 100644
--- a/frontend/src/App.jsx
+++ b/frontend/src/App.jsx
@@ -37,7 +37,7 @@ export default function App() {
           </li>
         ))}
       </ul>
-      <footer>Built by Ada and Linus</footer>
+      <footer>Built by Ada & Linus</footer>
     </main>
   );
 }
```

### Step 3 — 🟢 Linus: Rebase onto the new main

[▶ watch this step animated](../story.html#s47)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

Look at the first graph: `feature/auth` branches from an old `main`. After `git rebase origin/main` his five commits were *replayed* on top of Ada's newest commit — a straight line. Notice `origin/feature/auth` (the server's copy) still shows the **old** commits: local and remote have now diverged. We'll fix that at the end.

**Commands**

```bash
cd "$STORY/linus"
git fetch origin
git lg --all
git rebase origin/main
git lg --all
```

**Expected output**

```text
$ git fetch origin
From ../github
   a750bcc..65d53bc  main       -> origin/main

$ git lg --all
* 48c75a4 Linus  add middleware docs (HEAD -> feature/auth, origin/feature/auth)
* bfd5086 Linus  add middleware
* 7b4ded6 Linus  DEBUG print token
* 72a0e4b Linus  oops typo
* 20eb7e8 Linus  Add auth package skeleton
| * 65d53bc Ada    Use an ampersand in the footer (origin/main)
|/  
* a750bcc Linus  UI polish (#2) (main)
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

$ git rebase origin/main
Rebasing (1/5)
Rebasing (2/5)
Rebasing (3/5)
Rebasing (4/5)
Rebasing (5/5)

Successfully rebased and updated refs/heads/feature/auth.

$ git lg --all
* 77b11af Linus  add middleware docs (HEAD -> feature/auth)
* d194cbd Linus  add middleware
* 973fd03 Linus  DEBUG print token
* 014b6bf Linus  oops typo
* 0030b22 Linus  Add auth package skeleton
* 65d53bc Ada    Use an ampersand in the footer (origin/main)
| * 48c75a4 Linus  add middleware docs (origin/feature/auth)
| * bfd5086 Linus  add middleware
| * 7b4ded6 Linus  DEBUG print token
| * 72a0e4b Linus  oops typo
| * 20eb7e8 Linus  Add auth package skeleton
|/  
* a750bcc Linus  UI polish (#2) (main)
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

### Step 4 — 🟢 Linus: See the to-do list git would show

[▶ watch this step animated](../story.html#s48)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

This is exactly the list the editor opens with (oldest commit first). Linus's plan: `fixup` the typo, `drop` the debug commit, `reword` the middleware commit, and `squash` the docs commit into it.

**Commands**

```bash
cd "$STORY/linus"
git log --reverse --format='pick %h %s' origin/main..HEAD
```

**Expected output**

```text
$ git log --reverse --format='pick %h %s' origin/main..HEAD
pick 0030b22 Add auth package skeleton
pick 014b6bf oops typo
pick 973fd03 DEBUG print token
pick d194cbd add middleware
pick 77b11af add middleware docs
```

### Step 5 — 🟢 Linus: Interactive rebase: fixup, drop, reword, squash

[▶ watch this step animated](../story.html#s49)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

Normally you'd run just `git rebase -i origin/main`, edit the words in your editor, save, and type the new message. The two environment variables are **robot hands** that do that editing for you so the block is copy-pasteable: `GIT_SEQUENCE_EDITOR` rewrites the to-do list, `GIT_EDITOR` types the new commit message. Result: five messy commits → two clean ones, and the DEBUG commit is gone.

**Commands**

```bash
cd "$STORY/linus"
GIT_SEQUENCE_EDITOR="perl -pi -e 's/^pick (\w+) oops typo/fixup \$1 oops typo/; s/^pick (\w+) DEBUG/drop \$1 DEBUG/; s/^pick (\w+) add middleware\$/reword \$1 add middleware/; s/^pick (\w+) add middleware docs/squash \$1 add middleware docs/'" \
GIT_EDITOR="sh $ROOT/story/set-msg.sh 'Add bearer-token auth middleware'" \
git rebase -i origin/main
git log --oneline origin/main..HEAD
git lg --all
```

**Expected output**

```text
Rebasing (2/5)
Rebasing (3/5)
Rebasing (4/5)
[detached HEAD 1a3afdb] Add bearer-token auth middleware
 Date: Sat Dec 5 22:43:08 2026 +0000
 1 file changed, 9 insertions(+), 1 deletion(-)
Rebasing (5/5)
[detached HEAD 54ff2bd] Add bearer-token auth middleware
 Date: Sat Dec 5 22:43:08 2026 +0000
 2 files changed, 12 insertions(+), 1 deletion(-)

Successfully rebased and updated refs/heads/feature/auth.

$ git log --oneline origin/main..HEAD
54ff2bd Add bearer-token auth middleware
1b8b6ef Add auth package skeleton

$ git lg --all
* 54ff2bd Linus  Add bearer-token auth middleware (HEAD -> feature/auth)
* 1b8b6ef Linus  Add auth package skeleton
* 65d53bc Ada    Use an ampersand in the footer (origin/main)
| * 48c75a4 Linus  add middleware docs (origin/feature/auth)
| * bfd5086 Linus  add middleware
| * 7b4ded6 Linus  DEBUG print token
| * 72a0e4b Linus  oops typo
| * 20eb7e8 Linus  Add auth package skeleton
|/  
* a750bcc Linus  UI polish (#2) (main)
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

### Step 6 — 🟢 Linus: Publish the rewritten branch

[▶ watch this step animated](../story.html#s50)

> 🟢 **Linus's terminal** · working folder: `$STORY/linus`

The server still has the old five commits, so a plain push is rejected (*non-fast-forward*). `--force-with-lease` overwrites the server's copy **only if** it is still exactly what Linus last saw — if Ada had pushed to his branch meanwhile, git would refuse.

**Commands**

```bash
cd "$STORY/linus"
git push       # (fails on purpose)
git push --force-with-lease
git lg --all
```

**Expected output**

```text
$ git push
To ../github.git
 ! [rejected]        feature/auth -> feature/auth (non-fast-forward)
error: failed to push some refs to '../github.git'
hint: Updates were rejected because the tip of your current branch is behind
hint: its remote counterpart. If you want to integrate the remote changes,
hint: use 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.

$ git push --force-with-lease
To ../github.git
 + 48c75a4...54ff2bd feature/auth -> feature/auth (forced update)

$ git lg --all
* 54ff2bd Linus  Add bearer-token auth middleware (HEAD -> feature/auth, origin/feature/auth)
* 1b8b6ef Linus  Add auth package skeleton
* 65d53bc Ada    Use an ampersand in the footer (origin/main)
* a750bcc Linus  UI polish (#2) (main)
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

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Linus's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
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

**After this chapter**

```text
* 54ff2bd Linus  Add bearer-token auth middleware (HEAD -> feature/auth, origin/feature/auth)
* 1b8b6ef Linus  Add auth package skeleton
* 65d53bc Ada    Use an ampersand in the footer (origin/main)
* a750bcc Linus  UI polish (#2) (main)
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

## ✅ Checkpoint

You should now be able to:

- explain that rebase replays commits as *new* commits and why that changes their hashes;
- use `git rebase -i` with `pick`, `reword`, `squash`, `fixup` and `drop` to tidy a branch;
- publish a rewritten branch safely with `--force-with-lease` — and say why not to rebase shared branches;

## 🛟 Recovery

**This chapter used destructive commands (history rewriting). Chapter 8 starts with the safety net.**

- Rebase going badly **in the middle**? `git rebase --abort` returns to exactly where you started.
- Rebase finished but you hate the result? Git saved your old tip as `ORIG_HEAD`: `git reset --hard ORIG_HEAD` (right after the rebase), or find it later in `git reflog` (Chapter 11).
- Conflict during a rebase? Fix the file, `git add` it, then `git rebase --continue` (or `--skip` that commit).
- Force-pushed the wrong thing? Teammates still hold the old commits; `git reflog` on *your* machine also does. Re-push the old tip.

**Nuclear option (always works):** `bash story/replay.sh 6` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 7` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 6](06-pull-requests.md) · [Chapter 8 ➡](08-cherry-pick.md)
