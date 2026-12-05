#!/usr/bin/env bash
# Chapter 15: Config, Aliases and a Safety Hook  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: Where does `git lg` come from?
cd "$STORY/ada"
git config --global --list
git config --get alias.lg

# --- step 2: Ada: Add aliases
cd "$STORY/ada"
git config --global alias.st "status -sb"
git config --global alias.sw switch
git config --global alias.last "log -1 --stat"
git config --global alias.unstage "restore --staged"
git st
git last

# --- step 3: Ada: Safer, quieter defaults
cd "$STORY/ada"
git config --global fetch.prune true
git config --global rerere.enabled true
git config --global push.autoSetupRemote true
git config --global pull.rebase true
git config --global --list

# --- step 4: Ada: A hook that blocks DEBUG lines
cd "$STORY/ada"
cat > .git/hooks/pre-commit <<'EOF'
#!/bin/sh
if git diff --cached | grep -q '^+.*DEBUG'; then
  echo "pre-commit: remove DEBUG lines before committing"
  exit 1
fi
EOF
chmod +x .git/hooks/pre-commit
echo '// DEBUG hello' >> backend/main.go
git commit -am "try a debug line"       # (fails on purpose)
git restore backend/main.go
git status -s

# --- step 5: Ada: Victory lap
cd "$STORY/ada"
git shortlog -sn --all
git lg --all -n 12

