#!/usr/bin/env bash
# Writes fonts.js: three open-licence (SIL OFL) typefaces as embedded web fonts.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); tmp=$(mktemp -d); cd "$tmp"; echo "const FONTS={};" > fonts.js
add() { mkdir "$1"; (cd "$1" && npm pack --silent "@fontsource/$2@$3" >/dev/null && tar xzf ./*.tgz); printf 'FONTS.%s="data:font/woff2;base64,%s";\n' "$1" "$(base64 -w0 "$1/package/files/$2-latin-400-normal.woff2")" >> fonts.js; }
add Comic bangers 5.2.8; add Story berkshire-swash 5.2.8; add Pixel press-start-2p 5.2.7
cp fonts.js "$here/fonts.js"
