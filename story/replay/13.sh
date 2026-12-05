#!/usr/bin/env bash
# Chapter 13: Who Broke It? blame, grep, bisect  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: A week of teamwork passes
cd "$STORY/ada"
git switch main
git pull
bash "$ROOT/story/busy-week.sh"
git lg -n 9

# --- step 2: Ada: Reproduce the bug with the smoke test
cd "$STORY/ada"
./backend/check_toggle.sh; echo "exit code: $?"

# --- step 3: Ada: Three ways to look: grep, blame, pickaxe
cd "$STORY/ada"
git grep -n "SET done" -- backend
git blame --date=short -L '/SET done/,+1' backend/handlers.go
git log -S"NOT done" --oneline -- backend/handlers.go

# --- step 4: Ada: Let git find the culprit automatically
cd "$STORY/ada"
git bisect start
git bisect bad
git bisect good v1.0.0
git bisect run ./backend/check_toggle.sh
git bisect log
git bisect reset

# --- step 5: Ada: Revert the culprit and ship
cd "$STORY/ada"
git revert --no-edit $(git log -1 --grep='Simplify toggle' --format=%H)
./backend/check_toggle.sh && echo "toggle OK"
git push
git lg -n 10

