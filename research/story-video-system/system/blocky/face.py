"""Draws a character's face (eyes, brows, mouth) as a transparent picture for one expression and mouth shape."""
import os

from PIL import Image, ImageDraw

N = 1024
INK = (38, 20, 22, 255)
# emotion: lid openness, brow inner lift, brow height, mouth curve (+ smile), pupil size
EMOTIONS = {
    "neutral": (0.88, 0.0, 0.0, 0.25, 1.0), "happy": (0.9, 0.15, 0.3, 1.0, 1.05), "sleepy": (0.45, 0.0, -0.1, 0.0, 1.0),
    "shock": (1.18, 0.55, 0.9, -0.2, 0.62), "worry": (1.0, 0.9, 0.35, -0.55, 0.85), "sad": (0.7, 1.0, 0.1, -0.9, 1.0),
    "tease": (0.7, -0.15, 0.25, 0.85, 1.0), "firm": (0.8, -0.8, -0.35, -0.35, 0.95), "shut": (0.0, 0.6, 0.1, -0.4, 1.0)}


def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def stroke(d, pts, width, fill=INK, taper=True):
    for i, (x, y) in enumerate(pts):
        u = i / (len(pts) - 1)
        r = width * (0.35 + 0.65 * (1 - abs(2 * u - 1) ** 2)) / 2 if taper else width / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def eye(img, cx, cy, openness, pupil, iris, side, female, look):
    d = ImageDraw.Draw(img)
    w, h = 118, 100 * openness
    if openness < 0.12:
        stroke(d, bez((cx - w, cy), (cx, cy + 40), (cx + w, cy)), 30)
        return
    mask = Image.new("L", (N, N), 0)
    m = ImageDraw.Draw(mask)
    upper = bez((cx - w, cy + 8), (cx - side * 10, cy - h * 1.55), (cx + w, cy + 8))
    lower = bez((cx + w, cy + 8), (cx, cy + h * 1.25), (cx - w, cy + 8))
    m.polygon(upper + lower, fill=255)
    ball = Image.new("RGBA", (N, N), (255, 252, 250, 255))
    b = ImageDraw.Draw(ball)
    ix, iy = cx + look[0] * 38, cy + 6 + look[1] * 26
    r = 62 * (0.55 + 0.45 * pupil)
    b.ellipse((ix - r, iy - r, ix + r, iy + r), fill=tuple(int(c * 0.45) for c in iris) + (255,))
    b.ellipse((ix - r * 0.86, iy - r * 0.8, ix + r * 0.86, iy + r * 0.9), fill=iris + (255,))
    b.ellipse((ix - r * 0.46, iy - r * 0.52, ix + r * 0.46, iy + r * 0.40), fill=(20, 8, 8, 255))
    b.ellipse((ix - r * 0.62, iy - r * 0.62, ix - r * 0.10, iy - r * 0.10), fill=(255, 255, 255, 255))
    b.ellipse((ix + r * 0.22, iy + r * 0.26, ix + r * 0.48, iy + r * 0.52), fill=(255, 255, 255, 220))
    shade = [(x, y + 26) for x, y in upper]
    b.polygon(upper + shade[::-1], fill=(190, 160, 175, 255))
    img.paste(ball, (0, 0), mask)
    stroke(d, upper, 36)
    stroke(d, lower[4:-4], 10, fill=(120, 70, 60, 255))
    if female:
        tip = upper[0] if side < 0 else upper[-1]
        stroke(d, bez(tip, (tip[0] + side * 30, tip[1] - 6), (tip[0] + side * 46, tip[1] - 38)), 22)


def mouth(d, shape, curve, female, emotion):
    cx, cy = N / 2, 760
    lip = (150, 62, 62, 255) if female else (112, 52, 48, 255)
    inside, tongue, teeth = (74, 18, 24, 255), (214, 92, 96, 255), (255, 250, 244, 255)
    if shape in ("rest", "MBP"):
        if emotion == "shock" and shape == "rest":
            d.ellipse((cx - 40, cy - 28, cx + 40, cy + 48), fill=inside, outline=lip, width=12)
            return
        w = 96 if shape == "rest" else 84
        stroke(d, bez((cx - w, cy - curve * 30), (cx, cy + curve * 62), (cx + w, cy - curve * 30)), 24 if shape == "rest" else 32, fill=lip)
        return
    w, up, down = {"AA": (112, 30, 108), "EE": (142, 22, 52), "OH": (70, 50, 88), "OO": (44, 30, 48), "CON": (96, 16, 40), "FV": (100, 18, 26)}[shape]
    lift = curve * 24
    top = bez((cx - w, cy - lift), (cx, cy - up * 2 + lift), (cx + w, cy - lift))
    bot = bez((cx + w, cy - lift), (cx, cy + down * 2), (cx - w, cy - lift))
    mask = Image.new("L", (N, N), 0)
    ImageDraw.Draw(mask).polygon(top + bot, fill=255)
    fill = Image.new("RGBA", (N, N), inside)
    f = ImageDraw.Draw(fill)
    if shape in ("AA", "EE", "OH"):
        f.ellipse((cx - w * 0.7, cy + down * 0.45, cx + w * 0.7, cy + down * 2.0), fill=tongue)
    if shape in ("EE", "AA", "CON", "FV"):
        f.rectangle((cx - w, cy - up * 2, cx + w, cy - lift - up * 0.25 + (10 if shape == "EE" else 0)), fill=teeth)
    if shape == "EE":
        f.rectangle((cx - w, cy + down * 0.62, cx + w, cy + down * 2), fill=teeth)
    d._image.paste(fill, (0, 0), mask)
    stroke(d, top, 20, fill=lip, taper=False)
    stroke(d, bot, 20, fill=lip, taper=False)
    if shape == "FV":
        stroke(d, bez((cx - 70, cy + 6), (cx, cy + 22), (cx + 70, cy + 6)), 26, fill=(190, 100, 96, 255))


def draw(emotion="neutral", shape="rest", blink=0.0, look=(0.0, 0.0), iris=(150, 92, 42), female=False, brow=(38, 20, 22)):
    openness, inner, height, curve, pupil = EMOTIONS[emotion]
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    openness *= 1 - blink
    for side, cx in ((-1, 330), (1, 694)):
        eye(img, cx, 500, openness, pupil, iris, side, female, look)
        y = 330 - height * 60
        inner_pt = (cx - side * 100, y - inner * 66 + 14)
        outer_pt = (cx + side * 118, y + inner * 22 + 6)
        stroke(d, bez(outer_pt, (cx + side * 10, y - 40), inner_pt), 30 if female else 46, fill=brow + (255,))
    stroke(d, [(512, 610), (524, 640), (506, 650)], 12, fill=(170, 100, 80, 200), taper=False)
    mouth(d, shape, curve, female, emotion)
    if emotion in ("happy", "tease"):
        blush = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        b = ImageDraw.Draw(blush)
        for cx in (250, 774):
            for k in range(3):
                x = cx - 44 + k * 44
                b.line((x, 664, x - 22, 700), fill=(226, 90, 90, 150), width=11)
        img = Image.alpha_composite(img, blush)
    return img


def cached(folder, who, **state):
    os.makedirs(folder, exist_ok=True)
    key = "-".join([who] + [str(state[k]) for k in sorted(state) if k not in ("iris", "female", "brow")])
    key = "".join(c if c.isalnum() or c in "-." else "_" for c in key)
    path = os.path.join(folder, key + ".png")
    if not os.path.exists(path):
        draw(**state).save(path)
    return path
