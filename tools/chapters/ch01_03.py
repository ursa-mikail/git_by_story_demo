import sys
sys.path.insert(0, __file__.rsplit("/tools/", 1)[0] + "/tools")
from build import S

CHAPTERS = []

# ───────────────────────────── 1 ─────────────────────────────
CHAPTERS.append(dict(
    n=1, slug="first-commit", title="The First Commit",
    cast="🟣 Ada starts the project · 🟢 Linus joins by cloning",
    learn="`git init` · `git status` · `git add` · `git commit` · `git log` · `git diff` · `git clone`",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "Ada: Add README"
  commit id: "Ada: Add Go backend"
  commit id: "Ada: Add React frontend"
  commit id: "Ada: Document how to run"
''',
    story='''
Ada has an idea for a tiny task tracker: a list you can add to, tick off, and delete from. She has a folder, a laptop and a rule: *no more `final_v2_REALLY_final` folders.* She wants every change recorded so she can always go back.
Her friend Linus will write the Go + Postgres backend. Before he can, he needs his own copy of her work.
Ada creates the repository, saves her work in three snapshots (README, backend, frontend), checks her history, edits the README, and Linus clones the project.
''',
    concept='''
A **repository** is a folder plus a hidden `.git/` directory that stores every snapshot (**commit**) you have ever saved. Git moves your work through three places:

| Place | What it is | Command that moves things |
|---|---|---|
| **Working tree** | the files you see and edit | – |
| **Index (staging area)** | the *next* commit, being assembled | `git add` |
| **Repository** | permanent history | `git commit` |

`git status` tells you where every file currently is. `git diff` shows what changed. `git clone` copies an entire repository, history included.
''',
    steps=[
        S("ada", "Create the repository", '''
mkdir -p "$STORY/ada"
cd "$STORY/ada"
git init
git config user.name "Ada"
git config user.email "ada@example.com"
git status
''', text="`git init` turns an ordinary folder into a repository. The two `git config` lines tell git *who you are* — every commit is stamped with this name (that's how we'll tell Ada's code from Linus's code all story long)."),
        S("ada", "Stage and commit the README", '''
cd "$STORY/ada"
cat > README.md <<'EOF'
# Task Tracker
A tiny task list. Ada does the frontend, Linus does the backend.
EOF
git status
git add README.md
git status
git commit -m "Add README"
''', text="Watch `git status` change its mind: first the file is **untracked** (git sees it but doesn't care), after `git add` it is **staged** (\"Changes to be committed\"), after `git commit` it is safe in history.", commit=True),
        S("ada", "Commit the backend", '''
cd "$STORY/ada"
cp -R "$ROOT/app/backend" .
git status -s
git add backend
git commit -m "Add Go backend: list, create, toggle, delete tasks"
''', text="`$ROOT/app/backend` is the real Go code from this tutorial's demo app. `git status -s` is the short format: `??` means untracked."),
        S("ada", "Commit the frontend", '''
cd "$STORY/ada"
cp -R "$ROOT/app/frontend" .
git add frontend
git commit -m "Add React frontend"
'''),
        S("ada", "Read the history", '''
cd "$STORY/ada"
git log -2
git log --oneline
git lg
''', text="`git log` is the full story, `--oneline` is the headline version, and `git lg` is a helper alias pre-installed in the sandbox (it prints the author next to every commit; Chapter 15 shows how it's built)."),
        S("ada", "Edit a file and look at the change", '''
cd "$STORY/ada"
cat >> README.md <<'EOF'

## Run it
    make up
EOF
git diff
git commit -am "Document how to run the demo"
''', text="`git diff` shows *working tree vs. last commit*. The `-a` in `commit -am` means \"stage every already-tracked file for me\" — a shortcut; Chapter 2 explains what it skips.", code_by="ada", commit=False),
        S("linus", "Linus clones the project", '''
cd "$STORY"
git clone ada linus
cd linus
git config user.name "Linus"
git config user.email "linus@example.com"
git lg
git remote -v
''', text="`git clone <where> <folder>` copies everything, history included. Linus sets *his own* identity in *his* copy. `git remote -v` shows git remembered where the copy came from (it calls that place **origin**) — Chapter 5 builds on this."),
    ],
    checkpoint=[
        "explain the working tree → index → repository flow in one sentence;",
        "read `git status` and know whether a file is untracked, modified or staged;",
        "create a repo with `init`, record work with `add` + `commit`, and browse it with `log` / `diff`;",
    ],
    recovery='''
- Typed a wrong commit message *just now*? `git commit --amend -m "Better message"` rewrites the last commit (safe while it is still only on your machine).
- `fatal: not a git repository` → you are in the wrong folder. Run `cd "$STORY/ada"`.
- `$STORY` is empty → you forgot `source story/start.sh` in this terminal.
- Anything else: `bash story/replay.sh 0` wipes the sandbox, then start Chapter 1 again.
''',
))

# ───────────────────────────── 2 ─────────────────────────────
CHAPTERS.append(dict(
    n=2, slug="ignore-and-stage", title="Ignore the Noise, Stage with Care",
    cast="🟣 Ada",
    learn="`.gitignore` · `git status --ignored` · `git check-ignore` · `git add -p` · `git diff --staged` · `git commit -a`",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "Ada: Add README"
  commit id: "Ada: Add Go backend"
  commit id: "Ada: Add React frontend"
  commit id: "Ada: Document how to run"
  commit id: "Ada: Ignore deps and secrets"
  commit id: "Ada: Rename title"
  commit id: "Ada: Add footer credit"
''',
    story='''
Ada runs `npm install` and a test build. Suddenly `git status` lists thousands of files she never wrote, plus a `.env` file with a database password in it. One careless `git add .` and the password would be in history forever.
Then she edits two unrelated spots in `App.jsx` — the title and a footer — and wants them as two separate, honest commits.
''',
    concept='''
**`.gitignore`** lists patterns git should pretend don't exist (dependencies, build output, secrets). It only affects *untracked* files — it can't un-track something already committed.

**Staging** lets you choose exactly what goes into the next commit. `git add -p` goes further: it asks hunk by hunk. Two diffs answer two questions:

| Command | Compares | Answers |
|---|---|---|
| `git diff` | working tree ↔ index | "what have I changed but **not staged**?" |
| `git diff --staged` | index ↔ last commit | "what **will** my next commit contain?" |
''',
    steps=[
        S("ada", "Create the mess", '''
cd "$STORY/ada"
mkdir -p frontend/node_modules/react
echo "// pretend this is 4000 files" > frontend/node_modules/react/index.js
echo "DATABASE_URL=postgres://tasks:secret@localhost/tasks" > .env
echo "binary" > backend/server
git status -s
''', text="Three things appear that must **never** be committed: dependencies, a secret, and a build artifact."),
        S("ada", "Write .gitignore", '''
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
''', text="`git check-ignore -v` tells you *which rule* is hiding a file — the first thing to run when \"git won't add my file\".", commit=True),
        S("ada", "Two unrelated edits in one file", '''
cd "$STORY/ada"
perl -pi -e 's|<h1>Tasks</h1>|<h1>Task Tracker</h1>|' frontend/src/App.jsx
perl -0pi -e 's|    </main>|      <footer>Built by Ada and Linus</footer>\\n    </main>|' frontend/src/App.jsx
git diff
''', text="(`perl -pi -e` is just a portable find-and-replace so you can copy-paste; in real life you'd edit in your editor.) Notice git split the change into **two hunks** (`@@ … @@`).", code_by="ada"),
        S("ada", "Stage only the first hunk", '''
cd "$STORY/ada"
printf 'y\\nn\\n' | git add -p frontend/src/App.jsx   # y = stage hunk 1, n = skip hunk 2
git status -s
git diff --staged
git diff
''', text="In real life you run plain `git add -p` and answer each prompt yourself. `MM` in the status means *modified in the index AND modified again in the working tree* — the file is in two states at once. The first diff is the staged title; the second is the still-unstaged footer.", code_by="ada"),
        S("ada", "Commit each change on its own", '''
cd "$STORY/ada"
git commit -m "Rename title to Task Tracker"
git commit -am "Add footer credit"
git lg
''', text="First commit takes only what was staged (the title). `-a` then stages the remaining tracked change (the footer).", commit=False),
    ],
    checkpoint=[
        "keep secrets and generated files out of git with `.gitignore`, and debug it with `git check-ignore -v`;",
        "tell apart `git diff` (unstaged) and `git diff --staged` (about to be committed);",
        "split one messy working tree into clean, single-purpose commits with `git add -p`;",
    ],
    recovery='''
- Staged the wrong thing? `git restore --staged <file>` unstages it without touching your edits.
- **Already committed a secret?** Rotate the password first (treat it as leaked). Then `git rm --cached .env`, add it to `.gitignore`, and commit. The old commit still contains it — removing it from history is a rewrite (Chapter 7's tools) and, if it was pushed, never fully reliable.
- `git add -p` prompt confusing? Type `?` for help, `q` to quit without staging anything.
''',
))

# ───────────────────────────── 3 ─────────────────────────────
CHAPTERS.append(dict(
    n=3, slug="branches-and-merges", title="Branches: Fast-Forward and Three-Way",
    cast="🟣 Ada",
    learn="`git branch` · `git switch` · `git checkout` · `git merge` (fast-forward & 3-way) · `git branch -d` · detached HEAD",
    graph_repo="ada",
    mermaid='''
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
''',
    story='''
Ada wants to try two ideas — an "empty state" message and due dates — without risking the working app. In git, ideas live on **branches**: cheap, movable pointers to a commit.
The first branch is simple; nothing else happens on `main`, so merging is a formality (a **fast-forward**). The second isn't: while she builds due dates, she also has to fix something on `main`. Now history has genuinely **diverged**, and git has to weave the two lines together with a **merge commit**.
''',
    concept='''
A **branch** is just a name pointing at a commit; **HEAD** is "the branch (or commit) you are standing on". `git switch` moves HEAD.

| Merge kind | When | Result |
|---|---|---|
| **Fast-forward** | `main` hasn't moved since you branched | git just slides the `main` pointer forward — no new commit |
| **Three-way** | both branches have new commits | git creates a **merge commit** with two parents |

`git checkout` is the older, do-everything command; `git switch` (move between branches) and `git restore` (undo file changes) are its modern, safer halves. Both work.
''',
    steps=[
        S("ada", "Branch off and commit twice", '''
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
''', text="`git switch -c <name>` = create a branch **and** move onto it. `main` is untouched, still one step behind.", commit=False),
        S("ada", "Merge #1: fast-forward", '''
cd "$STORY/ada"
git checkout main               # same as: git switch main
git merge feature/empty-state
git lg --all
git branch -d feature/empty-state
''', text="`main` had no new commits, so git just moved the pointer: **Fast-forward**. `-d` deletes the branch *label* (safe: git refuses if the work isn't merged). The commits stay."),
        S("ada", "Diverge: a branch and a change on main", '''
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
''', text="While Ada was on `feature/due-dates`, she realised the API address should be configurable, and switched back to `main` to fix it there. The graph now **forks** — remember this one-line change to `api.js`, it comes back in Chapter 4.", code_by="ada"),
        S("ada", "Merge #2: three-way", '''
cd "$STORY/ada"
git merge feature/due-dates -m "Merge feature/due-dates"
git lg --all
git branch -d feature/due-dates
''', text="The two branches touched *different files*, so git combined them automatically and recorded a **merge commit** (two parents, the diamond shape in the graph)."),
        S("ada", "Peek at the past: detached HEAD", '''
cd "$STORY/ada"
git switch --detach HEAD~3
git status
git switch main
''', text="You can stand on *any* commit. That's called a **detached HEAD**: fine for looking around, but commits made here belong to no branch. `git switch main` walks you back."),
    ],
    checkpoint=[
        "explain a branch as \"a movable label on a commit\" and HEAD as \"where I'm standing\";",
        "predict whether a merge will be fast-forward or three-way, and read the result in `git lg --all`;",
        "create, switch, delete branches, and get out of a detached HEAD;",
    ],
    recovery='''
- On the wrong branch with uncommitted work? `git switch <right-branch>` carries your edits along if they don't clash (Chapter 9's `stash` handles the rest).
- Merged too early? Nothing is pushed yet, so `git reset --hard ORIG_HEAD` undoes the merge (Chapters 10–11 explain exactly why).
- `error: The branch 'x' is not fully merged` → git is protecting unmerged work. Merge it, or use `-D` only if you truly mean to throw it away.
''',
))
