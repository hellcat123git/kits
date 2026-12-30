#!/usr/bin/env python3
"""check.py <video.mp4> <shot.json>: machine checks, so review time goes to judgement. Prints PASS/FAIL lines."""
import json, re, subprocess, sys
import numpy as np

video, shot = sys.argv[1], json.load(open(sys.argv[2]))
ff = lambda *a: subprocess.run(["ffmpeg", "-nostats", "-i", video, *a], capture_output=True)
bad = 0
def report(ok, msg):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", msg)

dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]))
report(abs(dur - shot["duration"]) < 0.1, f"duration {dur:.2f}s")
log = ff("-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode()
lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
report(-18 < lufs < -13 and peak <= -1.0, f"loudness {lufs} LUFS, peak {peak} dBFS")
raw = ff("-vf", "fps=10,scale=160:90,format=gray", "-f", "rawvideo", "-").stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(int)
moved = (np.abs(np.diff(f, axis=0)) > 25).mean(axis=(1, 2))  # share of pixels that changed; ignores boil and grain
run = longest = 0
for m in moved:
    run = run + 1 if m < 0.004 else 0
    longest = max(longest, run)
report(longest <= 8, f"longest stretch with nothing moving {longest / 10:.1f}s (limit 0.8s)")
sys.exit(1 if bad else 0)
