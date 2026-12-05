#!/usr/bin/env python3
"""
Builds chapters/*.md and story/replay/*.sh from tools/chapters/*.py.

Every command in every chapter is EXECUTED here against real git in ./sandbox,
and the output you read in the chapter is what git actually printed.
Run:  python3 tools/build.py
"""
import os, re, shutil, subprocess, sys, tempfile, importlib.util, glob
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "sandbox"
CWDFILE = Path(tempfile.gettempdir()) / "gitstory.cwd"

PEOPLE = {
    "ada":   ("🟣", "Ada",   "frontend"),
    "linus": ("🟢", "Linus", "backend"),
    "both":  ("🟣🟢", "Ada & Linus", ""),
}


# ---------- DSL ----------
class Step:
    def __init__(self, who, title, cmds, text="", code_by=None, commit=None):
        self.who, self.title, self.cmds, self.text = who, title, cmds.strip("\n"), text.strip()
        self.code_by = code_by or who
        self.commit = commit          # True -> append the commit's patch ("what was submitted")


def S(*a, **k):
    return Step(*a, **k)


# ---------- running ----------
TRACK = None   # set to track_cmd() while chapters are built (see below)
DIFFY = re.compile(r"^git (diff|show|stash show|range-diff)\b")
NOTDIFF = re.compile(r"--(no-patch|stat|name-only|name-status|oneline|format)|\s-s\b")
ENV = dict(os.environ)
ENV.update(GIT_EDITOR="true", GIT_MERGE_AUTOEDIT="no", GIT_TERMINAL_PROMPT="0",
           LC_ALL="C", LANG="C")


def split_cmds(block):
    """Split a bash block into logical commands (handles heredocs and trailing backslashes)."""
    lines, out, i = block.split("\n"), [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip() or l.strip().startswith("#"):
            i += 1
            continue
        cmd = [l]
        while cmd[-1].rstrip().endswith("\\"):
            i += 1
            cmd.append(lines[i])
        m = re.search(r"<<-?\s*['\"]?(\w+)['\"]?", "\n".join(cmd))
        if m:
            term = m.group(1)
            i += 1
            while lines[i].strip() != term:
                cmd.append(lines[i])
                i += 1
            cmd.append(lines[i])
        out.append("\n".join(cmd))
        i += 1
    return out


def normalize(s):
    s = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)
    s = "\n".join(line.split("\r")[-1] for line in s.split("\n"))
    s = s.replace(str(SANDBOX), "/path/to/git-story/sandbox").replace(str(ROOT), "/path/to/git-story")
    s = re.sub(r"^(Date|AuthorDate|CommitDate):\s+.*$", lambda m: f"{m.group(1)}:   <date>", s, flags=re.M)
    s = re.sub(r"\b20\d\d-\d\d-\d\d( \d\d:\d\d:\d\d( [+-]\d{4})?)?\b", "<date>", s)
    return s


def run_one(cmd):
    script = (
        f'source "{ROOT}/story/start.sh" >/dev/null 2>&1\n'
        f'cd "$(cat {CWDFILE} 2>/dev/null)" 2>/dev/null || cd "$STORY"\n'
        f"{cmd}\n"
        f"__rc=$?\n"
        f"pwd > {CWDFILE}\n"
        f"exit $__rc\n"
    )
    p = subprocess.run(["bash", "-c", script], cwd=ROOT, env=ENV, stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout


def run_quiet(cmd):
    return normalize(run_one(cmd)[1]).rstrip("\n")


def run_step(step, where):
    """Execute a step. Returns segments: [('text', str) | ('diff', cmd, out)]."""
    segs = []
    for cmd in split_cmds(step.cmds):
        rc, out = run_one(cmd)
        expected_fail = "(fails on purpose)" in cmd
        if rc != 0 and not expected_fail:
            sys.exit(f"\n❌ {where} / {step.title}\n   command failed (rc={rc}):\n{cmd}\n--- output ---\n{out}")
        if rc == 0 and expected_fail:
            sys.exit(f"\n❌ {where} / {step.title}\n   expected failure but succeeded:\n{cmd}\n{out}")
        if TRACK:
            TRACK(cmd, rc)            # snapshot ALL repos right after this one command
        out = normalize(out).rstrip("\n")
        if not out:
            continue
        first = re.sub(r"\s+#\s.*$", "", cmd.split("\n")[0]).rstrip()
        shown = first if "\n" not in cmd else None
        if shown and DIFFY.match(shown) and not NOTDIFF.search(shown):
            segs.append(("diff", shown, out))
        else:
            body = (f"$ {shown}\n" if shown else "") + out
            if segs and segs[-1][0] == "text":
                segs[-1] = ("text", segs[-1][1] + "\n\n" + body)
            else:
                segs.append(("text", body))
    if step.commit:
        info = run_quiet("git log -1 --format='%h|%an|%s'").split("|", 2)
        patch = run_quiet("git show --format= --patch HEAD")
        segs.append(("commit", info, patch))
    return segs


# ---------- export for the interactive player ----------
# Per-command tracking.  After EVERY command we snapshot all three repositories and record
#   * which exact command created each commit (ORIGIN), and which later command copied it into
#     another repository: push / pull / fetch / clone (TRAVEL), and which command orphaned it (GONE)
#   * what that command changed in the diagram: commits, branches, tags, HEAD and the stash
import json, heapq
GENV = dict(ENV)
GENV.update(GIT_CONFIG_GLOBAL=str(SANDBOX / ".gitconfig"), GIT_CONFIG_NOSYSTEM="1")
DIRS = {"ada": "ada", "linus": "linus", "github": "github.git"}
RNAME = {"ada": "Ada's laptop", "linus": "Linus's laptop", "github": "GitHub"}
COMMITS, CID, HOF, META, EXPORT = [], {}, [], {}, []
STARTS = {}   # chapter number -> frame index of its intro in story.html
CMDS = []                           # every command that was executed, in story order
ORIGIN, TRAVEL, GONE = {}, {}, {}   # commit hash -> (repo, cmd#) / [(repo, cmd#)] / {repo: cmd#}
SEEN, STASHSEEN = {}, {}            # repo -> hashes it ever contained / stash entries on its shelf now
STASHES, STASHID = [], {}           # stash entries (details) and hash -> index
LASTSNAP, LASTJSON, LASTREACH = {}, {}, {}
CUR = {}


def g(repo, *args):
    p = subprocess.run(["git", "-C", str(SANDBOX / repo), *args], env=GENV, capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else ""


def ident(h):
    if h not in CID:
        CID[h] = len(COMMITS); COMMITS.append(None); HOF.append(h)
    return CID[h]


def clip(patch):
    if len(patch) > 7000:
        cut = patch[:7000].rsplit("\n", 1)[0]
        patch = cut + f"\n… ({patch[len(cut):].count(chr(10))} more lines not shown)"
    return patch


def stash_detail(repo, h, base, sj):
    """A stash is itself a commit: its diff against the commit it was made on (+ untracked files in ^3)."""
    patch, files = g(repo, "diff", base, h), g(repo, "diff", "--name-status", base, h)
    if g(repo, "rev-parse", "-q", "--verify", h + "^3").strip():
        patch += g(repo, "show", "--format=", "--patch", h + "^3")
        files += g(repo, "show", "--format=", "--name-status", h + "^3")
    return {"h": h[:7], "s": sj, "f": clip(patch), "fl": [l.replace("\t", "  ") for l in files.splitlines()], "b": ident(base)}


def snap_repo(key, base, k):
    """Snapshot one repo.  base = commits reachable at the start of the step (so commits abandoned
    during the step stay visible as dashed 'ghosts' until the step ends).  k = global command number."""
    repo = DIRS[key]
    if not (SANDBOX / repo).exists():
        return None, set()
    refs, tips = [], set()
    for line in g(repo, "for-each-ref", "--format=%(refname)|%(objectname)|%(*objectname)").splitlines():
        name, obj, deref = line.split("|")
        if name.startswith(("refs/stash", "refs/bisect")) or name.endswith("/HEAD"):
            continue
        h = deref or obj
        kind = "b" if name.startswith("refs/heads/") else "r" if name.startswith("refs/remotes/") else "t"
        refs.append([name.split("/", 2)[2], h, kind]); tips.add(h)
    headh = g(repo, "rev-parse", "-q", "--verify", "HEAD").strip()
    sym = g(repo, "symbolic-ref", "-q", "--short", "HEAD").strip()
    if headh: tips.add(headh)
    shelf = []                        # the stash: newest first
    for line in g(repo, "stash", "list", "--format=%H|%P|%gd|%s").splitlines():
        h, pr, gd, sj = line.split("|", 3)
        if pr:
            shelf.append((h, pr.split()[0], gd, sj)); tips.add(pr.split()[0])
    if not tips:
        return None, set()
    reach = set(g(repo, "rev-list", *tips).split())
    ghost = base - reach
    nodes = reach | ghost
    unk = [h for h in nodes if h not in META]
    for i in range(0, len(unk), 200):
        for l in g(repo, "log", "--no-walk=unsorted", "--format=%H|%P|%an|%ct|%s", *unk[i:i+200]).splitlines():
            h, p, a, ct, sj = l.split("|", 4)
            META[h] = (p.split(), a, int(ct), sj)
    indeg = {h: 0 for h in nodes}
    for h in nodes:
        for p in META[h][0]:
            if p in nodes: indeg[p] += 1
    heap = [(-META[h][2], h) for h in nodes if indeg[h] == 0]; heapq.heapify(heap); order = []
    while heap:
        _, h = heapq.heappop(heap); order.append(h)
        for p in META[h][0]:
            if p in nodes:
                indeg[p] -= 1
                if indeg[p] == 0: heapq.heappush(heap, (-META[p][2], p))

    def detail(h):
        pa = META[h][0]
        an, cn = (g(repo, "log", "-1", "--format=%an|%cn", h).strip() + "|").split("|")[:2]
        body = g(repo, "log", "-1", "--format=%b", h).strip()
        if len(pa) > 1:
            patch, files = g(repo, "diff", pa[0], h), g(repo, "diff", "--name-status", pa[0], h)
        else:
            patch, files = g(repo, "show", "--format=", "--patch", h), g(repo, "show", "--format=", "--name-status", h)
        return {"au": an, "cm": cn, "b": body, "f": clip(patch), "fl": [l.replace("\t", "  ") for l in files.splitlines()]}

    for h in order:
        i = ident(h)
        if COMMITS[i] is None:
            pa, a, ct, sj = META[h]
            COMMITS[i] = {"h": h[:7], "a": {"Ada": "a", "Linus": "l"}.get(a, "?"), "s": sj, "p": [ident(x) for x in pa if x in META], **detail(h)}
    if k is not None:                 # ---- who created / copied / orphaned what ----
        for h in reach - SEEN.setdefault(key, set()):
            if h not in ORIGIN: ORIGIN[h] = (key, k)                    # first time ANY repo has it: created here
            else: TRAVEL.setdefault(h, []).append((key, k))             # it already existed elsewhere: copied here
        SEEN[key] |= reach
        for h in ghost: GONE.setdefault(h, {}).setdefault(key, k)
        now = {h for h, *_ in shelf}
        for h, b, gd, sj in shelf:
            if h not in STASHID:
                STASHID[h] = len(STASHES)
                STASHES.append({**stash_detail(repo, h, b, sj), "o": [key, k], "e": None})
        for h in STASHSEEN.get(key, set()) - now:
            STASHES[STASHID[h]]["e"] = [key, k]
        STASHSEEN[key] = now
    out = {"o": [CID[h] for h in order], "g": [CID[h] for h in ghost], "r": [[n, ident(h), kd] for n, h, kd in refs],
           "h": [sym or None, ident(headh)] if headh else None}
    if shelf:
        out["st"] = [[STASHID[h], ident(b), gd] for h, b, gd, sj in shelf]
    return out, reach


# ---- what did this command change in the diagram?  (plain English, **bold** and `code` markup) ----
def _s(i, n=46):
    c = COMMITS[i]; sj = c["s"] if c else ""
    return f"`{HOF[i][:7]}` " + (sj[:n] + "…" if len(sj) > n else sj)


def _many(ids, n=3):
    return ", ".join(_s(i) for i in ids[:n]) + (f" … and {len(ids) - n} more" if len(ids) > n else "")


def _pl(n, w):
    return f"{n} {w}{'' if n == 1 else 's'}"


def changes(key, prev, cur, k, ctext):
    L = []
    if cur is None:
        return L
    if prev is None:
        L.append(f"**{RNAME[key]}** now exists")
    po = set(prev["o"]) if prev else set()
    gs = set(cur["g"])
    new = [i for i in cur["o"] if i not in po and i not in gs]
    made = [i for i in new if ORIGIN.get(HOF[i]) == (key, k)]
    came = [i for i in new if i not in made]
    if made:
        L.append(f"**{_pl(len(made), 'new commit')} created:** {_many(made)}")
    if came:
        src = ORIGIN.get(HOF[came[0]])
        L.append(f"**{_pl(len(came), 'commit')} copied in** (created earlier in {RNAME[src[0]] if src else 'another repo'}): {_many(came)}")
    A = {f"{r[2]}/{r[0]}": r[1] for r in prev["r"]} if prev else {}
    B = {f"{r[2]}/{r[0]}": r[1] for r in cur["r"]}
    KIND = {"b": "branch", "r": "remote-tracking label", "t": "tag"}
    for x in B:
        if x not in A:
            L.append(f"{KIND[x[0]]} **{x[2:]}** created at `{HOF[B[x]][:7]}`")
        elif A[x] != B[x]:
            L.append(f"{KIND[x[0]]} **{x[2:]}** moved `{HOF[A[x]][:7]}` → `{HOF[B[x]][:7]}`")
    for x in A:
        if x not in B:
            L.append(f"{KIND[x[0]]} **{x[2:]}** deleted (its commits stay)")
    pg = set(prev["g"]) if prev else set()
    ng = [i for i in cur["g"] if i not in pg]
    if ng:
        L.append(f"**{_pl(len(ng), 'commit')} left behind** (dashed; no branch points at them now): {_many(ng)}")
    ph, h = (prev or {}).get("h"), cur["h"]
    if h and (not ph or ph[0] != h[0] or (not h[0] and ph[1] != h[1])):
        L.append(f"HEAD now points at branch **{h[0]}**" if h[0] else f"HEAD is **detached** at `{HOF[h[1]][:7]}` (no branch name)")
    pe = {e[0]: e for e in (prev or {}).get("st", [])}
    ce = {e[0]: e for e in cur.get("st", [])}
    for sid, e in ce.items():
        if sid not in pe:
            L.append(f"📦 **stash entry {e[2]} created** on top of `{HOF[e[1]][:7]}`: your uncommitted work is shelved")
    for sid in pe:
        if sid not in ce:
            how = "popped: re-applied to your files and removed from the shelf" if re.search(r"stash\s+pop", ctext) else \
                  "dropped (thrown away)" if re.search(r"stash\s+drop", ctext) else "cleared" if re.search(r"stash\s+clear", ctext) else "removed"
            L.append(f"📦 **stash entry {pe[sid][2]} {how}**")
    if ce and re.search(r"git stash\s+apply", ctext):
        L.append("📦 stash **applied** to your files; the entry stays on the shelf (apply keeps it)")
    return L


def begin_step(n, i, st):
    global TRACK
    CUR.clear()
    CUR.update(n=n, i=i, who=st.who, j=0, log=[], base={key: set(LASTREACH.get(key, set())) for key in DIRS})
    TRACK = track_cmd


def track_cmd(cmd, rc):
    c = CUR
    k = len(CMDS)
    try:
        d = str(Path(CWDFILE.read_text().strip()).relative_to(ROOT))
    except Exception:
        d = ""
    CMDS.append({"n": c["n"], "i": c["i"], "j": c["j"], "w": c["who"], "c": cmd, "d": d})
    ch, sn = [], {}
    for key in DIRS:
        cur, reach = snap_repo(key, c["base"].get(key, set()), k)
        prev = LASTSNAP.get(key)
        cj = json.dumps(cur, sort_keys=True)
        if cj != LASTJSON.get(key):
            sn[key] = cur                         # only changed repos are stored (null = repo does not exist)
        ch += [[key, t] for t in changes(key, prev, cur, k, cmd)]
        LASTSNAP[key], LASTJSON[key], LASTREACH[key] = cur, cj, reach
        c["base"][key] = c["base"].get(key, set()) | reach   # a commit made and abandoned inside this step still shows (dashed)
    e = {"k": k, "ch": ch, "sn": sn}
    if rc != 0:
        e["x"] = 1
    c["log"].append(e)
    c["j"] += 1


def export_step(st, segs, log, n, i):
    from dialogue import DIALOG
    d = DIALOG.get(n, [])
    out = []
    for sg in segs:
        out.append(["t", sg[1]] if sg[0] == "text" else ["d", sg[1], sg[2]] if sg[0] == "diff" else ["c", *sg[1], sg[2]])
    return {"who": st.who, "title": st.title, "text": st.text, "cmds": st.cmds, "code_by": st.code_by, "segs": out, "log": log,
            "say": d[i - 1] if i - 1 < len(d) else "", "focus": {"ada": "ada", "linus": "linus", "both": "github"}[st.who]}


# ---------- rendering ----------
def cwd_hint(step_cmds):
    m = re.search(r'^cd\s+(.+)$', step_cmds, flags=re.M)
    return m.group(1).strip('"') if m else None


def graph(repo):
    if not (SANDBOX / repo / ".git").exists():
        return "(no repository yet)"
    out = run_quiet(f'cd "$STORY/{repo}" && git lg --all')
    return out or "(no commits yet)"


def render_chapter(ch, total, titles):
    n = ch["n"]
    prev_l = f"[⬅ Chapter {n-1}]({os.path.basename(titles[n-1][1])})" if n > 1 else "[⬅ Start here](00-start-here.md)"
    next_l = f"[Chapter {n+1} ➡]({os.path.basename(titles[n+1][1])})" if n < total else "[Appendix ➡](16-appendix-command-index.md)"
    md = []
    md.append(f"# Chapter {n}: {ch['title']}\n")
    md.append(f"> 🧭 **You are here:** Chapter {n} of {total} · {prev_l} · {next_l} · [📚 Index](../README.md) · [🗺 Branch cheat-sheet](../diagrams/branching-cheatsheet.md)  ")
    md.append(f"> 🎬 **Cast in this chapter:** {ch['cast']}  ")
    md.append(f"> 🧰 **Commands you'll learn:** {ch['learn']}  ")
    md.append(f"> 🔁 **Start from the right place:** `bash story/replay.sh {n-1}` then `source story/start.sh`\n")
    md.append(f"> 🎬 **Prefer to watch?** [▶ Open this chapter as an interactive story](../story.html#s{STARTS[n]}) — speech bubbles, owner-colored code, and a live commit graph you can click.\n")
    md.append("## 🗺 Where this chapter takes the history\n")
    md.append("```mermaid\n" + ch["mermaid"].strip("\n") + "\n```\n")
    md.append("## 📖 Story beat\n")
    md.append(ch["story"].strip() + "\n")
    md.append("## 💡 Concept\n")
    md.append(ch["concept"].strip() + "\n")
    before = graph(ch["graph_repo"])
    md.append("## 🛠 Hands-on\n")
    md.append("> **Legend** — 🟣 = Ada's terminal / Ada's code · 🟢 = Linus's terminal / Linus's code. "
              "Run each block in order. Hashes (like `a1b2c3d`) and dates on your screen will differ from this guide; the *shape* of the output will match.\n")
    replay = ["#!/usr/bin/env bash", f"# Chapter {n}: {ch['title']}  (generated from tools/chapters)",
              'ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT',
              'source "$ROOT/story/start.sh" >/dev/null', ""]
    CWDFILE.unlink(missing_ok=True)
    exp = {"n": n, "slug": ch["slug"], "title": ch["title"], "cast": ch["cast"], "learn": ch["learn"], "story": ch["story"].strip(), "concept": ch["concept"].strip(), "steps": []}
    EXPORT.append(exp)
    for i, st in enumerate(ch["steps"], 1):
        head = "\n".join(st.cmds.split("\n")[:3])
        assert "cd " in head, f"Chapter {n} step {i}: block must start with a cd line"
        begin_step(n, i, st)
        segs = run_step(st, f"Chapter {n} step {i}")
        exp["steps"].append(export_step(st, segs, CUR["log"], n, i))
        em, name, role = PEOPLE[st.who]
        md.append(f"### Step {i} — {em} {name}: {st.title}\n")
        md.append(f"[▶ watch this step animated](../story.html#s{STARTS[n] + i})\n")
        md.append(f"> {em} **{name}'s terminal**" + (f" · working folder: `{cwd_hint(st.cmds)}`" if cwd_hint(st.cmds) else "") + "\n")
        if st.text:
            md.append(st.text + "\n")
        md.append("**Commands**\n\n```bash\n" + st.cmds + "\n```\n")
        replay += [f"# --- step {i}: {name}: {st.title}", st.cmds, ""]
        shown_any = False
        for seg in segs:
            if seg[0] == "text":
                md.append("**Expected output**\n\n```text\n" + seg[1] + "\n```\n")
                shown_any = True
            elif seg[0] == "diff":
                cem, cname, _ = PEOPLE[st.code_by]
                md.append(f"**Expected output** — `{seg[1]}`  \n> {cem} **Code written by {cname}** (`+` green = added, `-` red = removed)\n\n```diff\n{seg[2]}\n```\n")
                shown_any = True
            elif seg[0] == "commit":
                h, a, s = seg[1]
                cem = "🟣" if a == "Ada" else "🟢"
                md.append(f"> {cem} **Authored by {a} — commit `{h}`: “{s}”.** Exactly what it contains (`git show {h}`):\n\n```diff\n{seg[2]}\n```\n")
        if not shown_any:
            md.append("**Expected output**\n\n_Nothing printed. In git, silence usually means success._\n")
    after = graph(ch["graph_repo"])
    md.append("## 🔀 Commit graph: before → after\n")
    md.append(f"_Real output of `git lg --all` in {PEOPLE[ch['graph_repo']][1]}'s repo (`git lg` is the sandbox alias for `git log --graph` with the author name next to each commit)._\n")
    md.append("**Before this chapter**\n\n```text\n" + before + "\n```\n")
    md.append("**After this chapter**\n\n```text\n" + after + "\n```\n")
    md.append("## ✅ Checkpoint\n")
    md.append("You should now be able to:\n\n" + "\n".join(f"- {c}" for c in ch["checkpoint"]) + "\n")
    md.append("## 🛟 Recovery\n")
    md.append(ch["recovery"].strip() + "\n\n"
              f"**Nuclear option (always works):** `bash story/replay.sh {n-1}` rewinds the whole sandbox to the start of this chapter; "
              f"`bash story/replay.sh {n}` jumps to the finished state. Then run `source story/start.sh` again.\n")
    md.append(f"---\n{prev_l} · {next_l}\n")
    # replay script for this chapter
    Path(ROOT / "story/replay").mkdir(exist_ok=True)
    Path(ROOT / f"story/replay/{n:02d}.sh").write_text("\n".join(replay) + "\n")
    return "\n".join(md), after


def write_player():
    from dialogue import DESC, EXTRAS
    lib, seen = [], set()
    for ch in EXPORT:
        for i, st in enumerate(ch["steps"], 1):
            for line in st["cmds"].split("\n"):
                for m in re.finditer(r"\bgit\s+(?:-c\s+\S+\s+)?([a-z][a-z-]+)", line):
                    sub = m.group(1)
                    if sub in DESC and sub not in seen:
                        seen.add(sub); lib.append({"sub": sub, "d": DESC[sub], "ex": line.split("#")[0].strip(), "n": ch["n"], "i": i})
    for h, i in CID.items():
        c = COMMITS[i]
        if c is None: continue
        if h in ORIGIN: c["o"] = list(ORIGIN[h])                                   # [repo, command#] that created it
        if h in TRAVEL: c["tr"] = [list(x) for x in TRAVEL[h]]                     # [[repo, command#], ...] that copied it
        if h in GONE: c["gn"] = [[r, k] for r, k in GONE[h].items()]               # [[repo, command#], ...] that orphaned it
    missing = [c["h"] for c in COMMITS if c and "o" not in c]
    assert not missing, f"commits with no recorded creating command: {missing}"
    data = json.dumps({"chapters": EXPORT, "commits": COMMITS, "lib": lib, "extras": EXTRAS, "cmds": CMDS, "stashes": STASHES}, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    tpl = (ROOT / "tools/player_template.html").read_text()
    (ROOT / "story.html").write_text(tpl.replace("__DATA__", data))
    print(f"✔ story.html  ({len(data)//1024} KB data, {sum(len(c['steps']) for c in EXPORT)} steps, {len(CMDS)} tracked commands, {len(COMMITS)} commits, {len(STASHES)} stash entries, {len(lib)} commands in index)")


def load_chapters():
    chs = []
    for f in sorted(glob.glob(str(ROOT / "tools/chapters/ch*.py"))):
        spec = importlib.util.spec_from_file_location(Path(f).stem, f)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[Path(f).stem] = mod
        spec.loader.exec_module(mod)
        chs += mod.CHAPTERS
    chs.sort(key=lambda c: c["n"])
    return chs


def main():
    only = int(sys.argv[1]) if len(sys.argv) > 1 else None   # build only up to chapter N
    shutil.rmtree(SANDBOX, ignore_errors=True)
    sys.path.insert(0, str(ROOT / "tools"))
    shutil.rmtree(ROOT / "story/replay", ignore_errors=True)
    chs = load_chapters()
    total = len(chs)
    k = 1
    for c in chs:
        STARTS[c["n"]] = k; k += 1 + len(c["steps"])
    titles = {c["n"]: (c["title"], f"{c['n']:02d}-{c['slug']}.md") for c in chs}
    for ch in chs:
        if only and ch["n"] > only:
            break
        md, after = render_chapter(ch, total, titles)
        path = ROOT / "chapters" / titles[ch["n"]][1]
        path.write_text(md)
        print(f"✔ chapter {ch['n']:>2}  {ch['title']}  ->  {path.name}")
    if not only:
        write_player()
    # last-state graph for validation
    print("\nFinal graph (Ada):\n" + graph("ada"))


if __name__ == "__main__":
    main()
