#!/usr/bin/env python3
"""cutouts.py <folder for downloads> : builds assets.js for the collage sample.
Downloads three public-domain pictures from The Met's Open Access collection (see CREDITS.md), cuts them out the way scissors
would, tints them, and renders a copper penny and paper textures. Needs numpy, pillow, scipy."""
import base64, io, json, os, sys, urllib.request
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
src = sys.argv[1]; os.makedirs(src, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(4); A = {}


def picture(i, width):
    p = f"{src}/{i}.jpg"
    if not os.path.exists(p):
        get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "kits-research/1.0 (command-line script)"}), timeout=60).read()
        o = json.loads(get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}")); assert o["isPublicDomain"], i
        open(p, "wb").write(get(o["primaryImage"]))
    im = Image.open(p).convert("RGB"); return im.resize((width, im.height * width // im.width), Image.LANCZOS)


def save(name, im, q=88):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q); A[name] = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode(); im.save(f"{src}/cut-{name}.png"); print(name, im.size, len(b.getvalue()) // 1024, "KB")


def smooth(n, s): x = nd.gaussian_filter(rng.standard_normal(n), s); return x / np.abs(x).max()


def paper_cut(im, mask, edge=9, rough=2.2):
    """A cut-out with a white paper edge, slightly uneven, and its own alpha."""
    pad = edge * 3; m = np.pad(np.asarray(mask, float) / 255, pad); d = nd.distance_transform_edt(m < .5); wob = nd.gaussian_filter(rng.standard_normal(m.shape), 7); wob *= rough / wob.std()
    a = np.where(d < 1, 1, np.clip(edge + wob - d + .5, 0, 1)); lab, n = nd.label(a > .5); a = a * (lab == 1 + np.argmax(nd.sum(a, lab, range(1, n + 1)))); rgb = np.pad(np.asarray(im, float), ((pad, pad), (pad, pad), (0, 0))); inside = np.clip(1.5 - d, 0, 1)[..., None]
    white = 246 + nd.gaussian_filter(rng.standard_normal(m.shape), 1)[..., None] * 10 * np.array([1, 1, 1.0]) - np.array([0, 4, 16])
    out = rgb * inside + white * (1 - inside); im = Image.fromarray(np.dstack([np.clip(out, 0, 255), a * 255]).astype("uint8"), "RGBA"); return im.crop(im.getchannel("A").getbbox())


def halftone(im, cell=6, amount=.35):
    g = np.asarray(im.convert("L"), float) / 255; y, x = np.mgrid[:g.shape[0], :g.shape[1]]; u, v = (x + y) / cell * 2.2, (x - y) / cell * 2.2; dots = (np.cos(u) + np.cos(v)) / 4 + .5
    k = np.clip((g - dots) * 4 + .5, 0, 1)[..., None]; return Image.fromarray(np.clip(np.asarray(im, float) * (1 - amount + amount * k * 1.25), 0, 255).astype("uint8"))


def duo(im, dark, light):
    g = np.asarray(im.convert("L"), float); lo, hi = np.percentile(g, [2, 98]); g = np.clip((g - lo) / (hi - lo), 0, 1)[..., None]; return Image.fromarray((np.array(dark) * (1 - g) + np.array(light) * g).astype("uint8"))


# the harbour of Le Havre in 1856: sky cut away by walking down from the top edge until the picture gets darker
im = picture(285467, 2000); w, h = im.size; im = im.crop((45, 45, w - 45, h - 60)); g = nd.gaussian_filter(np.asarray(im.convert("L"), float), 2); H, W = g.shape
sky = nd.gaussian_filter1d(np.percentile(g[:300], 60, axis=0), 120); solid = g < sky - 26; solid = nd.binary_opening(solid, iterations=3); solid[int(H * .62):] = True
lab, n = nd.label(solid); solid = lab == lab[H - 5, W // 2]; solid = nd.binary_fill_holes(nd.binary_closing(np.pad(solid, 40), iterations=22)[40:-40, 40:-40]); solid = nd.gaussian_filter(solid.astype(float), 6) > .5
save("town", paper_cut(halftone(duo(im, (38, 30, 58), (255, 214, 160))), Image.fromarray((solid * 255).astype("uint8"))), 84)


def ship(i, name, pts, scale, width=1500):
    full = picture(i, width); k = width / (full.width and Image.open(f"{src}/{i}.jpg").width); pts = [(x / scale * k, y / scale * k) for x, y in pts]
    m = Image.new("L", full.size); ImageDraw.Draw(m).polygon(pts, fill=255); box = m.getbbox(); save(name, paper_cut(halftone(full, 5, .16), m).copy()); return full


a = ship(769236, "cloud", [(373, 177), (255, 46), (196, 34), (190, 32), (170, 32), (165, 50), (140, 78), (118, 88), (116, 140), (112, 200), (124, 211), (296, 211), (346, 190)], 330 / 2872)
ship(765684, "gale", [(70, 200), (105, 188), (192, 58), (212, 56), (252, 42), (268, 42), (284, 68), (308, 84), (326, 96), (344, 168), (338, 232), (296, 238), (156, 236), (112, 222), (74, 208)], 330 / 3112)
sea = a.crop((int(a.width * .06), int(a.height * .632), int(a.width * .94), int(a.height * .84))).resize((2300, 420), Image.LANCZOS)
for k, (dark, light) in enumerate([((18, 62, 92), (150, 208, 208)), ((12, 46, 78), (110, 184, 196)), ((8, 32, 60), (80, 158, 180))]):  # torn strips of sea with a scalloped top
    s = duo(sea, dark, light); x = np.arange(2300); top = 70 - 34 * np.abs(np.sin(x / 2300 * np.pi * (9 + k))) ** .8 + 7 * smooth(2300, 14) + 5 * smooth(2300, 3); y = np.mgrid[:420, :2300][0]; save(f"sea{k}", paper_cut(halftone(s, 6, .25), Image.fromarray(((y > top) * 255).astype("uint8")), 7, 2.6).crop((20, 0, 2320, 400)))

# a copper penny: a height map lit from the top left
N = 560; y, x = np.mgrid[:N, :N]; r = np.hypot(x - N / 2, y - N / 2); z = np.where(r < 262, 0, -40.0) + 26 * np.clip(1 - np.abs(r - 248) / 12, 0, 1)
t = Image.new("L", (N, N)); d = ImageDraw.Draw(t); F = f"{here}/../studio/fonts/bricolage-grotesque-latin-800-normal.woff2"; f = ImageFont.truetype(F, 300); d.text((N / 2, N / 2 + 4), "1", font=f, fill=255, anchor="mm")
for k, ch in enumerate("ONE PENNY * ONE PENNY * "): # lettering around the edge
    q = Image.new("L", (80, 80)); ImageDraw.Draw(q).text((40, 40), ch, font=ImageFont.truetype(F, 46), fill=255, anchor="mm"); an = k / 24 * 360; q = q.rotate(-an, Image.BICUBIC); t.paste(255, (int(N / 2 + 205 * np.sin(np.radians(an)) - 40), int(N / 2 - 205 * np.cos(np.radians(an)) - 40)), q)
z += nd.gaussian_filter(np.asarray(t, float) / 255, 2.2) * 22 + nd.gaussian_filter(rng.standard_normal((N, N)), 2) * 3 + nd.gaussian_filter(rng.standard_normal((N, N)), .8) * .8; gy, gx = np.gradient(nd.gaussian_filter(z, 1.1)); nz = 1 / np.sqrt(1 + (gx * .55) ** 2 + (gy * .55) ** 2)
lit = np.clip((-gx * .55 * -.5 * -1 + gy * .55 * -.62 * -1 + .66) * nz, 0, 1); lit = np.clip((gx * .55 * .5 + gy * .55 * .62 + .66) * nz, 0, 1.2); sheen = np.exp(-(((x - N * .36) + (y - N * .3)) / 190) ** 2) * .22; pat = nd.gaussian_filter(rng.standard_normal((N, N)), 40); pat /= np.abs(pat).max()
c = np.array([196, 104, 58.0]) * (lit[..., None] * 1.25 + sheen[..., None]) + np.array([-10, 14, 16]) * pat[..., None] + np.clip(lit - .9, 0, 1)[..., None] * 260; al = np.clip(262 - r, 0, 1) * 255; coin = Image.fromarray(np.dstack([np.clip(c, 0, 255), al]).astype("uint8"), "RGBA"); save("penny", coin.resize((420, 420), Image.LANCZOS), 90)
# paper: fibres and soft mottling, to multiply over flat colour
n = nd.gaussian_filter(rng.standard_normal((700, 1100)), 1.1) * 1.6 + nd.gaussian_filter(rng.standard_normal((700, 1100)), (.6, 5)) * 2 + nd.gaussian_filter(rng.standard_normal((700, 1100)), 40) * 50; save("paper", Image.fromarray(np.clip(238 + n * 11, 150, 255).astype("uint8")).convert("RGB"), 82)
A["font"] = "data:font/woff2;base64," + base64.b64encode(open(F, "rb").read()).decode()
open(f"{here}/assets.js", "w").write("const ASSETS=" + json.dumps(A) + ";\n")
