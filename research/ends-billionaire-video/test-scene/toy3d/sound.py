"""sound.py <timing.json> <sfx-dir> <soundfont> <out.wav>: playful sampled score, CC0 effects on the action, voices on top."""
import json, subprocess, sys
import numpy as np, soundfile as sf, pretty_midi
timing, sfxdir, font, out = sys.argv[1:5]
T = json.load(open(timing)); SR, dur = 48000, T["duration"]; N = int(dur * SR)
m = pretty_midi.PrettyMIDI()
def inst(p, drum=False):
    i = pretty_midi.Instrument(p, is_drum=drum); m.instruments.append(i); return i
bass, pizz, mar, glock, drums = inst(32), inst(45), inst(12), inst(9), inst(0, True)
def n(i, p, at, d, v):
    if at < dur - .1: i.notes.append(pretty_midi.Note(velocity=v, pitch=p, start=at, end=min(dur, at + d)))
b = 60 / 108
chords = [(48, [64, 67, 72]), (45, [64, 69, 72]), (41, [65, 69, 72]), (43, [62, 67, 71])]
tune = [76, None, 79, 76, 72, None, 74, None, 77, None, 81, 77, 74, 71, 74, None]
k, t = 0, 0.0
while t < dur - .3:
    root, ch = chords[(k // 4) % 4]
    stop = 4.0 < t < 4.3 or 5.5 < t < 6.0  # hold the breath before "double" and "deal"
    if not stop:
        n(bass, root + (7 if k % 2 else 0), t, b * .7, 80)
        for p in ch: n(pizz, p, t + b / 2, .15, 52)
        if tune[k % 16] and t > 1.7: n(mar, tune[k % 16], t, b * .6, 58)
        n(drums, 76 if k % 2 else 77, t, .08, 44)
    t, k = t + b, k + 1
for i, p in enumerate([72, 76, 79, 84]): n(glock, p, 6.3 + i * .09, 1.0, 76); n(pizz, p - 24, 6.3, .4, 84)
m.write(out + ".mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-F", out + ".music.wav", "-r", str(SR), font, out + ".mid"], check=True, capture_output=True)
def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
voice, music, fx = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
def add(buf, at, x, g=1.0):
    i = max(0, int(at * SR)); buf[i:i + len(x)] += x[:max(0, N - i)] * g
mu = load(out + ".music.wav"); add(music, 0, mu / (np.abs(mu).max() + 1e-9))
for ln in T["lines"]: add(voice, ln["start"], load(ln["file"]))
def sfx(name, at, gain, length=1.5):
    x = load(f"{sfxdir}/{name}.mp3")
    x = x[max(0, np.flatnonzero(np.abs(x).max(axis=1) > np.abs(x).max() * .08)[0] - 200):][:int(length * SR)]
    f = min(len(x), int(.08 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    add(fx, at, x / (np.abs(x).max() + 1e-9), gain)
sfx("short-video-whoosh-01", 1.55, .45, .7); sfx("ready-coin-04", 2.0, .4); sfx("cartoon-pop-01", 2.35, .5)
sfx("short-video-whoosh-01", 3.95, .45, .7); sfx("cartoon-slide-whistle-01", 4.9, .3, .9); sfx("coin-dropped-on-wooden-table-01", 5.45, .5, .9)
sfx("short-video-impact-01", 5.9, .4, 1.0); sfx("service-bell-01", 6.25, .35, 1.0); sfx("busy-market-crowd-murmur-walla-01", 0, .04, dur)
env = np.convolve(np.abs(voice[:, 0]), np.ones(7200) / 7200, mode="same")
duck = (1 - .6 * np.clip(env / .03, 0, 1))[:, None]
mix = voice * 1.05 + music * .24 * duck + fx * .55 * (.6 + .4 * duck)
mix[-SR // 4:] *= np.linspace(1, 0, SR // 4)[:, None]
sf.write(out, mix / max(1, np.abs(mix).max()), SR)
