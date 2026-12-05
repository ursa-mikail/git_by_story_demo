#!/usr/bin/env bash
# Chapter 11: Reflog: Bringing Back the 'Lost' Work  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: Find the lost commit
cd "$STORY/ada"
git reflog -6
git log -g --grep='Experiment' --format='%h  %gd  %s'

# --- step 2: Ada: Rescue it onto a branch
cd "$STORY/ada"
git branch rescue $(git log -g --grep='Experiment' --format=%H -1)
git lg --all

# --- step 3: Ada: Bring the one useful line back
cd "$STORY/ada"
git cherry-pick rescue
git branch -D rescue
git lg -4

# --- step 4: Ada: Oops again — and undo the undo
cd "$STORY/ada"
git reset --hard HEAD~1
git reflog -3
git reset --hard 'HEAD@{1}'
git lg -3

# --- step 5: Ada: Ship the feature
cd "$STORY/ada"
git push -u origin feature/filter
git switch main
git pull
git merge feature/filter -m "Merge feature/filter"
git push
git push origin --delete feature/filter
git branch -d feature/filter
git lg -8

