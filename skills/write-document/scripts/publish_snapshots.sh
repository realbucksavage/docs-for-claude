#!/usr/bin/env bash
# Commit the snapshots in docs/formats/ to the orphan `assets` branch, which the README
# links to. The branch shares no history with main, so plugin installs do not download it.
# Usage: publish_snapshots.sh [name ...]   (default: every docs/formats/*.png)
# Pushing is left to the caller: git push origin assets
set -euo pipefail

repo="$(git rev-parse --show-toplevel)"
src="$repo/docs/formats"
work="$(mktemp -d)"
trap 'git -C "$repo" worktree remove --force "$work" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT

if git -C "$repo" show-ref --verify --quiet refs/heads/assets; then
  git -C "$repo" worktree add --quiet "$work" assets
elif git -C "$repo" ls-remote --exit-code --heads origin assets >/dev/null 2>&1; then
  git -C "$repo" fetch --quiet origin assets:assets
  git -C "$repo" worktree add --quiet "$work" assets
else
  git -C "$repo" worktree add --quiet --orphan -b assets "$work"
fi

mkdir -p "$work/formats"
if [ $# -eq 0 ]; then
  files=("$src"/*.png)
else
  files=(); for n in "$@"; do files+=("$src/$n.png"); done
fi
for f in "${files[@]}"; do
  [ -f "$f" ] || { echo "missing $f; run snapshot.py first" >&2; exit 1; }
  cp "$f" "$work/formats/"
done

git -C "$work" add formats
if git -C "$work" diff --cached --quiet; then
  echo "snapshots unchanged"
  exit 0
fi
names="$(cd "$work" && git diff --cached --name-only | sed 's#formats/##; s#\.png##' | paste -sd, - | sed 's/,/, /g')"
git -C "$work" commit --quiet -m "Update format snapshots: $names"
git -C "$repo" log --oneline -1 assets
echo "Push with: git push origin assets"
