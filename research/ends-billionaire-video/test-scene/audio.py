#!/usr/bin/env python3
"""Make music and sound effects from code and mix them under the voice. Usage: audio.py <audio-dir> <cues.json> <out.wav>"""
import json, sys
import numpy as np
import soundfile as sf

SR = 48000
d, cues_file, out = sys.argv[1:4]
T = json.load(open(f"{d}/timing.json"))
K = json.load(open(cues_file))
n = int(T["duration"] * SR)
rng = np.random.default_rng(5)
voice, music, fx = np.zeros(n), np.zeros(n), np.zeros(n)

def add(buf, at, sig, gain=1.0):
    i = int(at * SR)
    if 0 <= i < n:
        buf[i:i + len(sig)] += sig[: n - i] * gain

def t_(dur):
    return np.arange(int(dur * SR)) / SR

def pluck(f, dur=0.5, decay=7):
    t = t_(dur)
    return sum(np.sin(2 * np.pi * f * h * t) / h ** 2 for h in (1, 2, 3, 4)) * np.exp(-decay * t) * np.minimum(1, t * 400)

def bell(f, dur=0.9):
    t = t_(dur)
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-k * t) for r, a, k in ((1, 1, 5), (2.76, .5, 8), (5.4, .25, 12)))

def noise(dur, lo, hi):
    x = rng.standard_normal(int(dur * SR))
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, len(x))
    return y / (np.abs(y).max() + 1e-9)

def note(m):
    return 440 * 2 ** ((m - 69) / 12)

for ln in T["lines"]:
    x, sr = sf.read(ln["file"])
    assert sr == SR
    add(voice, ln["start"], x)

# bouncy walking bass and offbeat chords; stops for the reveal, returns for the tail
beat = 60 / 104
chords = [(48, [64, 67, 72]), (45, [64, 69, 72]), (41, [65, 69, 72]), (43, [62, 67, 71])]
t, i = 0.0, 0
while t < T["duration"] - 0.3:
    root, ch = chords[(i // 4) % 4]
    if not (K["land"] - 0.5 < t < K["land"] + 0.9):
        add(music, t, pluck(note(root + (7 if i % 2 else 0)), 0.5, 8))
        for m in ch:
            add(music, t + beat / 2, pluck(note(m), 0.25, 16), 0.22)
    t, i = t + beat, i + 1

add(fx, K["raise"] + 0.05, noise(0.3, 500, 3000) * np.sin(np.pi * t_(0.3) / 0.3) ** 2, 0.25)
add(fx, K["raise"] + 0.45, bell(1760), 0.35)
for k, at in enumerate(K["days"]):
    add(fx, at, bell(note(79 + k * 4), 0.4), 0.3)
add(fx, K["thirty"], bell(note(91)), 0.3)
for c in (K["c"] - 0.12, K["d"] - 0.12):
    add(fx, c - 0.08, noise(0.2, 300, 2500) * np.sin(np.pi * t_(0.2) / 0.2) ** 2, 0.3)
tt = t_(0.35)
add(fx, K["brow"], np.sin(2 * np.pi * np.cumsum(300 + 900 * tt) / SR) * np.exp(-7 * tt), 0.3)
for k, at in enumerate(K["count"]):
    add(fx, at, noise(0.02, 2000, 9000) * np.exp(-200 * t_(0.02)), 0.28)
    add(fx, at, pluck(note(60 + k), 0.12, 30), 0.14)
tt = t_(0.7)
add(fx, K["land"], np.sin(2 * np.pi * np.cumsum(110 * np.exp(-4 * tt) + 40) / SR) * np.exp(-5 * tt), 0.9)
for f in (note(72), note(76), note(79), note(84)):
    add(fx, K["land"], bell(f, 1.4), 0.22)
for h in (0.55, 1.05, 1.55):
    add(fx, K["land"] + h, pluck(note(50), 0.15, 25), 0.5)

# duck the music under the voice
env = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same")
duck = 1 - 0.55 * np.clip(env / 0.03, 0, 1)
mix = voice * 1.0 + music * 0.11 * duck + fx * 0.3
mix[-SR:] *= np.linspace(1, 0, SR)
sf.write(out, mix / max(1, np.abs(mix).max()), SR)
