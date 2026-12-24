#!/usr/bin/env bash
# Prose + Markdown lint for drafts. Output is advice for the writer and the agent, never a pass/fail gate.
#   lint.sh --init                write .vale.ini and .markdownlint.yaml in the project (once; never overwrites)
#   lint.sh <files...>            Vale (write-good, Readability, ai-tells) + markdownlint-cli2
#   lint.sh --links <files...>    also check links with lychee (only if lychee is installed)
# Pinned: @vale-cli/vale 3.33.1, markdownlint-cli2 0.25.0 (npx, nothing added to package.json). Needs Node >= 22.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VALE="@vale-cli/vale@3.33.1"
MDL="markdownlint-cli2@0.25.0"
links=0
if [ "${1:-}" = --init ]; then
  for f in .vale.ini .markdownlint.yaml; do
    if [ -e "$f" ]; then echo "keep  $f (exists)"; else cp "$HERE/../templates/${f#.}" "$f"; echo "wrote $f"; fi
  done
  grep -qx '.vale/styles/' .gitignore 2>/dev/null || echo '.vale/styles/' >> .gitignore
  npx -y "$VALE" sync 2>&1 | tail -1
  exit "${PIPESTATUS[0]}"
fi
[ "${1:-}" = --links ] && { links=1; shift; }
[ $# -gt 0 ] || { echo "usage: lint.sh [--init | --links] <files...>" >&2; exit 2; }
command -v npx >/dev/null || { echo "lint: npx (Node >= 22) not found; skipping lint. Read references/editing.md instead." >&2; exit 0; }
[ -f .vale.ini ] || { echo "lint: no .vale.ini here; run: $0 --init" >&2; exit 0; }
[ -d .vale/styles/write-good ] || npx -y "$VALE" sync >/dev/null
echo "== vale (advice; ai-tells are warnings, your voice profile wins)"
npx -y "$VALE" --output=line "$@" || true
md=() social=()
for f in "$@"; do case "$(basename "$f")" in x-thread*|linkedin*|social*) social+=("$f") ;; *) md+=("$f") ;; esac; done
echo "== markdownlint${social[*]:+ (skipped social drafts: ${social[*]})}"
[ ${#md[@]} -eq 0 ] || npx -y "$MDL" "${md[@]}" 2>&1 | grep -v -E '^(markdownlint-cli2|Finding|Linting|Summary)' || true
echo "== leftovers"
grep -n -H -E '\[TODO|TODO\(|XXX' "$@" || echo "no TODO markers"
if [ "$links" = 1 ]; then
  echo "== links"
  if command -v lychee >/dev/null; then lychee --no-progress "$@" || true
  else echo "lychee not installed; check links by hand (install: brew install lychee / cargo install lychee)"; fi
fi
exit 0
