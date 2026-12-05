# Branching Cheat-Sheet: branch · merge · rebase · cherry-pick · reset · revert · delete

> 🧭 [📚 Index](../README.md) · Each diagram shows **before → after** for one command. Dots = commits, time flows left → right. Chapter links tell you where the command is taught.

## 1. Branch & switch — [Ch 3](../chapters/03-branches-and-merges.md)
`git switch -c feature` creates a label and moves you onto it.
```mermaid
gitGraph
  commit id: "A"
  commit id: "B"
  branch feature
  checkout feature
  commit id: "C (on feature)"
```

## 2. Fast-forward merge — [Ch 3](../chapters/03-branches-and-merges.md)
`main` never moved, so `git merge feature` just slides the `main` label forward. **No merge commit.**

**Before**
```mermaid
gitGraph
  commit id: "A"
  commit id: "B"
  branch feature
  checkout feature
  commit id: "C"
  commit id: "D"
```
**After** (`main` now points at D; history is one straight line)
```mermaid
gitGraph
  commit id: "A "
  commit id: "B "
  commit id: "C " tag: "feature"
  commit id: "D " tag: "main"
```

## 3. Three-way merge — [Ch 3](../chapters/03-branches-and-merges.md)
Both sides moved → git creates a **merge commit with two parents**.

**Before**
```mermaid
gitGraph
  commit id: "A"
  branch feature
  checkout feature
  commit id: "C"
  checkout main
  commit id: "B"
```
**After** `git merge feature`
```mermaid
gitGraph
  commit id: "A"
  branch feature
  checkout feature
  commit id: "C"
  checkout main
  commit id: "B"
  merge feature id: "M (merge commit)"
```

## 4. Merge conflict — [Ch 4](../chapters/04-the-conflict.md)
Same line changed on both sides → git pauses.
```mermaid
flowchart LR
  A["git merge origin/main"] --> B{"Same lines<br/>changed?"}
  B -- "No" --> C["auto-merged ✔"]
  B -- "Yes" --> D["CONFLICT<br/>markers in file"]
  D --> E["edit file → git add → git commit"]
  D --> F["git merge --abort<br/>(back to before)"]
```

## 5. Rebase — [Ch 7](../chapters/07-rebase.md)
Replays your commits on a new base: **new hashes (D′, E′)**, straight line.

**Before**
```mermaid
gitGraph
  commit id: "A"
  branch feature
  checkout feature
  commit id: "D"
  commit id: "E"
  checkout main
  commit id: "B"
  commit id: "C"
```
**After** `git switch feature && git rebase main`
```mermaid
gitGraph
  commit id: "A"
  commit id: "B"
  commit id: "C"
  branch feature
  checkout feature
  commit id: "D' (new hash)"
  commit id: "E' (new hash)"
```

## 6. Interactive rebase (`rebase -i`) — [Ch 7](../chapters/07-rebase.md)
```text
BEFORE (5 commits)                     AFTER (2 commits)
pick   Add auth skeleton        ──────▶ Add auth skeleton        (typo folded in)
fixup  oops typo                ──────▶ (merged into the line above)
drop   DEBUG print token        ──────▶ (deleted)
reword add middleware           ──────▶ Add bearer-token auth middleware
squash add middleware docs      ──────▶ (merged into the line above)
```

## 7. Cherry-pick — [Ch 8](../chapters/08-cherry-pick.md)
Copies **one commit's change** onto your branch as a new commit (F′).

**Before**
```mermaid
gitGraph
  commit id: "A"
  branch feature
  checkout feature
  commit id: "D"
  commit id: "F (the fix)"
  checkout main
  commit id: "B"
```
**After** `git switch main && git cherry-pick F`
```mermaid
gitGraph
  commit id: "A"
  branch feature
  checkout feature
  commit id: "D"
  commit id: "F"
  checkout main
  commit id: "B"
  cherry-pick id: "F"
```

## 8. Squash merge — [Ch 6](../chapters/06-pull-requests.md)
Three branch commits become **one** commit on `main`; the branch commits are not part of `main`'s history.

**Before**
```mermaid
gitGraph
  commit id: "A"
  branch feature
  checkout feature
  commit id: "wip"
  commit id: "fix"
  commit id: "polish"
```
**After** `git merge --squash feature && git commit`
```mermaid
gitGraph
  commit id: "A"
  commit id: "S (wip+fix+polish squashed)"
```

## 9. Reset — three depths — [Ch 10](../chapters/10-undo.md)
`git reset <depth> HEAD~1` moves the branch back one commit. The flag decides what else is erased:
```mermaid
flowchart LR
  subgraph "git reset --soft HEAD~1"
    s1["branch moves back"] --> s2["index: KEPT (staged)"] --> s3["files: KEPT"]
  end
  subgraph "git reset --mixed HEAD~1 (default)"
    m1["branch moves back"] --> m2["index: RESET"] --> m3["files: KEPT"]
  end
  subgraph "git reset --hard HEAD~1 ⚠️"
    h1["branch moves back"] --> h2["index: RESET"] --> h3["files: OVERWRITTEN"]
  end
```
```mermaid
gitGraph
  commit id: "A"
  commit id: "B"
  commit id: "C (undone by reset)" type: REVERSE
```
After `reset HEAD~1`, `main` points at **B**; commit C still exists for ~90 days → [Reflog, Ch 11](../chapters/11-reflog.md).

## 10. Revert — [Ch 10](../chapters/10-undo.md)
For *shared* history: add a commit that cancels an old one. Nothing is rewritten.
```mermaid
gitGraph
  commit id: "A"
  commit id: "B (bad, already pushed)"
  commit id: "C"
  commit id: "Revert B" type: REVERSE
```

## 11. Deleting branches — [Ch 3](../chapters/03-branches-and-merges.md), [Ch 6](../chapters/06-pull-requests.md)
A branch is only a **label**. Deleting it never deletes merged commits.
```text
git branch -d feature            delete local label (refuses if unmerged)
git branch -D feature            delete local label anyway (needed after a squash merge)
git push origin --delete feature delete the label on the server
git fetch --prune                forget remote labels others already deleted
git tag -d v1 / push --delete    same idea for tags (Ch 12)
```
```mermaid
gitGraph
  commit id: "A"
  branch feature
  checkout feature
  commit id: "C"
  checkout main
  merge feature id: "M"
  commit id: "after: label 'feature' deleted, C is still in history"
```

## 12. Stash — [Ch 9](../chapters/09-stash.md)
```mermaid
flowchart LR
  W["Uncommitted work<br/>(modified + untracked)"] -- "git stash push -u" --> S[("stash shelf")]
  S -- "git stash pop (moves)" --> W
  S -- "git stash apply (copies)" --> W
  S -- "git stash drop" --> X["gone"]
```

## 13. Tags — [Ch 12](../chapters/12-tags-and-release.md)
```mermaid
gitGraph
  commit id: "A"
  commit id: "B" tag: "v0.9.0"
  commit id: "C"
  commit id: "D" tag: "v1.0.0"
```

## 14. Worktree — [Ch 14](../chapters/14-worktree.md)
```mermaid
flowchart LR
  R[(".git — one shared history")]
  R --- A["folder ada/<br/>branch main"]
  R --- B["folder ada-hotfix/<br/>branch hotfix/1.0.1"]
```

## 15. Which command moves what? (the big picture)
```mermaid
flowchart LR
  WT["Working tree"] -- "add" --> IDX["Index"]
  IDX -- "commit" --> REPO["Local repo"]
  REPO -- "push" --> REM["Remote"]
  REM -- "fetch" --> RT["origin/main<br/>(remote-tracking)"]
  RT -- "merge / rebase" --> REPO
  REM -- "pull = fetch + merge/rebase" --> REPO
  REPO -- "switch / checkout" --> WT
  IDX -- "restore --staged" --> WT
  REPO -- "reset" --> IDX
  REPO -- "stash" --> ST[("stash")]
```
