#!/usr/bin/env bash
# gh-scout.sh - token-efficient GitHub discovery. Needs: bash, curl, jq, git.
# Works without a token (search API: ~10-30 req/min). Set GITHUB_TOKEN for higher limits.
#
#   gh-scout.sh search "q1" "q2" ...   narrow repo searches, merged + deduped, ranked by stars
#   gh-scout.sh meta OWNER/NAME ...    batched metadata (stars, pushed, archived, license) - 1 call per 5 repos
#   gh-scout.sh score OWNER/NAME ...   meta + mechanical rubric score (recency, velocity, forks ratio, license)
#   gh-scout.sh code "query"           code search, e.g. 'filename:SKILL.md hackathon'
#   gh-scout.sh readme OWNER/NAME [BYTES]   README head (default 6000 bytes) via raw.githubusercontent
#   gh-scout.sh headings OWNER/NAME    README headings only (cheapest overview)
#   gh-scout.sh tree OWNER/NAME [GREP] file list via tree-only clone (no blobs), optional grep filter
#   gh-scout.sh file OWNER/NAME PATH [BYTES] one file from the default branch
#   gh-scout.sh tags OWNER/NAME [N]    latest tags (versions), newest first
#
# Query tips: keep each query 1-3 words + qualifiers. Never chain "a b OR c d" (OR binds single
# tokens and silently drops results). Quote phrases or run several narrow queries instead.
set -uo pipefail

API=https://api.github.com
AUTH=()
[ -n "${GITHUB_TOKEN:-}" ] && AUTH=(-H "Authorization: Bearer $GITHUB_TOKEN")
CACHE="${KITS_CACHE:-${TMPDIR:-/tmp}/kits-gh-cache}"
mkdir -p "$CACHE"

die() { echo "gh-scout: $*" >&2; exit 1; }
need() { command -v "$1" >/dev/null || die "missing $1"; }
need curl; need jq

gh_search() { # endpoint query [extra curl args...]
  local ep="$1" q="$2"; shift 2
  local out
  out=$(curl -s -m 20 -G "$API/search/$ep" "${AUTH[@]}" -H 'Accept: application/vnd.github+json' \
        --data-urlencode "q=$q" "$@")
  if echo "$out" | jq -e '.message? // empty' >/dev/null 2>&1; then
    echo "gh-scout: search failed for [$q]: $(echo "$out" | jq -r .message | head -c 160)" >&2
    echo '{"items":[]}'
  else
    echo "$out"
  fi
  sleep "${KITS_GH_SLEEP:-2}"   # stay under the search rate limit
}

TRIM='{r:.full_name,s:.stargazers_count,f:.forks_count,p:(.pushed_at//"")[0:10],c:(.created_at//"")[0:10],a:.archived,l:(.license.spdx_id//null),t:((.topics//[])[0:5]),d:((.description//"")|.[0:100])}'

cmd_search() {
  [ $# -ge 1 ] || die "search needs at least one query"
  for q in "$@"; do gh_search repositories "$q" -d per_page="${KITS_PER_PAGE:-30}" -d sort=stars; done \
    | jq -s -c "[.[].items[]?] | group_by(.full_name) | map(.[0]) | sort_by(-.stargazers_count) | .[] | $TRIM"
}

cmd_meta() {
  [ $# -ge 1 ] || die "meta needs OWNER/NAME"
  local batch=() r
  flush() {
    [ ${#batch[@]} -eq 0 ] && return
    local q=""; for r in "${batch[@]}"; do q+="repo:$r "; done
    gh_search repositories "$q" -d per_page=100 | jq -c ".items[]? | $TRIM"
    batch=()
  }
  for r in "$@"; do batch+=("$r"); [ ${#batch[@]} -ge 5 ] && flush; done
  flush
}

cmd_score() {
  local now; now=$(date -u +%s)
  cmd_meta "$@" | jq -c --argjson now "$now" '
    def days(d): if d == "" then 9999 else (($now - (d + "T00:00:00Z" | fromdateiso8601)) / 86400 | floor) end;
    (days(.p)) as $dp | (days(.c)) as $dc |
    (if $dp < 30 then 3 elif $dp < 90 then 2 elif $dp < 365 then 1 else 0 end) as $rec |
    ((.s / ((([$dc,30]|max)) / 30)) ) as $vel |
    (if .s > 1000 and (.f / ([.s,1]|max)) < 0.02 then "LOW_FORKS" else null end) as $flag |
    (if .l == null or .l == "NOASSERTION" then 0
     elif (.l|test("^(MIT|Apache-2.0|BSD|ISC|0BSD|Unlicense)")) then 3
     elif (.l|test("^(MPL|LGPL)")) then 2 else 1 end) as $lic |
    . + {days_since_push:$dp, stars_per_month:($vel|floor), recency:$rec, license_score:$lic,
         mech_score:($rec + $lic + (if $vel > 500 then 3 elif $vel > 100 then 2 elif $vel > 10 then 1 else 0 end)),
         flags:([ (if .a then "ARCHIVED" else empty end), (if $dp > 540 then "STALE_18M" else empty end),
                  (if $flag then $flag else empty end),
                  (if $dc < 60 and .s > 5000 then "YOUNG_HIGH_STARS" else empty end),
                  (if $lic == 0 then "NO_LICENSE" else empty end) ])}'
}

cmd_code() {
  [ $# -ge 1 ] || die "code needs a query"
  gh_search code "$1" -d per_page="${KITS_PER_PAGE:-20}" \
    | jq -c '.total_count as $t | ("total=\($t)"), (.items[]? | {r:.repository.full_name, path})'
}

raw() { curl -s -m 20 -f "https://raw.githubusercontent.com/$1/HEAD/$2"; }

cmd_readme() {
  local repo="${1:?OWNER/NAME}" bytes="${2:-6000}" f
  for f in README.md readme.md README.MD README.rst README; do
    if raw "$repo" "$f" > "$CACHE/readme.$$" 2>/dev/null; then
      head -c "$bytes" "$CACHE/readme.$$"; echo
      echo "[readme: $(wc -c < "$CACHE/readme.$$") bytes total, showed $bytes]" >&2
      rm -f "$CACHE/readme.$$"; return 0
    fi
  done
  rm -f "$CACHE/readme.$$"; die "no README found for $repo"
}

cmd_headings() {
  local repo="${1:?OWNER/NAME}"
  raw "$repo" README.md | grep -nE '^#{1,3} ' | head -60 || die "no README.md for $repo"
}

cmd_tree() {
  need git
  local repo="${1:?OWNER/NAME}" filt="${2:-}" d="$CACHE/tree-${1//\//__}"
  if [ ! -d "$d/.git" ]; then
    git clone -q --depth=1 --filter=blob:none --no-checkout "https://github.com/$repo" "$d" 2>/dev/null \
      || die "clone failed for $repo"
  fi
  if [ -n "$filt" ]; then git -C "$d" ls-tree -r --name-only HEAD | grep -E "$filt"
  else git -C "$d" ls-tree -r --name-only HEAD | head -"${KITS_TREE_MAX:-300}"; fi
}

cmd_file() {
  local repo="${1:?OWNER/NAME}" path="${2:?PATH}" bytes="${3:-8000}"
  raw "$repo" "$path" | head -c "$bytes" || die "cannot read $repo/$path"
}

cmd_tags() {
  need git
  git ls-remote --tags --refs --sort=-v:refname "https://github.com/${1:?OWNER/NAME}" 2>/dev/null \
    | head -"${2:-5}" | awk '{sub("refs/tags/","",$2); print $2, substr($1,1,12)}'
}

sub="${1:-}"; shift || true
case "$sub" in
  search) cmd_search "$@" ;;
  meta) cmd_meta "$@" ;;
  score) cmd_score "$@" ;;
  code) cmd_code "$@" ;;
  readme) cmd_readme "$@" ;;
  headings) cmd_headings "$@" ;;
  tree) cmd_tree "$@" ;;
  file) cmd_file "$@" ;;
  tags) cmd_tags "$@" ;;
  ""|-h|--help|help) sed -n '2,20p' "$0" ;;
  *) die "unknown command: $sub (try --help)" ;;
esac
