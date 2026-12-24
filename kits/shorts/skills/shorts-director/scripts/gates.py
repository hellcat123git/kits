#!/usr/bin/env python3
"""Quality gates for a Short: what code can measure is never left to a model.

Usage:
  gates.py <project> --pre            hyperframes check (lint, layout, contrast, Shorts safe zone, craft) before render
  gates.py <project> --render         render.mp4 via the pinned hyperframes
  gates.py <project> --post           frame/audio gates on render.mp4
  gates.py <project> --all            pre + render + post
Writes gates/pre.json, gates/post.json. Exit 1 if any gate fails.

Thresholds (starting values from research/shorts-quality; tune after real uploads):
  frozen stretch > 3 s fail (freezedetect -80 dB: -60/-50 dB call a small moving dot frozen)
  black frames (blackdetect pix_th 0.03 so dark navy grounds aren't flagged) > 0.4 s fail
  integrated loudness -14 ±1.5 LUFS, true peak <= -1.0 dBFS
  every beat must show visible change (mean frame difference over the beat above a floor)
  silence > 1.6 s inside the voice warns
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys

# HyperFrames reports craft findings as warnings even under --strict; for a Short these are failures.
ESCALATE = {"dead_stretch", "blank_span", "first_frame_empty", "film_silent", "text_below_floor", "line_unread",
            "outside_safe_zone", "media_missing_id", "text_occluded", "content_overlap", "clipped_text", "text_overflow",
            "caption_zone_collision", "contrast"}


def run(cmd, cwd=None, check=True, env=None):
    return subprocess.run(cmd, cwd=cwd, check=check, capture_output=True, text=True, env=env)


def hf(project):
    b = os.path.join(project, "node_modules", ".bin", "hyperframes")
    if not os.path.exists(b):
        sys.exit("hyperframes not installed in project (npm install)")
    return [os.path.abspath(b)]


def env():
    return dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", HYPERFRAMES_SKIP_SKILLS="1")


def pre(p):
    r = run(hf(p) + ["check", "--json", "--strict", "--safe-zone", "shorts", "--no-faces", "--no-cache", "--at-transitions",
                    "--max-transition-samples", "200"], cwd=p, check=False, env=env())
    out = r.stdout.strip()
    try:
        data = json.loads(out[out.index("{"):])
    except Exception:  # noqa: BLE001
        data = {"raw": out[-4000:], "stderr": r.stderr[-2000:]}
    issues = []

    def walk(x, path=""):
        if isinstance(x, dict):
            if ("message" in x or "msg" in x) and ("severity" in x or "level" in x or "code" in x or "rule" in x):
                issues.append(x)
            for k, v in x.items():
                walk(v, path + "/" + k)
        elif isinstance(x, list):
            for v in x:
                walk(v, path)

    walk(data)
    fails, warns = [], []
    for i in issues:
        sev = str(i.get("severity") or i.get("level") or "").lower()
        code = str(i.get("code") or i.get("rule") or sev)
        msg = f"[{code}] {i.get('message') or i.get('msg')}"
        if sev == "info":
            continue
        if sev in ("error", "fail", "fatal") or code in ESCALATE or code.startswith("contrast"):
            fails.append(msg)
        else:
            warns.append(msg)
    ok = r.returncode == 0 or not fails
    if r.returncode != 0 and not issues:
        fails.append(f"hyperframes check exited {r.returncode}: {(r.stderr or out)[-600:]}")
        ok = False
    rep = {"gate": "pre", "ok": ok and not fails, "exit": r.returncode, "fail": fails, "warn": warns}
    json.dump({"summary": rep, "check": data}, open(os.path.join(p, "gates", "pre.json"), "w"), indent=1)
    print_rep(rep)
    return rep["ok"]


def render(p):
    """Render in chunks (SHORTS_RENDER_CHUNK seconds, default 6; 0 = one pass), join losslessly, mux audio/mix.wav.
    Chunks keep browser memory bounded on long or heavy compositions and a stall only costs one chunk."""
    workers = os.environ.get("SHORTS_RENDER_WORKERS", "auto")  # GPU-less Linux/cloud boxes: 1-2
    quality = os.environ.get("SHORTS_RENDER_QUALITY", "looks")
    chunk = float(os.environ.get("SHORTS_RENDER_CHUNK", "6"))
    limit = float(os.environ.get("SHORTS_RENDER_CHUNK_TIMEOUT", "600"))  # seconds; a stalled chunk is killed and retried
    dur = json.load(open(os.path.join(p, "timing.json")))["duration"]
    fps = 30
    extra = ["--workers", workers, "--quality", quality, "--fps", str(fps)]
    out = os.path.join(p, "render.mp4")
    if chunk <= 0 or dur <= chunk * 1.25:
        r = run(hf(p) + ["render", "-o", "render.mp4"] + extra, cwd=p, check=False, env=env())
        print("\n".join((r.stdout + r.stderr).strip().splitlines()[-4:]))
        return r.returncode == 0 and os.path.exists(out)
    cdir = os.path.join(p, ".hyperframes", "chunks")
    os.makedirs(cdir, exist_ok=True)
    frames = int(round(dur * fps))
    step = int(chunk * fps)
    parts = []
    for i, f0 in enumerate(range(0, frames, step)):
        f1 = min(frames, f0 + step)
        t0, t1 = f0 / fps, f1 / fps
        part = os.path.join(cdir, f"c{i:02d}.mp4")
        for attempt in (1, 2, 3):
            pr = subprocess.Popen(hf(p) + ["render", "--start", f"{t0:.4f}", "--end", f"{t1:.4f}", "-o", os.path.abspath(part)] + extra,
                                  cwd=p, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env(), start_new_session=True)
            try:
                o, _ = pr.communicate(timeout=limit)
                ok, why = pr.returncode == 0 and os.path.exists(part), " | ".join(o.strip().splitlines()[-2:])
            except subprocess.TimeoutExpired:
                os.killpg(pr.pid, signal.SIGKILL)  # only this chunk's renderer and its browsers
                pr.communicate()
                ok, why = False, f"timed out after {limit:.0f} s (stalled browser?)"
            if ok:
                break
            print(f"  chunk {i} attempt {attempt} failed: {why}", flush=True)
        else:
            return False
        print(f"  chunk {i}: {t0:.2f}-{t1:.2f} s ok", flush=True)
        parts.append(part)
    lst = os.path.join(cdir, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in parts))
    joined = os.path.join(cdir, "video.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-map", "0:v", "-c", "copy", joined])
    mix = os.path.join(p, "audio", "mix.wav")
    if os.path.exists(mix):
        run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
    return os.path.exists(out)


def ff_lines(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def post(p):
    v = os.path.join(p, "render.mp4")
    if not os.path.exists(v):
        sys.exit("render.mp4 missing: gates.py --render first")
    timing = json.load(open(os.path.join(p, "timing.json")))
    fails, warns, info = [], [], {}
    pr = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", v]).stdout)
    vs = [s for s in pr["streams"] if s["codec_type"] == "video"]
    au = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    dur = float(pr["format"]["duration"])
    info.update(duration=round(dur, 2), size=f"{vs[0]['width']}x{vs[0]['height']}" if vs else None, audio=bool(au))
    if not vs or (vs[0]["width"], vs[0]["height"]) != (1080, 1920):
        fails.append(f"video must be 1080x1920 (got {info['size']})")
    if dur > 180:
        fails.append(f"{dur:.1f} s is longer than the 180 s Shorts limit")
    if not au:
        fails.append("no audio stream")
    if abs(dur - timing["duration"]) > 0.5:
        warns.append(f"render is {dur:.2f} s but voice is {timing['duration']:.2f} s")

    fz = ff_lines(["ffmpeg", "-hide_banner", "-i", v, "-vf", "freezedetect=n=-80dB:d=2", "-map", "0:v", "-f", "null", "-"])
    frozen = [(float(a), float(b)) for a, b in zip(re.findall(r"freeze_start: ([\d.]+)", fz), re.findall(r"freeze_end: ([\d.]+)", fz))]
    for a, b in frozen:
        (fails if b - a > 3 else warns).append(f"frozen picture {a:.1f}-{b:.1f} s ({b - a:.1f} s)")
    info["frozen"] = frozen

    bd = ff_lines(["ffmpeg", "-hide_banner", "-i", v, "-vf", "blackdetect=d=0.4:pix_th=0.03", "-map", "0:v", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
    for a, b in blacks:
        fails.append(f"black frames {float(a):.1f}-{float(b):.1f} s")

    if au:
        eb = ff_lines(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128=peak=true", "-map", "0:a", "-f", "null", "-"])
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)
        TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)
        if I:
            lufs = float(I[-1])
            info["lufs"] = lufs
            if abs(lufs + 14) > 1.5:
                fails.append(f"integrated loudness {lufs} LUFS (target -14 ±1.5): run mix.py")
        if TP:
            tp = float(TP[-1])
            info["true_peak"] = tp
            if tp > -1.0:
                fails.append(f"true peak {tp} dBFS (max -1.0)")
        sd = ff_lines(["ffmpeg", "-hide_banner", "-i", v, "-af", "silencedetect=noise=-45dB:d=1.6", "-map", "0:a", "-f", "null", "-"])
        for a, b in zip(re.findall(r"silence_start: ([\d.]+)", sd), re.findall(r"silence_end: ([\d.]+)", sd)):
            if float(b) < dur - 0.5:
                warns.append(f"silence {float(a):.1f}-{float(b):.1f} s")

    # cut rhythm and per-beat motion from one pass at 10 fps, 270x480
    m = run(["ffmpeg", "-hide_banner", "-v", "error", "-i", v, "-vf",
             "fps=10,scale=270:480,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
             "-f", "null", "-"]).stdout
    pts, vals = re.findall(r"pts_time:([\d.]+)", m), re.findall(r"YAVG=([\d.]+)", m)
    series = [(float(t), float(y)) for t, y in zip(pts, vals)]
    cuts = [t for t, y in series if y > 18]
    info["cuts"] = len(cuts)
    beats = []
    for b in timing["beats"]:
        seg = [y for t, y in series if b["start"] <= t < b["end"]]
        mean = sum(seg) / len(seg) if seg else 0
        peak = max(seg) if seg else 0
        beats.append({"n": b["n"], "mean_diff": round(mean, 3), "peak_diff": round(peak, 2)})
        if peak < 0.6:
            fails.append(f"beat {b['n']} ({b['start']:.1f}-{b['end']:.1f} s): no visible change (peak diff {peak:.2f})")
        elif mean < 0.08:
            warns.append(f"beat {b['n']}: barely moves (mean diff {mean:.3f}); is the change visible on a phone?")
    longest, run_start = 0.0, None
    for t, y in series:
        if y < 0.05:
            run_start = t if run_start is None else run_start
            longest = max(longest, t - run_start)
        else:
            run_start = None
    info["longest_still_s"] = round(longest, 1)
    if longest > 3:
        fails.append(f"longest stretch with no visible change: {longest:.1f} s (max 3)")
    info["beats"] = beats
    rep = {"gate": "post", "ok": not fails, "fail": fails, "warn": warns, "info": info}
    json.dump(rep, open(os.path.join(p, "gates", "post.json"), "w"), indent=1)
    print_rep(rep)
    return rep["ok"]


def print_rep(rep):
    print(f"== gate {rep['gate']}: {'PASS' if rep['ok'] else 'FAIL'}")
    for f in rep["fail"]:
        print("  FAIL ", f)
    for w in rep["warn"][:30]:
        print("  warn ", w)
    if len(rep["warn"]) > 30:
        print(f"  … {len(rep['warn']) - 30} more warnings in gates/{rep['gate']}.json")
    if rep.get("info"):
        i = {k: v for k, v in rep["info"].items() if k != "beats"}
        print("  info ", json.dumps(i))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--pre", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--post", action="store_true")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    p = a.project
    os.makedirs(os.path.join(p, "gates"), exist_ok=True)
    ok = True
    if a.pre or a.all:
        ok = pre(p) and ok
    if a.render or a.all:
        if not ok and a.all:
            print("pre gate failed: fix before rendering (or run --render explicitly)")
            sys.exit(1)
        ok = render(p) and ok
    if a.post or a.all:
        ok = post(p) and ok
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
