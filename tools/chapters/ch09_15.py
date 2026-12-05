import sys
sys.path.insert(0, __file__.rsplit("/tools/", 1)[0] + "/tools")
from build import S

CHAPTERS = []

# ───────────────────────────── 9 ─────────────────────────────
CHAPTERS.append(dict(
    n=9, slug="stash", title="Stash: Interrupted Mid-Feature",
    cast="🟣 Ada",
    learn="`git stash push -u -m` · `git stash list` · `git stash show -p` · `git stash pop` · `git stash apply` · `git stash drop`",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "…main after PR #3"
  branch "feature/filter"
  checkout main
  commit id: "Ada: Mention Docker in README"
  checkout "feature/filter"
  commit id: "Ada: Add filter state and component"
''',
    story='''
Ada is halfway through a filter-buttons feature: one file edited, one new file, nothing that compiles yet. Linus pings her: *"README says nothing about Docker and a customer is confused — can you fix that on `main` right now?"*
She can't commit half-baked code, and she doesn't want to carry it onto `main`. She needs to **put her mess on a shelf**, fix `main`, then pick the mess back up exactly as she left it.
''',
    concept='''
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
''',
    steps=[
        S("ada", "Ada starts a feature and gets interrupted", r'''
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
''', text="One **modified** file (`M`) and one **untracked** file (`??`)."),
        S("ada", "Shelve it", '''
cd "$STORY/ada"
git stash push -u -m "wip: filter buttons"
git status -s
git stash list
git stash show -p --include-untracked
''', text="`-u` matters: without it the untracked `Filter.jsx` would stay behind. `git status -s` printing nothing means the tree is clean.", code_by="ada"),
        S("ada", "Fix main, then come back", '''
cd "$STORY/ada"
git switch main
perl -pi -e 's/^## Run it$/## Run it (Docker)/' README.md
git commit -am "Mention Docker in the README"
git push
git switch feature/filter
git stash pop
git status -s
''', text="Hotfix shipped from a clean `main`. Back on her branch, `stash pop` restores both files and drops the stash.", code_by="ada", commit=False),
        S("ada", "apply vs pop vs drop", '''
cd "$STORY/ada"
git stash push -m "checkpoint"
git stash apply
git stash list
git stash drop
git stash list
git status -s
''', text="`apply` restored the changes but **left** the stash on the shelf (a safety copy); `drop` then discarded it. (The final `git stash list` is empty, so it prints nothing.)"),
        S("ada", "Finish the feature", '''
cd "$STORY/ada"
git add -A
git commit -m "Add filter state and Filter component"
git lg --all
''', commit=True),
    ],
    checkpoint=[
        "shelve and restore work-in-progress with `stash push -u` / `pop`;",
        "choose `apply` (keep a copy) or `pop` (move it), and clean up with `drop`;",
        "explain why a clean `main` fix is better than carrying half-done edits across branches;",
    ],
    recovery='''
**`stash drop` and `stash pop` (when it succeeds) delete the shelf entry.** If you dropped something you needed:

1. `git fsck --no-reflogs --unreachable | grep commit` lists orphaned commits (dropped stashes are among them).
2. `git show <hash>` to inspect, then `git stash apply <hash>` to bring it back.

- `stash pop` hit a conflict? The stash is **kept**; resolve the files, `git add` them, then `git stash drop`.
- Forgot what's on the shelf? `git stash list`, then `git stash show -p stash@{1}`.
''',
))

# ───────────────────────────── 10 ─────────────────────────────
CHAPTERS.append(dict(
    n=10, slug="undo", title="Undo: restore, reset, revert",
    cast="🟣 Ada (local undo) · 🟢 Linus (pushes a debug line) · 🟣 Ada (reverts it)",
    learn="`git restore` · `git restore --staged` · `git reset --soft / --mixed / --hard` · `git revert`",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "…main"
  branch "feature/filter"
  checkout "feature/filter"
  commit id: "Ada: Add filter component"
  commit id: "Ada: Style the filter bar"
  commit id: "Experiment: cache (reset --hard)" type: REVERSE
  checkout main
  commit id: "Linus: DEBUG print auth token"
  commit id: "Ada: Revert DEBUG" type: REVERSE
''',
    story='''
Ada makes four small mistakes in a row — a stray edit, a commit made too early, a commit with the wrong file, and a speculative "cache" experiment that she decides to bin. Each needs a *different* undo, depending on **how far** the mistake got.
Then something worse happens: Linus pushes a `DEBUG` line that prints an auth token, straight onto `main`. Everyone has pulled it. You can't "un-push" shared history — so Ada **reverts** it with a new commit that cancels the old one.
''',
    concept='''
Pick the undo by asking *"how far did the mistake travel?"*

```text
 working tree ──git add──▶ index ──git commit──▶ repository
      ▲                      ▲                        ▲
 git restore <file>   git restore --staged     git reset --soft / --mixed / --hard
```

| Command | Moves branch pointer? | Index | Working tree | Typical use |
|---|---|---|---|---|
| `git restore <file>` | no | – | file reset to last commit | discard edits to a file |
| `git restore --staged <file>` | no | file unstaged | untouched | oops, wrong `git add` |
| `git reset --soft HEAD~1` | ✅ back 1 | **kept** (staged) | kept | redo the last commit |
| `git reset --mixed HEAD~1` (default) | ✅ back 1 | reset | **kept** | un-commit, re-select |
| `git reset --hard HEAD~1` | ✅ back 1 | reset | **reset** ⚠️ | throw the work away |
| `git revert <commit>` | no — adds a new commit | – | – | undo something **already pushed** |

**Rule of thumb:** local and unpushed → `reset`. Shared → `revert` (history only moves forward).
''',
    steps=[
        S("ada", "restore: undo a file edit", '''
cd "$STORY/ada"
echo "oops, a stray edit" >> frontend/src/style.css
git diff --stat
git restore frontend/src/style.css
git status -s
''', text="After `restore` the file is back to the last commit. **There is no undo for this one** — uncommitted edits aren't recorded anywhere."),
        S("ada", "restore --staged: undo a git add", '''
cd "$STORY/ada"
echo "// also stray" >> frontend/src/api.js
git add frontend/src/api.js
git status -s
git restore --staged frontend/src/api.js
git status -s
git restore frontend/src/api.js
''', text="`M ` (letter in the *left* column) = staged. After `--staged` it moves to the right column (` M`) = still edited, but no longer in the next commit."),
        S("ada", "reset --soft: redo the commit message", '''
cd "$STORY/ada"
echo ".filters { display: flex; gap: 8px; }" >> frontend/src/style.css
git commit -am "stuff"
git reset --soft HEAD~1
git status -s
git commit -m "Style the filter bar"
''', text="`--soft` un-commits but leaves everything **staged**, so a fresh `commit -m` is all you need."),
        S("ada", "reset (mixed): wrong file in the commit", '''
cd "$STORY/ada"
echo "TODO: remove before release" >> README.md
git add README.md
git commit -m "oops: wrong file"
git reset HEAD~1
git status -s
git restore README.md
''', text="Plain `git reset` (= `--mixed`) un-commits **and** unstages, leaving the edit in the working tree. Then `restore` discards it."),
        S("ada", "reset --hard: bin the experiment ⚠️", '''
cd "$STORY/ada"
echo "export const CACHE_TTL = 30;" >> frontend/src/api.js
git commit -am "Experiment: cache tasks in memory"
git reset --hard HEAD~1
git lg
''', text="**Destructive.** `--hard` moves the branch back *and* overwrites the working tree. The experiment commit is no longer on any branch. Ada shrugs: \"it was a dead end.\" (Hold that thought — Chapter 11 needs it.)"),
        S("linus", "Linus pushes a DEBUG line to main", r'''
cd "$STORY/linus"
git switch main
git pull
perl -pi -e 's|(log.Println\(".*listening on :8080"\))|$1\n\tlog.Println("DEBUG auth token:", os.Getenv("AUTH_TOKEN"))|' backend/main.go
git commit -am "DEBUG: print auth token"
git push
''', code_by="linus", commit=True),
        S("ada", "Ada reverts it (shared history)", '''
cd "$STORY/ada"
git fetch origin
git switch main
git pull
git revert --no-edit HEAD
git push
git switch feature/filter
git lg --all
''', text="`git revert HEAD` creates a **new commit that does the opposite** of the bad one (the diff below shows the `DEBUG` line — 🟢 Linus's code — being removed by 🟣 Ada's commit). Nobody has to rewrite or re-clone anything; the secret-printing line is gone from now on. (For a *merge* commit you'd add `-m 1`: \"revert relative to parent 1\".)", code_by="linus", commit=True),
    ],
    checkpoint=[
        "pick the right undo for each stage: `restore`, `restore --staged`, `reset --soft/--mixed/--hard`;",
        "explain why `reset` is for local work and `revert` is for anything already pushed;",
        "recognise `reset --hard` as the dangerous one — it can destroy uncommitted work;",
    ],
    recovery='''
**`reset --hard` is destructive: Chapter 11 is the antidote.** Even a "lost" commit survives in the reflog for ~90 days.

- Reset *too far* with `--soft`/`--mixed`? Nothing is lost: `git reset <old-hash>` (find it in `git reflog`).
- Reverted by mistake? Revert the revert: `git revert <revert-commit>`.
- **Uncommitted** edits destroyed by `restore` or `reset --hard` are not recoverable by git. Commit (even a throwaway `wip`) *before* experimenting.
''',
))

# ───────────────────────────── 11 ─────────────────────────────
CHAPTERS.append(dict(
    n=11, slug="reflog", title="Reflog: Bringing Back the 'Lost' Work",
    cast="🟣 Ada",
    learn="`git reflog` · `git log -g` · `git branch <name> <hash>` · `git reset --hard 'HEAD@{1}'` · `git branch -D`",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "…main"
  branch "feature/filter"
  checkout "feature/filter"
  commit id: "Ada: Add filter component"
  commit id: "Ada: Style the filter bar"
  commit id: "Ada: Experiment: cache (recovered)"
  checkout main
  commit id: "…Ada: Revert DEBUG"
  merge "feature/filter" id: "Ada: Merge feature/filter"
''',
    story='''
Two days later, Ada realises the "dead-end" cache idea had one useful line. She hard-reset it away in Chapter 10 — so is it gone?
Not quite. Git keeps a private diary called the **reflog** of every place `HEAD` has pointed. The commit is orphaned (no branch reaches it) but still in the database. Ada finds it, rescues it onto a branch, brings it back, and then — because she's tired — hard-resets again by accident and undoes *that* too.
''',
    concept='''
The **reflog** records every move of `HEAD` and branch tips **in your local repo only**: commits, checkouts, resets, rebases, merges. Entries are numbered `HEAD@{0}` (now), `HEAD@{1}` (one move ago), …

A commit nobody points to is **unreachable**, but git only deletes unreachable objects after ~30–90 days (garbage collection). In that window you can resurrect anything:

1. `git reflog` → find the entry (or `git log -g --grep=…` to search by message).
2. Point a branch at it: `git branch rescue <hash>` — now it's safe.

**Instant undo of the last move:** `git reset --hard 'HEAD@{1}'` (quote it so your shell doesn't eat the braces).

What the reflog can **not** save: changes that were never committed.
''',
    steps=[
        S("ada", "Find the lost commit", '''
cd "$STORY/ada"
git reflog -6
git log -g --grep='Experiment' --format='%h  %gd  %s'
''', text="The reflog still lists the commit (`commit: Experiment: cache tasks in memory`) right before the `reset: moving to HEAD~1` line. `git log -g` walks the reflog like a normal log, so `--grep` can search it."),
        S("ada", "Rescue it onto a branch", '''
cd "$STORY/ada"
git branch rescue $(git log -g --grep='Experiment' --format=%H -1)
git lg --all
''', text="`git branch rescue <hash>` gives the orphan a name — it's reachable again, so it can no longer be garbage-collected. (The `$(…)` inserts the hash so the block is copy-pasteable; normally you'd paste it from the reflog.)"),
        S("ada", "Bring the one useful line back", '''
cd "$STORY/ada"
git cherry-pick rescue
git branch -D rescue
git lg -4
''', text="Cherry-pick (Chapter 8) copies the commit onto `feature/filter`. The temporary `rescue` label has done its job, so she deletes it (`-D`, because the cherry-pick has a different hash and git can't tell it's \"merged\")."),
        S("ada", "Oops again — and undo the undo", '''
cd "$STORY/ada"
git reset --hard HEAD~1
git reflog -3
git reset --hard 'HEAD@{1}'
git lg -3
''', text="She hard-resets by accident. `HEAD@{1}` means *where HEAD was one move ago* — i.e. right before the mistake. One command and the branch is exactly as it was."),
        S("ada", "Ship the feature", '''
cd "$STORY/ada"
git push -u origin feature/filter
git switch main
git pull
git merge feature/filter -m "Merge feature/filter"
git push
git push origin --delete feature/filter
git branch -d feature/filter
git lg -8
''', text="Finally the feature merges into `main` — the 1.0 release is within reach."),
    ],
    checkpoint=[
        "use `git reflog` to find any previous state of `HEAD` and explain why commits survive `reset --hard`;",
        "rescue an orphaned commit with `git branch <name> <hash>`;",
        "undo your own last mistake with `git reset --hard 'HEAD@{1}'`;",
    ],
    recovery='''
- Reflog is **local**: a fresh clone has none. It also expires (default 90 days for reachable, 30 for unreachable entries).
- Can't find the commit by message? `git reflog --date=relative` shows *when* each move happened — look for the time of your mistake.
- Lost a **stash**? Chapter 9's recovery (`git fsck --no-reflogs --unreachable`) applies here too.
- Dangling commits you forgot to name are collected by `git gc`; run `git branch rescue <hash>` first and you're safe.
''',
))

# ───────────────────────────── 12 ─────────────────────────────
CHAPTERS.append(dict(
    n=12, slug="tags-and-release", title="Tags and the 1.0 Release",
    cast="🟢 Linus (cuts the release) · 🟣 Ada (fetches tags)",
    learn="`git tag` · `git tag -a` · `git show <tag>` · `git describe` · `git push --tags` · `git tag -d` · `git shortlog` · `git archive`",
    graph_repo="linus",
    mermaid='''
gitGraph
  commit id: "…"
  commit id: "Ada: Merge PR #1" tag: "v0.9.0"
  commit id: "…PR #2, PR #3, hotfix, revert"
  commit id: "Ada: Merge feature/filter" tag: "v1.0.0"
''',
    story='''
Everything the team promised is on `main`. Linus will cut **release 1.0**. Customers need a *name* for "the version that works" — a 40-character hash won't do. He tags the first beta retroactively (`v0.9.0`, the day PR #1 merged), tags the release (`v1.0.0`) with a proper message, writes release notes straight from the log, builds a downloadable archive, and pushes the tags.
Then he makes a typo'd tag — and deletes it, locally and on the server.
''',
    concept='''
A **tag** is a permanent, human-readable name for one commit.

| Kind | Command | Stores |
|---|---|---|
| **Lightweight** | `git tag v0.9.0 <commit>` | just a name → commit |
| **Annotated** ✅ for releases | `git tag -a v1.0.0 -m "…"` | name + tagger + date + message |

Tags are **not** pushed by default: `git push origin --tags` (or `git push origin v1.0.0`). Deleting is two steps: `git tag -d` (local) and `git push origin --delete <tag>` (remote).

Release helpers: `git log v0.9.0..v1.0.0` (what's new), `git shortlog -sn` (commits per author), `git describe` (nearest tag + distance), `git archive` (tarball of a tag, without `.git`).
''',
    steps=[
        S("linus", "Tag the beta (retroactively) and the release", '''
cd "$STORY/linus"
git switch main
git pull
git tag v0.9.0 $(git log -1 --grep='Merge PR #1' --format=%H)
git tag
git tag -a v1.0.0 -m "Task Tracker 1.0: create, complete, delete, filter, auth"
git tag -n
git show --no-patch v1.0.0
git describe
''', text="`v0.9.0` is lightweight and points at an *old* commit — you can tag any commit, any time. `v1.0.0` is annotated: `git show` prints the tag's own message, tagger and the commit it points to. `git describe` says `v1.0.0` because HEAD *is* the tag."),
        S("linus", "Write release notes from the log", '''
cd "$STORY/linus"
git log --oneline v0.9.0..v1.0.0
git shortlog -sn v0.9.0..v1.0.0
''', text="`A..B` means \"reachable from B but not from A\" = everything new in the release. `shortlog -sn` counts commits per **author** — Ada's cherry-picked hotfix is credited to Linus because authorship survives (Chapter 8)."),
        S("linus", "Build the downloadable archive", '''
cd "$STORY/linus"
git archive --format=tar.gz --prefix=task-tracker-1.0.0/ -o ../task-tracker-1.0.0.tar.gz v1.0.0
tar tzf ../task-tracker-1.0.0.tar.gz | sed -n '1,8p'
''', text="`git archive` exports a tag as a tarball — only tracked files, no `.git/`, nothing ignored."),
        S("linus", "Publish the tags (and fix a typo'd one)", '''
cd "$STORY/linus"
git push origin --tags
git tag v1.1.0-oops
git push origin v1.1.0-oops
git tag -d v1.1.0-oops
git push origin --delete v1.1.0-oops
''', text="A tag pushed by mistake is removed in two places: `tag -d` locally, `push --delete` on the server."),
        S("ada", "Ada fetches the release", '''
cd "$STORY/ada"
git pull
git fetch --tags
git tag -l 'v1.*'
git tag -l
''', text="`git fetch --tags` makes sure every tag arrives; `-l` takes a pattern."),
    ],
    checkpoint=[
        "create lightweight and annotated tags (even on old commits) and say when to use which;",
        "push and delete tags on the remote;",
        "produce release notes with `A..B`, `shortlog`, and a tarball with `git archive`;",
    ],
    recovery='''
- Tagged the wrong commit? Locally: `git tag -d v1.0.0`, retag with `git tag -a v1.0.0 -m "…" <right-commit>`. If it was pushed: `git push origin --delete v1.0.0` first. (Moving a published tag confuses everyone who already fetched it — prefer a new tag like `v1.0.1`.)
- `git describe` says `fatal: No names found`? There are no *annotated* tags yet (add `--tags` to include lightweight ones).
- Remember this chapter: Chapter 13 uses `v1.0.0` as the "last known good" version.
''',
))

# ───────────────────────────── 13 ─────────────────────────────
CHAPTERS.append(dict(
    n=13, slug="blame-and-bisect", title="Who Broke It? blame, grep, bisect",
    cast="🟣 Ada (investigates) · 🟢🟣 both (a busy week of commits)",
    learn="`git blame` · `git grep` · `git log -S` · `git bisect start/good/bad/run/reset` · `git revert` (again)",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "v1.0.0 (good)" tag: "v1.0.0"
  commit id: "Linus: Document the API"
  commit id: "Ada: Soften delete button"
  commit id: "Linus: Simplify toggle (BAD)" type: HIGHLIGHT
  commit id: "Ada: Mute empty state"
  commit id: "Linus: Log ready"
  commit id: "Ada: Comment helpers"
  commit id: "Linus: Note Go version"
  commit id: "Ada: Revert Simplify toggle" type: REVERSE
''',
    story='''
A week passes (we fast-forward it with one script: seven commits, alternating Ada and Linus). Then a tester reports: *"Ticking a task works, but un-ticking it does nothing."* The bug **wasn't there in v1.0.0**. Somewhere in seven commits, one broke it.
Ada could read all seven diffs. Instead she asks git to **binary-search** history: git checks out the middle commit, she (or a script) says good/bad, and in two or three steps the culprit is found. Then she undoes it with a revert.
''',
    concept='''
- `git blame <file>` — for every line, who last changed it and in which commit.
- `git grep <text>` — search tracked files (fast, ignores `node_modules`).
- `git log -S"text"` — the **pickaxe**: commits that *added or removed* that exact text.
- `git bisect` — binary search for the commit that introduced a bug. With *N* commits it needs only about log₂N steps.

```text
 good ──●──●──●──●──●──●──●── bad        bisect tests the middle, discards half, repeats
```

`git bisect run <script>` automates it: the script must exit **0 for good**, **non-zero for bad**. Our script is `backend/check_toggle.sh` (it fails if the toggle logic stops flipping `done`).
''',
    steps=[
        S("ada", "A week of teamwork passes", '''
cd "$STORY/ada"
git switch main
git pull
bash "$ROOT/story/busy-week.sh"
git lg -n 9
''', text="The helper script (`story/busy-week.sh`, readable!) makes seven commits as alternating authors. Ada's own repo now has `v1.0.0` plus seven newer commits."),
        S("ada", "Reproduce the bug with the smoke test", '''
cd "$STORY/ada"
./backend/check_toggle.sh; echo "exit code: $?"
''', text="Exit code **1** = broken."),
        S("ada", "Three ways to look: grep, blame, pickaxe", '''
cd "$STORY/ada"
git grep -n "SET done" -- backend
git blame --date=short -L '/SET done/,+1' backend/handlers.go
git log -S"NOT done" --oneline -- backend/handlers.go
''', text="`blame` already points at a suspect — but blame only shows the *last* change to a line, which isn't always the culprit (e.g. a later reformat hides it). The pickaxe shows both ends of the story: the commit that removed `NOT done` and the original that introduced it. When the cause isn't this obvious, you bisect.", code_by="linus"),
        S("ada", "Let git find the culprit automatically", '''
cd "$STORY/ada"
git bisect start
git bisect bad
git bisect good v1.0.0
git bisect run ./backend/check_toggle.sh
git bisect log
git bisect reset
''', text="We tell git: HEAD is **bad**, `v1.0.0` is **good**, and the script decides for each commit it checks out. Seven commits → only two test runs. `git bisect reset` returns you to `main` — **never forget it**, bisect leaves you on a detached HEAD."),
        S("ada", "Revert the culprit and ship", '''
cd "$STORY/ada"
git revert --no-edit $(git log -1 --grep='Simplify toggle' --format=%H)
./backend/check_toggle.sh && echo "toggle OK"
git push
git lg -n 10
''', text="`$(git log -1 --grep=… --format=%H)` fetches the culprit's hash so the block is copy-pasteable. Revert (Chapter 10) because the commit is shared history.", code_by="linus", commit=True),
    ],
    checkpoint=[
        "find who/what changed a line with `blame`, `grep`, and `log -S`;",
        "run a manual or automated `git bisect` with a good and a bad commit, and always `bisect reset` after;",
        "write a pass/fail script (exit 0/1) that `bisect run` can use;",
    ],
    recovery='''
- Stuck "in the middle of a bisect" (`git status` says so)? `git bisect reset`.
- Marked a commit good/bad by mistake? `git bisect log > log.txt`, edit the file, then `git bisect replay log.txt`.
- Commit can't be tested (doesn't build)? `git bisect skip`.
- `bisect run` printed a weird commit? Your script's exit code is the only thing git trusts — run it yourself on that commit.
''',
))

# ───────────────────────────── 14 ─────────────────────────────
CHAPTERS.append(dict(
    n=14, slug="worktree", title="Worktree: Two Branches, Two Folders",
    cast="🟣 Ada",
    learn="`git worktree add / list / remove` (plus a note on `git submodule`)",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "…" tag: "v1.0.0"
  branch "hotfix/1.0.1"
  checkout "hotfix/1.0.1"
  commit id: "Ada: Bump version to 1.0.1" tag: "v1.0.1"
  checkout main
  commit id: "…Revert Simplify toggle"
''',
    story='''
A customer is still on **v1.0.0** and needs a patch release *today*. Ada's main checkout has a half-finished experiment in `App.jsx`. She doesn't want to stash, switch, patch, switch back, unstash (Chapter 9) — and a second `git clone` would duplicate the whole history.
`git worktree` gives her a **second working folder attached to the same repository**, checked out at the old tag. She patches there, tags `v1.0.1`, deletes the folder, and her experiment never moved.
''',
    concept='''
A **worktree** is an extra working directory linked to one repository. All worktrees share the same history, branches and stash; each has its own checked-out branch and its own files.

| Command | Does |
|---|---|
| `git worktree add -b <new> <path> <start>` | new folder on a new branch starting at `<start>` |
| `git worktree list` | show all folders |
| `git worktree remove <path>` | delete the folder (git keeps the commits) |

Git forbids checking out the same branch in two worktrees — that protects you from edit collisions.

> **Submodules, in one paragraph:** `git submodule add <url> <path>` embeds *another repository* at a fixed commit inside yours (a library you don't own). Collaborators run `git clone --recurse-submodules` (or `git submodule update --init`). Worktrees = *one repo, many folders*; submodules = *many repos, one folder*. This project doesn't need submodules, so we only name them here.
''',
    steps=[
        S("ada", "Ada is mid-experiment; open a second folder", '''
cd "$STORY/ada"
echo "// half-finished idea" >> frontend/src/App.jsx
git status -s
git worktree add -b hotfix/1.0.1 ../ada-hotfix v1.0.0
git worktree list
''', text="Her experiment (` M App.jsx`) is untouched. The new folder `ada-hotfix` contains the project exactly as of `v1.0.0`."),
        S("ada", "Patch and release from the second folder", '''
cd "$STORY/ada-hotfix"
perl -pi -e 's/"version": "0.1.0"/"version": "1.0.1"/' frontend/package.json
git commit -am "Bump version to 1.0.1"
git tag -a v1.0.1 -m "Hotfix release 1.0.1"
git push origin hotfix/1.0.1 v1.0.1
git lg -3
''', text="Same repository, same identity, same remote. `git lg -3` shows the hotfix branch *beside* `v1.0.0`.", code_by="ada", commit=True),
        S("ada", "Remove the extra folder; the experiment is still there", '''
cd "$STORY/ada"
git status -s
git worktree remove ../ada-hotfix
git worktree list
git restore frontend/src/App.jsx
''', text="`worktree remove` deletes the folder but keeps the branch and tag. Ada then discards her experiment with `restore`, leaving a clean tree for the next chapter."),
    ],
    checkpoint=[
        "explain a worktree as \"another folder, same repository\" and when it beats stash or a second clone;",
        "add, list and remove worktrees;",
        "say in one sentence what a submodule is and how it differs;",
    ],
    recovery='''
- `fatal: 'hotfix/1.0.1' is already checked out at …` → that branch lives in another worktree; `git worktree list` shows where.
- Deleted the folder by hand instead of `worktree remove`? `git worktree prune` cleans the dangling record.
- Folder removed but you need the work? The branch (`hotfix/1.0.1`) and commits are untouched — `git worktree add ../again hotfix/1.0.1`.
''',
))

# ───────────────────────────── 15 ─────────────────────────────
CHAPTERS.append(dict(
    n=15, slug="config-and-aliases", title="Config, Aliases and a Safety Hook",
    cast="🟣 Ada",
    learn="`git config` (--global / --local / --list) · aliases · `rerere` · `.git/hooks/pre-commit` · `--no-verify`",
    graph_repo="ada",
    mermaid='''
gitGraph
  commit id: "Ch1-3: Ada builds the app"
  commit id: "Ch4-5: Linus joins, they share"
  commit id: "Ch6-8: PRs, rebase, cherry-pick"
  commit id: "Ch9-11: stash, undo, reflog"
  commit id: "Ch12: v1.0.0" tag: "v1.0.0"
  commit id: "Ch13: bisect + revert"
  commit id: "Ch15: config changes no history"
''',
    story='''
The project shipped. Ada looks back at what hurt: typing the same long commands, `git status` being too wordy, and — worst — Linus's `DEBUG` line that nearly leaked a token (Chapter 10). She makes git work *for* her: short aliases, safe defaults, and a **pre-commit hook** that refuses any commit containing the word `DEBUG`.
''',
    concept='''
Git reads settings from three layers, later ones win:

| Level | Flag | File | Scope |
|---|---|---|---|
| system | `--system` | `/etc/gitconfig` | every user |
| **global** | `--global` | `~/.gitconfig` | you, everywhere |
| **local** | (default) | `.git/config` | this repo only |

(In this tutorial "global" is a sandbox file, so your real settings are never touched.)

**Aliases** (`alias.<name>`) are shortcuts; the `git lg` you've used all story long is one. **Hooks** are scripts git runs at moments like `pre-commit`; they live in `.git/hooks/` and are **not** shared by `git push` (share them with `core.hooksPath`, or a tool like pre-commit/husky).
''',
    steps=[
        S("ada", "Where does `git lg` come from?", '''
cd "$STORY/ada"
git config --global --list
git config --get alias.lg
''', text="It was in the sandbox's global config from the start. That's all an alias is: a name and an expansion."),
        S("ada", "Add aliases", '''
cd "$STORY/ada"
git config --global alias.st "status -sb"
git config --global alias.sw switch
git config --global alias.last "log -1 --stat"
git config --global alias.unstage "restore --staged"
git st
git last
''', text="`git st` is `git status -sb` (short + branch line). `git last` shows the latest commit with a file summary."),
        S("ada", "Safer, quieter defaults", '''
cd "$STORY/ada"
git config --global fetch.prune true
git config --global rerere.enabled true
git config --global push.autoSetupRemote true
git config --global pull.rebase true
git config --global --list
''', text="`fetch.prune` forgets deleted remote branches automatically (Chapter 6); `rerere` remembers conflict resolutions (Chapter 4); `push.autoSetupRemote` saves the `-u` dance (Chapter 5); `pull.rebase true` makes `git pull` rebase instead of creating merge bubbles (Chapter 7). Last one is a team decision — agree on it before you set it."),
        S("ada", "A hook that blocks DEBUG lines", r'''
cd "$STORY/ada"
cat > .git/hooks/pre-commit <<'EOF'
#!/bin/sh
if git diff --cached | grep -q '^+.*DEBUG'; then
  echo "pre-commit: remove DEBUG lines before committing"
  exit 1
fi
EOF
chmod +x .git/hooks/pre-commit
echo '// DEBUG hello' >> backend/main.go
git commit -am "try a debug line"       # (fails on purpose)
git restore backend/main.go
git status -s
''', text="The hook scans the staged diff; any added line containing `DEBUG` aborts the commit. In a real emergency `git commit --no-verify` skips hooks — use sparingly."),
        S("ada", "Victory lap", '''
cd "$STORY/ada"
git shortlog -sn --all
git lg --all -n 12
''', text="Two authors, one project. Welcome to git."),
    ],
    checkpoint=[
        "read and write config at the right level (`--global` vs local) and list it with `git config --list`;",
        "create aliases for your most-typed commands;",
        "install a `pre-commit` hook and know how to bypass (and share) it;",
    ],
    recovery='''
- Alias misbehaving? `git config --global --unset alias.<name>`.
- Hook not running? It must be executable (`chmod +x`), named exactly `pre-commit`, and live in `.git/hooks/` (or wherever `core.hooksPath` points).
- Set `pull.rebase true` and now regret it? `git config --global pull.rebase false`.
- Not sure *which* file a setting came from? `git config --list --show-origin`.
''',
))
