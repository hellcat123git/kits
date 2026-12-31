#!/usr/bin/env bash
# review.sh <assets> <timing.json> <workdir>: one still per shot + numbered contact sheets for the critic agents.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; py="${BPY_PYTHON:-python3}"
rm -rf "$3/stills"; "$py" "$here/director.py" "$1" "$2" "$3/stills" --stills --size 640x360 --samples 8 > "$3/stills.log" 2>&1 || { tail -20 "$3/stills.log"; exit 1; }
"$py" "$here/sheet.py" "$3/stills" "$3/sheet"; echo "$(grep -c '^FRAME' "$3/stills.log") shots; sheets: $3/sheet-*.png"
