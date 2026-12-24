#!/usr/bin/env python3
"""Voice a storyboard beat by beat with local Kokoro (via HyperFrames tts) and write the timing the score uses.

Usage: voice.py <project-dir> [--voice am_michael] [--speed 1.0] [--align] [--lead-in 0.15] [--tail 0.8]

Why per beat: each beat's start and end are then exact (picture-to-voice sync is the rule that matters most),
and changing one line re-voices only that beat (cached by text+voice+speed hash).
Word times inside a beat are estimated from syllable-ish weights; --align refines them with whisper
(`hyperframes transcribe`, needs its model download) and keeps the estimates if that fails.

Writes audio/beats/*.wav, audio/vo.wav (48 kHz mono), timing.json and timing.js (window.TIMING).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

SR = 48000


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout
    return float(out.strip())


def hf(project):
    local = os.path.join(project, "node_modules", ".bin", "hyperframes")
    if os.path.exists(local):
        return [local]
    sys.exit("hyperframes is not installed in the project (run npm install there)")


def weight(word):
    w = re.sub(r"[^a-z0-9]", "", word.lower())
    syl = max(1, len(re.findall(r"[aeiouy]+", w))) if w and not w.isdigit() else max(1, len(w))
    pause = 0.9 if re.search(r"[.!?]$", word) else 0.45 if re.search(r"[,;:—-]$", word) else 0
    return syl + 0.4, pause


def estimate_words(text, start, end):
    toks = text.split()
    if not toks:
        return []
    ws = [weight(t) for t in toks]
    total = sum(a + p for a, p in ws) or 1
    k = (end - start) / total
    out, t = [], start
    for tok, (a, p) in zip(toks, ws):
        d = a * k
        out.append({"w": tok, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + p * k
    return out


def align(project, vo_path, beats):
    """Replace estimated word times with whisper ones where the words match in order."""
    try:
        res = run(hf(project) + ["transcribe", vo_path, "--json", "--model", "base.en", "-d", project], cwd=project, timeout=900)
        data = json.loads(res.stdout.strip().splitlines()[-1])
    except Exception as e:  # noqa: BLE001
        print(f"align: skipped ({e.__class__.__name__}); keeping estimated word times", file=sys.stderr)
        return False
    found = []

    def walk(x):
        if isinstance(x, dict):
            text = x.get("word") or x.get("text")
            if isinstance(text, str) and "start" in x and "end" in x and len(text.split()) == 1:
                found.append((text.strip(), float(x["start"]), float(x["end"])))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(data)
    if not found:
        print("align: no word timestamps in transcript; keeping estimates", file=sys.stderr)
        return False
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    i = 0
    hits = 0
    for b in beats:
        for wd in b["words"]:
            for j in range(i, min(i + 6, len(found))):
                if norm(found[j][0]) == norm(wd["w"]) and b["start"] - 0.5 <= found[j][1] <= b["end"] + 0.5:
                    wd["start"], wd["end"] = round(found[j][1], 3), round(found[j][2], 3)
                    i = j + 1
                    hits += 1
                    break
    print(f"align: matched {hits} words with whisper timestamps")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float)
    ap.add_argument("--align", action="store_true")
    ap.add_argument("--lead-in", type=float, default=0.15)
    ap.add_argument("--tail", type=float, default=0.8)
    a = ap.parse_args()
    p = a.project
    sb = json.load(open(os.path.join(p, "storyboard.json")))
    vcfg = sb.get("video", {}).get("voice", {})
    voice = a.voice or vcfg.get("id", "am_michael")
    speed = a.speed or float(vcfg.get("speed", 1.0))
    bdir = os.path.join(p, "audio", "beats")
    os.makedirs(bdir, exist_ok=True)
    env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1")
    py = os.path.join(os.path.abspath(p), ".venv", "bin", "python")
    if os.path.exists(py):
        env["HYPERFRAMES_PYTHON"] = py

    parts, beats, t = [], [], a.lead_in
    lead = os.path.join(bdir, "lead.wav")
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(a.lead_in), lead])
    parts.append(lead)
    for b in sb["beats"]:
        n, text = b["n"], b["vo"].strip()
        h = hashlib.sha1(f"{voice}|{speed}|{text}".encode()).hexdigest()[:10]
        raw = os.path.join(bdir, f"b{n:02d}-{h}.raw.wav")
        clean = os.path.join(bdir, f"b{n:02d}-{h}.wav")
        if not os.path.exists(clean):
            for old in os.listdir(bdir):
                if old.startswith(f"b{n:02d}-"):
                    os.remove(os.path.join(bdir, old))
            txt = os.path.join(bdir, f"b{n:02d}.txt")
            open(txt, "w").write(text)
            run(hf(p) + ["tts", "--text-file", txt, "-o", raw, "--voice", voice, "--speed", str(speed)], cwd=p, env=env)
            # trim leading/trailing silence so beat boundaries are tight, resample to 48 kHz mono
            trim = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03,areverse," \
                   "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse"
            run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", trim, "-ar", str(SR), "-ac", "1", clean])
            os.remove(raw)
            os.remove(txt)
        d = duration(clean)
        pause = float(b.get("pause_after_s", 0.2) or 0)
        gap = os.path.join(bdir, f"gap{n:02d}.wav")
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{max(pause, 0.001):.3f}", gap])
        parts += [clean, gap]
        beats.append({"n": n, "start": round(t, 3), "vo_end": round(t + d, 3), "end": round(t + d + pause, 3),
                      "vo": text, "stress": b.get("stress"), "words": estimate_words(text, t, t + d)})
        t += d + pause
    tail = os.path.join(bdir, "tail.wav")
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(a.tail), tail])
    parts.append(tail)
    beats[-1]["end"] = round(t + a.tail, 3)
    lst = os.path.join(bdir, "concat.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in parts))
    vo = os.path.join(p, "audio", "vo.wav")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ar", str(SR), "-ac", "1", vo])
    total = round(duration(vo), 3)
    if a.align:
        align(p, vo, beats)
    timing = {"duration": total, "fps": 30, "voice": voice, "speed": speed, "words_estimated": not a.align, "beats": beats}
    json.dump(timing, open(os.path.join(p, "timing.json"), "w"), indent=1)
    open(os.path.join(p, "timing.js"), "w").write("/* generated by voice.py */\nwindow.TIMING = " + json.dumps(timing) + ";\n")
    words = sum(len(b["words"]) for b in beats)
    print(f"voice {voice} x{speed}: {len(beats)} beats, {words} words, {total:.1f} s ({words / max(total, 1):.2f} words/s)")
    for b in beats:
        print(f"  beat {b['n']:2}: {b['start']:6.2f} -> {b['end']:6.2f}  {b['vo'][:60]}")
    html = os.path.join(p, "index.html")
    if os.path.exists(html):
        s = open(html).read()
        # only the root composition and the soundtrack follow the voice length
        fix = lambda m: re.sub(r'data-duration="[^"]*"', f'data-duration="{total}"', m.group(0))
        s2 = re.sub(r'<(?:div[^>]*data-composition-id|audio)[^>]*>', fix, s)
        if s2 != s:
            open(html, "w").write(s2)
            print(f"index.html: set data-duration to {total}")
    shutil.rmtree(os.path.join(bdir, "__pycache__"), ignore_errors=True)


if __name__ == "__main__":
    main()
