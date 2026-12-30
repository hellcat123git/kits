#!/usr/bin/env python3
"""Voice script.json with local Kokoro. Usage: voice.py <toolchain-dir> <out-dir>  (toolchain-dir: a shorts new.sh project)"""
import json, os, subprocess, sys
tool, out = (os.path.abspath(a) for a in sys.argv[1:3])
os.makedirs(out, exist_ok=True)
env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", HYPERFRAMES_PYTHON=f"{tool}/.venv/bin/python")
def run(*c, **k): return subprocess.run(c, check=True, capture_output=True, text=True, **k).stdout
script = sys.argv[3] if len(sys.argv) > 3 else "script.json"
vname = sys.argv[4] if len(sys.argv) > 4 else "am_michael"
t, lines = float(os.environ.get("LEAD", 0.5)), []
for ln in json.load(open(os.path.join(os.path.dirname(__file__), script))):
    raw, wav, txt = (f"{out}/{ln['id']}{e}" for e in (".raw.wav", ".wav", ".txt"))
    open(txt, "w").write(ln["text"])
    run(f"{tool}/node_modules/.bin/hyperframes", "tts", "--text-file", txt, "-o", raw, "--voice", vname, env=env, cwd=tool)
    trim = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03,areverse"
    run("ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"{trim},{trim}", "-ar", "48000", "-ac", "1", wav)
    d = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav))
    lines.append({"id": ln["id"], "start": round(t, 3), "end": round(t + d, 3), "file": wav})
    t += d + ln["pause"]
json.dump({"duration": round(t, 3), "lines": lines}, open(f"{out}/timing.json", "w"), indent=1)
print(json.dumps([[l["id"], l["start"], l["end"]] for l in lines]), round(t, 2))
