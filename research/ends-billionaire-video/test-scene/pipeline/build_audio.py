#!/usr/bin/env python3
"""voice: build_audio.py voice <shot.json> <toolchain> <dir>  -> line wavs + timing.json (with per-frame mouth levels)
mix:   build_audio.py mix <shot.json> <dir> <out.wav>          -> narration + music + the sfx listed in the shot file"""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

SR = 48000
rng = np.random.default_rng(5)
t_ = lambda d: np.arange(int(d * SR)) / SR
note = lambda m: 440 * 2 ** ((m - 69) / 12)

def noise(d, lo, hi):
    x = np.fft.rfft(rng.standard_normal(int(d * SR)))
    f = np.fft.rfftfreq(int(d * SR), 1 / SR)
    x[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(x, int(d * SR))
    return y / (np.abs(y).max() + 1e-9)

def tone(f0, f1, d, decay=0.0):
    t = t_(d)
    return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR) * np.exp(-decay * t) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 100)

def pluck(f, d=0.5, decay=8):
    t = t_(d)
    return sum(np.sin(2 * np.pi * f * h * t) / h ** 2 for h in (1, 2, 3, 4)) * np.exp(-decay * t) * np.minimum(1, t * 400)

def stack(*parts):
    out = np.zeros(max(len(p) for p in parts))
    for p in parts:
        out[:len(p)] += p
    return out

# Reusable effects. Each returns (signal, gain).
SFX = {
    "room": lambda: (noise(7.2, 90, 700) * np.minimum(1, t_(7.2) * 2), 0.025),
    "scratch": lambda: (noise(0.22, 2500, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t_(0.22))) * np.sin(np.pi * t_(0.22) / 0.22), 0.05),
    "whoosh": lambda: (noise(0.28, 300, 3500) * np.sin(np.pi * t_(0.28) / 0.28) ** 2, 0.2),
    "slap": lambda: (stack(tone(190, 55, 0.35, 12), noise(0.09, 800, 6000) * np.exp(-45 * t_(0.09)) * 0.8), 0.75),
    "clink": lambda: (stack(tone(3400, 3400, 0.3, 18), tone(5100, 5100, 0.25, 22) * 0.6), 0.14),
    "mew": lambda: (stack(tone(620, 980, 0.18, 2), np.r_[np.zeros(int(0.17 * SR)), tone(980, 520, 0.28, 3)]), 0.09),
    "rise": lambda: (tone(330, 660, 0.5, 1), 0.07),
    "pop": lambda: (stack(tone(300, 900, 0.14, 14), noise(0.02, 2000, 9000)), 0.3),
    "stamp": lambda: (stack(tone(130, 40, 0.6, 7), noise(0.14, 100, 2500) * np.exp(-30 * t_(0.14))), 0.95),
    "ding": lambda: (stack(tone(1568, 1568, 1.0, 4), tone(2349, 2349, 1.0, 5) * 0.5), 0.14),
}

def voice(shot, toolchain, out):
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, HYPERFRAMES_PYTHON=f"{toolchain}/.venv/bin/python", HYPERFRAMES_NO_TELEMETRY="1")
    n = int(round(shot["duration"] * 30))
    mouth, lines = {}, []
    for i, ln in enumerate(shot["lines"]):
        raw, wav = f"{out}/raw{i}.wav", f"{out}/line{i}.wav"
        open(f"{out}/line{i}.txt", "w").write(ln["text"])
        subprocess.run([f"{toolchain}/node_modules/.bin/hyperframes", "tts", "--text-file", f"{out}/line{i}.txt", "-o", raw, "--voice", ln["voice"]], env=env, check=True, capture_output=True)
        trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", trim, "-ar", str(SR), "-ac", "1", wav], check=True)
        x, _ = sf.read(wav)
        lines.append({"start": ln["at"], "end": ln["at"] + len(x) / SR, "file": wav, "text": ln["text"]})
        track = mouth.setdefault(ln["speaker"], [0.0] * n)
        hop = SR // 30
        rms = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x), hop)])
        for k, v in enumerate(rms / (rms.max() + 1e-9)):
            f = int(ln["at"] * 30) + k
            if f < n:
                track[f] = round(float(v), 3)
    for a, b in zip(lines, lines[1:]):
        if a["end"] > b["start"]:
            sys.exit(f"lines overlap: '{a['text']}' ends {a['end']:.2f}, next starts {b['start']:.2f}")
    json.dump({"duration": shot["duration"], "lines": lines, "mouth": mouth}, open(f"{out}/timing.json", "w"))

def mix(shot, d, out):
    n = int(shot["duration"] * SR)
    voice_, music, fx = np.zeros(n), np.zeros(n), np.zeros(n)
    def add(buf, at, sig, gain=1.0):
        i = int(at * SR)
        buf[i:i + len(sig)] += sig[:max(0, n - i)] * gain
    for ln in json.load(open(f"{d}/timing.json"))["lines"]:
        add(voice_, ln["start"], sf.read(ln["file"])[0])
    for at, name in shot["sfx"]:
        add(fx, at, *SFX[name]())
    beat, t, i = 60 / shot["music"]["bpm"], 0.0, 0
    chords = [(48, [64, 67, 72]), (45, [64, 69, 72]), (41, [65, 69, 72]), (43, [62, 67, 71])]
    while t < shot["duration"] - 0.3:
        root, ch = chords[(i // 4) % 4]
        if not any(a < t < b for a, b in shot["music"]["stop"]):
            add(music, t, pluck(note(root + (7 if i % 2 else 0))))
            for m in ch:
                add(music, t + beat / 2, pluck(note(m), 0.25, 16), 0.2)
        t, i = t + beat, i + 1
    env = np.convolve(np.abs(voice_), np.ones(7200) / 7200, mode="same")
    duck = 1 - 0.6 * np.clip(env / 0.03, 0, 1)
    y = voice_ + music * 0.09 * duck + fx * 0.55 * (0.6 + 0.4 * duck)
    y[-SR // 3:] *= np.linspace(1, 0, SR // 3)
    sf.write(out, y / max(1, np.abs(y).max()), SR)

if __name__ == "__main__":
    mode, shot = sys.argv[1], json.load(open(sys.argv[2]))
    voice(shot, *sys.argv[3:5]) if mode == "voice" else mix(shot, *sys.argv[3:5])
