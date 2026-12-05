#!/usr/bin/env bash
# Chapter 3: Branches: Fast-Forward and Three-Way  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: Branch off and commit twice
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

# --- step 2: Ada: Merge #1: fast-forward
cd "$STORY/ada"
git checkout main               # same as: git switch main
git merge feature/empty-state
git lg --all
git branch -d feature/empty-state

# --- step 3: Ada: Diverge: a branch and a change on main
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

# --- step 4: Ada: Merge #2: three-way
cd "$STORY/ada"
git merge feature/due-dates -m "Merge feature/due-dates"
git lg --all
git branch -d feature/due-dates

# --- step 5: Ada: Peek at the past: detached HEAD
cd "$STORY/ada"
git switch --detach HEAD~3
git status
git switch main

