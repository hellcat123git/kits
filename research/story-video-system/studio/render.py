#!/usr/bin/env python3
"""Render frames of a video. Used locally for preview stills and on the GPU for the full run.

  render.py <video dir> <timing.json> <out dir> [--size 1080x1920] [--samples 48] [--shot NAME] [--at 0.1,0.5,0.9] [--gpu] [--part I/N]
--at renders preview stills at those fractions of each shot; without it every frame is rendered (frame_000123.jpg).
"""
import argparse
import json
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("timing")
ap.add_argument("out")
ap.add_argument("--size", default="1080x1920")
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--shot")
ap.add_argument("--at")
ap.add_argument("--gpu", action="store_true")
ap.add_argument("--part", default="0/1")
args = ap.parse_args()
sys.path.insert(0, os.path.abspath(args.video))
import scenes  # noqa: E402  (lives in the video folder)
from kit import Rig  # noqa: E402

timing = json.load(open(args.timing))
fps = timing["fps"]
os.makedirs(args.out, exist_ok=True)
part, parts = (int(v) for v in args.part.split("/"))


def setup():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.use_denoising = args.samples, True, 0.02, True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 6, 2, 3, 8
    if args.gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    break
            except TypeError:
                continue
        for d in prefs.devices:
            d.use = d.type != "CPU"
        c.device = "GPU"
        c.denoiser = "OPENIMAGEDENOISE"  # the OptiX denoiser cannot start inside Kaggle containers
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in args.size.split("x"))
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94


for shot in timing["shots"]:
    if args.shot and shot["shot"] not in args.shot.split(","):
        continue
    first, last = round(shot["start"] * fps), round(shot["end"] * fps)
    if args.at:
        frames = [first + int(float(f) * (last - first - 1)) for f in args.at.split(",")]
    else:
        frames = [f for f in range(first, last) if f % parts == part]
    frames = [f for f in frames if not os.path.exists(os.path.join(args.out, f"frame_{f:06d}.jpg"))]
    if not frames:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup()
    rig = Rig()
    update = scenes.SHOTS[shot["shot"]](rig)
    dur = shot["end"] - shot["start"]
    for f in frames:
        t0 = time.time()
        update(f / fps - shot["start"], dur, shot["words"])
        bpy.context.scene.render.filepath = os.path.join(args.out, f"frame_{f:06d}.jpg")
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} {shot['shot']} {time.time() - t0:.1f}s", flush=True)
print("DONE", flush=True)
