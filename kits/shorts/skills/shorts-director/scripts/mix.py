#!/usr/bin/env python3
"""Mix voice + SFX cues + optional music (ducked under the voice) and normalise loudness.

Usage: mix.py <project-dir> [--music path.mp3] [--music-db -20] [--lufs -14] [--tp -1.5]

SFX cues come from storyboard beats: "sfx": [{"name": "whoosh", "at": "stress"|"start"|"end"|"word:battery", "offset": -0.1, "db": -6}]
Files are looked up in audio/sfx/<name>.wav (scripts/sfx.py makes a licence-free set; replace with your own cleared sounds).
Music: video.music = {"file": "audio/music.mp3", "db": -20} or --music. Use only tracks you have the right to use
(e.g. YouTube Audio Library, your own); AI-generated music needs a commercial-use licence.
Loudness: two-pass loudnorm to -14 LUFS integrated, -1.5 dBTP (a common target for YouTube; not an official spec).
Writes audio/mix.wav and audio/mix.json (cue list + measured loudness).
"""
import argparse
import json
import os
import re
import subprocess
import sys

SR = 48000


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def cue_time(beat, cue):
    at = str(cue.get("at", "stress"))
    off = float(cue.get("offset", 0))
    if at == "start":
        t = beat["start"]
    elif at == "end":
        t = beat.get("vo_end", beat["end"])
    elif at.startswith("word:") or at == "stress":
        key = at[5:] if at.startswith("word:") else (beat.get("stress") or "")
        norm = lambda s: re.sub(r"[^a-z0-9%]", "", s.lower())
        t = next((w["start"] for w in beat["words"] if norm(w["w"]) == norm(key)), beat["start"])
    else:
        t = beat["start"] + float(at)
    return max(0.0, t + off)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--music")
    ap.add_argument("--music-db", type=float)
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.5)
    a = ap.parse_args()
    p = a.project
    sb = json.load(open(os.path.join(p, "storyboard.json")))
    timing = json.load(open(os.path.join(p, "timing.json")))
    vo = os.path.join(p, "audio", "vo.wav")
    if not os.path.exists(vo):
        sys.exit("audio/vo.wav missing: run voice.py first")
    tb = {b["n"]: b for b in timing["beats"]}
    inputs, filters, labels, cues = ["-i", vo], [], [], []
    k = 1
    for b in sb["beats"]:
        for cue in b.get("sfx") or []:
            f = os.path.join(p, "audio", "sfx", cue["name"] + ".wav")
            if not os.path.exists(f):
                print(f"warning: sfx {f} missing; skipped", file=sys.stderr)
                continue
            t = cue_time(tb[b["n"]], cue)
            db = float(cue.get("db", -8))
            inputs += ["-i", f]
            ms = int(t * 1000)
            filters.append(f"[{k}:a]aresample={SR},volume={db}dB,adelay={ms}:all=1[s{k}]")
            labels.append(f"[s{k}]")
            cues.append({"beat": b["n"], "name": cue["name"], "t": round(t, 3), "db": db})
            k += 1
    music = a.music or (sb.get("video", {}).get("music") or {}).get("file")
    if music and not os.path.isabs(music):
        music = os.path.join(p, music) if not os.path.exists(music) else music
    filters.insert(0, f"[0:a]aresample={SR},asplit=2[vo][key]")
    mix_in = ["[vo]"] + labels
    if music:
        if not os.path.exists(music):
            sys.exit(f"music file {music} not found")
        mdb = a.music_db if a.music_db is not None else float((sb.get("video", {}).get("music") or {}).get("db", -20))
        inputs += ["-stream_loop", "-1", "-i", music]
        filters.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=mono,volume={mdb}dB,atrim=0:{timing['duration']},"
                       f"afade=t=out:st={max(0, timing['duration'] - 1.2)}:d=1.2[mus]")
        filters.append("[mus][key]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[duck]")
        mix_in.append("[duck]")
    else:
        filters.append("[key]anullsink")
    filters.append(f"{''.join(mix_in)}amix=inputs={len(mix_in)}:normalize=0:duration=first[pre]")
    pre = os.path.join(p, "audio", "pre.wav")
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[pre]", "-ac", "1", "-ar", str(SR), pre])
    # pass 1: measure
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", f"loudnorm=I={a.lufs}:TP={a.tp}:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I={a.lufs}:TP={a.tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = os.path.join(p, "audio", "mix.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", pre, "-af", ln, "-ar", str(SR), "-ac", "2", out])
    os.remove(pre)

    def measure(path):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        i, tp = re.findall(r"I:\s+(-?[\d.]+) LUFS", e), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
        return (float(i[-1]) if i else None), (float(tp[-1]) if tp else None)

    lufs, peak = measure(out)
    if lufs is not None and peak is not None and abs(lufs - a.lufs) > 0.3:
        gain = min(a.lufs - lufs, a.tp - peak)  # never push the peak past the ceiling
        if abs(gain) > 0.1:
            tmp = out + ".tmp.wav"
            run(["ffmpeg", "-y", "-v", "error", "-i", out, "-af", f"volume={gain:.2f}dB", tmp])
            os.replace(tmp, out)
    after = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", after)
    TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", after)
    rep = {"cues": cues, "music": music, "target_lufs": a.lufs, "integrated_lufs": float(I[-1]) if I else None,
           "true_peak_dbfs": float(TP[-1]) if TP else None}
    json.dump(rep, open(os.path.join(p, "audio", "mix.json"), "w"), indent=1)
    print(f"mix: {len(cues)} sfx cues, music={'yes' if music else 'no'}, {rep['integrated_lufs']} LUFS, peak {rep['true_peak_dbfs']} dBFS -> {out}")


if __name__ == "__main__":
    main()
