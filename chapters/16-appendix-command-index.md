# Appendix: Command Index and Extras

> 🧭 [⬅ Chapter 15](15-config-and-aliases.md) · [📚 Index](../README.md) · [▶ Searchable command list in the story](../story.html#s0) (tab *All commands*)

## A. Every command taught in the story

| Chapter | Commands |
|---|---|
| [1](01-first-commit.md) | init, status, add, commit, log, diff, show(-ish), clone |
| [2](02-ignore-and-stage.md) | .gitignore, check-ignore, add -p, diff --staged, commit -a |
| [3](03-branches-and-merges.md) | branch, switch, checkout, merge (ff & 3-way), branch -d, detached HEAD |
| [4](04-the-conflict.md) | fetch (preview), merge conflicts, merge --abort, rerere, diff --diff-filter |
| [5](05-remotes.md) | remote add/rename/-v/show, push -u, fetch, pull, branch -vv/-a, rejected push |
| [6](06-pull-requests.md) | PR flow: log main..x, diff main...x, merge --no-ff, merge --squash, push --delete, fetch --prune, branch -D |
| [7](07-rebase.md) | rebase, rebase -i (pick/reword/squash/fixup/drop), push --force-with-lease, rebase --abort/--continue |
| [8](08-cherry-pick.md) | cherry-pick (-x, -n, ranges, --abort), cherry -v, log --format=fuller |
| [9](09-stash.md) | stash push -u / list / show / pop / apply / drop |
| [10](10-undo.md) | restore, restore --staged, reset --soft/--mixed/--hard, revert |
| [11](11-reflog.md) | reflog, log -g, branch <name> <hash>, reset --hard HEAD@{n} |
| [12](12-tags-and-release.md) | tag, tag -a, tag -d, describe, show <tag>, push --tags, shortlog, archive |
| [13](13-blame-and-bisect.md) | blame, grep, log -S, bisect start/good/bad/run/log/reset |
| [14](14-worktree.md) | worktree add/list/remove (+ submodule explained) |
| [15](15-config-and-aliases.md) | config --global/--list, aliases, rerere, hooks, --no-verify |

## B. Extra commands (reference — *not* executed in the story)

These didn't have a natural story moment, so they're listed here with a one-line example each. Try them in `$STORY/ada`.

| Need | Command |
|---|---|
| Delete / rename a tracked file | `git rm old.txt` · `git mv old.txt new.txt` |
| Stop tracking but keep the file | `git rm --cached .env` |
| Preview / delete untracked files | `git clean -n` · `git clean -fd` ⚠️ |
| List tracked files / inspect a tree | `git ls-files` · `git ls-tree -r HEAD` |
| Print any object | `git cat-file -p HEAD` · `git cat-file -t HEAD` |
| Resolve a name to a hash | `git rev-parse HEAD~2` · `git rev-parse --short main` |
| List commits (scripting) | `git rev-list --count main` |
| Fix the last commit | `git commit --amend` (message) · `git commit --amend --no-edit` (add staged files) |
| Compare two rebased versions | `git range-diff main old-tip new-tip` |
| Email-style patches | `git format-patch -3` → `git am *.patch` / `git apply x.patch` |
| Attach notes to commits | `git notes add -m "reviewed" HEAD` |
| Show a file at a commit | `git show HEAD~2:README.md` |
| Compare branches/commits | `git diff main..feature` · `git diff --stat HEAD~3` · `git difftool` |
| Search the log | `git log --author=Ada` · `git log --since=2.weeks` · `git log --follow -- file` · `git log -p -- file` |
| Show where branches differ | `git merge-base main feature` · `git show-branch` |
| Check repo health | `git fsck` · `git count-objects -vH` |
| Clean up / compress | `git gc` · `git prune` · `git maintenance start` |
| Pack a repo into one file | `git bundle create repo.bundle --all` |
| Partial checkout of big repos | `git sparse-checkout set backend` · `git clone --depth 1 <url>` |
| Submodules | `git submodule add <url> libs/x` · `git submodule update --init --recursive` |
| Subtree (alternative to submodules) | `git subtree add --prefix=libs/x <url> main` |
| Share hooks | `git config core.hooksPath .githooks` |
| Per-file attributes | `.gitattributes` (line endings, `*.png binary`) |
| Get help | `git help <command>` · `git <command> -h` |

## C. If something ever goes wrong — the decision tree

```mermaid
flowchart TD
  A["Something went wrong"] --> B{"Committed it?"}
  B -- "No: just edited files" --> C["git restore &lt;file&gt;  (Ch 10)<br/>or git stash (Ch 9)"]
  B -- "Yes" --> D{"Pushed it?"}
  D -- "No (local only)" --> E{"Want the changes kept?"}
  E -- "Yes" --> F["git reset --soft/--mixed HEAD~1 (Ch 10)"]
  E -- "No" --> G["git reset --hard HEAD~1 (Ch 10)"]
  D -- "Yes (shared)" --> H["git revert &lt;commit&gt; (Ch 10)"]
  G --> I["Regret it?  git reflog (Ch 11)"]
  F --> I
  C --> J["Lost, mid-rebase/merge/cherry-pick?<br/>git rebase|merge|cherry-pick --abort"]
```
