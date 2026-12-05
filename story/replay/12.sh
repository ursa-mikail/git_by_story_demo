#!/usr/bin/env bash
# Chapter 12: Tags and the 1.0 Release  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Linus: Tag the beta (retroactively) and the release
cd "$STORY/linus"
git switch main
git pull
git tag v0.9.0 $(git log -1 --grep='Merge PR #1' --format=%H)
git tag
git tag -a v1.0.0 -m "Task Tracker 1.0: create, complete, delete, filter, auth"
git tag -n
git show --no-patch v1.0.0
git describe

# --- step 2: Linus: Write release notes from the log
cd "$STORY/linus"
git log --oneline v0.9.0..v1.0.0
git shortlog -sn v0.9.0..v1.0.0

# --- step 3: Linus: Build the downloadable archive
cd "$STORY/linus"
git archive --format=tar.gz --prefix=task-tracker-1.0.0/ -o ../task-tracker-1.0.0.tar.gz v1.0.0
tar tzf ../task-tracker-1.0.0.tar.gz | sed -n '1,8p'

# --- step 4: Linus: Publish the tags (and fix a typo'd one)
cd "$STORY/linus"
git push origin --tags
git tag v1.1.0-oops
git push origin v1.1.0-oops
git tag -d v1.1.0-oops
git push origin --delete v1.1.0-oops

# --- step 5: Ada: Ada fetches the release
cd "$STORY/ada"
git pull
git fetch --tags
git tag -l 'v1.*'
git tag -l

