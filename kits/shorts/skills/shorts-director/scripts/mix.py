#!/usr/bin/env python3
"""Mix voice + SFX cues + optional music (ducked under the voice) and normalise loudness.

Usage: mix.py <project-dir> [--music path.mp3] [--music-db -20] [--lufs -14] [--tp -2.0]

SFX cues come from storyboard beats: "sfx": [{"name": "whoosh", "at": "stress"|"start"|"end"|"word:battery", "offset": -0.1, "db": -4}]
  db is relative to the kit's levelled sounds: 0 ≈ a few dB under the voice; accents -2..-6, texture -8..-14.
Beds: video.ambience = [{"name": "amb-wind", "from": 0, "to": "beat:3:end", "db": 0, "fade": 0.8}] ("beat:N" = start of beat N).
Chain: voice levelled to -18 LUFS + high-pass/de-ess/compression/presence; SFX bus ducked lightly under the voice,
beds/music ducked deeper; limiter; then loudness normalisation. Output is stereo.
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


def bed_time(spec, tb, duration):
    """Seconds from a number, "beat:N" (start of beat N) or "beat:N:end"."""
    if isinstance(spec, (int, float)):
        return float(spec)
    s = str(spec)
    if s.startswith("beat:"):
        parts = s.split(":")
        b = tb[int(parts[1])]
        return b["end"] if len(parts) > 2 and parts[2] == "end" else b["start"]
    if s == "end":
        return duration
    return float(s)


def measure_lufs(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    return float(i[-1]) if i else None


VOICE_LUFS = -18.0  # voice is levelled to this before mixing; sfx.py one-shots sit around -18..-21, beds around -30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--music")
    ap.add_argument("--music-db", type=float)
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-2.0)  # AAC encoding adds ~0.5-1 dB of overshoot; the MP4 gate wants <= -1
    ap.add_argument("--no-voice-fx", action="store_true", help="skip the voice chain (high-pass, de-ess, compression, presence)")
    a = ap.parse_args()
    p = a.project
    sb = json.load(open(os.path.join(p, "storyboard.json")))
    timing = json.load(open(os.path.join(p, "timing.json")))
    vo = os.path.join(p, "audio", "vo.wav")
    if not os.path.exists(vo):
        sys.exit("audio/vo.wav missing: run voice.py first")
    tb = {b["n"]: b for b in timing["beats"]}
    dur = timing["duration"]
    vl = measure_lufs(vo) or VOICE_LUFS
    vgain = VOICE_LUFS - vl
    vchain = "" if a.no_voice_fx else ("highpass=f=75,deesser=i=0.4,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=140:makeup=1,"
                                       "equalizer=f=3200:t=q:w=1.2:g=2,")
    inputs, filters, sfx_labels, bed_labels, cues, beds = ["-i", vo], [], [], [], [], []
    filters.append(f"[0:a]aresample={SR},aformat=channel_layouts=mono,volume={vgain:.2f}dB,{vchain}"
                   f"aformat=channel_layouts=stereo,asplit=3[vo][key1][key2]")
    k = 1
    for b in sb["beats"]:
        for cue in b.get("sfx") or []:
            f = os.path.join(p, "audio", "sfx", cue["name"] + ".wav")
            if not os.path.exists(f):
                print(f"warning: sfx {f} missing; skipped", file=sys.stderr)
                continue
            t = cue_time(tb[b["n"]], cue)
            db = float(cue.get("db", -4))
            inputs += ["-i", f]
            filters.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo,volume={db}dB,adelay={int(t * 1000)}:all=1[s{k}]")
            sfx_labels.append(f"[s{k}]")
            cues.append({"beat": b["n"], "name": cue["name"], "t": round(t, 3), "db": db})
            k += 1
    # ambience / pads: video.ambience = [{"name": "amb-wind", "from": 0, "to": "beat:3:end", "db": 0, "fade": 0.8}, ...]
    for bed in (sb.get("video", {}).get("ambience") or []):
        f = os.path.join(p, "audio", "sfx", bed["name"] + ".wav")
        if not os.path.exists(f):
            print(f"warning: bed {f} missing; skipped", file=sys.stderr)
            continue
        t0 = bed_time(bed.get("from", 0), tb, dur)
        t1 = bed_time(bed.get("to", "end"), tb, dur)
        fd = float(bed.get("fade", 0.8))
        ln = max(0.1, t1 - t0)
        inputs += ["-stream_loop", "-1", "-i", f]
        filters.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo,atrim=0:{ln + fd:.3f},asetpts=PTS-STARTPTS,"
                       f"volume={float(bed.get('db', 0))}dB,afade=t=in:d={fd}:curve=qsin,afade=t=out:st={max(0, ln - 0.01):.3f}:d={fd}:curve=qsin,"
                       f"adelay={int(max(0, t0 - fd / 2) * 1000)}:all=1[b{k}]")
        bed_labels.append(f"[b{k}]")
        beds.append({"name": bed["name"], "from": round(t0, 2), "to": round(t1, 2), "db": bed.get("db", 0)})
        k += 1
    music = a.music or (sb.get("video", {}).get("music") or {}).get("file")
    if music and not os.path.isabs(music):
        music = os.path.join(p, music) if not os.path.exists(music) else music
    if music:
        if not os.path.exists(music):
            sys.exit(f"music file {music} not found")
        mdb = a.music_db if a.music_db is not None else float((sb.get("video", {}).get("music") or {}).get("db", -20))
        inputs += ["-stream_loop", "-1", "-i", music]
        filters.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo,volume={mdb}dB,atrim=0:{dur},"
                       f"afade=t=out:st={max(0, dur - 1.2)}:d=1.2[mus]")
        bed_labels.append("[mus]")
    mix_in = ["[vo]"]
    # SFX bus: gentle duck under the voice so effects never mask a word
    if sfx_labels:
        filters.append(f"{''.join(sfx_labels)}amix=inputs={len(sfx_labels)}:normalize=0,highpass=f=35[sfxsum]" if len(sfx_labels) > 1
                       else f"{sfx_labels[0]}highpass=f=35[sfxsum]")
        filters.append("[sfxsum][key1]sidechaincompress=threshold=0.05:ratio=3:attack=8:release=200[sfxbus]")
        mix_in.append("[sfxbus]")
    else:
        filters.append("[key1]anullsink")
    # bed bus (ambience, pads, music): deeper duck
    if bed_labels:
        filters.append(f"{''.join(bed_labels)}amix=inputs={len(bed_labels)}:normalize=0[bedsum]" if len(bed_labels) > 1
                       else f"{bed_labels[0]}anull[bedsum]")
        filters.append("[bedsum][key2]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[bedbus]")
        mix_in.append("[bedbus]")
    else:
        filters.append("[key2]anullsink")
    filters.append(f"{''.join(mix_in)}amix=inputs={len(mix_in)}:normalize=0:duration=first,alimiter=limit=0.7:attack=3:release=60:level=false[pre]")
    pre = os.path.join(p, "audio", "pre.wav")
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[pre]", "-t", f"{dur}", "-ac", "2", "-ar", str(SR), pre])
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
    def momentary(path):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        return [float(x) for x in re.findall(r"lavfi.r128.M=(-?[\d.]+)", e)]

    mm, vv = momentary(out), momentary(vo)
    n = min(len(mm), len(vv))
    sp = sorted(mm[i] for i in range(n) if vv[i] > -30)
    gp = sorted(mm[i] for i in range(n) if vv[i] < -55)
    vob = round(sp[len(sp) // 2] - gp[len(gp) // 2], 1) if sp and gp else None
    if vob is not None and vob < 12:
        print(f"warning: voice is only {vob} dB above the background in pauses (aim >= 12-15): lower video.ambience db or cue db", file=sys.stderr)
    rep = {"voice_over_background_db": vob, "cues": cues, "beds": beds, "voice_gain_db": round(vgain, 2), "music": music, "target_lufs": a.lufs, "integrated_lufs": float(I[-1]) if I else None,
           "true_peak_dbfs": float(TP[-1]) if TP else None}
    json.dump(rep, open(os.path.join(p, "audio", "mix.json"), "w"), indent=1)
    print(f"mix: {len(cues)} sfx cues, {len(beds)} beds, music={'yes' if music else 'no'}, {rep['integrated_lufs']} LUFS, peak {rep['true_peak_dbfs']} dBFS voice over background {rep['voice_over_background_db']} dB -> {out}")


if __name__ == "__main__":
    main()
