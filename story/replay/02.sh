#!/usr/bin/env bash
# Chapter 2: Ignore the Noise, Stage with Care  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: Create the mess
cd "$STORY/ada"
mkdir -p frontend/node_modules/react
echo "// pretend this is 4000 files" > frontend/node_modules/react/index.js
echo "DATABASE_URL=postgres://tasks:secret@localhost/tasks" > .env
echo "binary" > backend/server
git status -s

# --- step 2: Ada: Write .gitignore
cd "$STORY/ada"
cat > .gitignore <<'EOF'
node_modules/
dist/
.env
backend/server
EOF
git status -s
git check-ignore -v .env
git status --ignored -s
git add .gitignore
git commit -m "Ignore dependencies, build output and secrets"

# --- step 3: Ada: Two unrelated edits in one file
cd "$STORY/ada"
perl -pi -e 's|<h1>Tasks</h1>|<h1>Task Tracker</h1>|' frontend/src/App.jsx
perl -0pi -e 's|    </main>|      <footer>Built by Ada and Linus</footer>\n    </main>|' frontend/src/App.jsx
git diff

# --- step 4: Ada: Stage only the first hunk
cd "$STORY/ada"
printf 'y\nn\n' | git add -p frontend/src/App.jsx   # y = stage hunk 1, n = skip hunk 2
git status -s
git diff --staged
git diff

# --- step 5: Ada: Commit each change on its own
cd "$STORY/ada"
git commit -m "Rename title to Task Tracker"
git commit -am "Add footer credit"
git lg

