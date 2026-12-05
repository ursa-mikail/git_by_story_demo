# Story Map: The Whole Story on One Page

> 🧭 [📚 Index](../README.md) · Simplified master graph of everything Ada 🟣 and Linus 🟢 do. Commit labels start with the **author**. (Exact hashes are in each chapter's real `git log` output.)

```mermaid
gitGraph
  commit id: "🟣 Ada: README / backend / frontend (Ch1)"
  commit id: "🟣 Ada: .gitignore, title, footer (Ch2)"
  branch "feature/empty-state"
  checkout "feature/empty-state"
  commit id: "🟣 Ada: EmptyState + style (Ch3)"
  checkout main
  merge "feature/empty-state" id: "fast-forward (Ch3)"
  branch "feature/due-dates"
  checkout "feature/due-dates"
  commit id: "🟣 Ada: due-date formatter"
  checkout main
  commit id: "🟣 Ada: VITE_API_URL"
  merge "feature/due-dates" id: "🟣 Ada: 3-way merge (Ch3)"
  branch "linus/main"
  checkout "linus/main"
  commit id: "🟢 Linus: 127.0.0.1 (Ch4)"
  merge main id: "🟢 Linus: CONFLICT resolved (Ch4)"
  checkout main
  merge "linus/main" id: "push/pull sync (Ch5)"
  branch "feature/validation"
  checkout "feature/validation"
  commit id: "🟢 Linus: validation x3 (Ch6)"
  checkout main
  merge "feature/validation" id: "🟣 Ada: Merge PR #1 (Ch6)" tag: "v0.9.0"
  commit id: "🟢 Linus: UI polish squash (Ch6)"
  branch "feature/auth"
  checkout "feature/auth"
  commit id: "🟢 Linus: auth (rebase -i) (Ch7)"
  commit id: "🟢 Linus: DELETE 404 fix (wrong branch!)"
  checkout main
  commit id: "🟣 Ada: ampersand footer"
  cherry-pick id: "🟢 Linus: DELETE 404 fix (wrong branch!)"
  merge "feature/auth" id: "🟣 Ada: Merge PR #3 (Ch8)"
  branch "feature/filter"
  checkout "feature/filter"
  commit id: "🟣 Ada: filter (stash, reset, reflog Ch9-11)"
  checkout main
  commit id: "🟢 Linus: DEBUG line"
  commit id: "🟣 Ada: Revert DEBUG (Ch10)" type: REVERSE
  merge "feature/filter" id: "🟣 Ada: Merge filter (Ch11)" tag: "v1.0.0"
  commit id: "🟢🟣 busy week (Ch13)"
  commit id: "🟢 Linus: Simplify toggle (BUG)" type: HIGHLIGHT
  commit id: "🟣 Ada: Revert via bisect (Ch13)" type: REVERSE
```

## Who did what

| Chapter | 🟣 Ada | 🟢 Linus | Git idea |
|---|---|---|---|
| 1 | `init`, commits | `clone` | the three areas |
| 2 | `.gitignore`, `add -p` | – | staging |
| 3 | branches, merges | – | ff vs 3-way |
| 4 | (her line collides) | resolves the conflict | conflicts |
| 5 | publishes, push rejected | re-points remote, pushes first | remotes |
| 6 | reviews PR #1, opens PR #2 | opens PR #1, squash-merges #2 | PR flow |
| 7 | moves `main` | rebases & cleans `feature/auth` | rebase |
| 8 | cherry-picks the hotfix | commits it on the wrong branch | cherry-pick |
| 9 | stashes WIP | – | stash |
| 10 | restore/reset, reverts DEBUG | pushes DEBUG | undo |
| 11 | rescues the experiment | – | reflog |
| 12 | fetches tags | tags 1.0.0 | releases |
| 13 | bisects & reverts | (wrote the bug) | blame/bisect |
| 14 | hotfix worktree | – | worktree |
| 15 | aliases, hook | – | config |

## Where each cast member's code lives

```mermaid
flowchart LR
  subgraph Ada["🟣 Ada (frontend)"]
    A1["frontend/src/App.jsx"]
    A2["frontend/src/api.js"]
    A3["frontend/src/style.css"]
    A4["frontend/src/Filter.jsx · EmptyState.jsx · dates.js"]
  end
  subgraph Linus["🟢 Linus (backend)"]
    L1["backend/main.go"]
    L2["backend/handlers.go"]
    L3["backend/auth.go"]
    L4["backend/check_toggle.sh"]
  end
  A2 -. "the Ch4 conflict:<br/>Linus edited Ada's file" .- L1
```
