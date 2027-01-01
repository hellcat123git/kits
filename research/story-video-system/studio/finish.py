#!/usr/bin/env python3
"""finish.py <video dir> <work dir> <frames dir> <out.mp4>: captions, on-screen numbers, sound design, music, loudness."""
import glob, json, math, multiprocessing, os, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

video, work, frames, out = sys.argv[1:5]
sys.path.insert(0, os.path.abspath(video))
from beats import FOLD, GROW, beats  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "bricolage-grotesque-latin-800-normal.woff2")
T = json.load(open(os.path.join(work, "timing.json")))
FPS = T["fps"]
YELLOW, WHITE, DARK = (255, 196, 40), (255, 255, 255), (8, 10, 24)
_fonts = {}


def font(n):
    return _fonts.setdefault(n, ImageFont.truetype(FONT, n))


def pop(x):
    x = max(0.0, min(1.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def height_text(folds):
    m = 0.0001 * 2 ** folds
    if m < 0.01:
        return f"{m * 1000:.1f} mm" if m < 0.001 else f"{m * 1000:.0f} mm"
    if m < 1:
        return f"{m * 100:.1f} cm" if m < 0.095 else f"{m * 100:.0f} cm"
    if m < 1000:
        return f"{m:.1f} m" if m < 10 else f"{m:,.0f} m"
    return f"{m / 1000:.1f} km" if m < 9500 else f"{m / 1000:,.0f} km"


def text_sprite(text, size, color, stroke=8):
    f = font(size)
    box = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (box[2] - box[0] + 24, box[3] - box[1] + 24))
    d = ImageDraw.Draw(im)
    d.text((12 - box[0], 18 - box[1]), text, font=f, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
    im = im.filter(ImageFilter.GaussianBlur(5))
    ImageDraw.Draw(im).text((12 - box[0], 12 - box[1]), text, font=f, fill=color, stroke_width=stroke, stroke_fill=DARK)
    return im


def place(canvas, sprite, cx, cy, scale=1.0):
    if scale != 1.0:
        sprite = sprite.resize((max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale))), Image.LANCZOS)
    canvas.alpha_composite(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)))


def chunks(say, end):
    """Caption groups of up to three words, broken at punctuation."""
    out, cur = [], []
    for w, t in say:
        if cur and font(92).getlength(" ".join(x for x, _ in cur + [(w, t)]).upper()) > 840:
            out.append(cur)
            cur = []
        cur.append((w, t))
        if w[-1] in ".,?!…" or len(cur) == 3:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [(g, g[0][1], out[i + 1][0][1] if i + 1 < len(out) else end) for i, g in enumerate(out)]


def caption(canvas, shot, t):
    for group, start, stop in chunks(shot["say"], shot["end"]):
        if start - 0.05 <= t < stop - 0.05:
            size = 92
            while True:
                sprites = [text_sprite(w.upper(), size, YELLOW if t >= at - 0.03 and (k + 1 == len(group) or t < group[k + 1][1] - 0.03) else WHITE) for k, (w, at) in enumerate(group)]
                total = sum(s.width for s in sprites) + 4 * (len(sprites) - 1)
                if total <= 960 or size <= 56:
                    break
                size -= 6
            s = 0.86 + 0.14 * pop((t - start + 0.05) / 0.18)
            x = 540 - total * s / 2
            for sp in sprites:
                place(canvas, sp, x + sp.width * s / 2, 1390, s)
                x += (sp.width + 4) * s
            return


def counter(canvas, shot, t):
    name, rel, dur = shot["shot"], t - shot["start"], shot["end"] - shot["start"]
    words = shot["words"]
    b = beats(name, dur, words)
    big = small = None
    since = rel
    if name == "moon_hook":  # the opening image stays clean; the captions carry the claim
        return
    elif name == "desk":
        big, small = "1 SHEET", "0.1 mm thick"
    elif name == "folding":
        n = sum(1 for c in b if rel >= c + FOLD)
        big, small = f"FOLD {n}", f"{2 ** n} LAYER{'S' if n else ''}"
        since = rel - (b[n - 1] + FOLD) if n else rel
    elif name == "record":
        n = GROW[name][3] + sum(1 for c in b if rel >= c)
        big, small = "WORLD RECORD", f"{n} FOLDS"
        since = rel - max([c for c in b if rel >= c] or [-9])
    else:
        passed = [c for c in b if rel >= c + 0.08]
        n = GROW[name][3] + len(passed)
        big, small = f"FOLD {n}", height_text(n)
        since = rel - passed[-1] - 0.08 if passed else 1.0
    place(canvas, text_sprite(big, 82, WHITE), 540, 250, 1 + 0.07 * max(0, 1 - since / 0.16))
    size = 132
    while font(size).getlength(small) > 820:
        size -= 6
    place(canvas, text_sprite(small, size, YELLOW, 10), 540, 385, 1 + 0.12 * max(0, 1 - since / 0.2))


# ------------------------------------------------------------------ picture
vignette = Image.new("L", (270, 480), 0)
ImageDraw.Draw(vignette).ellipse((-70, -60, 340, 540), fill=255)
vignette = vignette.filter(ImageFilter.GaussianBlur(45)).resize((1080, 1920)).point(lambda v: 150 + v * 105 // 255)
vignette = Image.merge("RGB", (vignette,) * 3)


def picture(index, t, shot):
    im = Image.open(os.path.join(frames, f"frame_{index:06d}.jpg")).convert("RGB")
    if im.size != (1080, 1920):
        im = im.resize((1080, 1920), Image.LANCZOS)
    age = t - shot["start"]
    s = 1 + 0.05 * max(0.0, 1 - (shot["end"] - t) / 1.6) ** 1.3  # a slow push keeps the end of a shot alive
    if shot is not T["shots"][0] and age < 0.28:  # a small push on every cut
        s *= 1 + 0.09 * (1 - age / 0.28) ** 2
    if s > 1:
        w, h = 1080 / s, 1920 / s
        im = im.resize((1080, 1920), Image.BICUBIC, box=((1080 - w) / 2, (1920 - h) / 2, (1080 + w) / 2, (1920 + h) / 2))
    small = im.resize((270, 480), Image.BILINEAR)
    glow = small.point(lambda v: max(0, v - 190) * 2).filter(ImageFilter.GaussianBlur(7)).resize((1080, 1920), Image.BILINEAR)
    im = ImageChops.screen(im, glow.point(lambda v: v * 6 // 10))
    im = ImageChops.multiply(im, vignette).convert("RGBA")
    counter(im, shot, t)
    caption(im, shot, t)
    return im.convert("RGB")


# ------------------------------------------------------------------ sound
SR = 48000
rng = np.random.default_rng(5)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.clip(t / attack, 0, 1) * np.exp(-np.maximum(0, t - attack) / decay)


def lowpass(x, hz):
    a = math.exp(-2 * math.pi * hz / SR)
    y, last = np.empty_like(x), 0.0
    for i, v in enumerate(x):
        last = (1 - a) * v + a * last
        y[i] = last
    return y


def paper_flip():
    n = int(0.28 * SR)
    x = lowpass(rng.standard_normal(n), 5200) - lowpass(rng.standard_normal(n), 900)
    t = np.arange(n) / SR
    return x * (env(n, 0.02, 0.05) + 0.7 * np.exp(-((t - 0.17) / 0.018) ** 2)) * 0.5


def whoosh(sec=0.45):
    n = int(sec * SR)
    x = lowpass(rng.standard_normal(n), 1400)
    return x * np.sin(np.linspace(0, math.pi, n)) ** 2 * 0.8


def swell(sec, low, high):
    n = int((sec + 0.35) * SR)
    k = np.clip(np.arange(n) / (sec * SR), 0, 1)
    ph = 2 * math.pi * np.cumsum(low * (high / low) ** k) / SR
    e = np.where(np.arange(n) < sec * SR, k ** 1.5, np.exp(-(np.arange(n) - sec * SR) / (0.09 * SR)))
    return (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * e * 0.22


def boom():
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    low = np.sin(2 * math.pi * np.cumsum(70 * np.exp(-t * 1.4) + 32) / SR) * env(n, 0.006, 0.55)
    return low * 0.9 + lowpass(rng.standard_normal(n), 300) * env(n, 0.004, 0.25) * 0.6


def chime(f0=784):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    return sum(a * np.sin(2 * math.pi * f0 * r * t) * np.exp(-t / d) for r, a, d in ((1, 1, 0.55), (1.5, 0.5, 0.4), (2.0, 0.25, 0.3))) * np.clip(t / 0.004, 0, 1) * 0.22


def design(total):
    fx = np.zeros(int(total * SR) + SR * 3)
    cues = []

    def add(x, at, gain, name):
        i = max(0, int(at * SR))
        fx[i:i + len(x)] += x[: len(fx) - i] * gain
        cues.append((name, round(at, 2)))

    for i, s in enumerate(T["shots"]):
        start, dur = s["start"], s["end"] - s["start"]
        b = beats(s["shot"], dur, s["words"])
        # only the moments that carry the story get a sound; everything else is left to the music
        if s["shot"] in ("tower", "space"):
            add(whoosh(0.6), start - 0.3, 0.15, "whoosh")
        if s["shot"] == "folding":
            for c in b:
                add(paper_flip(), start + c + 0.1, 0.55, "fold")
        elif s["shot"] in ("moon_hook", "moon"):
            hit = s["words"].get("moon", dur - 0.6)
            add(swell(hit - 0.15, 90, 420), start + 0.15, 0.32, "swell")
            add(boom(), start + hit, 0.6, "boom")
        elif s["shot"] in ("mug", "fridge", "peak"):
            add(chime({"mug": 659, "fridge": 784, "peak": 988}[s["shot"]]), start + b[-1] + 0.05, 0.4, "ding")
        elif s["shot"] == "record":
            add(chime(523), start + b[-1] + 0.1, 0.55, "ding")
    return fx[: int(total * SR)], cues


def to48(path):
    x, sr = sf.read(path, dtype="float64", always_2d=True)
    n = int(len(x) * SR / sr)
    return np.stack([np.interp(np.arange(n) * sr / SR, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1)


def best_music(tracks, total):
    """The track that competes least with a voice: steady level, little energy between 500 Hz and 4 kHz."""
    def cost(path):
        x, sr = sf.read(path, always_2d=True)
        x = x[: int(total * sr)].mean(1)
        level = [20 * np.log10(np.sqrt(np.mean(c ** 2)) + 1e-9) for c in np.array_split(x, 10)]
        power, f = np.abs(np.fft.rfft(x)) ** 2, np.fft.rfftfreq(len(x), 1 / sr)
        return power[(f > 500) & (f < 4000)].sum() / power.sum() + max(0, max(level) - min(level) - 6) * 0.05
    pick = min(tracks, key=cost)
    print("music:", os.path.basename(pick))
    return pick


def mix(total):
    n = int(total * SR)
    voice = to48(os.path.join(work, "voice.wav"))[:, 0][:n]
    voice = np.pad(voice, (0, n - len(voice)))
    voice *= 0.13 / (np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)) + 1e-9)
    music = np.zeros((n, 2))
    tracks = sorted(glob.glob(os.path.join(work, "music-*.wav")))
    if tracks:
        m = to48(os.environ.get("MUSIC") or best_music(tracks, total))
        m = np.tile(m, (math.ceil(n / len(m)), 1))[:n]
        m = m if m.shape[1] == 2 else np.repeat(m, 2, 1)
        talk = np.abs(voice)
        hop = SR // 50
        level = np.array([talk[i:i + hop].max() for i in range(0, n, hop)])
        duck = np.array([level[max(0, i - 6):i + 14].max() for i in range(len(level))]) > 0.03
        gain = np.where(duck, 0.025, 0.06)
        for i in range(1, len(gain)):
            gain[i] = gain[i - 1] + (gain[i] - gain[i - 1]) * (0.35 if gain[i] < gain[i - 1] else 0.08)
        m = m / (np.sqrt(np.mean(m ** 2)) + 1e-9)
        music = m * np.interp(np.arange(n), np.arange(len(gain)) * hop, gain)[:, None]
        music[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None]
        music[: int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))[:, None]
    fx, cues = design(total)
    fx = np.pad(fx, (0, n - len(fx)))
    stereo = music + (voice + fx * 0.22)[:, None]
    stereo = np.tanh(stereo * 1.1) / 1.1
    json.dump(cues, open(os.path.join(work, "cues.json"), "w"))
    sf.write(os.path.join(work, "mix-raw.wav"), stereo, SR)
    sf.write(os.path.join(work, "bed.wav"), music + (fx * 0.22)[:, None], SR)
    target = "loudnorm=I=-14:TP=-1.5:LRA=11"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(work, "mix-raw.wav"), "-af", target + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m1 = json.loads(p.stderr[p.stderr.rindex("{"):])
    second = f"{target}:linear=true:measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:measured_LRA={m1['input_lra']}:measured_thresh={m1['input_thresh']}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(work, "mix-raw.wav"), "-af", second, "-ar", str(SR), os.path.join(work, "mix.wav")], check=True)
    print("sound:", len(cues), "effects,", "music" if tracks else "NO MUSIC")


def _job(job):
    f, i = job
    return picture(f, f / FPS, T["shots"][i]).tobytes()


def main():
    total = T["shots"][-1]["end"]
    mix(total)
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                            "-i", os.path.join(work, "mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    count = 0
    jobs = [(f, i) for i, shot in enumerate(T["shots"]) for f in range(round(shot["start"] * FPS), round(shot["end"] * FPS))]
    with multiprocessing.Pool(os.cpu_count()) as pool:
        for raw in pool.imap(_job, jobs, chunksize=4):
            enc.stdin.write(raw)
            count += 1
    enc.stdin.close()
    if enc.wait():
        sys.exit("ffmpeg failed")
    print("wrote", out, count, "frames")


if __name__ == "__main__":
    main()
