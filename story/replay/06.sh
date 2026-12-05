#!/usr/bin/env bash
# Chapter 6: Pull Requests: Review, Merge Commit vs Squash  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Linus: Linus: branch, two commits, push (PR #1)
cd "$STORY/linus"
git switch -c feature/validation
perl -0pi -e 's|(\t\t\tjson.NewDecoder\(r.Body\).Decode\(&t\)\n)|$1\t\t\tif t.Title == "" {\n\t\t\t\thttp.Error(w, "title required", http.StatusBadRequest)\n\t\t\t\treturn\n\t\t\t}\n|' backend/handlers.go
git commit -am "Reject empty task titles"
perl -0pi -e 's|(http.StatusBadRequest\)\n\t\t\t\treturn\n\t\t\t\}\n)|$1\t\t\tif len(t.Title) > 200 {\n\t\t\t\thttp.Error(w, "title too long", http.StatusBadRequest)\n\t\t\t\treturn\n\t\t\t}\n|' backend/handlers.go
git commit -am "Cap task titles at 200 characters"
git push -u origin feature/validation

# --- step 2: Ada: Ada: review PR #1 locally
cd "$STORY/ada"
git fetch origin
git switch feature/validation
git log --oneline main..feature/validation
git diff main...feature/validation

# --- step 3: Linus: Linus: address the review
cd "$STORY/linus"
perl -pi -e 's|^(\t\t\tif t.Title == "")|\t\t\tt.Title = strings.TrimSpace(t.Title)\n$1|' backend/handlers.go
git commit -am "Trim whitespace before validating (review feedback)"
git push

# --- step 4: Ada: Ada: approve and merge with a merge commit
cd "$STORY/ada"
git fetch origin
git switch main
git merge --no-ff origin/feature/validation -m "Merge PR #1: validate task titles"
git push
git push origin --delete feature/validation
git branch -d feature/validation
git lg --all

# --- step 5: Ada: Ada: opens PR #2 with messy commits
cd "$STORY/ada"
git switch -c feature/ui-polish
cat >> frontend/src/style.css <<'EOF'
h1 { letter-spacing: -0.5px; }
EOF
git commit -am "wip"
cat >> frontend/src/style.css <<'EOF'
li { padding: 10px 0; }
EOF
git commit -am "fix spacing"
perl -pi -e 's/What needs doing\?/What needs doing today?/' frontend/src/App.jsx
git commit -am "polish placeholder"
git push -u origin feature/ui-polish
git log --oneline main..feature/ui-polish

# --- step 6: Linus: Linus: reviews PR #2 and squash-merges it
cd "$STORY/linus"
git fetch --prune
git switch main
git pull
git branch -d feature/validation
git merge --squash origin/feature/ui-polish
git status -s
git commit -m "UI polish (#2)" -m "Co-authored-by: Ada <ada@example.com>"
git push
git lg --all

# --- step 7: Ada: Ada: clean up after the squash
cd "$STORY/ada"
git fetch origin
git switch main
git pull
git push origin --delete feature/ui-polish
git branch -d feature/ui-polish       # (fails on purpose)
git branch -D feature/ui-polish
git lg --all

