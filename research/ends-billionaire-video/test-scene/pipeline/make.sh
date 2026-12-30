#!/usr/bin/env bash
# make.sh <shot.json> <toolchain-dir> <work-dir> [stills t1,t2,... | all]
# stills: render only those instants into <work>/sheet.jpg (cheap design loop). all: voice, frames, mix, video, checks.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
shot=$(realpath "$1") tool=$(realpath "$2") work=$(realpath -m "$3") mode=${4:-all}
page=$(node -p "require('$shot').page")
mkdir -p "$work"
[ -f "$work/audio/timing.json" ] && [ "$work/audio/timing.json" -nt "$shot" ] ||
  "$tool/.venv/bin/python" "$here/pipeline/build_audio.py" voice "$shot" "$tool" "$work/audio"
rm -rf "$work/frames"
if [ "$mode" != all ]; then
  PAGE=$page node "$here/render.js" "$work/audio/timing.json" "$work/frames" "$mode"
  n=$(find "$work/frames" -name '*.jpg' | wc -l)
  ffmpeg -y -v error -i "$work/frames/f%05d.jpg" -vf "scale=640:360,tile=2x$(((n + 1) / 2))" -frames:v 1 "$work/sheet.jpg"
  echo "$work/sheet.jpg"
  exit
fi
PAGE=$page node "$here/render.js" "$work/audio/timing.json" "$work/frames"
"$tool/.venv/bin/python" "$here/pipeline/build_audio.py" mix "$shot" "$work/audio" "$work/mix.wav"
ffmpeg -y -v error -framerate 30 -i "$work/frames/f%05d.jpg" -i "$work/mix.wav" -af loudnorm=I=-15:TP=-1.5:LRA=11 \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$work/out.mp4"
"$tool/.venv/bin/python" "$here/pipeline/check.py" "$work/out.mp4" "$shot" || echo "(checks failed: see above)"
echo "$work/out.mp4"
