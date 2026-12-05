#!/usr/bin/env bash
# Chapter 5: Sharing: Remote, Push, Pull  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada & Linus: Create the shared 'GitHub'
cd "$STORY"
git init --bare github.git

# --- step 2: Ada: Ada publishes
cd "$STORY/ada"
git remote add origin ../github.git
git remote -v
git push -u origin main
git branch -vv

# --- step 3: Linus: Linus re-points his clone
cd "$STORY/linus"
git remote -v
git remote rename origin ada
git remote add origin ../github.git
git fetch origin
git branch -u origin/main
git status
git push

# --- step 4: Ada: Ada catches up
cd "$STORY/ada"
git fetch
git status
git pull
git lg --all

# --- step 5: Linus: Linus pushes first…
cd "$STORY/linus"
perl -pi -e 's|backend listening on :8080|task-tracker backend listening on :8080|' backend/main.go
git commit -am "Log a friendlier startup line"
git push

# --- step 6: Ada: …and Ada's push is rejected
cd "$STORY/ada"
cat >> frontend/src/style.css <<'EOF'
footer { margin-top: 24px; color: #8b87a3; font-size: 13px; }
EOF
git commit -am "Style the footer"
git push       # (fails on purpose)

# --- step 7: Ada: Integrate, then push
cd "$STORY/ada"
git pull --no-edit
git push
git lg --all

# --- step 8: Linus: Linus syncs; inspect the remote
cd "$STORY/linus"
git pull
git remote show origin
git branch -a

