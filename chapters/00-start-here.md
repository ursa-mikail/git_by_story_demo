# Start Here: Setup and How to Read This Course

> 🎬 **Prefer a guided, visual version?** [▶ Open the interactive story](../story.html#s0). It covers every chapter below with speech bubbles, owner-colored code and a live, clickable commit graph. This page and the chapters are the written documentation of the same story.

> 🧭 **You are here:** Start · [Chapter 1 ➡](01-first-commit.md) · [📚 Index](../README.md)

You will learn git by watching — and **doing** — what two developers do while building one app:

| | Who | Job | Color in this guide |
|---|---|---|---|
| 🟣 | **Ada** | frontend (React) | purple |
| 🟢 | **Linus** | backend (Go + Postgres) | green |

## 1. What you need (5 minutes)

- **git ≥ 2.34** (`git --version`), a terminal (macOS/Linux, or **Git Bash / WSL** on Windows), `perl` and `tar` (preinstalled on macOS/Linux/Git Bash).
- *Only to run the demo app:* Docker Desktop (or Docker Engine + Compose v2).

## 2. Open the sandbox (do this in **every** new terminal)

```bash
cd git-story            # the folder you unzipped
source story/start.sh   # defines $ROOT and $STORY, isolates git config
```

This creates `sandbox/` inside the project. **Everything the story does happens there** — your real repositories and your real `~/.gitconfig` are never touched (git is pointed at a sandbox-only config file).

```text
sandbox/
├── ada/         🟣 Ada's laptop  (a normal repository)
├── linus/       🟢 Linus's laptop (a clone, created in Chapter 1)
└── github.git/  ☁️ the shared server (created in Chapter 5)
```

## 3. How every chapter is built (so you're never lost)

```text
🧭 header bar     where you are, previous / next links, how to resume
🗺 history map    a Mermaid graph of where the chapter takes the commits
📖 Story beat     why the characters need the command
💡 Concept        the idea in plain English
🛠 Hands-on       numbered steps: WHO is typing → Commands → Expected output
                  (the 🟣/🟢 banner above every diff says WHOSE code you're looking at)
🔀 Before/after   real `git log --graph` output at the start and end
✅ Checkpoint     3 things you can now do
🛟 Recovery       what to do if you broke something
```

**Reading a diff:** lines starting with `+` (green on GitHub) were *added*, `-` (red) were *removed*. The banner above each diff names the author. After many commits you'll also see a block titled *"Authored by Ada/Linus — commit …"* = exactly what was submitted in that commit.

## 4. The golden safety net

Every chapter's commands are real and were executed to produce this guide. If you get lost or break something:

```bash
bash story/replay.sh 5     # rebuild the sandbox exactly as it is at the END of chapter 5
bash story/replay.sh 0     # wipe everything (start of chapter 1)
source story/start.sh      # then re-enter the sandbox in this terminal
```

To restart chapter **N**, replay **N‑1**. Hashes (`a1b2c3d`) and dates will differ from the guide — that's normal; compare the *shape*.

## 5. Three words to know before Chapter 1

- **Commit** — a saved snapshot with a message and an author.
- **Branch** — a movable label pointing at a commit.
- **Remote** — another copy of the repository (like GitHub).

```mermaid
flowchart LR
  W["Working tree<br/>(files you edit)"] -- "git add" --> I["Index / staging<br/>(next commit)"]
  I -- "git commit" --> R["Local repository<br/>(history)"]
  R -- "git push" --> O["Remote<br/>(GitHub)"]
  O -- "git fetch" --> R
  R -- "git switch / checkout / restore" --> W
  O -- "git pull = fetch + merge" --> W
```

Ready? ➡ [Chapter 1: The First Commit](01-first-commit.md)
