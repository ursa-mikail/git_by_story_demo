#!/bin/sh
# Stand-in for "typing a commit message in your editor".
# Used as:  GIT_EDITOR="sh story/set-msg.sh 'My message'"  -> git calls: set-msg.sh 'My message' <file>
printf '%s\n' "$1" > "$2"
