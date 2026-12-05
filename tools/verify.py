#!/usr/bin/env python3
"""Checks: (1) every markdown link resolves, (2) replay of all chapters works and ends in the expected state,
(3) docker-compose is valid and exposes the fixed ports."""
import re, subprocess, sys, yaml
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
bad = 0

# 1. links
for md in list(ROOT.glob("*.md")) + list(ROOT.glob("chapters/*.md")) + list(ROOT.glob("diagrams/*.md")):
    text = md.read_text()
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for m in re.finditer(r"\]\(([^)#\s]+)(#[^)]*)?\)", text):
        t = m.group(1)
        if t.startswith(("http", "mailto")): continue
        if not (md.parent / t).exists():
            print("BROKEN LINK", md.relative_to(ROOT), "->", t); bad += 1
print("links checked")

# 2. replay
r = subprocess.run(["bash", str(ROOT / "story/replay.sh"), "15"], capture_output=True, text=True)
g = subprocess.run(f'source "{ROOT}/story/start.sh" >/dev/null; cd "$STORY/ada" && git lg --all | wc -l && git status -s | wc -l && git tag | tr "\\n" " "',
                   shell=True, executable="/bin/bash", capture_output=True, text=True).stdout.split("\n")
print("replay 15 ->", g)
if int(g[1]) != 0 or "v1.0.0" not in g[2]: print("REPLAY STATE WRONG"); bad += 1

# 3. compose
c = yaml.safe_load((ROOT / "docker-compose.yml").read_text())["services"]
want = {"frontend": "5173:5173", "backend": "8080:8080", "postgres": "5432:5432", "adminer": "8081:8080"}
for s, p in want.items():
    if p not in c[s]["ports"] or "healthcheck" not in c[s]: print("COMPOSE PROBLEM", s); bad += 1
print("compose ok" if not bad else "")
sys.exit(1 if bad else 0)
