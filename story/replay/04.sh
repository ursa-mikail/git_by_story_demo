#!/usr/bin/env bash
# Chapter 4: The Conflict  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Linus: Linus fixes his IPv6 problem
cd "$STORY/linus"
perl -pi -e 's|http://localhost:8080|http://127.0.0.1:8080|' frontend/src/api.js
git diff
git commit -am "Use 127.0.0.1: localhost resolves to IPv6 on my machine"

# --- step 2: Linus: Bring in Ada's work — and collide
cd "$STORY/linus"
git fetch origin
git lg --all
git merge origin/main       # (fails on purpose)
git status
git diff --name-only --diff-filter=U
cat frontend/src/api.js

# --- step 3: Linus: Panic button: abort, then try again
cd "$STORY/linus"
git merge --abort
git status
git merge origin/main       # (fails on purpose)

# --- step 4: Linus: Resolve: keep both ideas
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

# --- step 5: Linus: Make git remember (rerere)
cd "$STORY/linus"
git config rerere.enabled true
git config --get rerere.enabled

