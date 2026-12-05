#!/usr/bin/env bash
# Chapter 13: fast-forwards a week of teamwork: 7 commits alternating Ada / Linus.
# Exactly ONE of them (#3) quietly breaks the "complete task" toggle.
set -e
cd "$STORY/ada"
c() { # author, message
  git add -A
  git -c user.name="$1" -c user.email="$(echo "$1" | tr 'A-Z' 'a-z')@example.com" commit -q -m "$2"
}
printf '\n## API\nGET/POST /tasks, PATCH/DELETE /tasks/:id\n' >> README.md;                       c Linus "Document the API in README"
printf '\nli button.x { opacity: .7; }\n' >> frontend/src/style.css;                             c Ada   "Soften the delete button"
perl -pi -e 's/SET done = NOT done/SET done = TRUE/' backend/handlers.go;                        c Linus "Simplify toggle: set done directly"
printf '\n.empty { color: #8b87a3; }\n' >> frontend/src/style.css;                               c Ada   "Mute the empty-state colour"
perl -pi -e 's|(log.Println\(".*listening on :8080"\))|$1\n\tlog.Println("ready")|' backend/main.go; c Linus "Log when the server is ready"
printf '\n// getTasks/addTask/toggleTask/deleteTask: keep names in sync with the backend\n' >> frontend/src/api.js; c Ada "Comment the API helpers"
printf '\nRequires Go 1.22.\n' >> README.md;                                                     c Linus "Note the Go version"
echo "seven commits added to Ada's main."
