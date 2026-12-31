"""compose.py <frames_dir> <timing.json> <mix.wav> <out.mp4> [--fps 12]
Draws the floating numbers and word-by-word captions onto the rendered frames and muxes the sound."""
import argparse, glob, json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument("frames"); ap.add_argument("timing"); ap.add_argument("audio"); ap.add_argument("out")
ap.add_argument("--fps", type=int, default=12); ap.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"); args = ap.parse_args()
T = json.load(open(args.timing)); meta = {}
for f in glob.glob(args.frames + "/meta-*.json"): meta.update(json.load(open(f)))
names = sorted(meta); W, H = Image.open(os.path.join(args.frames, names[0])).size; OW, OH = 1920, 1080; K = OW / W
fonts = {}
def font(px): return fonts.setdefault(px, ImageFont.truetype(args.font, px))
def chunks(line):
    out, cur = [], []
    for k, w in enumerate(line["words"]):
        cur.append(k)
        if len(cur) >= 5 or (w[0][-1] in ".?!," and len(cur) >= 2): out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def caption(im, t):
    line = next((l for l in T["lines"] if l["start"] - 0.03 <= t < l["end"] + 0.25), None)
    if not line: return
    at = 0
    for k, w in enumerate(line["words"]):
        if t >= w[1] - 0.04: at = k
    group = next(c for c in chunks(line) if at in c); d = ImageDraw.Draw(im); f = font(64)
    words = [line["words"][k][0].upper() for k in group]; widths = [d.textlength(w, font=f) + 26 for w in words]; x = (OW - sum(widths)) / 2
    for k, w, wd in zip(group, words, widths):
        if k <= at: d.text((x + wd / 2, 975), w, font=f, anchor="mm", fill="#ffd23f" if k == at else "#ffffff", stroke_width=8, stroke_fill="#1a0f0a")
        x += wd
def number(im, x, y, text, colour, age):
    pop = 1.0 if age > 0.4 else max(0.05, 1 - math.exp(-9 * age) * math.cos(14 * age)) + max(0.0, 0.4 - age) * 0.6
    size = max(10, int((118 if len(text) < 4 else 100) * pop))
    f = font(size); pad = size
    d0 = ImageDraw.Draw(im); box = d0.textbbox((0, 0), text, font=f, stroke_width=10)
    layer = Image.new("RGBA", (box[2] - box[0] + pad * 2, box[3] - box[1] + pad * 2))
    d = ImageDraw.Draw(layer); pos = (pad - box[0], pad - box[1])
    d.text(pos, text, font=f, fill=colour); glow = layer.filter(ImageFilter.GaussianBlur(22))
    d.text(pos, text, font=f, fill=colour, stroke_width=9, stroke_fill="#1c1208")
    y = min(max(y - layer.height / 2 + pad * 0.4, 24 - pad), OH - layer.height)
    at = (int(min(max(x - layer.width / 2, -pad / 2), OW - layer.width + pad / 2)), int(y))
    im.alpha_composite(glow, (max(0, at[0]), max(0, at[1]))); im.alpha_composite(layer, (max(0, at[0]), max(0, at[1])))
vignette = Image.new("L", (192, 108), 0)
for yy in range(108):
    for xx in range(192):
        r = math.hypot((xx - 96) / 96, (yy - 50) / 54); vignette.putpixel((xx, yy), int(max(0, min(1, (r - 0.75) / 0.6)) * 110))
vignette = vignette.resize((OW, OH), Image.BILINEAR); shade = Image.new("RGBA", (OW, OH), (20, 8, 4, 0)); shade.putalpha(vignette)
since = {}; prev = None
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(args.fps), "-i", "-", "-i", args.audio,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", args.out], stdin=subprocess.PIPE)
for n in names:
    m = meta[n]; t = m["t"]
    im = Image.open(os.path.join(args.frames, n)).convert("RGBA").resize((OW, OH), Image.LANCZOS); im.alpha_composite(shade)
    keys = {(who, v[2]) for who, v in m["num"].items()}
    for key in list(since):
        if key not in keys: del since[key]
    for who, (x, y, text, colour) in m["num"].items():
        since.setdefault((who, text), t); number(im, x * K, y * K, text, colour, t - since[(who, text)])
    caption(im, t)
    fade = max(0.0, 1 - (T["duration"] - t) / 0.8)
    if fade: im = Image.blend(im, Image.new("RGBA", im.size, (0, 0, 0, 255)), min(1, fade))
    enc.stdin.write(im.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print("wrote", args.out, len(names), "frames")
