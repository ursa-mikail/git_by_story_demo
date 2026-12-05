#!/usr/bin/env bash
# Chapter 10: Undo: restore, reset, revert  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: restore: undo a file edit
cd "$STORY/ada"
echo "oops, a stray edit" >> frontend/src/style.css
git diff --stat
git restore frontend/src/style.css
git status -s

# --- step 2: Ada: restore --staged: undo a git add
cd "$STORY/ada"
echo "// also stray" >> frontend/src/api.js
git add frontend/src/api.js
git status -s
git restore --staged frontend/src/api.js
git status -s
git restore frontend/src/api.js

# --- step 3: Ada: reset --soft: redo the commit message
cd "$STORY/ada"
echo ".filters { display: flex; gap: 8px; }" >> frontend/src/style.css
git commit -am "stuff"
git reset --soft HEAD~1
git status -s
git commit -m "Style the filter bar"

# --- step 4: Ada: reset (mixed): wrong file in the commit
cd "$STORY/ada"
echo "TODO: remove before release" >> README.md
git add README.md
git commit -m "oops: wrong file"
git reset HEAD~1
git status -s
git restore README.md

# --- step 5: Ada: reset --hard: bin the experiment ⚠️
cd "$STORY/ada"
echo "export const CACHE_TTL = 30;" >> frontend/src/api.js
git commit -am "Experiment: cache tasks in memory"
git reset --hard HEAD~1
git lg

# --- step 6: Linus: Linus pushes a DEBUG line to main
cd "$STORY/linus"
git switch main
git pull
perl -pi -e 's|(log.Println\(".*listening on :8080"\))|$1\n\tlog.Println("DEBUG auth token:", os.Getenv("AUTH_TOKEN"))|' backend/main.go
git commit -am "DEBUG: print auth token"
git push

# --- step 7: Ada: Ada reverts it (shared history)
cd "$STORY/ada"
git fetch origin
git switch main
git pull
git revert --no-edit HEAD
git push
git switch feature/filter
git lg --all

