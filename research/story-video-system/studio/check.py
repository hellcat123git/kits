#!/usr/bin/env python3
"""check.py <video dir> <work dir> <video.mp4>: automatic quality gates. Exit 1 if any fails; writes checks.json.

Looks for what a viewer would notice first: dead or black frames, missing words, buried narration, wrong loudness.
"""
import difflib, json, os, re, subprocess, sys
import numpy as np
import soundfile as sf

video, work, mp4 = sys.argv[1:4]
T = json.load(open(os.path.join(work, "timing.json")))
spec = json.load(open(os.path.join(video, "spec.json")))
results = []


def gate(name, ok, detail):
    results.append({"gate": name, "ok": bool(ok), "detail": detail})


def run(*a):
    return subprocess.run(a, capture_output=True, text=True)


probe = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames:format=duration", "-of", "json", mp4).stdout)
vs = next(s for s in probe["streams"] if s["codec_type"] == "video")
dur = float(probe["format"]["duration"])
gate("vertical 1080x1920", (vs["width"], vs["height"]) == (1080, 1920), f"{vs['width']}x{vs['height']}")
gate("length 25-60 s", 25 <= dur <= 60, round(dur, 1))
gate("every frame present", abs(int(vs["nb_frames"]) - dur * T["fps"]) <= 3, vs["nb_frames"])

raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype("float32")
gate("no black frames", fr.mean((1, 2)).min() > 12, round(float(fr.mean((1, 2)).min()), 1))
scene = np.abs(np.diff(fr[:, 40:112], axis=0)).mean((1, 2))  # the picture between number and caption
win = T["fps"]
still = max(range(len(scene) - win), key=lambda i: -scene[i:i + win].mean())
gate("picture never freezes for 1 s", scene[still:still + win].mean() > 0.12, f"least motion {scene[still:still + win].mean():.2f} at {still / win:.1f}s")

from faster_whisper import WhisperModel  # noqa: E402
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", os.path.join(work, "final16.wav")], check=True)
a, _ = sf.read(os.path.join(work, "final16.wav"), dtype="float32")
segs, _ = WhisperModel("small.en", compute_type="int8").transcribe(a)
heard = " ".join(s.text for s in segs)
norm = lambda t: re.findall(r"[a-z]+", t.lower().replace("42", "forty two").replace("23", "twenty three").replace("kilometer", "kilometre").replace("30", "thirty").replace("14", "fourteen").replace("10", "ten").replace("12", "twelve").replace("16", "sixteen"))
want = norm(" ".join(l["text"] for l in spec["lines"]))
ratio = difflib.SequenceMatcher(None, want, norm(heard), autojunk=False).ratio()
gate("narration understood in the final mix", ratio > 0.93, {"match": round(ratio, 3), "heard": heard.strip()})

ln = run("ffmpeg", "-hide_banner", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
lufs, peak = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ln)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ln)[-1])
gate("loudness -14 LUFS", abs(lufs + 14) < 1.2, lufs)
gate("true peak under -1", peak <= -0.9, peak)
v, sr = sf.read(os.path.join(work, "voice.wav"))
bed, br = sf.read(os.path.join(work, "bed.wav"))
v = v * 0.13 / np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2))
worst = []
for s in T["shots"]:
    x, y = s["speech"]
    rms = lambda d, r: 20 * np.log10(np.sqrt(np.mean(d[int(x * r):int(y * r)] ** 2)) + 1e-9)
    worst.append((round(rms(v, sr) - rms(bed, br), 1), s["id"]))
gate("voice at least 9 dB over music and effects", min(worst)[0] >= 9, min(worst))
n = len(json.load(open(os.path.join(work, "cues.json"))))
gate("sound effects are sparse (at most 1 per 1.4 s)", n <= dur / 1.4, n)

json.dump(results, open(os.path.join(work, "checks.json"), "w"), indent=1)
for r in results:
    print("PASS" if r["ok"] else "FAIL", r["gate"], "-", r["detail"])
sys.exit(0 if all(r["ok"] for r in results) else 1)
