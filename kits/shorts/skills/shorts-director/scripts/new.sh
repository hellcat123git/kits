#!/usr/bin/env bash
# Create a new Short project: shorts/<slug>/ with a pinned HyperFrames renderer, vendored GSAP and fonts,
# the director runtime, and empty brief/storyboard files. Usage: new.sh <slug> [--root shorts] [--no-install]
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; skill="$(dirname "$here")"
. "$here/versions.env"
slug="${1:?usage: new.sh <slug> [--root shorts] [--no-install]}"; shift
root="shorts"; install=1
while [ $# -gt 0 ]; do case "$1" in --root) root="$2"; shift 2;; --no-install) install=0; shift;; *) echo "unknown arg $1" >&2; exit 2;; esac; done
case "$slug" in *[!a-z0-9-]*|"") echo "slug must be lowercase letters, digits and dashes" >&2; exit 2;; esac
dir="$root/$slug"
[ -e "$dir" ] && { echo "$dir already exists; not touching it" >&2; exit 1; }
mkdir -p "$dir"/{runtime,vendor,fonts,art,audio/sfx,assets,gates,sheets,critique}
cp "$skill/runtime/director.js" "$skill/runtime/director.css" "$dir/runtime/"
cp "$skill/templates/brief.md" "$dir/brief.md"
cp "$skill/templates/storyboard.json" "$dir/storyboard.json"
cp "$skill/templates/index.html" "$dir/index.html"
cat > "$dir/hyperframes.json" <<JSON
{
  "\$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
  "paths": { "blocks": "compositions", "components": "compositions/components", "assets": "assets" },
  "media": { "autoProxy": true }
}
JSON
printf '{ "id": "%s", "name": "%s" }\n' "$slug" "$slug" > "$dir/meta.json"
cat > "$dir/package.json" <<JSON
{
  "name": "short-$slug",
  "private": true,
  "type": "module",
  "devDependencies": { "hyperframes": "$HYPERFRAMES_VERSION", "gsap": "$GSAP_VERSION" },
  "scripts": {
    "preview": "hyperframes preview",
    "check": "hyperframes check --strict --safe-zone shorts",
    "render": "hyperframes render -o render.mp4"
  }
}
JSON
cat > "$dir/.gitignore" <<'GI'
node_modules/
.venv/
.hyperframes/
render*.mp4
audio/beats/
GI
if [ "$install" = 1 ]; then
  ( cd "$dir"
    export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1
    npm install --silent --no-fund --no-audit --save-exact >/dev/null
    # shellcheck disable=SC2086
    npm install --silent --no-fund --no-audit --no-save $FONTSOURCE_PACKAGES >/dev/null
    cp node_modules/gsap/dist/gsap.min.js vendor/
    cp node_modules/gsap/LICENSE.md vendor/GSAP-LICENSE.md 2>/dev/null || true
    if command -v uv >/dev/null; then
      uv venv -q .venv && uv pip install -q --python .venv/bin/python "kokoro-onnx==$KOKORO_ONNX_VERSION" "soundfile==$SOUNDFILE_VERSION"
    else
      python3 -m venv .venv && .venv/bin/pip install -q "kokoro-onnx==$KOKORO_ONNX_VERSION" "soundfile==$SOUNDFILE_VERSION"
    fi )
fi
python3 "$here/sfx.py" "$dir/audio/sfx" >/dev/null
echo "created $dir"
echo "next: fill $dir/brief.md, then follow the shorts-director workflow (storylines -> storyboard -> art -> voice -> build)."
