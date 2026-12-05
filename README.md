# 🌿 git-story: learn git by watching two programmers

## ▶ START HERE: open `story.html` in your browser (double-click it)

That's the whole course. It is an **interactive scripted story**: click **Next** and watch **Ada 🟣** (frontend) and **Linus 🟢** (backend) use git.
At every step you get, on one screen:

| You see | Where |
|---|---|
| A speech bubble: what the character is thinking, and why they need this command | top left |
| The exact command in a terminal that is **purple for Ada, green for Linus**, plus git's real output | left, below |
| The **code that changed, tinted in its owner's color** (and "Linus submitted commit abc123" cards showing exactly what each commit contains) | left, below the terminal |
| A **live commit graph** (Ada's laptop / Linus's laptop / GitHub): new commits pulse, branches appear and disappear, rewritten history turns dashed, stash entries show as 📦 pills. Under it, **every command of the step is listed with what it did to the diagram**; click one to see only its effect | right, always visible |

Top tabs: **Story** · **Branching diagrams** (before → after of branch, fast-forward, 3-way merge, rebase, cherry-pick, squash, revert, reset, delete, tag, fetch vs pull) · **All commands** (searchable; every command links to the step where it is used).
Keys: ← → to move. Chapter buttons (1–15) jump anywhere. ▶ auto-plays.

---

## Want to type the commands yourself? (optional)

Every command in the story is real. To follow along in a terminal:
```bash
cd git-story
source story/start.sh      # safe sandbox: never touches your real git config or repos
bash story/replay.sh 5     # jump the sandbox to the END of chapter 5 (0 = fresh start)
```
Written versions of each chapter (same content as text) are in [`chapters/`](chapters/00-start-here.md); a [branching cheat-sheet](diagrams/branching-cheatsheet.md) and [story map](diagrams/story-map.md) are in `diagrams/`.

---

## 🚀 Quick start (3 steps)

| # | Do this | Why |
|---|---|---|
| **1** | `cd git-story` then `source story/start.sh` | opens the safe **sandbox** (your real git config and repos are never touched) |
| **2** | Open [**Start Here**](chapters/00-start-here.md) (5-minute setup + how to read the chapters) | so you're never lost |
| **3** | Follow the chapters **in order**: [Chapter 1 ➡](chapters/01-first-commit.md) · [▶ watch](story.html#s1) | each one ends with a working repo state |

Want the running app too? `./up` — see [Demo app](#-the-demo-app-react--go--postgres) below.

> Requirements: git ≥ 2.34 · a terminal (macOS/Linux, or Git Bash/WSL on Windows) · `perl`, `tar` · Docker *(only for the demo app)*.

---

## 🗺 The journey at a glance

```mermaid
flowchart LR
  subgraph Basics
    C1["1 First commit"] --> C2["2 Ignore & stage"] --> C3["3 Branches & merges"]
  end
  subgraph Teamwork
    C4["4 Conflict"] --> C5["5 Remotes"] --> C6["6 Pull requests"]
  end
  subgraph "Rewriting & fixing"
    C7["7 Rebase"] --> C8["8 Cherry-pick"] --> C9["9 Stash"] --> C10["10 Undo"] --> C11["11 Reflog"]
  end
  subgraph "Shipping & debugging"
    C12["12 Tags & release"] --> C13["13 Blame & bisect"] --> C14["14 Worktree"] --> C15["15 Config & hooks"]
  end
  C3 --> C4
  C6 --> C7
  C11 --> C12
```

Also: 🗺 [**Branching / merging / rebasing / deleting cheat-sheet**](diagrams/branching-cheatsheet.md) (before→after diagrams for every operation) · 🎬 [**Story map**](diagrams/story-map.md) (the whole story on one page) · 📚 [**Command index + extras**](chapters/16-appendix-command-index.md)

---

## 📖 Table of contents: the story IS the documentation

Every chapter exists in two forms that always match (both are generated from the same real git runs):
**📄 written** (the link on the chapter title) and **▶ watch** (the same chapter inside `story.html`, with speech bubbles, owner-colored code and a clickable commit graph).
Inside each written chapter, every step has a *"▶ watch this step animated"* link; inside the story, every screen links back to its written chapter. In the story, **click any commit in the graph** (or a 📦 stash) to see **the exact command line that created it**, who typed it, and which later commands copied it to the other repos (`clone`, `push`, `fetch`, `pull`) or left it behind (`reset`, `rebase`), plus its exact code change, author and committer. Click a **command** under the graph and its nodes pulse on the diagram.


Legend: 🟣 Ada · 🟢 Linus. Every chapter has: story beat → concept → commands + real output → before/after commit graph → checkpoint → recovery.

| # | Chapter | The story moment | You'll learn |
|---|---|---|---|
| 0 | [**Start Here**](chapters/00-start-here.md) · [▶ welcome](story.html#s0) | setup & how to read | the sandbox, the legend, the safety net |
| 1 | [The First Commit](chapters/01-first-commit.md) | 🟣 starts the project, 🟢 clones it | `init` `status` `add` `commit` `log` `diff` `clone` |
| 2 | [Ignore the Noise, Stage with Care](chapters/02-ignore-and-stage.md) · [▶ watch](story.html#s9) | a `.env` password nearly gets committed | `.gitignore` `check-ignore` `add -p` `diff --staged` |
| 3 | [Branches: Fast-Forward and Three-Way](chapters/03-branches-and-merges.md) · [▶ watch](story.html#s15) | two ideas, two branches | `branch` `switch` `checkout` `merge` `branch -d` detached HEAD |
| 4 | [The Conflict](chapters/04-the-conflict.md) · [▶ watch](story.html#s21) | 🟢 edits 🟣's line | conflict markers, `merge --abort`, `rerere` |
| 5 | [Sharing: Remote, Push, Pull](chapters/05-remotes.md) · [▶ watch](story.html#s27) | the shared "GitHub"; a rejected push | `remote` `push -u` `fetch` `pull` `branch -vv` |
| 6 | [Pull Requests](chapters/06-pull-requests.md) · [▶ watch](story.html#s36) | review, merge commit vs squash | `diff main...x` `merge --no-ff` `merge --squash` `push --delete` |
| 7 | [Rebase](chapters/07-rebase.md) · [▶ watch](story.html#s44) | 🟢 cleans a messy branch (and a leaked DEBUG) | `rebase` `rebase -i` (pick/reword/squash/fixup/drop) `--force-with-lease` |
| 8 | [Cherry-Pick](chapters/08-cherry-pick.md) · [▶ watch](story.html#s51) | 🟢's hotfix is on the wrong branch; 🟣 needs it now | `cherry-pick` `-x` `cherry -v` `--abort` |
| 9 | [Stash](chapters/09-stash.md) · [▶ watch](story.html#s58) | 🟣 interrupted mid-feature | `stash push -u` `list` `show` `pop` `apply` `drop` |
| 10 | [Undo](chapters/10-undo.md) · [▶ watch](story.html#s64) | four small mistakes + a pushed DEBUG line | `restore` `reset --soft/--mixed/--hard` `revert` |
| 11 | [Reflog](chapters/11-reflog.md) · [▶ watch](story.html#s72) | the "deleted" experiment comes back | `reflog` `log -g` `reset --hard HEAD@{1}` |
| 12 | [Tags and the 1.0 Release](chapters/12-tags-and-release.md) · [▶ watch](story.html#s78) | 🟢 ships v1.0.0 | `tag` `tag -a` `describe` `push --tags` `shortlog` `archive` |
| 13 | [Who Broke It?](chapters/13-blame-and-bisect.md) · [▶ watch](story.html#s84) | un-ticking tasks stopped working | `blame` `grep` `log -S` `bisect run` |
| 14 | [Worktree](chapters/14-worktree.md) · [▶ watch](story.html#s90) | patch 1.0.1 while WIP is open | `worktree add/list/remove` (+ submodule note) |
| 15 | [Config, Aliases and a Hook](chapters/15-config-and-aliases.md) · [▶ watch](story.html#s94) | never leak DEBUG again | `config` aliases `rerere` `pre-commit` |
| A | [Appendix: command index & extras](chapters/16-appendix-command-index.md) | reference + "what do I do now?" tree | ~40 extra commands |

---

## 🧭 How you'll never get lost

- **Header bar in every chapter:** where you are, previous/next links, and the exact replay command to resume.
- **Who's typing?** Every step is labelled 🟣 *Ada's terminal* or 🟢 *Linus's terminal*, with the folder to `cd` into. Every diff has a banner telling you **whose code** it is, and each commit shows an *"Authored by …"* block with the exact lines submitted.
- **Real output:** hashes and dates will differ from yours; the *shape* matches.
- **Safety net:** `bash story/replay.sh N` rebuilds the sandbox at the end of chapter N (`0` = fresh start). Then `source story/start.sh`.
- **Every destructive chapter is followed by recovery** (rebase → Ch 8, stash drop → Ch 10, reset --hard → Ch 11).

---

## 🐳 The demo app (React + Go + Postgres)

The chapters use the app's real source files (`app/`), so the git history you create contains real code. You can also **run** it — and you never need to type `docker`:

| Type | What happens |
|---|---|
| `./up`  *(or `make up`)* | builds & starts everything, waits until all 4 healthchecks pass, prints the URLs |
| `./down`  *(or `make down`)* | stops it (data kept) |
| `./clean`  *(or `make clean`)* | stops it **and** deletes containers, DB volume, images |

When it's up (full details in [`ports.md`](ports.md)):

| What | Address |
|---|---|
| 👉 **The tutorial (start here)**: the interactive story | **http://localhost:5173** |
| 🧩 The demo app (task list Ada and Linus build) | http://localhost:5173/app |
| ⚙️ Backend (Go API) | http://localhost:8080 (try `/tasks`, `/health`) |
| 🗄 Postgres | `localhost:5432` (user/password/db: `tasks`) |
| 🔍 Adminer | http://localhost:8081 — *a web page for looking inside the database; log in with System `PostgreSQL`, Server `postgres`, user/password/db `tasks`* |

---

## 📁 What's in the box

```text
git-story/
├── README.md                ← you are here
├── ports.md                 ← every localhost:port + what Adminer is
├── up  down  clean          ← one-word Docker commands  (also: make up / down / clean)
├── docker-compose.yml       ← 4 services, all with healthchecks
├── app/                     ← the demo app (frontend/ React+Vite, backend/ Go+Postgres)
├── chapters/                ← 00 start-here, 01–15 the story, 16 appendix
├── diagrams/                ← branching cheat-sheet + whole-story map
├── story/                   ← start.sh (sandbox), replay.sh (rewind), helpers
└── tools/                   ← generator + verifier (runs every command for real)
```

## ⚙️ What the Go backend does (and what it does not)

`app/backend/` (`main.go`, `handlers.go`) is **only the demo task-list API**, Linus's part of the app the two characters build. It connects to Postgres (retrying for up to 30 s), creates the `tasks` table, and serves `GET/POST /tasks`, `PATCH/DELETE /tasks/{id}` and `/health`, with open CORS so the React page can call it.
It has **nothing to do with the git graph**. The graph, the command log and the stash entries are produced by `tools/build.py` (Python running real `git`), embedded into `story.html`, and drawn in your browser. The frontend container just serves that static file.

## 🔧 For maintainers: how the guide stays truthful

`python3 tools/build.py` executes **every** chapter command in a fresh sandbox and regenerates the chapters from the captured output, then `python3 tools/verify.py` checks that every link resolves, every Mermaid block parses, and replaying all chapters reproduces the final history. If a command fails unexpectedly, the build stops.

**Per-command tracking.** `build.py` snapshots all three repositories after *every single command* (not once per step) and records, for each commit, the command that created it (`o`), the commands that copied it into other repos (`tr`) and the commands that orphaned it (`gn`); for each command, what it changed in the diagram (commits, branches, tags, HEAD, stash). The build fails if any commit has no recorded creating command.
