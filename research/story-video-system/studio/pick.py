#!/usr/bin/env python3
"""pick.py <video dir> <takes dir> <work dir>: choose the best recording of every line and lay out the timeline.

Writes voice.wav (the narration) and timing.json (shot start/end, per-word times). Needs faster-whisper, soundfile, numpy.
"""
import difflib, json, os, re, sys
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

video, takes, work = sys.argv[1:4]
spec = json.load(open(os.path.join(video, "spec.json")))
model = WhisperModel("small.en", compute_type="int8")
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()


def words_of(text):
    """Lower-case words with digits spelled out, so "42" and "forty-two" compare equal."""
    out = []
    for w in re.findall(r"[a-z']+|\d+", text.lower().replace(",", "").replace("kilometer", "kilometre")):
        if w.isdigit() and int(w) < 100:
            n = int(w)
            out += [ONES[n]] if n < 20 else [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
        else:
            out.append(w)
    return out


def trim(x, sr):
    hop = sr // 100
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    on = np.where(env > max(env.max() * 0.04, 1e-4))[0]
    a, b = max(0, on[0] * hop - int(0.03 * sr)), min(len(x), (on[-1] + 1) * hop + int(0.12 * sr))
    y = x[a:b].copy()
    f = int(0.012 * sr)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def judge(path, text):
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    x = trim(x, sr)
    low = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype("float32")
    segs, _ = model.transcribe(low, word_timestamps=True, condition_on_previous_text=False)
    heard = [(w.word, w.start, w.end) for s in segs for w in s.words]
    tok = [(t, a, b) for w, a, b in heard for t in words_of(w)]
    want = words_of(text)
    match = difflib.SequenceMatcher(None, want, [t for t, _, _ in tok], autojunk=False).ratio()
    pace = len(want) / (len(x) / sr)
    gaps = max([b[1] - a[2] for a, b in zip(tok, tok[1:])] or [0])
    score = match * 10 - abs(pace - 2.8) * 0.6 - max(0, gaps - 0.5) * 2
    return dict(path=path, x=x, sr=sr, tok=tok, match=match, pace=pace, gap=gaps, score=score)


def word_times(text, take):
    """Start time of every script word, matched to what was heard and interpolated where they differ."""
    script = text.split()
    flat, owner = [], []
    for i, w in enumerate(script):
        for t in words_of(w):
            flat.append(t)
            owner.append(i)
    heard = [t for t, _, _ in take["tok"]]
    at = [None] * len(script)
    for a, b, n in difflib.SequenceMatcher(None, flat, heard, autojunk=False).get_matching_blocks():
        for k in range(n):
            if at[owner[a + k]] is None:
                at[owner[a + k]] = take["tok"][b + k][1]
    dur = len(take["x"]) / take["sr"]
    known = [(i, t) for i, t in enumerate(at) if t is not None]
    xs, ys = [-1] + [i for i, _ in known] + [len(script)], [0.0] + [t for _, t in known] + [dur]
    return [(w, float(at[i] if at[i] is not None else np.interp(i, xs, ys))) for i, w in enumerate(script)], dur


track, shots, t, report, sr = [], [], 0.0, [], None
for line in spec["lines"]:
    files = sorted(f for f in os.listdir(takes) if re.fullmatch(rf"{line['id']}-\d+\.wav", f))
    ranked = sorted((judge(os.path.join(takes, f), line["text"]) for f in files), key=lambda r: -r["score"])
    best = ranked[0]
    sr = best["sr"]
    words, dur = word_times(line["text"], best)
    lead = line["gap"]
    rel = {}
    for w, at in words:
        for k in [w.lower().strip(".,?!…")] + w.lower().strip(".,?!…").split("-"):
            rel.setdefault(k, round(at + lead, 3))
    end = t + lead + dur
    shots.append({"id": line["id"], "shot": line["shot"], "start": round(t, 3), "end": round(end, 3), "words": rel,
                  "say": [[w, round(t + lead + at, 3)] for w, at in words], "speech": [round(t + lead, 3), round(end, 3)]})
    track += [np.zeros(int(lead * sr), "float32"), best["x"]]
    t = end
    report.append({"line": line["id"], "take": os.path.basename(best["path"]), "match": round(best["match"], 3), "pace": round(best["pace"], 2), "longest_gap": round(best["gap"], 2)})
tail = 1.0
shots[-1]["end"] = round(t + tail, 3)
track.append(np.zeros(int(tail * sr), "float32"))
os.makedirs(work, exist_ok=True)
sf.write(os.path.join(work, "voice.wav"), np.concatenate(track), sr)
json.dump({"fps": spec["fps"], "shots": shots}, open(os.path.join(work, "timing.json"), "w"), indent=1)
json.dump(report, open(os.path.join(work, "voice-report.json"), "w"), indent=1)
for r in report:
    print(r)
print("duration", round(t + tail, 2))
