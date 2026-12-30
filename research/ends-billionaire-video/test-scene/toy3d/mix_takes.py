"""mix_takes.py <takes-dir> <sfx-dir> <out-dir>: treat the chosen voice takes, lay them on a timeline, mix with
generated music and CC0 effects, and write timing.json for the render plus mix.wav."""
import json, subprocess, sys
import numpy as np, soundfile as sf
takes, sfxdir, out = sys.argv[1:4]
SR, FPS = 48000, 30
def load(path, af="anull"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
CHAIN = TRIM + ("highpass=f=80,equalizer=f=300:t=q:w=1.2:g=-2.5,equalizer=f=4000:t=q:w=1:g=2.5,"
                "acompressor=threshold=-20dB:ratio=3:attack=8:release=120,deesser=i=0.3,loudnorm=I=-18:TP=-3:LRA=9")
LINES = [("vox-n1-4", "narrator", .15, "Pip has an offer. And honestly? It sounds harmless."),
         ("vox-p1-4", "pip", None, "One penny, today! Just one."),
         ("vox-p2-3", "pip", None, "Then tomorrow... you double it."),
         ("vox-o1-3", "oduya", None, "Ha! Deal."),
         ("vox-n2-3", "narrator", None, "By day thirty, she owes him more than five million dollars!")]
gaps = [0, .3, .4, .6, .45]
lines, audio, t = [], [], 0.0
for (name, who, at, text), gap in zip(LINES, gaps):
    x = load(f"{takes}/{name}.wav", CHAIN); start = at if at is not None else t + gap
    t = start + len(x) / SR; audio.append(x); lines.append({"start": round(start, 3), "end": round(t, 3), "who": who, "text": text})
dur = round((int((t + .9) * FPS)) / FPS, 3); N = int(dur * SR)
voice, music, fx = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
def add(buf, at, x, g=1.0):
    i = max(0, int(at * SR)); buf[i:i + len(x)] += x[:max(0, N - i)] * g
mouth = {w: [0.0] * int(dur * FPS + 1) for w in ("narrator", "pip", "oduya")}
for ln, x in zip(lines, audio):
    add(voice, ln["start"], x)
    env = np.array([np.sqrt(np.mean(x[i:i + SR // FPS] ** 2)) for i in range(0, len(x), SR // FPS)])
    for i, v in enumerate(env / (np.percentile(env, 90) + 1e-9)):
        j = int(ln["start"] * FPS) + i
        if j < len(mouth[ln["who"]]): mouth[ln["who"]][j] = round(float(np.clip(v - .12, 0, 1)), 3)
def fade(x, a=.05, b=.3):
    a, b = int(a * SR), int(b * SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
s = [ln["start"] for ln in lines]
cuts = [0, s[1] - .2, s[2] - .2, s[3] - .3, s[4] - .15]
bed = load(f"{takes}/music-bed-1.wav", "loudnorm=I=-18:TP=-2")
add(music, 0, fade(bed[:int((cuts[4]) * SR)].copy(), .05, .25))
rise = load(f"{takes}/music-rise-1.wav", "loudnorm=I=-18:TP=-2")
add(music, cuts[4], fade(rise[:int((dur - cuts[4]) * SR)].copy(), .05, .6))
def sfx(name, at, gain, length=1.0):
    x = load(f"{sfxdir}/{name}.mp3")
    x = x[max(0, np.flatnonzero(np.abs(x).max(axis=1) > np.abs(x).max() * .08)[0] - 200):][:int(length * SR)]
    x = fade(x, .002, .08); add(fx, at, x / (np.abs(x).max() + 1e-9), gain)
sfx("ready-coin-04", s[1] + .05, .3); sfx("short-video-whoosh-01", cuts[2] - .1, .25, .6)
sfx("coin-dropped-on-wooden-table-01", s[2] + 1.1, .35, .9); sfx("cartoon-pop-01", s[3], .25, .6)
sfx("service-bell-01", lines[3]["end"] + .05, .25); sfx("short-video-impact-01", lines[4]["end"] - .9, .35, 1.2)
env = np.convolve(np.abs(voice[:, 0]), np.ones(9600) / 9600, mode="same")
duck = (1 - .65 * np.clip(env / .025, 0, 1))[:, None]
mix = voice + music * .42 * duck + fx * .5
sf.write(f"{out}/mix.wav", mix / max(1, np.abs(mix).max()), SR)
warp = [[0, 0], [lines[0]["end"], 1.45], [s[1], 1.95], [lines[1]["end"], 4.0], [s[2], 4.35], [lines[2]["end"], 5.45], [s[3], 5.95], [s[4] - .15, 7.2], [dur, 9.6]]
json.dump({"duration": dur, "lines": lines, "mouth": mouth, "cuts": cuts, "warp": warp}, open(f"{out}/timing.json", "w"))
