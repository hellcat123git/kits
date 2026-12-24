#!/usr/bin/env python3
"""Generate a small, licence-free SFX set (no downloads): whoosh, swish, pop, tick, thud, riser, ding, type.

Usage: sfx.py <outdir>
Deterministic (seeded). 48 kHz mono 16-bit WAV. These are placeholders that sound clean; swap in your own
cleared sounds (e.g. Freesound CC0, YouTube Audio Library) any time: mix.py only looks at file names.
"""
import math
import os
import random
import struct
import sys
import wave

SR = 48000


def write(path, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    k = 0.89 / peak  # about -1 dBFS peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s * k)) * 32767)) for s in samples))


def env(i, n, attack, release):
    t = i / n
    if t < attack:
        return t / attack
    return max(0.0, 1 - (t - attack) / max(1e-9, release)) ** 2


def noise(rng):
    return rng.uniform(-1, 1)


def whoosh(dur=0.55, lo=0.02, hi=0.35, seed=1):
    rng, n, y, out = random.Random(seed), int(SR * dur), 0.0, []
    for i in range(n):
        t = i / n
        a = lo + (hi - lo) * math.sin(math.pi * t)  # filter opens then closes
        y += a * (noise(rng) - y)
        out.append(y * math.sin(math.pi * t) ** 1.5)
    return out


def swish():
    rng, n, prev, out = random.Random(2), int(SR * 0.22), 0.0, []
    for i in range(n):
        x = noise(rng)
        hp = x - prev  # crude high-pass
        prev = x
        out.append(hp * env(i, n, 0.15, 0.85))
    return out


def pop():
    n, out, ph = int(SR * 0.14), [], 0.0
    for i in range(n):
        t = i / n
        f = 700 - 400 * t
        ph += 2 * math.pi * f / SR
        out.append(math.sin(ph) * (1 - t) ** 3)
    return out


def tick():
    n = int(SR * 0.03)
    return [math.sin(2 * math.pi * 2400 * i / SR) * (1 - i / n) ** 4 for i in range(n)]


def thud():
    rng, n, out, y = random.Random(3), int(SR * 0.4), [], 0.0
    for i in range(n):
        t = i / n
        y += 0.05 * (noise(rng) - y)
        out.append((math.sin(2 * math.pi * (80 - 30 * t) * i / SR) * 0.9 + y * 0.6) * (1 - t) ** 4)
    return out


def riser(dur=1.6):
    rng, n, out, y, ph = random.Random(4), int(SR * dur), [], 0.0, 0.0
    for i in range(n):
        t = i / n
        y += (0.01 + 0.3 * t) * (noise(rng) - y)
        ph += 2 * math.pi * (180 + 900 * t * t) / SR
        out.append((y * 0.7 + math.sin(ph) * 0.25) * t ** 2 * (1 if t < 0.97 else (1 - t) / 0.03))
    return out


def ding():
    n = int(SR * 0.9)
    return [(math.sin(2 * math.pi * 1320 * i / SR) + 0.4 * math.sin(2 * math.pi * 2640 * i / SR)) * math.exp(-5 * i / n) for i in range(n)]


def typing():
    rng, out = random.Random(5), []
    for _ in range(6):
        c = tick()
        out += [s * rng.uniform(0.5, 1) for s in c] + [0.0] * int(SR * rng.uniform(0.05, 0.09))
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "audio/sfx"
    os.makedirs(out, exist_ok=True)
    made = {"whoosh": whoosh(), "whoosh-long": whoosh(1.0, seed=7), "swish": swish(), "pop": pop(), "tick": tick(),
            "thud": thud(), "riser": riser(), "ding": ding(), "type": typing()}
    for name, s in made.items():
        write(os.path.join(out, name + ".wav"), s)
    print("wrote", len(made), "sfx to", out)


if __name__ == "__main__":
    main()
