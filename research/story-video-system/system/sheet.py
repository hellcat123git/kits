"""sheet.py <stills_dir> <out_prefix>: numbered contact sheets (3x4) of every shot, with each shot's intent, for review."""
import glob, json, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, __file__.rsplit("/", 1)[0]); from shots import SHOTS
files = sorted(glob.glob(sys.argv[1] + "/shot-*.png")); font = ImageFont.load_default(size=15)
for p in range(0, len(files), 12):
    sheet = Image.new("RGB", (640 * 3, 400 * 4), "black"); d = ImageDraw.Draw(sheet)
    for n, f in enumerate(files[p:p + 12]):
        i = int(f[-7:-4]); x, y = (n % 3) * 640, (n // 3) * 400
        sheet.paste(Image.open(f).convert("RGB").resize((640, 360)), (x, y))
        s = SHOTS[i]; num = " | number: " + ", ".join(f"{k} {v[0]}" for k, v in s["num"].items()) if s["num"] else ""
        d.text((x + 6, y + 364), textwrap.shorten(f"#{i} {s['set']} {s['cam']['size']}: {s['note']}{num}", 88), fill="white", font=font)
    sheet.save(f"{sys.argv[2]}-{p // 12:02d}.png")
