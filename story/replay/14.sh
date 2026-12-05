#!/usr/bin/env bash
# Chapter 14: Worktree: Two Branches, Two Folders  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: Ada is mid-experiment; open a second folder
cd "$STORY/ada"
echo "// half-finished idea" >> frontend/src/App.jsx
git status -s
git worktree add -b hotfix/1.0.1 ../ada-hotfix v1.0.0
git worktree list

# --- step 2: Ada: Patch and release from the second folder
cd "$STORY/ada-hotfix"
perl -pi -e 's/"version": "0.1.0"/"version": "1.0.1"/' frontend/package.json
git commit -am "Bump version to 1.0.1"
git tag -a v1.0.1 -m "Hotfix release 1.0.1"
git push origin hotfix/1.0.1 v1.0.1
git lg -3

# --- step 3: Ada: Remove the extra folder; the experiment is still there
cd "$STORY/ada"
git status -s
git worktree remove ../ada-hotfix
git worktree list
git restore frontend/src/App.jsx

