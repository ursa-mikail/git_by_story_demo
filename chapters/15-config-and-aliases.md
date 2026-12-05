# Chapter 15: Config, Aliases and a Safety Hook

> 🧭 **You are here:** Chapter 15 of 15 · [⬅ Chapter 14](14-worktree.md) · [Appendix ➡](16-appendix-command-index.md) · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  
> 🎬 **Cast in this chapter:** 🟣 Ada  
> 🧰 **Commands you'll learn:** `git config` (--global / --local / --list) · aliases · `rerere` · `.git/hooks/pre-commit` · `--no-verify`  
> 🔁 **Start from the right place:** `bash story/replay.sh 14` then `source story/start.sh`

> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s94) — speech bubbles, owner-colored code, and a live commit graph you can click.

## 🗺 Where this chapter takes the history

```mermaid
gitGraph
  commit id: "Ch1-3: Ada builds the app"
  commit id: "Ch4-5: Linus joins, they share"
  commit id: "Ch6-8: PRs, rebase, cherry-pick"
  commit id: "Ch9-11: stash, undo, reflog"
  commit id: "Ch12: v1.0.0" tag: "v1.0.0"
  commit id: "Ch13: bisect + revert"
  commit id: "Ch15: config changes no history"
```

## 📖 Story beat

The project shipped. Ada looks back at what hurt: typing the same long commands, `git status` being too wordy, and — worst — Linus's `DEBUG` line that nearly leaked a token (Chapter 10). She makes git work *for* her: short aliases, safe defaults, and a **pre-commit hook** that refuses any commit containing the word `DEBUG`.

## 💡 Concept

Git reads settings from three layers, later ones win:

| Level | Flag | File | Scope |
|---|---|---|---|
| system | `--system` | `/etc/gitconfig` | every user |
| **global** | `--global` | `~/.gitconfig` | you, everywhere |
| **local** | (default) | `.git/config` | this repo only |

(In this tutorial "global" is a sandbox file, so your real settings are never touched.)

**Aliases** (`alias.<name>`) are shortcuts; the `git lg` you've used all story long is one. **Hooks** are scripts git runs at moments like `pre-commit`; they live in `.git/hooks/` and are **not** shared by `git push` (share them with `core.hooksPath`, or a tool like pre-commit/husky).

## 🛠 Hands-on

> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.

### Step 1 — 🟣 Ada: Where does `git lg` come from?

[▶ watch this step animated](../story.html#s95)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

It was in the sandbox's global config from the start. That's all an alias is: a name and an expansion.

**Commands**

```bash
cd "$STORY/ada"
git config --global --list
git config --get alias.lg
```

**Expected output**

```text
$ git config --global --list
init.defaultbranch=main
pull.rebase=false
alias.lg=log --graph --format='%h %<(6,trunc)%an %s%d'

$ git config --get alias.lg
log --graph --format='%h %<(6,trunc)%an %s%d'
```

### Step 2 — 🟣 Ada: Add aliases

[▶ watch this step animated](../story.html#s96)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`git st` is `git status -sb` (short + branch line). `git last` shows the latest commit with a file summary.

**Commands**

```bash
cd "$STORY/ada"
git config --global alias.st "status -sb"
git config --global alias.sw switch
git config --global alias.last "log -1 --stat"
git config --global alias.unstage "restore --staged"
git st
git last
```

**Expected output**

```text
$ git st
## main...origin/main

$ git last
commit d7015b1e3f3c053cdfea2ab116e81615d99baa20
Author: Ada <ada@example.com>
Date:   <date>

    Revert "Simplify toggle: set done directly"
    
    This reverts commit 044af3250f5cf92e8785e361bb38f794a3290bc4.

 backend/handlers.go | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

### Step 3 — 🟣 Ada: Safer, quieter defaults

[▶ watch this step animated](../story.html#s97)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

`fetch.prune` forgets deleted remote branches automatically (Chapter 6); `rerere` remembers conflict resolutions (Chapter 4); `push.autoSetupRemote` saves the `-u` dance (Chapter 5); `pull.rebase true` makes `git pull` rebase instead of creating merge bubbles (Chapter 7). Last one is a team decision — agree on it before you set it.

**Commands**

```bash
cd "$STORY/ada"
git config --global fetch.prune true
git config --global rerere.enabled true
git config --global push.autoSetupRemote true
git config --global pull.rebase true
git config --global --list
```

**Expected output**

```text
$ git config --global --list
init.defaultbranch=main
pull.rebase=true
alias.lg=log --graph --format='%h %<(6,trunc)%an %s%d'
alias.st=status -sb
alias.sw=switch
alias.last=log -1 --stat
alias.unstage=restore --staged
fetch.prune=true
rerere.enabled=true
push.autosetupremote=true
```

### Step 4 — 🟣 Ada: A hook that blocks DEBUG lines

[▶ watch this step animated](../story.html#s98)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

The hook scans the staged diff; any added line containing `DEBUG` aborts the commit. In a real emergency `git commit --no-verify` skips hooks — use sparingly.

**Commands**

```bash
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
```

**Expected output**

```text
$ git commit -am "try a debug line"
pre-commit: remove DEBUG lines before committing
```

### Step 5 — 🟣 Ada: Victory lap

[▶ watch this step animated](../story.html#s99)

> 🟣 **Ada's terminal** · working folder: `$STORY/ada`

Two authors, one project. Welcome to git.

**Commands**

```bash
cd "$STORY/ada"
git shortlog -sn --all
git lg --all -n 12
```

**Expected output**

```text
$ git shortlog -sn --all
    28	Ada
    16	Linus

$ git lg --all -n 12
* 78c7035 Ada    Bump version to 1.0.1 (tag: v1.0.1, origin/hotfix/1.0.1, hotfix/1.0.1)
| * d7015b1 Ada    Revert "Simplify toggle: set done directly" (HEAD -> main, origin/main)
| * e488cc2 Linus  Note the Go version
| * cee3e03 Ada    Comment the API helpers
| * 500da39 Linus  Log when the server is ready
| * 4a5926f Ada    Mute the empty-state colour
| * 044af32 Linus  Simplify toggle: set done directly
| * dfa3ce2 Ada    Soften the delete button
| * 03edaa0 Linus  Document the API in README
|/  
*   8857cf8 Ada    Merge feature/filter (tag: v1.0.0)
|\  
| * 8c355f2 Ada    Experiment: cache tasks in memory
| * ba53739 Ada    Style the filter bar
```

## 🔀 Commit graph: before → after

_Real output of `git lg --all` in Ada's repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._

**Before this chapter**

```text
* 78c7035 Ada    Bump version to 1.0.1 (tag: v1.0.1, origin/hotfix/1.0.1, hotfix/1.0.1)
| * d7015b1 Ada    Revert "Simplify toggle: set done directly" (HEAD -> main, origin/main)
| * e488cc2 Linus  Note the Go version
| * cee3e03 Ada    Comment the API helpers
| * 500da39 Linus  Log when the server is ready
| * 4a5926f Ada    Mute the empty-state colour
| * 044af32 Linus  Simplify toggle: set done directly
| * dfa3ce2 Ada    Soften the delete button
| * 03edaa0 Linus  Document the API in README
|/  
*   8857cf8 Ada    Merge feature/filter (tag: v1.0.0)
|\  
| * 8c355f2 Ada    Experiment: cache tasks in memory
| * ba53739 Ada    Style the filter bar
| * 29d004d Ada    Add filter state and Filter component
* | c3d50f5 Ada    Revert "DEBUG: print auth token"
* | d506fa4 Linus  DEBUG: print auth token
* | b14dec7 Ada    Mention Docker in the README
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
*   c20b77d Ada    Merge PR #1: validate task titles (tag: v0.9.0)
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
* 78c7035 Ada    Bump version to 1.0.1 (tag: v1.0.1, origin/hotfix/1.0.1, hotfix/1.0.1)
| * d7015b1 Ada    Revert "Simplify toggle: set done directly" (HEAD -> main, origin/main)
| * e488cc2 Linus  Note the Go version
| * cee3e03 Ada    Comment the API helpers
| * 500da39 Linus  Log when the server is ready
| * 4a5926f Ada    Mute the empty-state colour
| * 044af32 Linus  Simplify toggle: set done directly
| * dfa3ce2 Ada    Soften the delete button
| * 03edaa0 Linus  Document the API in README
|/  
*   8857cf8 Ada    Merge feature/filter (tag: v1.0.0)
|\  
| * 8c355f2 Ada    Experiment: cache tasks in memory
| * ba53739 Ada    Style the filter bar
| * 29d004d Ada    Add filter state and Filter component
* | c3d50f5 Ada    Revert "DEBUG: print auth token"
* | d506fa4 Linus  DEBUG: print auth token
* | b14dec7 Ada    Mention Docker in the README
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
*   c20b77d Ada    Merge PR #1: validate task titles (tag: v0.9.0)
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

- read and write config at the right level (`--global` vs local) and list it with `git config --list`;
- create aliases for your most-typed commands;
- install a `pre-commit` hook and know how to bypass (and share) it;

## 🛟 Recovery

- Alias misbehaving? `git config --global --unset alias.<name>`.
- Hook not running? It must be executable (`chmod +x`), named exactly `pre-commit`, and live in `.git/hooks/` (or wherever `core.hooksPath` points).
- Set `pull.rebase true` and now regret it? `git config --global pull.rebase false`.
- Not sure *which* file a setting came from? `git config --list --show-origin`.

**Nuclear option (always works):** `bash story/replay.sh 14` rewinds the whole sandbox to the start of this chapter; `bash story/replay.sh 15` jumps to the finished state. Then run `source story/start.sh` again.

---
[⬅ Chapter 14](14-worktree.md) · [Appendix ➡](16-appendix-command-index.md)
