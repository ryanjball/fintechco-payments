#!/bin/sh
# Reset the repo to a clean main before each demo run.
# Remote PRs and branches created during a run must be closed/deleted by hand.
set -e
cd "$(dirname "$0")/.."

git checkout -q main
git fetch -q origin
git reset -q --hard origin/main
git clean -fdq

# Remove worktrees left by parallel sessions.
for wt in $(git worktree list --porcelain | awk '/^worktree /{print $2}' | tail -n +2); do
  git worktree remove --force "$wt" || true
done
git worktree prune

# Delete local branches other than main and the fallback.
git for-each-ref --format='%(refname:short)' refs/heads \
  | grep -v -x -e main -e pay-142-fallback \
  | xargs -r git branch -D

rm -f .claude/audit.log
echo "Demo reset: on clean main."
git status --short --branch
