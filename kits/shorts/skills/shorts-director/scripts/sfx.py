#!/usr/bin/env python3
"""Generate a licence-free sound kit (no downloads): designed SFX, ambience beds and soft pads. Standard library only.

Usage: sfx.py <outdir> [--list]
Deterministic (seeded). 48 kHz stereo 16-bit WAV.

How it is made (so it doesn't sound like raw maths):
- RBJ biquad filters with moving cutoffs (whooshes are band-passed noise sweeping up and down, not white noise),
- every sound is layered (air + body + sub) and gets a small stereo room (Schroeder reverb) and width,
- one-shots are matched by loudness (RMS of the loud part), not peak, so a cue's "db" in the storyboard means the same
  thing for every sound. Reference level: 0 dB in a cue = about 6 dB under the voice. Typical cue: -6..-12.
Sounds are named for what they do on screen; see SOUNDS. Swap in your own cleared files any time (same names):
mix.py only looks at audio/sfx/<name>.wav.
"""
import math
import os
import random
import struct
import sys
import wave

SR = 48000
TAU = 2 * math.pi


# ---------- building blocks ----------
class Biquad:
    """RBJ cookbook biquad; set() can be called while running for sweeps."""

    def __init__(self, kind, f, q=0.707):
        self.kind, self.x1 = kind, 0.0
        self.x2 = self.y1 = self.y2 = 0.0
        self.set(f, q)

    def set(self, f, q=0.707):
        f = max(20.0, min(f, SR * 0.45))
        w = TAU * f / SR
        c, s = math.cos(w), math.sin(w)
        al = s / (2 * q)
        if self.kind == "lp":
            b0, b1, b2 = (1 - c) / 2, 1 - c, (1 - c) / 2
        elif self.kind == "hp":
            b0, b1, b2 = (1 + c) / 2, -(1 + c), (1 + c) / 2
        else:  # band-pass, constant 0 dB peak
            b0, b1, b2 = al, 0.0, -al
        a0, a1, a2 = 1 + al, -2 * c, 1 - al
        self.b = (b0 / a0, b1 / a0, b2 / a0)
        self.a = (a1 / a0, a2 / a0)

    def __call__(self, x):
        b0, b1, b2 = self.b
        a1, a2 = self.a
        y = b0 * x + b1 * self.x1 + b2 * self.x2 - a1 * self.y1 - a2 * self.y2
        self.x2, self.x1, self.y2, self.y1 = self.x1, x, self.y1, y
        return y


def sweep(n, kind, f_of_t, q=0.9, src=None, seed=1, step=32):
    """Filter noise (or src) with a cutoff that follows f_of_t(t in 0..1)."""
    rng, flt, out = random.Random(seed), Biquad(kind, f_of_t(0), q), []
    for i in range(n):
        if i % step == 0:
            flt.set(f_of_t(i / n), q)
        out.append(flt(src[i] if src else rng.uniform(-1, 1)))
    return out


def adsr(n, a=0.01, d=0.1, s=0.0, r=0.2, curve=2.0):
    """Envelope in seconds; s = sustain level; total length n samples."""
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    out = []
    for i in range(n):
        if i < A:
            v = i / max(1, A)
        elif i < A + D:
            v = 1 - (1 - s) * ((i - A) / max(1, D))
        elif i < n - R:
            v = s
        else:
            v = s * max(0.0, (n - i) / max(1, R))
        out.append(max(0.0, v) ** (curve if i >= A else 1))
    return out


def tone(n, f_of_t, shape="sine", ph=0.0):
    out = []
    for i in range(n):
        ph += TAU * f_of_t(i / n) / SR
        x = math.sin(ph)
        if shape == "tri":
            x = (2 / math.pi) * math.asin(x)
        elif shape == "soft":  # warm, few harmonics; the 2nd/3rd also make sub sounds audible on phone speakers
            x = math.sin(ph) + 0.35 * math.sin(2 * ph) + 0.15 * math.sin(3 * ph)
        out.append(x)
    return out


def mul(a, b):
    return [x * y for x, y in zip(a, b)]


def add(*tracks, gains=None):
    n = max(len(t) for t in tracks)
    gains = gains or [1.0] * len(tracks)
    out = [0.0] * n
    for t, g in zip(tracks, gains):
        for i, x in enumerate(t):
            out[i] += x * g
    return out


def pad(x, n):
    return x + [0.0] * max(0, n - len(x))


def crackle(n, density=60, lo=3500, hi=9000, seed=9):
    """Sparse filtered clicks (ice, static)."""
    rng = random.Random(seed)
    imp = [0.0] * n
    for _ in range(int(density * n / SR)):
        i = rng.randrange(n)
        imp[i] = rng.uniform(-1, 1) * rng.uniform(0.3, 1)
    bp = Biquad("bp", (lo + hi) / 2, 1.2)
    return [bp(x) for x in imp]


def reverb(x, mix=0.18, size=1.0, damp=0.35, seed=0):
    """Small Schroeder room, returns (left, right) with slightly different taps for width."""
    def one(offs):
        combs = [int(d * size) + offs for d in (1557, 1617, 1491, 1422)]
        bufs = [[0.0] * d for d in combs]
        idx = [0] * 4
        lp = [0.0] * 4
        wet = []
        tail = x + [0.0] * int(SR * 0.6 * size)
        for s in tail:
            acc = 0.0
            for k in range(4):
                y = bufs[k][idx[k]]
                lp[k] = y * (1 - damp) + lp[k] * damp
                bufs[k][idx[k]] = s + lp[k] * 0.78
                idx[k] = (idx[k] + 1) % len(bufs[k])
                acc += y
            wet.append(acc * 0.25)
        for d in (225 + offs // 3, 556 + offs // 3):  # two allpasses
            buf, j, out = [0.0] * d, 0, []
            for s in wet:
                b = buf[j]
                y = -s + b
                buf[j] = s + b * 0.5
                j = (j + 1) % d
                out.append(y)
            wet = out
        dry = tail
        return [d * (1 - mix) + w * mix for d, w in zip(dry, wet)]
    return one(0), one(23)


def stereo(x, pan=None, width=0.0, room=0.15, size=1.0):
    """Mono -> stereo with optional pan curve pan(t)->-1..1, Haas width, and room."""
    n = len(x)
    if room > 0:
        L, R = reverb(x, room, size)
    else:
        L, R = list(x), list(x)
    if width > 0:
        d = int(0.011 * SR)
        R = [0.0] * d + R[:-d] if len(R) > d else R
        L = [a * (1 - width * 0.3) for a in L]
    if pan:
        m = len(L)
        for i in range(m):
            p = pan(min(1.0, i / max(1, n)))
            gl, gr = math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)
            L[i] *= gl * 1.41
            R[i] *= gr * 1.41
    return L, R


def loud_norm(L, R, target_db=-18.0, peak_db=-1.0):
    """Scale so the RMS of the loudest 300 ms is target_db, capped so the peak stays under peak_db."""
    n, win = len(L), int(0.3 * SR)
    best = 1e-12
    for s in range(0, max(1, n - win), win // 3):
        e = sum(L[i] * L[i] + R[i] * R[i] for i in range(s, min(n, s + win))) / (2 * win)
        best = max(best, e)
    rms = math.sqrt(best)
    peak = max(1e-9, max(max(abs(v) for v in L), max(abs(v) for v in R)))
    k = min(10 ** (target_db / 20) / rms, 10 ** (peak_db / 20) / peak)
    return [v * k for v in L], [v * k for v in R]


def fade_edges(L, R, fin=0.003, fout=0.02):
    a, b = int(fin * SR), int(fout * SR)
    n = len(L)
    for i in range(min(a, n)):
        L[i] *= i / a
        R[i] *= i / a
    for i in range(min(b, n)):
        g = i / b
        L[n - 1 - i] *= g
        R[n - 1 - i] *= g
    return L, R


def write(path, L, R):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        fr = bytearray()
        for l, r in zip(L, R):
            fr += struct.pack("<hh", int(max(-1, min(1, l)) * 32767), int(max(-1, min(1, r)) * 32767))
        w.writeframes(bytes(fr))


def N(sec):
    return int(sec * SR)


# ---------- sounds ----------
def whoosh(dur=0.6, seed=1, lo=350, hi=3200, pan=(-0.6, 0.6)):
    n = N(dur)
    peak = 0.55
    f = lambda t: lo + (hi - lo) * (math.sin(math.pi * min(1, t / (2 * peak))) if t < peak else math.cos(math.pi / 2 * (t - peak) / (1 - peak)) ** 1.5)
    air = sweep(n, "bp", f, 1.3, seed=seed)
    body = sweep(n, "lp", lambda t: 200 + 500 * math.sin(math.pi * t), 0.7, seed=seed + 10)
    e = [math.sin(math.pi * min(1, i / n / peak) / 2) ** 2 * (1 if i / n < peak else max(0, 1 - (i / n - peak) / (1 - peak)) ** 1.6) for i in range(n)]
    x = mul(add(air, body, gains=[1.0, 0.5]), e)
    return stereo(x, pan=lambda t: pan[0] + (pan[1] - pan[0]) * t, width=0.4, room=0.12)


def swish():
    n = N(0.28)
    x = sweep(n, "bp", lambda t: 2500 + 5000 * t, 2.0, seed=2)
    return stereo(mul(x, adsr(n, 0.04, 0.05, 0.6, 0.18)), pan=lambda t: -0.3 + 0.8 * t, width=0.3, room=0.1)


def tick():
    """Soft UI tick: filtered click with a tiny body."""
    n = N(0.06)
    click = sweep(n, "bp", lambda t: 3200, 3.0, seed=3)
    body = tone(n, lambda t: 1800)
    x = mul(add(click, body, gains=[1, 0.25]), adsr(n, 0.0005, 0.03, 0.0, 0.02, 3))
    return stereo(x, room=0.12, size=0.6)


def bubble(seed=4, f0=380, f1=1150, dur=0.12):
    """Ion in liquid: short sine with a rising chirp (the classic bubble shape)."""
    n = N(dur)
    x = mul(tone(n, lambda t: f0 + (f1 - f0) * t ** 0.6), adsr(n, 0.002, 0.03, 0.4, dur * 0.7, 2))
    rng = random.Random(seed)
    return stereo(x, pan=lambda t: rng.uniform(-0.3, 0.3) * 0 + (seed % 3 - 1) * 0.25, room=0.22, size=0.7)


def bubbles():
    """A small cluster for 'full of ions'."""
    rng, n = random.Random(11), N(0.9)
    L, R = [0.0] * n, [0.0] * n
    for k in range(7):
        bl, br = bubble(seed=k, f0=rng.uniform(300, 520), f1=rng.uniform(900, 1500), dur=rng.uniform(0.08, 0.14))
        at = int(rng.uniform(0, 0.7) * SR)
        g = rng.uniform(0.4, 1.0)
        for i in range(min(len(bl), n - at)):
            L[at + i] += bl[i] * g
            R[at + i] += br[i] * g
    return L, R


def gloop():
    """Syrup: a slow, low, falling bubble with a muffled body."""
    n = N(0.55)
    x = tone(n, lambda t: 260 - 150 * t, "soft")
    x = sweep(n, "lp", lambda t: 900 - 600 * t, 1.4, src=x)
    return stereo(mul(x, adsr(n, 0.01, 0.15, 0.5, 0.35, 2)), room=0.25, size=0.8)


def freeze():
    """Cold hits: glassy shimmer (inharmonic high partials) + ice crackle + a cold air swell."""
    n = N(1.4)
    rng = random.Random(12)
    parts = [tone(n, (lambda f: (lambda t: f))(rng.uniform(2200, 5200))) for _ in range(6)]
    glass = mul(add(*parts), [math.exp(-3.2 * i / n) * min(1, i / N(0.01)) for i in range(n)])
    ice = crackle(n, 80, 3000, 9000, seed=13)
    air = mul(sweep(n, "bp", lambda t: 1800 + 2500 * t, 0.8, seed=14), adsr(n, 0.35, 0.3, 0.4, 0.6))
    x = add(glass, ice, air, gains=[0.12, 1.2, 0.35])
    return stereo(x, width=0.6, room=0.3, size=1.2)


def power_down():
    """Phone dies: falling tone + closing filter + soft thump at the end."""
    n = N(0.9)
    t1 = tone(n, lambda t: 520 * (0.12 ** t), "soft")
    t1 = sweep(n, "lp", lambda t: 4000 * (0.08 ** t) + 120, 0.9, src=t1)
    env = [min(1, i / N(0.01)) * (1 - i / n) ** 1.2 for i in range(n)]
    thump = pad([0.0] * N(0.62) + mul(tone(N(0.28), lambda t: 80 - 30 * t, "soft"), adsr(N(0.28), 0.002, 0.08, 0, 0.18, 3)), n)
    return stereo(add(mul(t1, env), thump, gains=[0.8, 0.9]), room=0.15)


def shutdown():
    """Lights out: deep sub hit + a filtered noise 'fff' tail."""
    n = N(1.2)
    sub = mul(tone(n, lambda t: 58 * (0.7 ** t), "soft"), [math.exp(-4 * i / n) for i in range(n)])
    tail = mul(sweep(n, "lp", lambda t: 1500 * (0.1 ** t) + 80, 0.7, seed=15), [math.exp(-3 * i / n) for i in range(n)])
    return stereo(add(sub, tail, gains=[1.0, 0.35]), width=0.3, room=0.25, size=1.3)


def power_up():
    """Warm it up: rising filtered tone + shimmer that blooms (the reverse of power_down)."""
    n = N(1.3)
    t1 = tone(n, lambda t: 90 * (6 ** t), "soft")
    t1 = sweep(n, "lp", lambda t: 200 + 5000 * t * t, 0.9, src=t1)
    air = sweep(n, "bp", lambda t: 600 + 4000 * t, 1.0, seed=16)
    e = [(i / n) ** 1.8 * (1 if i < n - N(0.05) else (n - i) / N(0.05)) for i in range(n)]
    return stereo(mul(add(t1, air, gains=[0.7, 0.4]), e), width=0.5, room=0.25)


def riser(dur=1.6):
    n = N(dur)
    air = sweep(n, "bp", lambda t: 400 + 6000 * t * t, 1.1, seed=4)
    t1 = tone(n, lambda t: 110 * (4 ** t), "tri")
    e = [(i / n) ** 2.2 * (1 if i < n - N(0.03) else (n - i) / N(0.03)) for i in range(n)]
    return stereo(mul(add(air, t1, gains=[1.0, 0.18]), e), width=0.5, room=0.2)


def dive():
    """Zoom-through into a world: short riser into a whoosh that lands on a soft sub boom."""
    rl, rr = riser(0.5)
    wl, wr = whoosh(0.9, seed=7, lo=200, hi=2600, pan=(0.0, 0.0))
    n = len(rl) + len(wl)
    boom = mul(tone(N(0.8), lambda t: 55 - 12 * t, "soft"), [math.exp(-4.5 * i / N(0.8)) for i in range(N(0.8))])
    bl, br = stereo(boom, room=0.3, size=1.3)
    L, R = [0.0] * (n + len(bl)), [0.0] * (n + len(bl))
    for i, (a, b) in enumerate(zip(rl, rr)):
        L[i] += a * 0.6
        R[i] += b * 0.6
    o = len(rl) - N(0.05)
    for i, (a, b) in enumerate(zip(wl, wr)):
        L[o + i] += a
        R[o + i] += b
    o2 = o + N(0.5)
    for i, (a, b) in enumerate(zip(bl, br)):
        L[o2 + i] += a * 0.9
        R[o2 + i] += b * 0.9
    return L, R


def shutter():
    """Camera: two mechanical clicks 45 ms apart with a little spring."""
    n = N(0.2)
    x = [0.0] * n
    for at, g, f in ((0, 1.0, 2600), (N(0.045), 0.7, 1900)):
        c = sweep(N(0.03), "bp", lambda t, f=f: f, 2.5, seed=at + 5)
        c = mul(c, adsr(N(0.03), 0.0005, 0.02, 0, 0.008, 3))
        for i, v in enumerate(c):
            x[at + i] += v * g
    spring = mul(tone(N(0.12), lambda t: 1200), [math.exp(-30 * i / N(0.12)) for i in range(N(0.12))])
    for i, v in enumerate(spring):
        x[N(0.05) + i] += v * 0.15
    return stereo(x, room=0.1, size=0.5)


def strain():
    """Demand spikes: tense rising buzz (for 'burst')."""
    n = N(0.7)
    t1 = tone(n, lambda t: 180 + 260 * t, "tri")
    t2 = tone(n, lambda t: 183 + 266 * t, "tri")
    x = sweep(n, "lp", lambda t: 800 + 2500 * t, 1.6, src=add(t1, t2))
    return stereo(mul(x, adsr(n, 0.05, 0.1, 0.8, 0.12, 1.5)), width=0.5, room=0.12)


def sag():
    """Voltage sags: a drooping tone, like a tape slowing."""
    n = N(1.0)
    x = tone(n, lambda t: 330 * (0.45 ** (t ** 1.4)), "soft")
    x = sweep(n, "lp", lambda t: 2500 * (0.3 ** t) + 200, 0.8, src=x)
    return stereo(mul(x, adsr(n, 0.02, 0.2, 0.7, 0.4, 1.5)), room=0.2)


def pop():
    n = N(0.12)
    x = mul(tone(n, lambda t: 900 - 500 * t), adsr(n, 0.001, 0.04, 0.0, 0.08, 3))
    return stereo(x, room=0.12, size=0.6)


def thud():
    n = N(0.45)
    sub = mul(tone(n, lambda t: 90 - 40 * t, "soft"), adsr(n, 0.002, 0.1, 0.0, 0.3, 3))
    knock = mul(sweep(n, "lp", lambda t: 600, 1.0, seed=3), adsr(n, 0.001, 0.03, 0, 0.05, 3))
    return stereo(add(sub, knock, gains=[1, 0.5]), room=0.18)


def ding():
    """Soft bell: inharmonic partials (1, 2.76, 5.4, 8.93) with their own decays."""
    n = N(2.2)
    f0 = 880
    parts = [(1.0, 1.0, 1.6), (2.76, 0.5, 2.6), (5.4, 0.25, 4.0), (8.93, 0.12, 6.0)]
    x = [0.0] * n
    for r, g, dec in parts:
        ph = 0.0
        for i in range(n):
            ph += TAU * f0 * r / SR
            x[i] += math.sin(ph) * g * math.exp(-dec * i / SR) * min(1, i / N(0.002))
    return stereo(x, width=0.3, room=0.3, size=1.2)


def typing():
    rng, out = random.Random(5), []
    tl, _ = tick()
    for _ in range(6):
        out += [s * rng.uniform(0.5, 1) for s in tl] + [0.0] * N(rng.uniform(0.05, 0.09))
    return stereo(out, room=0.08, size=0.5)


# ---------- beds (loopable, long, quiet) ----------
def amb_wind(dur=12.0):
    """Outside at night: two layers of filtered noise with slow gusts, wide."""
    n = N(dur)
    g = lambda t, k: 0.55 + 0.45 * math.sin(TAU * (t * dur) / k) * math.sin(TAU * (t * dur) / (k * 2.3))
    lo = sweep(n, "lp", lambda t: 380 + 220 * g(t, 5.1), 0.7, seed=21, step=256)
    hi = sweep(n, "bp", lambda t: 900 + 700 * g(t, 3.7), 1.8, seed=22, step=256)
    e = [g(i / n, 4.3) for i in range(n)]
    L = [a * 0.8 + b * 0.25 * e[i] for i, (a, b) in enumerate(zip(lo, hi))]
    lo2 = sweep(n, "lp", lambda t: 400 + 200 * g(t, 5.9), 0.7, seed=23, step=256)
    R = [a * 0.8 + b * 0.25 * e[(i + N(1.3)) % n] for i, (a, b) in enumerate(zip(lo2, hi))]
    return L, R


def amb_inside(dur=12.0):
    """Inside the battery: low electrical hum + liquid murmur + an occasional bubble."""
    n = N(dur)
    hum = add(tone(n, lambda t: 55), tone(n, lambda t: 110), tone(n, lambda t: 165.4), gains=[0.5, 0.25, 0.08])
    mur = sweep(n, "lp", lambda t: 300 + 120 * math.sin(TAU * t * dur / 3.1), 1.2, seed=24, step=256)
    L = add(hum, mur, gains=[0.35, 0.9])
    R = add(hum, sweep(n, "lp", lambda t: 320 + 110 * math.sin(TAU * t * dur / 2.7), 1.2, seed=25, step=256), gains=[0.35, 0.9])
    rng = random.Random(26)
    for _ in range(int(dur * 1.2)):
        bl, br = bubble(seed=rng.randrange(99), f0=rng.uniform(250, 400), f1=rng.uniform(700, 1100), dur=0.1)
        at = rng.randrange(n - len(bl))
        g = rng.uniform(0.15, 0.4)
        for i in range(len(bl)):
            L[at + i] += bl[i] * g
            R[at + i] += br[i] * g
    return L, R


def pad_chord(freqs, dur=12.0, bright=1500, seed=30):
    """Soft pad: detuned soft-saw voices, slow filter breathing, long fades. Not music, a colour."""
    n = N(dur)
    L, R = [0.0] * n, [0.0] * n
    rng = random.Random(seed)
    for f in freqs:
        for side, det in ((L, 0.997), (R, 1.003)):
            v = tone(n, (lambda ff: (lambda t: ff))(f * det * rng.uniform(0.999, 1.001)), "soft", ph=rng.uniform(0, TAU))
            v = sweep(n, "lp", lambda t: bright * (0.7 + 0.3 * math.sin(TAU * t * dur / 6.0)), 0.6, src=v, step=256)
            for i in range(n):
                side[i] += v[i] / len(freqs)
    return L, R


SOUNDS = {
    # one-shots: name -> (maker, target loudness dB)
    "tick": (tick, -20), "pop": (pop, -20), "swish": (swish, -20), "whoosh": (whoosh, -21),
    "whoosh-long": (lambda: whoosh(1.0, seed=7, lo=250, hi=2800), -21), "riser": (riser, -20), "dive": (dive, -18),
    "bubble": (bubble, -21), "bubbles": (bubbles, -21), "gloop": (gloop, -19), "freeze": (freeze, -19),
    "power-down": (power_down, -18), "shutdown": (shutdown, -17), "power-up": (power_up, -19), "shutter": (shutter, -19),
    "strain": (strain, -20), "sag": (sag, -19), "thud": (thud, -18), "ding": (ding, -21), "type": (typing, -21),
}
BEDS = {
    "amb-wind": (amb_wind, -30), "amb-inside": (amb_inside, -30),
    "pad-warm": (lambda: pad_chord([174.6, 261.6, 329.6, 392.0], bright=1300, seed=31), -32),   # F, C, E, G: warm, open
    "pad-cold": (lambda: pad_chord([146.8, 220.0, 329.6, 440.0, 659.3], bright=2600, seed=32), -33),  # D, A, E: hollow, airy
}


def main():
    if "--list" in sys.argv:
        print("one-shots:", ", ".join(SOUNDS))
        print("beds (use in video.ambience):", ", ".join(BEDS))
        return
    out = next((a for a in sys.argv[1:] if not a.startswith("--")), "audio/sfx")
    os.makedirs(out, exist_ok=True)
    for name, (make, target) in list(SOUNDS.items()) + list(BEDS.items()):
        L, R = make()
        L, R = loud_norm(L, R, target)
        L, R = fade_edges(L, R, 0.003 if name in SOUNDS else 0.5, 0.03 if name in SOUNDS else 0.5)
        write(os.path.join(out, name + ".wav"), L, R)
    print("wrote", len(SOUNDS), "sfx and", len(BEDS), "beds to", out)


if __name__ == "__main__":
    main()
