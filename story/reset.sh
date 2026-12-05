#!/usr/bin/env bash
# Delete the sandbox and start the story from zero.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
rm -rf "$ROOT/sandbox"
echo "sandbox deleted. Run:  source story/start.sh"
