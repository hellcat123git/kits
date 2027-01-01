#!/usr/bin/env bash
# Writes font.js: the hand lettering (Patrick Hand, SIL Open Font License) as an embedded web font.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$tmp" && npm pack --silent @fontsource/patrick-hand@6.0.2 >/dev/null && tar xzf ./*.tgz
b64=$(base64 -w0 package/files/patrick-hand-latin-400-normal.woff2)
printf 'document.head.insertAdjacentHTML("beforeend","<style>@font-face{font-family:Hand;src:url(data:font/woff2;base64,%s)}</style>");\n' "$b64" > "$here/font.js"
