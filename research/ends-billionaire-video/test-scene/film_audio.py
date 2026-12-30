#!/usr/bin/env python3
"""Stereo score and effects for the six-shot film. Usage: audio.py <audio-dir> <cues.json> <out.wav>"""
import json, sys
import numpy as np
import soundfile as sf

SR = 48000
d, cues_file, out = sys.argv[1:4]
T = json.load(open(f"{d}/timing.json"))
K = json.load(open(cues_file))
n = int(T["duration"] * SR)
rng = np.random.default_rng(5)
voice, music, fx, pan = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros((n, 2))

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

# helpers
def whoosh(at, dur=0.35, gain=0.3, lo=300, hi=3000, sweep=None):
    x = noise(dur, lo, hi) * np.sin(np.pi * t_(dur) / dur) ** 2
    if sweep:  # pan across the stereo field
        p = np.linspace(0, 1, len(x)) if sweep > 0 else np.linspace(1, 0, len(x))
        i = int(at * SR)
        m = min(len(x), n - i)
        pan[i:i + m, 0] += x[:m] * np.sqrt(1 - p[:m]) * gain
        pan[i:i + m, 1] += x[:m] * np.sqrt(p[:m]) * gain
    else:
        add(fx, at, x, gain)

def clink(at, gain=0.2, side=0.5):
    f = rng.uniform(2600, 5200)
    t = t_(0.22)
    x = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.47 * t)) * np.exp(-28 * t)
    i = int(at * SR)
    m = min(len(x), n - i)
    if m > 0:
        pan[i:i + m, 0] += x[:m] * gain * (1 - side)
        pan[i:i + m, 1] += x[:m] * gain * side

def thud(at, gain=0.8, f0=120):
    t = t_(0.6)
    add(fx, at, np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-5 * t) + 36) / SR) * np.exp(-6 * t), gain)

def slide(at, f0, f1, dur, gain):
    t = t_(dur)
    add(fx, at, np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR) * np.sin(np.pi * t / dur), gain)

# score: sparse start, bouncing middle, driving flood, half-time night
chords = [(48, [64, 67, 72]), (45, [64, 69, 72]), (41, [65, 69, 72]), (43, [62, 67, 71])]
t, i = 0.0, 0
while t < T["duration"] - 0.4:
    bpm = 92 if t < K["s2"] else 112 if t < K["s4"] else 124 if t < K["s5"] else 140 if t < K["s6"] else 84
    beat = 60 / bpm
    root, ch = chords[(i // 4) % 4]
    stop = K["burst"] - 0.45 < t < K["burst"] or K["fly"] < t < K["rise"] or K["land"] - 0.1 < t < K["land"] + 0.7
    if not stop:
        add(music, t, pluck(note(root + (7 if i % 2 else 0)), 0.5, 8))
        if t >= K["s2"]:
            for m in ch:
                add(music, t + beat / 2, pluck(note(m), 0.25, 15), 0.22)
        if K["s3"] <= t < K["s6"]:
            add(music, t + beat / 2, noise(0.04, 6000, 14000) * np.exp(-90 * t_(0.04)), 0.25)
        if K["s5"] <= t < K["s6"]:
            add(music, t, noise(0.07, 80, 250) * np.exp(-50 * t_(0.07)), 0.9)
            add(music, t, pluck(note(ch[i % 3] + 12), 0.3, 10), 0.35)
        if t >= K["s6"]:
            for m in ch:
                add(music, t, bell(note(m + 12), 1.2), 0.07)
    t, i = t + beat, i + 1

# 1: street, pigeon, grab
add(fx, 0, noise(K["s2"], 200, 1400) * 0.06 * np.minimum(1, t_(K["s2"]) * 4))
for at in (0.1, 0.36, 0.62):
    slide(at, 620, 430, 0.13, 0.12)
whoosh(K["grab"] - 0.15, 0.25, 0.3, sweep=1)
for k in range(7):
    whoosh(K["grab"] + k * 0.06, 0.07, 0.2, 2000, 8000)  # pigeon flaps
add(fx, K["grab"] + 0.12, bell(2093, 0.6), 0.3)
slide(K["grab"] + 0.45, 260, 620, 0.55, 0.1)
# 2: whip pan, steps, the offer
whoosh(K["s2"] - 0.22, 0.45, 0.7, 200, 5000, sweep=-1)
for k in range(4):
    thud(K["s2"] + 0.15 + k * 0.27, 0.22, 90)
add(fx, K["s2"] + 1.55, bell(1760), 0.3)
slide(K["double"], 300, 1200, 0.28, 0.28)
add(fx, K["double"] + 0.3, bell(note(88), 0.8), 0.25)
# 3: coin stacks
for k, at in enumerate(K["stacks"]):
    thud(at, 0.25, 150)
    for j in range(2 + k):
        clink(at + j * 0.012, 0.13, 0.35 + k * 0.05)
    add(fx, at, pluck(note(72 + [0, 2, 4, 5, 7, 9, 11][k]), 0.3, 12), 0.3)
# 4: rumble, eruption, cat
whoosh(K["s4"] - 0.1, 0.3, 0.4, sweep=1)
rise = K["burst"] - K["s4"]
add(fx, K["s4"], noise(rise, 30, 140) * np.linspace(0, 1, int(rise * SR)) ** 2, 0.55)
for k in range(14):
    clink(K["s4"] + k * 0.1, 0.18, rng.uniform(0.2, 0.8))
thud(K["burst"], 1.0, 160)
whoosh(K["burst"], 0.9, 0.55, 800, 9000)
for k in range(260):
    clink(K["burst"] + rng.exponential(0.4), 0.1, rng.uniform(0, 1))
slide(K["burst"] + 0.08, 700, 1500, 0.45, 0.14)  # cat
slide(K["burst"] + 0.5, 1500, 900, 0.3, 0.1)
whoosh(K["s5"] - 0.35, 0.6, 0.8, 150, 4000, sweep=1)
# 5: flood
dur = K["s6"] - K["s5"]
add(fx, K["s5"], noise(dur, 40, 220) * np.minimum(1, t_(dur) * 3), 0.35)
add(fx, K["s5"], noise(dur, 1800, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t_(dur))), 0.07)
for k in range(int(dur * 70)):
    clink(K["s5"] + rng.uniform(0, dur), 0.07, rng.uniform(0, 1))
for at in (K["s5"] + 0.3, K["s5"] + 1.1, K["s5"] + 2.0):
    slide(at, 500, 950, 0.35, 0.1)
thud(K["surge"], 0.9)
whoosh(K["surge"], 0.8, 0.5, sweep=-1)
slide(K["fly"], 220, 1400, K["s6"] - K["fly"], 0.25)
# 6: moon, sign, pigeon
add(fx, K["s6"] + 0.1, bell(note(84), 2.0), 0.25)
slide(K["rise"], 180, 520, 0.6, 0.2)
thud(K["rise"] + 0.55, 0.5, 100)
for k in range(6):
    whoosh(K["land"] - 0.45 + k * 0.07, 0.07, 0.18, 2000, 8000)
thud(K["land"], 0.55, 90)
for f in (note(72), note(76), note(79)):
    add(fx, K["land"] + 0.15, bell(f, 1.1), 0.18)
slide(K["land"] + 0.55, 620, 420, 0.18, 0.2)

env = np.convolve(np.abs(voice), np.ones(7200) / 7200, mode="same")
duck = 1 - 0.6 * np.clip(env / 0.03, 0, 1)
bed = music * 0.14 * duck + fx * 0.34 * (0.55 + 0.45 * duck)
mix = np.stack([voice + bed, voice + bed], axis=1) + pan * 0.34 * duck[:, None] ** 0.5
mix[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]
sf.write(out, mix / max(1, np.abs(mix).max()), SR)
