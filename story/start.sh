# Source me:  source story/start.sh
# Creates an isolated sandbox so the tutorial NEVER touches your real git config or repos.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
export ROOT
export STORY="$ROOT/sandbox"
mkdir -p "$STORY"
export GIT_CONFIG_GLOBAL="$STORY/.gitconfig"   # sandbox-only "global" config
export GIT_CONFIG_NOSYSTEM=1
export GIT_PAGER=cat
[ -f "$GIT_CONFIG_GLOBAL" ] || cp "$ROOT/story/gitconfig" "$GIT_CONFIG_GLOBAL"
echo "git-story ready. ROOT=$ROOT"
echo "sandbox   = $STORY   (Ada: \$STORY/ada, Linus: \$STORY/linus, GitHub: \$STORY/github.git)"
