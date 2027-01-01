#!/usr/bin/env python3
"""sound.py pick <script.json> <takes> <work>   choose the best take per line, lay out the shots, write voice.wav + timing.json
   sound.py mix  <work>                         effects made in code, music that ducks under speech, loudness -> mix.wav"""
import difflib, glob, json, math, os, re, subprocess, sys
import numpy as np, soundfile as sf
SR = 48000
# shot, lines in it with the pause before each, pause after the last, how the cut looks
PLAN = [("penny", [("a", .75)], .45, ""), ("offer", [("b", .3)], .12, "coin"), ("deal", [("c", .12)], .75, ""), ("week", [("d", .2)], .75, "coin"),
        ("twenty", [("e", .25)], .55, ""), ("thirty", [("f", .25)], .7, "coin"), ("regret", [("g", .7), ("h", .75)], 1.15, "")]


def mono(path, sr=SR):
    from scipy.signal import resample_poly
    x, r = sf.read(path, dtype="float32", always_2d=True)
    g = math.gcd(sr, r)
    return resample_poly(x.mean(1), sr // g, r // g).astype("float32")


def trim(x):
    h = SR // 100
    e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)])
    on = np.where(e > max(e.max() * .035, 1e-4))[0]
    y = x[max(0, on[0] * h - 1400):min(len(x), (on[-1] + 1) * h + 5000)].copy()
    y[:500] *= np.linspace(0, 1, 500); y[-900:] *= np.linspace(1, 0, 900)
    return y / (np.sqrt(np.mean(y[np.abs(y) > .02] ** 2)) + 1e-9) * .12


def liveliness(x):
    """Spread of the voice's pitch in semitones: a flat reading scores low."""
    import librosa
    f0, v, _ = librosa.pyin(mono_to(x, 16000), fmin=55, fmax=500, sr=16000)
    p = f0[v]
    return 0 if len(p) < 15 else float(np.subtract(*np.percentile(12 * np.log2(p / np.median(p)), [90, 10])))


def mono_to(x, sr):
    from scipy.signal import resample_poly
    return resample_poly(x, sr // 1000, SR // 1000).astype("float32")


def pick(script, takes, work):
    from faster_whisper import WhisperModel
    S, asr, chosen = json.load(open(script)), WhisperModel("small.en", compute_type="int8"), {}
    norm = lambda s: re.findall(r"[a-z]+|\d+", s.lower().replace("'", "").replace("-", " "))
    groups = {}
    for row in S["lines"]:
        for p in sorted(glob.glob(f"{takes}/{row['id']}-v*-*.wav")):
            x = trim(mono(p)); segs, _ = asr.transcribe(mono_to(x, 16000), word_timestamps=True, condition_on_previous_text=False)
            ws = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
            want, got = norm(row["text"]), [q for w, *_ in ws for q in norm(w)]
            m = difflib.SequenceMatcher(None, want, got, autojunk=False).ratio()
            pace, live = len(want) / (len(x) / SR), liveliness(x)
            score = m * 12 + min(live, 14) * .35 - abs(pace - (3.1 if row["who"] != "captain" else 2.2)) * 1.1
            v = os.path.basename(p).split("-")[1]
            groups.setdefault(row["who"], {}).setdefault(v, {}).setdefault(row["id"], []).append(dict(path=p, x=x, ws=ws, match=round(m, 2), pace=round(pace, 2), live=round(live, 1), score=score))
    for who, vs in groups.items():  # one voice per character for the whole film: the version whose best takes score highest
        v = os.environ.get(who.upper()) or max(vs, key=lambda v: np.mean([max(t["score"] for t in ts) for ts in vs[v].values()]))
        print(who, "voice", v, {k: round(float(np.mean([max(t["score"] for t in ts) for ts in q.values()])), 2) for k, q in vs.items()})
        for i, ts in vs[v].items(): chosen[i] = max(ts, key=lambda t: t["score"])
    text = {r["id"]: r for r in S["lines"]}; t, words, shots, clips = 0.0, [], [], []
    for shot, lines, post, cut in PLAN:
        s0 = t
        for i, gap in lines:
            t += gap; k = chosen[i]; clips.append((t, k["x"])); script_words, heard = text[i]["text"].split(), k["ws"]
            span = [heard[0][1], heard[-1][2]] if heard else [0, len(k["x"]) / SR]
            if len(heard) == len(script_words): tt = [(a, b) for _, a, b in heard]
            else:  # spread by length where the transcript splits words differently
                L = np.cumsum([0] + [len(w) + 2 for w in script_words]) / sum(len(w) + 2 for w in script_words); tt = [(span[0] + L[q] * (span[1] - span[0]), span[0] + L[q + 1] * (span[1] - span[0])) for q in range(len(script_words))]
            words += [dict(who=text[i]["who"], w=w, start=round(t + a, 3), end=round(t + b, 3)) for w, (a, b) in zip(script_words, tt)]
            print(i, os.path.basename(k["path"]), {q: k[q] for q in ("match", "pace", "live")}); t += len(k["x"]) / SR
        t += post; shots.append(dict(shot=shot, start=round(s0, 3), end=round(t, 3), cut=cut))
    v = np.zeros(int(t * SR) + SR, "float32")
    for at, x in clips: v[int(at * SR):int(at * SR) + len(x)] += x
    v = v[:int(t * SR)]; h = SR // 50; loud = [float(np.sqrt(np.mean(v[i:i + h] ** 2))) for i in range(0, len(v), h)]; top = np.percentile([q for q in loud if q > .005], 92)
    sf.write(f"{work}/voice.wav", v, SR)
    json.dump(dict(fps=24, duration=round(t, 3), shots=shots, words=words, loud=[round(min(1, q / top), 3) for q in loud]), open(f"{work}/timing.json", "w"))
    print("duration", round(t, 2))


# ---------------------------------------------------------------- effects
rng = np.random.default_rng(3)
T = lambda d: np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (lo / (q + 1)) ** 4) / (1 + (q / hi) ** 4), len(x))
def clink(f=2900, d=.35):  # a coin: a few stretched overtones that ring and die
    t = T(d); return sum(a * np.sin(2 * math.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 14), (1.52, .6, 20), (2.37, .45, 28), (3.1, .25, 40))) * np.clip(t / .001, 0, 1) * .3
def thud(d=.5): t = T(d); return (np.sin(2 * math.pi * (46 * t + 5 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9) + band(rng.standard_normal(len(t)), 80, 900) * np.exp(-t * 30) * 1.4) * .9
def whoosh(d=.5): t = T(d); return band(rng.standard_normal(len(t)), 300, 2600) * np.sin(math.pi * t / d) ** 2 * .8
def scrape(d=.32): t = T(d); return band(rng.standard_normal(len(t)), 1800, 6500) * np.sin(math.pi * t / d) ** 1.5 * .5
def pour(d): # many coins, thickening
    y = np.zeros(int((d + .5) * SR))
    for _ in range(int(d * 75)):
        a = d * rng.random() ** .7; k = clink(rng.uniform(2300, 5200), rng.uniform(.08, .22)) * rng.uniform(.15, .6); i = int(a * SR); y[i:i + len(k)] += k
    n = len(y); return y * np.clip(np.arange(n) / (.3 * SR), 0, 1) * np.clip((n - np.arange(n)) / (.5 * SR), 0, 1) + band(rng.standard_normal(n), 60, 260) * np.sin(math.pi * np.arange(n) / n) * .35
def gull():
    t = T(.42); f = 1250 + 520 * np.sin(math.pi * np.clip(t / .3, 0, 1)) ; p = 2 * math.pi * np.cumsum(f) / SR; return (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(3 * p)) * np.sin(math.pi * t / .42) ** .7 * .18
def harbour(d): t = T(d); return band(rng.standard_normal(len(t)), 90, 700) * (.55 + .45 * np.sin(2 * math.pi * t / 5.1)) * .35


def mix(work):
    Z = json.load(open(f"{work}/timing.json")); D = Z["duration"]; n = int(D * SR); S = {s["shot"]: s for s in Z["shots"]}; W = Z["words"]
    v = mono(f"{work}/voice.wav")[:n]; v = np.pad(v, (0, n - len(v))); fx = np.zeros(n + 3 * SR); cues = []
    def put(x, at, g, name):
        i = max(0, int(at * SR)); m = min(len(x), len(fx) - i); fx[i:i + m] += x[:m] * g; cues.append([name, round(at, 2)])
    word = lambda who, s, d=0: next((w["start"] for w in W if w["who"] == who and w["w"].lower().startswith(s)), d)
    for s in ("penny", "thirty", "regret"): h = harbour(S[s]["end"] - S[s]["start"]); h[:4000] *= np.linspace(0, 1, 4000); h[-4000:] *= np.linspace(1, 0, 4000); i = int(S[s]["start"] * SR); fx[i:i + len(h)] += h * .25
    put(clink(3100, .9), .42, .5, "glint"); put(gull(), 1.55, .5, "gull")
    for s in Z["shots"]:
        if s["cut"]: put(whoosh(.5), s["start"] - .27, .34, "whoosh")
    o = S["offer"]["start"]; [put(scrape(), o + .35 + k * .42, .5, "sweep") for k in range(1)]
    hit = word("captain", "deal", S["deal"]["start"] + 1); put(thud(), hit + .04, 1.0, "fist"); put(clink(2700, .5), hit + .62, .5, "coin lands")
    w = S["week"]; beat = (w["end"] - w["start"] - 1.5) / 7; [put(clink(2100 * 1.09 ** k, .3), w["start"] + .36 + k * beat, .3, "stack") for k in (0, 2, 4, 6)]
    put(pour(S["twenty"]["end"] - S["twenty"]["start"] + .1), S["twenty"]["start"], .42, "pour"); put(pour(1.9), S["thirty"]["start"], .6, "flood"); put(thud(.8), S["thirty"]["start"] + .75, .7, "flood lands")
    put(clink(2900, .7), D - .62, .6, "last coin"); put(gull(), D - .36, .55, "gull")
    fx = fx[:n]
    e = np.sqrt(np.convolve(v ** 2, np.ones(SR // 10) / (SR // 10), "same")); soft = np.convolve(e > .012, np.ones(SR // 8) / (SR // 8), "same"); fx *= 1 - .62 * np.clip(soft, 0, 1)  # effects step back while someone talks
    tracks = sorted(glob.glob(f"{work}/music-*.wav")); m = np.zeros((n, 2))
    if tracks:
        from scipy.signal import resample_poly
        x, r = sf.read(os.environ.get("MUSIC") or tracks[0], always_2d=True); g = math.gcd(SR, r); x = resample_poly(x, SR // g, r // g)[:n]; x = np.pad(x, ((0, n - len(x)), (0, 0))); x /= np.sqrt(np.mean(x ** 2)) + 1e-9
        h = SR // 50; talk = np.array([np.abs(v[max(0, i - 8 * h):i + 12 * h]).max() > .03 for i in range(0, n, h)]); g = np.where(talk, .016, .046); cut = [(S["regret"]["start"] - .05, word("pip", "same", D) - .3)]
        for a, b in cut: g[int(a * 50):int(b * 50)] = .0  # the joke lands in silence
        for i in range(1, len(g)): g[i] = g[i - 1] + (g[i] - g[i - 1]) * (.3 if g[i] < g[i - 1] else .09)
        m = x * np.interp(np.arange(n), np.arange(len(g)) * h, g)[:, None]; m[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]
    bed = m + (fx * .2)[:, None]; sf.write(f"{work}/bed.wav", bed, SR); sf.write(f"{work}/raw.wav", np.clip(bed + v[:, None], -1, 1), SR)
    f = "loudnorm=I=-14:TP=-1.5:LRA=11"; r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{work}/raw.wav", "-af", f + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    q = json.loads(r[r.rindex("{"):r.rindex("}") + 1]); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{work}/raw.wav", "-af", f"{f}:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true", "-ar", "48000", f"{work}/mix.wav"], check=True)
    over = [20 * math.log10((np.sqrt(np.mean(v[int(w["start"] * SR):int(w["end"] * SR)] ** 2)) + 1e-9) / (np.sqrt(np.mean(bed[int(w["start"] * SR):int(w["end"] * SR)] ** 2)) + 1e-9)) for w in W if w["end"] > w["start"]]
    json.dump(cues, open(f"{work}/cues.json", "w")); low = sorted(zip(over, [w["w"] for w in W if w["end"] > w["start"]]))[:5]; print([(w, round(float(d), 1)) for d, w in low]); print(len(cues), "effects; voice over bed, quietest 10% of words:", round(float(np.percentile(over, 10)), 1), "dB")


if __name__ == "__main__": pick(*sys.argv[2:5]) if sys.argv[1] == "pick" else mix(sys.argv[2])
