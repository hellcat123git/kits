"""mix.py <takes-dir> <sfx-dir> <out-dir>: pick the best take of every line, get word timings, lay out the
timeline, score it with generated music and CC0 effects. Writes timing.json and mix.wav."""
import glob, json, os, re, subprocess, sys, difflib, warnings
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
REF = {w: pitch(*librosa.load(f"{takes}/ref-{w}.wav", sr=16000))[0] for w in ("narrator", "leo", "mum")}
import match as fit
direction = json.load(open(__file__.replace("mix.py", "direction.json")))
judged = json.load(open(f"{takes}/judged.json")); sim = json.load(open(f"{takes}/similarity.json"))
cache_file = f"{out}/heard.json"; cache = json.load(open(cache_file)) if os.path.exists(cache_file) else {}
def listen(f):  # transcription and pitch are slow, remember them per take
    if f not in cache:
        y, sr = librosa.load(f, sr=16000); yt, _ = librosa.effects.trim(y, top_db=40)
        p, r = pitch(yt, sr); cache[f] = [" ".join(s.text for s in asr.transcribe(yt)[0]), p, r, len(yt) / sr]
        json.dump(cache, open(cache_file, "w"))
    return cache[f]
def pick(row):
    best = None
    for f in sorted(glob.glob(f"{takes}/{row['id']}-*.wav")):
        name = os.path.basename(f)[:-4]
        if name not in judged: continue
        heard, p, r, secs = listen(f); match = difflib.SequenceMatcher(None, norm(row["text"]), norm(heard)).ratio()
        per_word = secs / len(row["text"].split())
        score = (fit.score(judged[name], direction[row["id"]]) + 14 * match - 45 * max(0, .80 - sim.get(name, .7)) + 6 * sim.get(name, .7)
                 - (abs(12 * np.log2(p / REF[row["who"]])) * .12 if p else .5) - 3 * max(0, per_word - .6) - 6 * max(0, .2 - per_word))
        if best is None or score > best[0]: best = (score, f, match, p, heard)
    return best
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
CHAIN = TRIM + "highpass=f=80,equalizer=f=300:t=q:w=1.2:g=-2.5,equalizer=f=4000:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,deesser=i=0.3,loudnorm=I=-18:TP=-3:LRA=9"
lines, audio, t, report = [], [], 0.35, []
for row in rows:
    score, f, match, p, heard = pick(row)
    n = os.path.basename(f)[:-4]; report.append(f"{row['id']} {n} match {match:.2f} voice {sim.get(n, 0):.2f} {judged[n]['emotion']}/{judged[n]['intensity']} nat{judged[n]['natural']} | {heard.strip()}")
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
        j = int(ln["start"] * FPS) + i - 1
        if j < len(mouth[ln["who"]]): mouth[ln["who"]][j] = round(float(np.clip(v - .12, 0, 1)), 3)
# music follows the story: (first line, track, level)
CUES = [("a1", "mystery-1", 1.0), ("c2", "tense-1", 1.0), ("f1", "sad-1", 1.1), ("i1", "hope-1", 1.0), ("k1", "sad-2", .9)]
for k, (lid, name, level) in enumerate(CUES):
    a = 0 if k == 0 else L[lid]["start"] - .25; b = L[CUES[k + 1][0]]["start"] - .25 if k + 1 < len(CUES) else dur
    x = load(f"{takes}/music-{name}.wav", "silenceremove=start_periods=1:start_threshold=-40dB,loudnorm=I=-18:TP=-2")
    need = int((b - a + .5) * SR)
    while len(x) < need: x = np.concatenate([x, x])
    add(music, a, fade(x[:need].copy(), .12 if k else .02, .8 if k + 1 < len(CUES) else 2.0), level)
def clip(name, length):
    x = load(f"{sfxdir}/{name}.mp3")
    x = x[max(0, np.flatnonzero(np.abs(x).max(axis=1) > np.abs(x).max() * .08)[0] - 200):][:int(length * SR)]
    return x / (np.abs(x).max() + 1e-9)
def sfx(name, at, gain, length=1.0):
    add(fx, at, fade(clip(name, length), .002, .1), gain)
S = lambda i, w=0: L[i]["words"][w][1]
# the picture tells the sound what to do: ask the film for its cuts, locations, numbers and walks
json.dump({"duration": dur, "lines": lines, "mouth": mouth}, open(f"{out}/timing.json", "w"))
cues = json.loads(subprocess.run(["node", __file__.replace("mix.py", "cues.js"), f"{out}/timing.json"], capture_output=True, check=True, text=True).stdout)
cuts = cues["cuts"] + [dur]
AMBIENCE = {"kitchen": ("animal-bird-03", .05), "street": ("bus-engine-01", .09), "clinic": ("laboratory-ambience-01", .07), "bedroom": ("night-ambience-01", .09), "dorm": ("night-ambience-01", .07), "porch": ("animal-bird-03", .09)}
def bed(name, a, b, gain):
    x = load(f"{sfxdir}/{name}.mp3"); x = x / (np.abs(x).max() + 1e-9); need = int((b - a) * SR)
    while len(x) < need: x = np.concatenate([x, x])
    add(fx, a, fade(x[:need].copy(), .15, .15), gain)
run = 0
for i, shot in enumerate(cues["shots"]):
    a, b = cuts[i], cuts[i + 1]
    if i == len(cues["shots"]) - 1 or cues["shots"][i + 1]["set"] != shot["set"]:
        if shot["set"] in AMBIENCE: bed(AMBIENCE[shot["set"]][0], cuts[run], b, AMBIENCE[shot["set"]][1])
        if i + 1 < len(cues["shots"]): sfx("short-video-whoosh-01", b - .16, .12, .5)
        run = i + 1
    for who, (text, color) in ((k, v) for k, v in shot["num"].items() if v):
        prev = cues["shots"][i - 1]["num"].get(who) if i else None
        if prev and prev[0] == text: continue  # unchanged number, no new sound
        if color == "#6cf09a": sfx("ready-coin-04", a + .02, .24, .8)
        elif color == "#ff5a4a": sfx("short-video-impact-01", a, .45, 1.5)
        else: sfx("cartoon-pop-01", a + .02, .24, .5)
    if shot["walk"]: sfx("footsteps-concrete-03", a + .05, .3, min(b - a, 2.0))
    for name, off, gain, length in shot["sfx"]: sfx(name, max(0, a + off), gain, length)
env = np.convolve(np.abs(voice[:, 0]), np.ones(9600) / 9600, mode="same")
duck = (1 - .66 * np.clip(env / .025, 0, 1))[:, None]
for at, hold in ((L["c2"]["start"], .9), (S("f3", 4), .8), (L["h4"]["start"], .7)):
    a, b = int((at - .45) * SR), int((at + hold) * SR); g = np.ones(b - a); n = int(.2 * SR); g[n:-n] = .08; g[:n] = np.linspace(1, .08, n); g[-n:] = np.linspace(.08, 1, n); music[a:b] *= g[:, None]
mix = voice + music * .38 * duck + fx * .55
sf.write(f"{out}/mix.wav", mix / max(1, np.abs(mix).max()), SR)
json.dump({"duration": dur, "lines": lines, "mouth": mouth}, open(f"{out}/timing.json", "w"))
print("duration", dur); print("\n".join(report))
