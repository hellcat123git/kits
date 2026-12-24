#!/usr/bin/env bash
# check-update.sh - SessionStart hook installed by kits into a project as .kits/check-update.sh.
# At most once a day it asks the kits repo for its newest release tag (one `git ls-remote`, ~1 KB) and,
# if newer than kits.lock, prints ONE line that the agent sees. Never installs anything itself.
# Silent when offline, when up to date, or when KITS_NO_CHECK=1.
[ "${KITS_NO_CHECK:-0}" = 1 ] && exit 0
dir="${CLAUDE_PROJECT_DIR:-$(pwd)}"
lock="$dir/kits.lock"
[ -f "$lock" ] || exit 0
cache="$dir/.kits/.last-check"
now=$(date +%s)
if [ -f "$cache" ] && [ $(( now - $(stat -c %Y "$cache" 2>/dev/null || stat -f %m "$cache" 2>/dev/null || echo 0) )) -lt 86400 ]; then
  latest=$(cat "$cache")
else
  repo=$(sed -n 's/.*"kits_repo": *"\([^"]*\)".*/\1/p' "$lock" | head -1)
  [ -n "$repo" ] || exit 0
  latest=$(timeout 5 git ls-remote --tags --refs "$repo" 'refs/tags/v*' 2>/dev/null \
    | sed 's#.*refs/tags/v##' | sort -t. -k1,1n -k2,2n -k3,3n | tail -1)
  [ -n "$latest" ] || exit 0
  mkdir -p "$dir/.kits" && printf '%s' "$latest" > "$cache"
fi
have=$(sed -n 's/.*"source_version": *"\([^"]*\)".*/\1/p' "$lock" | head -1)
[ -z "$have" ] && exit 0
newest=$(printf '%s\n%s\n' "$have" "$latest" | sort -t. -k1,1n -k2,2n -k3,3n | tail -1)
if [ "$newest" != "$have" ]; then
  echo "kits: update available ($have -> $latest). Tell the user; if they agree, get the kits repo at v$latest and run: scripts/kits sync --target \"$dir\" --dry-run"
fi
exit 0
