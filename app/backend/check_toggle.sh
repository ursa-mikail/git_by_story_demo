#!/bin/sh
# Smoke test used in Chapter 13 (bisect): the toggle must flip done <-> not done.
grep -q 'SET done = NOT done' "$(dirname "$0")/handlers.go"
