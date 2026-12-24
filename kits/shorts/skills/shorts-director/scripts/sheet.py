#!/usr/bin/env python3
"""Contact sheets of a render for the critic and the review page.

Usage: sheet.py <project> [--video render.mp4]
Writes sheets/:
  beats-N.png     per beat: start, stressed word, end (3 tiles per row, 4 beats per page), labelled
  seams-N.png     every beat boundary: 0.25 s before, at, 0.25 s after (is something carried across?)
  overview.png    one frame per second, 6 per row
  safe-N.png      stressed-word frames with the Shorts safe box (x 48-888, y 288-1248) drawn in
Labels need ffmpeg's drawtext (fontconfig); without it tiles are unlabelled and listed in sheets/index.json.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile

TW, TH = 270, 480


def has_drawtext():
    r = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return " drawtext " in r


DT = None


def frame(video, t, out, label=None, safe=False):
    vf = [f"scale={TW}:{TH}"]
    if safe:
        k = TW / 1080
        vf.append(f"drawbox=x={48 * k:.0f}:y={288 * k:.0f}:w={840 * k:.0f}:h={960 * k:.0f}:color=red@0.9:t=2")
        vf.append(f"drawbox=x=0:y={1248 * k:.0f}:w={TW}:h={TH - 1248 * k:.0f}:color=red@0.18:t=fill")
    if label and DT:
        txt = re.sub(r"[^A-Za-z0-9 .:#+\-]", "", label)
        vf.append(f"drawtext=text='{txt}':fontcolor=white:fontsize=18:box=1:boxcolor=black@0.65:boxborderw=4:x=6:y=6")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", video, "-frames:v", "1", "-vf", ",".join(vf), out], check=True)


def tile(paths, cols, out, rows=None):
    tmp = tempfile.mkdtemp()
    for i, pth in enumerate(paths):
        shutil.copyfile(pth, os.path.join(tmp, f"{i:04d}.png"))
    rows = rows or (len(paths) + cols - 1) // cols
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "1", "-i", os.path.join(tmp, "%04d.png"), "-vf",
                    f"tile={cols}x{rows}:padding=6:margin=6:color=white", "-frames:v", "1", out], check=True)
    shutil.rmtree(tmp)


def stress_time(b):
    norm = lambda s: re.sub(r"[^a-z0-9%]", "", (s or "").lower())
    for w in b["words"]:
        if b.get("stress") and norm(w["w"]) == norm(b["stress"]):
            return w["start"] + 0.15
    return (b["start"] + b["end"]) / 2


def main():
    global DT
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--video", default="render.mp4")
    a = ap.parse_args()
    p = a.project
    v = os.path.join(p, a.video)
    timing = json.load(open(os.path.join(p, "timing.json")))
    sd = os.path.join(p, "sheets")
    os.makedirs(sd, exist_ok=True)
    for f in os.listdir(sd):
        if f.endswith(".png"):
            os.remove(os.path.join(sd, f))
    DT = has_drawtext()
    tmp = tempfile.mkdtemp()
    index = {"beats": [], "seams": [], "labels": DT}
    beats = timing["beats"]
    tiles, safes = [], []
    for b in beats:
        ts = [("start", b["start"] + 0.12), ("stress", stress_time(b)), ("end", max(b["start"] + 0.2, b["end"] - 0.12))]
        for name, t in ts:
            out = os.path.join(tmp, f"b{b['n']:02d}-{name}.png")
            frame(v, t, out, f"b{b['n']} {name} {t:.1f}s")
            tiles.append(out)
            index["beats"].append({"beat": b["n"], "kind": name, "t": round(t, 2)})
        so = os.path.join(tmp, f"s{b['n']:02d}.png")
        frame(v, ts[1][1], so, f"b{b['n']} {ts[1][1]:.1f}s", safe=True)
        safes.append(so)
    for i in range(0, len(tiles), 12):
        tile(tiles[i:i + 12], 3, os.path.join(sd, f"beats-{i // 12 + 1}.png"))
    for i in range(0, len(safes), 8):
        tile(safes[i:i + 8], 4, os.path.join(sd, f"safe-{i // 8 + 1}.png"))
    seams = []
    for b in beats[1:]:
        for d, name in ((-0.25, "pre"), (0.0, "at"), (0.25, "post")):
            out = os.path.join(tmp, f"seam{b['n']:02d}{name}.png")
            frame(v, b["start"] + d, out, f"{b['n'] - 1}>{b['n']} {name}")
            seams.append(out)
        index["seams"].append({"into_beat": b["n"], "t": b["start"]})
    for i in range(0, len(seams), 12):
        tile(seams[i:i + 12], 3, os.path.join(sd, f"seams-{i // 12 + 1}.png"))
    ov = []
    t = 0.0
    while t < timing["duration"]:
        out = os.path.join(tmp, f"o{int(t * 10):05d}.png")
        frame(v, t, out, f"{t:.0f}s")
        ov.append(out)
        t += 1.0
    tile(ov, 6, os.path.join(sd, "overview.png"))
    shutil.rmtree(tmp)
    index["files"] = {f: ("overview: 1 frame per second, 6 per row" if f == "overview.png" else
                          "safe: Shorts safe box overlaid" if f.startswith("safe") else
                          "seams: 0.25 s before / at / after each cut" if f.startswith("seams") else
                          "beats: start / stressed word / end per beat")
                      for f in sorted(os.listdir(sd)) if f.endswith(".png")}
    index["overview"] = {"file": "overview.png", "every_s": 1.0, "per_row": 6}
    json.dump(index, open(os.path.join(sd, "index.json"), "w"), indent=1)
    print("sheets:", ", ".join(sorted(f for f in os.listdir(sd) if f.endswith(".png"))))


if __name__ == "__main__":
    main()
