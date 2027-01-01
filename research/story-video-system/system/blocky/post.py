#!/usr/bin/env python3
"""Glow, grade, vignette, word captions and sound.  post.py <frames> <timing.json> <mix.wav> <out.mp4> [--fps 12] [--end 11.35]"""
import argparse
import json
import os
import subprocess

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument("frames"); ap.add_argument("timing"); ap.add_argument("audio"); ap.add_argument("out")
ap.add_argument("--fps", type=int, default=12); ap.add_argument("--end", type=float, default=11.35)
args = ap.parse_args()
T = json.load(open(args.timing))
W, H = 1080, 1920
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 66)

# caption chunks: up to four words, broken at punctuation
chunks = []
for line in T["lines"]:
    cur = []
    for i, (word, t) in enumerate(line["words"]):
        cur.append((word, t))
        if len(cur) == 4 or word[-1] in ".?!," or i == len(line["words"]) - 1:
            chunks.append([cur, line["end"]]); cur = []
for a, b in zip(chunks, chunks[1:]):
    a[1] = min(a[1] + 0.35, b[0][0][1])

vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: int(max(0, v - 120) * 0.85))
black = Image.new("RGB", (W, H), "black")


def caption(img, t):
    for words, end in chunks:
        if not words[0][1] <= t < end:
            continue
        d = ImageDraw.Draw(img)
        rows, row = [], []
        for w in words:
            if row and d.textlength(" ".join(x for x, _ in row + [w]), font=font) > W - 120:
                rows.append(row); row = []
            row.append(w)
        rows.append(row)
        current = max((s for _, s in words if s <= t), default=words[0][1])
        for k, row in enumerate(rows):
            x = (W - d.textlength(" ".join(x for x, _ in row), font=font)) / 2
            for word, start in row:
                d.text((x, 1370 + k * 84), word, font=font, fill=(255, 210, 40) if start == current else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
                x += d.textlength(word + " ", font=font)


p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(args.fps), "-i", "-",
                      "-t", str(args.end), "-i", args.audio, "-r", "24", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                      "-af", f"afade=t=out:st={args.end - 0.25}:d=0.25,loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", args.out], stdin=subprocess.PIPE)
for f in range(int(args.end * args.fps)):
    img = Image.open(os.path.join(args.frames, f"f-{f:05d}.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
    small = img.resize((W // 8, H // 8))
    bright = small.point(lambda v: max(0, v - 165) * 2).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    img = ImageChops.screen(img, ImageEnhance.Brightness(bright).enhance(0.6))
    img = ImageEnhance.Color(img).enhance(1.12).filter(ImageFilter.UnsharpMask(radius=1.6, percent=60))
    img.paste(black, (0, 0), vig)
    caption(img, f / args.fps)
    p.stdin.write(img.tobytes())
p.stdin.close()
assert p.wait() == 0
print("wrote", args.out)
