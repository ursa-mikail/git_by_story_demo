#!/usr/bin/env bash
# Rebuild the sandbox exactly as it is at the END of chapter N.
#   bash story/replay.sh 5     -> state after chapter 5
#   bash story/replay.sh 0     -> empty sandbox (before chapter 1)
# To restart chapter N from scratch, replay N-1.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
N="${1:?usage: bash story/replay.sh <chapter-number 0-15>}"
bash "$ROOT/story/reset.sh" >/dev/null
export GIT_EDITOR=true GIT_MERGE_AUTOEDIT=no GIT_TERMINAL_PROMPT=0
for i in $(seq 1 "$N"); do
  f="$ROOT/story/replay/$(printf '%02d' "$i").sh"
  echo "replaying chapter $i ..."
  bash "$f" >/dev/null 2>&1
done
echo "done. Now run:  source story/start.sh   (then continue with chapter $((N+1)))"
