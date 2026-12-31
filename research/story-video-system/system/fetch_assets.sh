#!/usr/bin/env bash
# fetch_assets.sh <dest>: every third-party file the video uses, all CC0, from pinned commits or Poly Haven's API.
set -euo pipefail
d="$1"; here="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$d/vrm" "$d/anim" "$d/ph"
for n in HairSample_Male Sendagaya_Shino Sakurada_Fumiriya; do   # CC0 per each file's own VRM metadata (VRoid samples)
  [ -s "$d/vrm/$n.vrm" ] || curl -sSf -m 600 -o "$d/vrm/$n.vrm" "https://raw.githubusercontent.com/madjin/vrm-samples/e16eb187100149a315ad92c3c9968f1d5baa6c7d/vroid/beta/$n.vrm"
done
base="https://raw.githubusercontent.com/J-Ponzo/gltf-universal-animation-library/e24c23cf2a1323488a3faa226ea7ea21f644b73e/glTF"   # Quaternius Universal Animation Library, CC0
[ -s "$d/anim/ual.gltf" ] || curl -sSf -m 600 -o "$d/anim/ual.gltf" "$base/AnimationLibrary_Godot_Standard.gltf"
[ -s "$d/anim/AnimationLibrary_Godot_Standard.bin" ] || curl -sSf -m 600 -o "$d/anim/AnimationLibrary_Godot_Standard.bin" "$base/AnimationLibrary_Godot_Standard.bin"
python3 "$here/fetch_polyhaven.py" "$d/ph" model:painted_wooden_table model:painted_wooden_chair_01 model:painted_wooden_cabinet model:potted_plant_02 \
  model:ceramic_vase_01 model:ceramic_vase_03 model:carrot_cake model:brass_pan_01 model:wooden_cutting_board model:food_apple_01 model:alarm_clock_01 hdri:artist_workshop
