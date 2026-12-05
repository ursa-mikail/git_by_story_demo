#!/usr/bin/env bash
# Chapter 1: The First Commit  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: Create the repository
mkdir -p "$STORY/ada"
cd "$STORY/ada"
git init
git config user.name "Ada"
git config user.email "ada@example.com"
git status

# --- step 2: Ada: Stage and commit the README
cd "$STORY/ada"
cat > README.md <<'EOF'
# Task Tracker
A tiny task list. Ada does the frontend, Linus does the backend.
EOF
git status
git add README.md
git status
git commit -m "Add README"

# --- step 3: Ada: Commit the backend
cd "$STORY/ada"
cp -R "$ROOT/app/backend" .
git status -s
git add backend
git commit -m "Add Go backend: list, create, toggle, delete tasks"

# --- step 4: Ada: Commit the frontend
cd "$STORY/ada"
cp -R "$ROOT/app/frontend" .
git add frontend
git commit -m "Add React frontend"

# --- step 5: Ada: Read the history
cd "$STORY/ada"
git log -2
git log --oneline
git lg

# --- step 6: Ada: Edit a file and look at the change
cd "$STORY/ada"
cat >> README.md <<'EOF'

## Run it
    make up
EOF
git diff
git commit -am "Document how to run the demo"

# --- step 7: Linus: Linus clones the project
cd "$STORY"
git clone ada linus
cd linus
git config user.name "Linus"
git config user.email "linus@example.com"
git lg
git remote -v

