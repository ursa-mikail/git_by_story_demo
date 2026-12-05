import sys
sys.path.insert(0, __file__.rsplit("/tools/", 1)[0] + "/tools")
from build import S

CHAPTERS = []

# ───────────────────────────── 4 ─────────────────────────────
CHAPTERS.append(dict(
    n=4, slug="the-conflict", title="The Conflict",
    cast="🟢 Linus (who changed Ada's file) · 🟣 Ada (whose change he collides with)",
    learn="`git fetch` (preview) · `git merge` conflicts · `git merge --abort` · resolving markers · `git diff --diff-filter=U` · `rerere`",
    graph_repo="linus",
    mermaid='''
gitGraph
  commit id: "Ch1: Document how to run"
  branch "ada/main"
  checkout "ada/main"
  commit id: "Ada: 7 commits from Ch2-3"
  commit id: "Ada: Read API URL from env"
  checkout main
  commit id: "Linus: Use 127.0.0.1"
  merge "ada/main" id: "Linus: Merge, conflict resolved"
''',
    story='''
Linus cloned Ada's project back in Chapter 1. On his machine `localhost` resolves to IPv6, but his Go server listens on IPv4, so the frontend can't reach it. He fixes it — in **Ada's file** `api.js`, the same line she changed on her side in Chapter 3.
When Linus brings Ada's latest work into his copy, git reaches a line that *both* people rewrote differently. It can't guess who is right, so it stops and asks. This is a **merge conflict**, and it is not an error — it's git asking for a human decision.
''',
    concept='''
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
''',
    steps=[
        S("linus", "Linus fixes his IPv6 problem", r'''
cd "$STORY/linus"
perl -pi -e 's|http://localhost:8080|http://127.0.0.1:8080|' frontend/src/api.js
git diff
git commit -am "Use 127.0.0.1: localhost resolves to IPv6 on my machine"
''', text="This commit exists only on Linus's computer so far."),
        S("linus", "Bring in Ada's work — and collide", r'''
cd "$STORY/linus"
git fetch origin
git lg --all
git merge origin/main       # (fails on purpose)
git status
git diff --name-only --diff-filter=U
cat frontend/src/api.js
''', text="`git lg --all` shows the two lines of history have diverged. The merge reports `CONFLICT` in exactly one file; everything else merged cleanly by itself. In the file, the part **above** `=======` is 🟢 **Linus's** line (`HEAD` = where he stands); the part **below** is 🟣 **Ada's** line (`origin/main`).", code_by="both"),
        S("linus", "Panic button: abort, then try again", r'''
cd "$STORY/linus"
git merge --abort
git status
git merge origin/main       # (fails on purpose)
''', text="`git merge --abort` rewinds to the moment before the merge — a free undo. Linus aborts to prove it's safe, then merges again for real."),
        S("linus", "Resolve: keep both ideas", r'''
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
''', text="Linus's final line merges both intentions: Ada's configurable `VITE_API_URL` **and** his `127.0.0.1` default. (In a real editor you'd delete the three marker lines by hand. The heredoc here just writes the finished file so you can copy-paste.) `git add` means \"this file is resolved\"; the commit ends the merge."),
        S("linus", "Make git remember (rerere)", '''
cd "$STORY/linus"
git config rerere.enabled true
git config --get rerere.enabled
''', text="`rerere` (\"reuse recorded resolution\") makes git remember *how* you resolved a conflict and replay that resolution next time the same conflict appears — a lifesaver during repeated rebases. Off by default; Chapter 15 turns it on globally."),
    ],
    checkpoint=[
        "explain why git stops on a conflict and read the `<<<<<<<` / `=======` / `>>>>>>>` markers;",
        "resolve a conflict with edit → `git add` → `git commit`, or bail out with `git merge --abort`;",
        "list the conflicted files with `git diff --name-only --diff-filter=U`;",
    ],
    recovery='''
- Resolved it wrong *before committing*? `git checkout --merge frontend/src/api.js` re-creates the conflict markers for that file.
- Resolved it wrong *after committing* (not pushed)? `git reset --hard ORIG_HEAD` undoes the merge commit.
- Want to take one side wholesale? `git checkout --ours <file>` (your side) or `git checkout --theirs <file>`, then `git add <file>`.
- Prefer a visual tool? `git mergetool` opens your configured diff/merge program.
''',
))

# ───────────────────────────── 5 ─────────────────────────────
CHAPTERS.append(dict(
    n=5, slug="remotes", title="Sharing: Remote, Push, Pull",
    cast="🟣 Ada · 🟢 Linus",
    learn="`git remote add/rename/-v` · `git push -u` · `git fetch` · `git pull` · `git branch -vv` · rejected pushes",
    graph_repo="ada",
    mermaid='''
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
''',
    story='''
Up to now Linus and Ada have been swapping work by pointing at each other's folders. That doesn't scale — you can't push into someone's checked-out repo. They agree on a shared "GitHub": a central **bare** repository both can push to and pull from.
Ada publishes first. Linus re-points his clone at the new shared home, pushes his merge, and Ada catches up. Then they collide in the most classic way: both commit, Linus pushes first, and Ada's push is **rejected**.
''',
    concept='''
A **remote** is a named bookmark to another copy of the repo (`origin` by convention). A **bare** repo has no working files — it's a pure storage hub like GitHub.

| Command | Direction | Touches your files? |
|---|---|---|
| `git fetch` | remote → your *remote-tracking* branches (`origin/main`) | ❌ never |
| `git merge origin/main` | remote-tracking → your branch | ✅ |
| `git pull` | **fetch + merge** in one step | ✅ |
| `git push` | your branch → remote | – |

`git push -u origin main` also sets **upstream tracking**: afterwards plain `git push` / `git pull` / `git status` know which remote branch you mean ("ahead 2, behind 1").

If someone pushed first, git rejects your push (`non-fast-forward`): you must integrate their work (`pull`), then push again.
''',
    steps=[
        S("both", "Create the shared 'GitHub'", '''
cd "$STORY"
git init --bare github.git
''', text="`--bare` = no working tree, just the database. This folder plays the role of GitHub/GitLab for the rest of the story. (You'll see extra progress lines such as `Enumerating objects…` on a real terminal; this guide hides them.)"),
        S("ada", "Ada publishes", '''
cd "$STORY/ada"
git remote add origin ../github.git
git remote -v
git push -u origin main
git branch -vv
''', text="`git remote add <name> <url>` registers the bookmark. `-u` links local `main` ⇄ `origin/main`; `git branch -vv` shows that link in square brackets."),
        S("linus", "Linus re-points his clone", '''
cd "$STORY/linus"
git remote -v
git remote rename origin ada
git remote add origin ../github.git
git fetch origin
git branch -u origin/main
git status
git push
''', text="His `origin` still points at **Ada's laptop folder**. He renames that remote to `ada`, adds the real shared one as `origin`, and sets upstream. `git status` says he's *ahead by 2* (his fix + the merge) — so `git push` is a clean fast-forward."),
        S("ada", "Ada catches up", '''
cd "$STORY/ada"
git fetch
git status
git pull
git lg --all
''', text="`fetch` only looked; `status` reports *behind by 2, can be fast-forwarded*; `pull` brings the commits in. Both laptops and GitHub now agree."),
        S("linus", "Linus pushes first…", '''
cd "$STORY/linus"
perl -pi -e 's|backend listening on :8080|task-tracker backend listening on :8080|' backend/main.go
git commit -am "Log a friendlier startup line"
git push
''', code_by="linus", commit=True),
        S("ada", "…and Ada's push is rejected", r'''
cd "$STORY/ada"
cat >> frontend/src/style.css <<'EOF'
footer { margin-top: 24px; color: #8b87a3; font-size: 13px; }
EOF
git commit -am "Style the footer"
git push       # (fails on purpose)
''', text="Ada committed on top of an *older* `main`. GitHub already has Linus's newer commit, so git refuses to overwrite it. Read the hint: **fetch first**.", code_by="ada", commit=True),
        S("ada", "Integrate, then push", '''
cd "$STORY/ada"
git pull --no-edit
git push
git lg --all
''', text="`git pull` = fetch + merge, which creates a merge commit because both people added work. (`--no-edit` accepts git's default merge message.) Chapter 7 shows a tidier alternative: `pull --rebase`."),
        S("linus", "Linus syncs; inspect the remote", '''
cd "$STORY/linus"
git pull
git remote show origin
git branch -a
''', text="`git remote show origin` is a handy dashboard: what's tracked, what `push`/`pull` will do. `git branch -a` lists local **and** remote-tracking branches."),
    ],
    checkpoint=[
        "explain the difference between `fetch`, `pull` and `push` — and which one never changes your files;",
        "set up a remote and upstream tracking, and read `ahead N, behind M` in `git status`;",
        "recover from a rejected push without panicking (`pull`, then `push`);",
    ],
    recovery='''
- `fatal: 'origin' already exists` → you ran `remote add` twice. Check with `git remote -v`; fix with `git remote set-url origin <url>`.
- `has no upstream branch` → `git push -u origin <branch>` once.
- Never "fix" a rejected push with `--force` on a shared branch: you would erase your teammate's commit. Pull, then push (Chapter 7 covers the one safe form of force).
''',
))

# ───────────────────────────── 6 ─────────────────────────────
CHAPTERS.append(dict(
    n=6, slug="pull-requests", title="Pull Requests: Review, Merge Commit vs Squash",
    cast="🟢 Linus (PR #1 author) · 🟣 Ada (reviewer, then PR #2 author) · 🟢 Linus (reviewer)",
    learn="`git switch -c` + `git push -u` · `git diff main...branch` · `git log main..branch` · `git merge --no-ff` · `git merge --squash` · `git push origin --delete` · `git fetch --prune`",
    graph_repo="ada",
    mermaid='''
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
''',
    story='''
Nobody pushes straight to `main` anymore. Linus builds input validation on a branch and opens **PR #1** (pull request). Ada reviews it, asks for one change, Linus pushes a follow-up commit, and Ada merges with a **merge commit** that preserves the whole story.
Then Ada's own PR #2 ("UI polish") arrives with three messy commits named *wip*, *fix spacing*, *polish placeholder*. Nobody wants those on `main` forever, so Linus **squashes** them into one.
''',
    concept='''
A **pull request** isn't a git feature — it's GitHub/GitLab's *conversation around a branch*: "please merge `feature/x` into `main`; here's the diff; discuss". Git's part is simple: push a branch, review it, merge it.

| Merge style | Command | History afterwards | Use when |
|---|---|---|---|
| **Merge commit** | `git merge --no-ff` | every commit kept + a merge bubble | each commit is meaningful |
| **Squash** | `git merge --squash` + `git commit` | one tidy commit, branch commits dropped | the branch is full of "wip" |

Review helpers: `git log main..branch` = *commits the PR adds*; `git diff main...branch` (three dots) = *the PR's changes only*, ignoring what `main` did meanwhile.
''',
    steps=[
        S("linus", "Linus: branch, two commits, push (PR #1)", r'''
cd "$STORY/linus"
git switch -c feature/validation
perl -0pi -e 's|(\t\t\tjson.NewDecoder\(r.Body\).Decode\(&t\)\n)|$1\t\t\tif t.Title == "" {\n\t\t\t\thttp.Error(w, "title required", http.StatusBadRequest)\n\t\t\t\treturn\n\t\t\t}\n|' backend/handlers.go
git commit -am "Reject empty task titles"
perl -0pi -e 's|(http.StatusBadRequest\)\n\t\t\t\treturn\n\t\t\t\}\n)|$1\t\t\tif len(t.Title) > 200 {\n\t\t\t\thttp.Error(w, "title too long", http.StatusBadRequest)\n\t\t\t\treturn\n\t\t\t}\n|' backend/handlers.go
git commit -am "Cap task titles at 200 characters"
git push -u origin feature/validation
''', text="On GitHub he would now click **Compare & pull request** and write a title and description. The code is on the server — that's all git needs.", commit=True),
        S("ada", "Ada: review PR #1 locally", r'''
cd "$STORY/ada"
git fetch origin
git switch feature/validation
git log --oneline main..feature/validation
git diff main...feature/validation
''', text="`git switch <name>` on a branch that only exists on the remote creates a local branch that tracks it. Ada reads the PR's diff. Her review comment on GitHub: *\"Titles like `   ` (spaces only) will pass — please trim first.\"*", code_by="linus"),
        S("linus", "Linus: address the review", r'''
cd "$STORY/linus"
perl -pi -e 's|^(\t\t\tif t.Title == "")|\t\t\tt.Title = strings.TrimSpace(t.Title)\n$1|' backend/handlers.go
git commit -am "Trim whitespace before validating (review feedback)"
git push
''', text="Follow-up commits on the same branch update the open PR automatically.", commit=True),
        S("ada", "Ada: approve and merge with a merge commit", '''
cd "$STORY/ada"
git fetch origin
git switch main
git merge --no-ff origin/feature/validation -m "Merge PR #1: validate task titles"
git push
git push origin --delete feature/validation
git branch -d feature/validation
git lg --all
''', text="`--no-ff` forces a merge commit even when a fast-forward was possible, so the PR stays visible in history as a bubble. Afterwards the branch is deleted on the server (`push origin --delete`) and locally (`branch -d`)."),
        S("ada", "Ada: opens PR #2 with messy commits", r'''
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
'''),
        S("linus", "Linus: reviews PR #2 and squash-merges it", '''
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
''', text="First Linus tidies up PR #1 on his side (`fetch --prune` forgets deleted remote branches; `pull` catches up). Then `merge --squash` stages the *combined* result of all three commits **without committing**; he commits it once. Because Linus typed the commit, git records him as author — the `Co-authored-by:` trailer is how GitHub credits Ada.", code_by="ada", commit=True),
        S("ada", "Ada: clean up after the squash", '''
cd "$STORY/ada"
git fetch origin
git switch main
git pull
git push origin --delete feature/ui-polish
git branch -d feature/ui-polish       # (fails on purpose)
git branch -D feature/ui-polish
git lg --all
''', text="Once the server's copy is deleted, `-d` refuses: after a squash git can't *see* that her three commits were merged (the squashed commit has a different hash), so it thinks they're unmerged. Ada knows the work is safe on `main`, so she forces with `-D`. This is the classic squash side-effect."),
    ],
    checkpoint=[
        "run the PR loop in plain git: branch → push → review (`log main..x`, `diff main...x`) → follow-up commit → merge;",
        "choose between `--no-ff` merge commits and `--squash`, and explain what each leaves in history;",
        "delete finished branches locally, on the remote, and prune stale remote-tracking refs;",
    ],
    recovery='''
- Merged a PR by mistake? If **not pushed**: `git reset --hard ORIG_HEAD`. If pushed: `git revert -m 1 <merge-commit>` (Chapter 10).
- Squash left the branch "unmerged"? That is expected; `git branch -D` is the right tool *after* you've confirmed the squash commit is on `main`.
- `error: pathspec 'feature/x' did not match` → run `git fetch` first so the remote branch exists locally.
''',
))

# ───────────────────────────── 7 ─────────────────────────────
CHAPTERS.append(dict(
    n=7, slug="rebase", title="Rebase: Rewriting History Before Anyone Reads It",
    cast="🟢 Linus (messy branch) · 🟣 Ada (moves `main` underneath him)",
    learn="`git rebase <branch>` · `git rebase -i` (pick / reword / squash / fixup / drop) · `git push --force-with-lease` · `git log --reverse`",
    graph_repo="linus",
    mermaid='''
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
''',
    story='''
Linus starts PR #3, bearer-token authentication, and commits the way real people do: a skeleton, a typo fix, a **DEBUG print that prints secrets**, the actual middleware, and a docs tweak. He pushes it so Ada can see progress.
Meanwhile Ada pushes a change to `main`, so his branch now sits on an out-of-date base. Before asking for review he will (1) **rebase** onto the new `main` and (2) **clean up** the history with an *interactive* rebase: fold the typo fix away, delete the debug commit, reword the middleware commit, squash the docs into it.
''',
    concept='''
**Rebase** replays your commits, one by one, on top of a new base — as *brand-new commits* (new hashes). Same changes, tidier line:

```text
before:   A──B──C  main           after rebase:   A──B──C  main
               \\                                         \\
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
''',
    steps=[
        S("linus", "Linus works the messy, human way", r'''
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
''', text="Five commits, one of them embarrassing. He pushes anyway so the team can follow along.", code_by="linus"),
        S("ada", "Ada moves main underneath him", r'''
cd "$STORY/ada"
perl -pi -e 's/Built by Ada and Linus/Built by Ada \& Linus/' frontend/src/App.jsx
git commit -am "Use an ampersand in the footer"
git push
''', code_by="ada", commit=True),
        S("linus", "Rebase onto the new main", '''
cd "$STORY/linus"
git fetch origin
git lg --all
git rebase origin/main
git lg --all
''', text="Look at the first graph: `feature/auth` branches from an old `main`. After `git rebase origin/main` his five commits were *replayed* on top of Ada's newest commit — a straight line. Notice `origin/feature/auth` (the server's copy) still shows the **old** commits: local and remote have now diverged. We'll fix that at the end."),
        S("linus", "See the to-do list git would show", '''
cd "$STORY/linus"
git log --reverse --format='pick %h %s' origin/main..HEAD
''', text="This is exactly the list the editor opens with (oldest commit first). Linus's plan: `fixup` the typo, `drop` the debug commit, `reword` the middleware commit, and `squash` the docs commit into it."),
        S("linus", "Interactive rebase: fixup, drop, reword, squash", r'''
cd "$STORY/linus"
GIT_SEQUENCE_EDITOR="perl -pi -e 's/^pick (\w+) oops typo/fixup \$1 oops typo/; s/^pick (\w+) DEBUG/drop \$1 DEBUG/; s/^pick (\w+) add middleware\$/reword \$1 add middleware/; s/^pick (\w+) add middleware docs/squash \$1 add middleware docs/'" \
GIT_EDITOR="sh $ROOT/story/set-msg.sh 'Add bearer-token auth middleware'" \
git rebase -i origin/main
git log --oneline origin/main..HEAD
git lg --all
''', text="Normally you'd run just `git rebase -i origin/main`, edit the words in your editor, save, and type the new message. The two environment variables are **robot hands** that do that editing for you so the block is copy-pasteable: `GIT_SEQUENCE_EDITOR` rewrites the to-do list, `GIT_EDITOR` types the new commit message. Result: five messy commits → two clean ones, and the DEBUG commit is gone."),
        S("linus", "Publish the rewritten branch", '''
cd "$STORY/linus"
git push       # (fails on purpose)
git push --force-with-lease
git lg --all
''', text="The server still has the old five commits, so a plain push is rejected (*non-fast-forward*). `--force-with-lease` overwrites the server's copy **only if** it is still exactly what Linus last saw — if Ada had pushed to his branch meanwhile, git would refuse."),
    ],
    checkpoint=[
        "explain that rebase replays commits as *new* commits and why that changes their hashes;",
        "use `git rebase -i` with `pick`, `reword`, `squash`, `fixup` and `drop` to tidy a branch;",
        "publish a rewritten branch safely with `--force-with-lease` — and say why not to rebase shared branches;",
    ],
    recovery='''
**This chapter used destructive commands (history rewriting). Chapter 8 starts with the safety net.**

- Rebase going badly **in the middle**? `git rebase --abort` returns to exactly where you started.
- Rebase finished but you hate the result? Git saved your old tip as `ORIG_HEAD`: `git reset --hard ORIG_HEAD` (right after the rebase), or find it later in `git reflog` (Chapter 11).
- Conflict during a rebase? Fix the file, `git add` it, then `git rebase --continue` (or `--skip` that commit).
- Force-pushed the wrong thing? Teammates still hold the old commits; `git reflog` on *your* machine also does. Re-push the old tip.
''',
))

# ───────────────────────────── 8 ─────────────────────────────
CHAPTERS.append(dict(
    n=8, slug="cherry-pick", title="Cherry-Pick: The Hotfix on the Wrong Branch",
    cast="🟢 Linus (commits on the wrong branch) · 🟣 Ada (needs it on `main` now)",
    learn="`git cherry-pick` · `-x` · `git cherry -v` · `git cherry-pick --abort` · `git log -1 --format=fuller`",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "…main"
  branch "feature/auth"
  checkout "feature/auth"
  commit id: "Linus: Add auth skeleton"
  commit id: "Linus: Add auth middleware"
  commit id: "Linus: Fix DELETE 404"
  checkout main
  commit id: "Ada: ampersand footer"
  cherry-pick id: "Linus: Fix DELETE 404"
  merge "feature/auth" id: "Ada: Merge PR #3"
''',
    story='''
While testing his auth work, Linus notices a nasty bug: deleting a task that doesn't exist returns **500** instead of **404**. He fixes it right away — and commits it on `feature/auth`, **by mistake**. That branch won't be reviewed until tomorrow.
Ada is on `main` and users are hitting the bug today. She doesn't want the half-reviewed auth code; she wants *only that one fix*. That is exactly what `git cherry-pick` is for.
''',
    concept='''
`git cherry-pick <commit>` takes the **change** introduced by one commit and re-applies it on your current branch as a **new commit** (new hash, same author, same message).

```text
main:         A──B──C                     main:         A──B──C──F'   ← copy of F
                 \\                                          \\
feature:          D──E──F                  feature:          D──E──F
```

Things to know:

- It copies a *diff*, not history — it can't bring along earlier commits the fix depends on (you'll see that fail below).
- `-x` appends `(cherry picked from commit …)` to the message — breadcrumbs for later.
- The **author** stays the original person; the **committer** is you. `git log --format=fuller` shows both.
- When the whole branch later merges, git sees both sides made the *same* change and doesn't complain.
''',
    steps=[
        S("linus", "Linus fixes the bug… on the wrong branch", r'''
cd "$STORY/linus"
git branch --show-current
perl -0pi -e 's|_, err := db.Exec\("DELETE FROM tasks WHERE id = \$1", id\)(.*?\n\t\t\t\}\n)|res, err := db.Exec("DELETE FROM tasks WHERE id = \$1", id)$1\t\t\tif n, _ := res.RowsAffected(); n == 0 {\n\t\t\t\thttp.Error(w, "task not found", http.StatusNotFound)\n\t\t\t\treturn\n\t\t\t}\n|s' backend/handlers.go
git commit -am "Fix: DELETE returns 404 when the task does not exist"
git push
''', text="`git branch --show-current` prints `feature/auth` — not `main`. Too late: the fix is committed and pushed there.", code_by="linus", commit=True),
        S("ada", "Ada: find the one commit she wants", '''
cd "$STORY/ada"
git fetch origin
git log --oneline main..origin/feature/auth
git cherry -v main origin/feature/auth
''', text="Three commits live on Linus's branch. `git cherry -v` marks which ones `main` doesn't have yet (`+`). The fix is the **tip** (last one), which we can name as `origin/feature/auth`."),
        S("ada", "Cherry-pick the fix onto main", '''
cd "$STORY/ada"
git switch main
git cherry-pick -x origin/feature/auth
git log -1 --format=fuller
git cherry -v main origin/feature/auth
''', text="A branch name used as a commit means *its tip*, so only the fix is copied. In `--format=fuller` look at **Author: Linus** vs **Commit: Ada** — the credit stays with Linus. The second `git cherry` now shows `-` next to the fix: git recognises it as already applied.", code_by="linus", commit=True),
        S("ada", "A cherry-pick that can't work", '''
cd "$STORY/ada"
git cherry-pick origin/feature/auth~1       # (fails on purpose)
git status -s
git cherry-pick --abort
git status -s
''', text="`~1` = \"one commit before the tip\" = the middleware commit. It *edits* `auth.go`, but `auth.go` doesn't exist on `main` (it was created by the skeleton commit, which Ada didn't pick). Git can't apply a diff to a file that isn't there: **conflict**. Lesson: cherry-pick copies a diff, not its dependencies. `--abort` rewinds cleanly."),
        S("ada", "Ship the hotfix, then merge the whole PR", '''
cd "$STORY/ada"
git push
git merge --no-ff origin/feature/auth -m "Merge PR #3: bearer-token auth"
git push
git push origin --delete feature/auth
git lg --all
''', text="Hotfix is live. When PR #3 is later merged, git sees the fix on both sides and merges **cleanly** — no conflict, no duplicate."),
        S("linus", "Linus syncs and tidies", '''
cd "$STORY/linus"
git fetch --prune
git switch main
git pull
git branch -d feature/auth
''', text="He moves to `main`, pulls everything (the cherry-pick, Ada's merge), and deletes his now-merged branch."),
    ],
    checkpoint=[
        "explain cherry-pick as \"copy one commit's diff onto here as a new commit\";",
        "use `git cherry -v` to see which commits a branch still has that you lack;",
        "know when it fails (missing dependencies) and back out with `git cherry-pick --abort`;",
    ],
    recovery='''
**Recovery for Chapter 7 (the rebase):** if your branch looks wrong after rewriting, `git reflog` lists every place `HEAD` has been; `git reset --hard 'HEAD@{N}'` returns to the state before the rebase (Chapter 11 trains this properly).

- Cherry-picked onto the wrong branch? `git reset --hard HEAD~1` (if not pushed) or `git revert HEAD` (if pushed).
- Mid-conflict and lost? `git cherry-pick --abort`. Resolved it? `git add <file>` then `git cherry-pick --continue`.
- Picking several commits: `git cherry-pick A B C`, or a range `git cherry-pick A^..C`. Want the change staged but not committed? Add `-n` (`--no-commit`).
''',
))
