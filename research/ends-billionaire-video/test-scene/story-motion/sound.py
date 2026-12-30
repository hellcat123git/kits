"""sound.py <timing.json> <cues.json> <sfx-dir> <soundfont> <out.wav>: sampled-instrument score, CC0 effects, narration."""
import json, subprocess, sys
import numpy as np, soundfile as sf, pretty_midi

timing, cuesf, sfxdir, font, out = sys.argv[1:6]
T, C = json.load(open(timing)), json.load(open(cuesf))
SR, dur = 48000, T["duration"]
s, l, e = C["s"], C["l"], C["e"]

# ---- score
m = pretty_midi.PrettyMIDI()
def inst(program, drum=False):
    i = pretty_midi.Instrument(program, is_drum=drum); m.instruments.append(i); return i
bass, pizz, clar, mar, glock, tuba, strings, drums = inst(32), inst(45), inst(71), inst(12), inst(9), inst(58), inst(48), inst(0, True)
def n(i, pitch, at, d, vel=80):
    if at < dur - .1:
        i.notes.append(pretty_midi.Note(velocity=int(vel), pitch=int(pitch), start=at, end=min(dur, at + d)))
chords = [(38, [62, 65, 69]), (43, [62, 67, 70]), (45, [61, 64, 69]), (38, [62, 65, 69])]  # D minor: Dm Gm A Dm
tune = [74, 77, 81, 80, 79, 74, 70, 74, 73, 76, 81, 79, 77, 74, 69, None]
t, k = 0.0, 0
while t < dur - .3:
    bpm = 96 if t < s[2] else 112 if t < s[3] else 128 if t < s[4] else 148 if t < s[5] else 80
    b = 60 / bpm
    root, ch = chords[(k // 4) % 4]
    hit = any(x - .35 < t < x for x in (l[3] + (e[3] - l[3]) * .6, l[4] + (e[4] - l[4]) * .55))
    if not hit:
        n(bass, root + (7 if k % 2 else 0), t, b * .8, 92)
        if t >= s[1] and t < s[5]:
            for p in ch: n(pizz, p, t + b / 2, .18, 62)
        if (s[1] <= t < s[3]) and tune[k % 16]:
            n(clar if t < s[2] else mar, tune[k % 16], t, b * .7, 66)
        if t >= s[2] and t < s[5]:
            n(drums, 42, t + b / 2, .08, 50); n(drums, 37 if k % 2 else 36, t, .1, 68)
        if s[3] <= t < s[5]:
            n(tuba, root, t, b * .5, 90)
            for j in range(2): n(mar, ch[(k + j) % 3] + 12, t + j * b / 2, .2, 74)
        if s[4] <= t < s[5]:
            for p in ch: n(strings, p, t, b, 78)
        if t >= s[5]:
            for p in ch: n(strings, p - 12, t, b * 1.1, 46)
            n(glock, ch[k % 3] + 12, t, .8, 52)
    t, k = t + b, k + 1
for i, p in enumerate([74, 81, 86]):  # button at the end
    n(glock, p, e[5] + .25 + i * .12, 1.2, 80); n(pizz, p - 24, e[5] + .25, .4, 90)
m.write(out + ".mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-F", out + ".music.wav", "-r", str(SR), font, out + ".mid"], check=True, capture_output=True)

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

N = int(dur * SR)
voice, music, fx = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
def add(buf, at, x, gain=1.0):
    i = max(0, int(at * SR))
    buf[i:i + len(x)] += x[:max(0, N - i)] * gain
mu = load(out + ".music.wav"); add(music, 0, mu / (np.abs(mu).max() + 1e-9))
for ln in T["lines"]:
    add(voice, ln["start"], load(ln["file"]))

def sfx(name, at, gain=.5, length=None, fade=.08):
    x = load(f"{sfxdir}/{name}.mp3")
    loud = np.flatnonzero(np.abs(x).max(axis=1) > np.abs(x).max() * .08)
    x = x[max(0, loud[0] - 200):]  # start on the attack so it lands on the picture
    if length: x = x[:int(length * SR)]
    f = min(len(x), int(fade * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    add(fx, at, x / (np.abs(x).max() + 1e-9), gain)

sfx("coin-dropped-on-wooden-table-01", l[0] + .45, .55)
sfx("animal-bird-03", .1, .18, 1.0)
for x in s[1:]:
    sfx("short-video-whoosh-01", x - .28, .5, .8)
two = l[1] + (e[1] - l[1]) * .56
sfx("cartoon-pop-01", two, .55); sfx("service-bell-01", two + .5, .25, 1.2)
sfx("busy-market-crowd-murmur-walla-01", s[1], .07, s[2] - s[1], .4)
for i in range(7):
    sfx("coin-dropped-on-wooden-table-01", l[2] + i * .3, .28 + i * .04, .45)
h3, h4 = l[3] + (e[3] - l[3]) * .6, l[4] + (e[4] - l[4]) * .55
sfx("sand-pour-01", s[3], .2, h3 - s[3]); sfx("reveal-impact-01", h3, .8, 2.0); sfx("ready-coin-04", h3 + .05, .5)
sfx("rock-crumbling-01", h3, .4, 2.0)
sfx("flood-water-rush-01", s[4], .35, s[5] - s[4], .3); sfx("rock-crumbling-01", s[4] + .2, .45, 2.5)
sfx("crowd-ooh-01", s[4] + .5, .3, 1.8, .3); sfx("impact-slam-35", h4, .8, 1.8)
sfx("temple-bell-01", s[5] + .1, .16, 2.6, .8)
sfx("short-video-impact-01", e[5] - .55, .55, 1.2); sfx("crowd-groan-01", e[5] + .15, .18, 1.2, .3)

env = np.convolve(np.abs(voice[:, 0]), np.ones(7200) / 7200, mode="same")
duck = (1 - .6 * np.clip(env / .03, 0, 1))[:, None]
mix = voice * 1.05 + music * .26 * duck + fx * .55 * (.55 + .45 * duck)
mix[-SR // 3:] *= np.linspace(1, 0, SR // 3)[:, None]
sf.write(out, mix / max(1, np.abs(mix).max()), SR)
