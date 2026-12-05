#!/usr/bin/env bash
# Chapter 7: Rebase: Rewriting History Before Anyone Reads It  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Linus: Linus works the messy, human way
cd "$STORY/linus"
git fetch --prune
git switch -c feature/auth
cat > backend/auth.go <<'EOF'
package main

import "net/http"

// requireToken wraps a handler with a bearer-token check (skeleten).
func requireToken(next http.Handler) http.Handler { return next }
EOF
git add backend/auth.go
git commit -m "Add auth package skeleton"
perl -pi -e 's/skeleten/skeleton/' backend/auth.go
git commit -am "oops typo"
cat > backend/debug.go <<'EOF'
package main

func debugToken(t string) { println("token:", t) }
EOF
git add backend/debug.go
git commit -m "DEBUG print token"
perl -0pi -e 's|func requireToken\(next http.Handler\) http.Handler \{ return next \}|func requireToken(next http.Handler) http.Handler {\n\treturn http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {\n\t\tif r.Header.Get("Authorization") == "" {\n\t\t\thttp.Error(w, "unauthorized", http.StatusUnauthorized)\n\t\t\treturn\n\t\t}\n\t\tnext.ServeHTTP(w, r)\n\t})\n}|' backend/auth.go
git commit -am "add middleware"
printf '\n## Auth\nSend `Authorization: Bearer <token>` with every request.\n' >> README.md
git commit -am "add middleware docs"
git push -u origin feature/auth
git lg --all

# --- step 2: Ada: Ada moves main underneath him
cd "$STORY/ada"
perl -pi -e 's/Built by Ada and Linus/Built by Ada \& Linus/' frontend/src/App.jsx
git commit -am "Use an ampersand in the footer"
git push

# --- step 3: Linus: Rebase onto the new main
cd "$STORY/linus"
git fetch origin
git lg --all
git rebase origin/main
git lg --all

# --- step 4: Linus: See the to-do list git would show
cd "$STORY/linus"
git log --reverse --format='pick %h %s' origin/main..HEAD

# --- step 5: Linus: Interactive rebase: fixup, drop, reword, squash
cd "$STORY/linus"
GIT_SEQUENCE_EDITOR="perl -pi -e 's/^pick (\w+) oops typo/fixup \$1 oops typo/; s/^pick (\w+) DEBUG/drop \$1 DEBUG/; s/^pick (\w+) add middleware\$/reword \$1 add middleware/; s/^pick (\w+) add middleware docs/squash \$1 add middleware docs/'" \
GIT_EDITOR="sh $ROOT/story/set-msg.sh 'Add bearer-token auth middleware'" \
git rebase -i origin/main
git log --oneline origin/main..HEAD
git lg --all

# --- step 6: Linus: Publish the rewritten branch
cd "$STORY/linus"
git push       # (fails on purpose)
git push --force-with-lease
git lg --all

