#!/usr/bin/env bash
# Chapter 9: Stash: Interrupted Mid-Feature  (generated from tools/chapters)
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; export ROOT
source "$ROOT/story/start.sh" >/dev/null

# --- step 1: Ada: Ada starts a feature and gets interrupted
cd "$STORY/ada"
git switch -c feature/filter
perl -pi -e 's|(const \[title, setTitle\] = useState\(""\);)|$1\n  const [filter, setFilter] = useState("all");|' frontend/src/App.jsx
cat > frontend/src/Filter.jsx <<'EOF'
export default function Filter({ value, onChange }) {
  return (
    <div className="filters">
      {["all", "open", "done"].map((f) => (
        <button key={f} disabled={f === value} onClick={() => onChange(f)}>{f}</button>
      ))}
    </div>
  );
}
EOF
git status -s

# --- step 2: Ada: Shelve it
cd "$STORY/ada"
git stash push -u -m "wip: filter buttons"
git status -s
git stash list
git stash show -p --include-untracked

# --- step 3: Ada: Fix main, then come back
cd "$STORY/ada"
git switch main
perl -pi -e 's/^## Run it$/## Run it (Docker)/' README.md
git commit -am "Mention Docker in the README"
git push
git switch feature/filter
git stash pop
git status -s

# --- step 4: Ada: apply vs pop vs drop
cd "$STORY/ada"
git stash push -m "checkpoint"
git stash apply
git stash list
git stash drop
git stash list
git status -s

# --- step 5: Ada: Finish the feature
cd "$STORY/ada"
git add -A
git commit -m "Add filter state and Filter component"
git lg --all

