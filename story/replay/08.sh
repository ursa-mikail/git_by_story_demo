#!/usr/bin/env bash
# Chapter 8: Cherry-Pick: The Hotfix on the Wrong Branch  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Linus: Linus fixes the bug… on the wrong branch
cd "$STORY/linus"
git branch --show-current
perl -0pi -e 's|_, err := db.Exec\("DELETE FROM tasks WHERE id = \$1", id\)(.*?\n\t\t\t\}\n)|res, err := db.Exec("DELETE FROM tasks WHERE id = \$1", id)$1\t\t\tif n, _ := res.RowsAffected(); n == 0 {\n\t\t\t\thttp.Error(w, "task not found", http.StatusNotFound)\n\t\t\t\treturn\n\t\t\t}\n|s' backend/handlers.go
git commit -am "Fix: DELETE returns 404 when the task does not exist"
git push

# --- step 2: Ada: Ada: find the one commit she wants
cd "$STORY/ada"
git fetch origin
git log --oneline main..origin/feature/auth
git cherry -v main origin/feature/auth

# --- step 3: Ada: Cherry-pick the fix onto main
cd "$STORY/ada"
git switch main
git cherry-pick -x origin/feature/auth
git log -1 --format=fuller
git cherry -v main origin/feature/auth

# --- step 4: Ada: A cherry-pick that can't work
cd "$STORY/ada"
git cherry-pick origin/feature/auth~1       # (fails on purpose)
git status -s
git cherry-pick --abort
git status -s

# --- step 5: Ada: Ship the hotfix, then merge the whole PR
cd "$STORY/ada"
git push
git merge --no-ff origin/feature/auth -m "Merge PR #3: bearer-token auth"
git push
git push origin --delete feature/auth
git lg --all

# --- step 6: Linus: Linus syncs and tidies
cd "$STORY/linus"
git fetch --prune
git switch main
git pull
git branch -d feature/auth

