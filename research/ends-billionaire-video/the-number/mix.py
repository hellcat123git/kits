"""mix.py <takes-dir> <sfx-dir> <out-dir>: pick the best take of every line, get word timings, lay out the
timeline, score it with generated music and CC0 effects. Writes timing.json and mix.wav."""
import json, re, subprocess, sys, difflib, warnings
import numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
warnings.filterwarnings("ignore")
takes, sfxdir, out = sys.argv[1:4]
SR, FPS = 48000, 30
rows = json.load(open(__file__.replace("mix.py", "script.json")))
asr = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
NUM = {"11": "eleven", "10": "ten", "1": "one", "4012": "four thousand and twelve", "38": "thirty eight", "900": "nine hundred", "90": "ninety", "12": "twelve", "40": "forty", "200": "two hundred", "6": "six", "5": "five", "9": "nine", "4": "four"}
def norm(s):
    w = re.sub(r"[^a-z0-9' ]", "", s.lower().replace("-", " ").replace(",", "")).split()
    return " ".join(NUM.get(x, x) for x in w).replace("favorite", "favourite").replace("neighbors", "neighbours").split()
def load(path, af="anull"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def pitch(y, sr):
    f0, v, _ = librosa.pyin(y, fmin=65, fmax=500, sr=sr); p = f0[v]
    if not len(p): return 0.0, 0.0
    st = 12 * np.log2(p / np.median(p)); return float(np.median(p)), float(np.percentile(st, 90) - np.percentile(st, 10))
import glob, os
REF = {w: pitch(*librosa.load(f"{takes}/ref-{w}.wav", sr=16000))[0] for w in ("narrator", "leo", "mum")}
def pick(row):
    best = None
    for f in sorted(glob.glob(f"{takes}/{row['id']}-*.wav")):
        y, sr = librosa.load(f, sr=16000); yt, idx = librosa.effects.trim(y, top_db=40)
        heard = " ".join(s.text for s in asr.transcribe(yt)[0]); match = difflib.SequenceMatcher(None, norm(row["text"]), norm(heard)).ratio()
        p, r = pitch(yt, sr); per_word = len(yt) / sr / len(row["text"].split())
        score = 9 * match - (abs(12 * np.log2(p / REF[row["who"]])) * .28 if p else 1.5) + .12 * min(r, 11) - 3 * max(0, per_word - .55) - 6 * max(0, .2 - per_word)
        if best is None or score > best[0]: best = (score, f, match, p, heard)
    return best
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
CHAIN = TRIM + "highpass=f=80,equalizer=f=300:t=q:w=1.2:g=-2.5,equalizer=f=4000:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,deesser=i=0.3,loudnorm=I=-18:TP=-3:LRA=9"
lines, audio, t, report = [], [], 0.35, []
for row in rows:
    score, f, match, p, heard = pick(row)
    report.append(f"{row['id']} {os.path.basename(f)} match {match:.2f} pitch {p:.0f}/{REF[row['who']]:.0f} | {heard.strip()}")
    x = load(f, CHAIN); clean = f"{out}/line-{row['id']}.wav"; sf.write(clean, x, SR)
    # word start times from the recording, mapped onto the script's own words
    y16, _ = librosa.load(clean, sr=16000)
    spoken = [(norm(w.word), w.start) for s in asr.transcribe(y16, word_timestamps=True)[0] for w in s.words]
    flat = [(n, st) for ns, st in spoken for n in ns]
    words = row["text"].split(); script = [(n, i) for i, w in enumerate(words) for n in norm(w)]
    starts = [None] * len(words)
    for a, b, size in difflib.SequenceMatcher(None, [s[0] for s in script], [q[0] for q in flat]).get_matching_blocks():
        for k in range(size):
            i = script[a + k][1]
            if starts[i] is None: starts[i] = flat[b + k][1]
    dur = len(x) / SR; chars = np.cumsum([0] + [len(w) for w in words]) / sum(map(len, words))
    known = [i for i, v in enumerate(starts) if v is not None]
    starts = np.interp(range(len(words)), known, [starts[i] for i in known]) if known else chars[:-1] * dur
    lines.append({"id": row["id"], "who": row["who"], "start": round(t, 3), "end": round(t + dur, 3), "words": [[w, round(t + float(s), 3)] for w, s in zip(words, starts)]})
    audio.append(x); t += dur + row["gap"]
open(f"{out}/picks.txt", "w").write("\n".join(report))
dur = round(int((t + 1.6) * FPS) / FPS, 3); N = int(dur * SR)
voice, music, fx = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
def add(buf, at, x, g=1.0):
    i = max(0, int(at * SR)); buf[i:i + len(x)] += x[:max(0, N - i)] * g
def fade(x, a, b):
    a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:a] *= np.linspace(0, 1, a)[:, None]; x[len(x) - b:] *= np.linspace(1, 0, b)[:, None]; return x
L = {l["id"]: l for l in lines}
mouth = {w: [0.0] * int(dur * FPS + 2) for w in ("narrator", "leo", "mum")}
for ln, x in zip(lines, audio):
    add(voice, ln["start"], x)
    env = np.array([np.sqrt(np.mean(x[i:i + SR // FPS] ** 2)) for i in range(0, len(x), SR // FPS)])
    for i, v in enumerate(env / (np.percentile(env, 90) + 1e-9)):
        j = int(ln["start"] * FPS) + i
        if j < len(mouth[ln["who"]]): mouth[ln["who"]][j] = round(float(np.clip(v - .12, 0, 1)), 3)
# music follows the story: (first line, track, level)
CUES = [("a1", "mystery-1", 1.0), ("c2", "tense-1", 1.0), ("f1", "sad-1", 1.1), ("i1", "hope-1", 1.0), ("k1", "sad-2", .9)]
for k, (lid, name, level) in enumerate(CUES):
    a = 0 if k == 0 else L[lid]["start"] - .25; b = L[CUES[k + 1][0]]["start"] - .25 if k + 1 < len(CUES) else dur
    x = load(f"{takes}/music-{name}.wav", "silenceremove=start_periods=1:start_threshold=-40dB,loudnorm=I=-18:TP=-2")
    need = int((b - a + .5) * SR)
    while len(x) < need: x = np.concatenate([x, x])
    add(music, a, fade(x[:need].copy(), .12 if k else .02, .8 if k + 1 < len(CUES) else 2.0), level)
def sfx(name, at, gain, length=1.0):
    x = load(f"{sfxdir}/{name}.mp3")
    x = x[max(0, np.flatnonzero(np.abs(x).max(axis=1) > np.abs(x).max() * .08)[0] - 200):][:int(length * SR)]
    add(fx, at, fade(x, .002, .1) / (np.abs(x).max() + 1e-9), gain)
S = lambda i, f=0.0: L[i]["start"] + (L[i]["end"] - L[i]["start"]) * f
for i in ("b2", "d1", "e1", "f1", "g1", "h1", "i1"): sfx("short-video-whoosh-01", S(i) - .18, .2, .6)
for at in (S("a1", .45), S("b2"), S("b3"), S("b4"), S("g1", .55), S("g2"), S("g2", .38), S("g2", .68)): sfx("cartoon-pop-01", at - .05, .3, .5)
sfx("short-video-impact-01", S("c2") - .1, .55, 1.6); sfx("short-video-impact-01", S("f3", .55), .4, 1.4)
sfx("service-bell-01", S("i4"), .2); sfx("service-bell-01", S("j1", .7), .35, 1.4)
for f in (0, .33, .66): sfx("ready-coin-04", S("j2", f), .28)
env = np.convolve(np.abs(voice[:, 0]), np.ones(9600) / 9600, mode="same")
duck = (1 - .66 * np.clip(env / .025, 0, 1))[:, None]
mix = voice + music * .45 * duck + fx * .5
sf.write(f"{out}/mix.wav", mix / max(1, np.abs(mix).max()), SR)
json.dump({"duration": dur, "lines": lines, "mouth": mouth}, open(f"{out}/timing.json", "w"))
print("duration", dur); print("\n".join(report))
