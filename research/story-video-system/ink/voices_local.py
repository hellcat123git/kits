#!/usr/bin/env python3
"""voices_local.py <script.json> <model dir> <out dir> [approved narrator.wav]: the same recording as voices.py, on an
ordinary CPU (about 10 s per second of speech). Needs voxcpm==2.0.3 with torch==2.8.0 (newer torch lacks torch.jit.script).
Existing files are kept, so it resumes."""
import json, os, sys
import numpy as np, soundfile as sf, torch, librosa
from voxcpm import VoxCPM
script, model, out = sys.argv[1:4]; liked = sys.argv[4] if len(sys.argv) > 4 else None
S = json.load(open(script)); os.makedirs(out, exist_ok=True)
m = VoxCPM.from_pretrained(model, load_denoiser=False, optimize=False); sr = m.tts_model.sample_rate


def pitch(w):
    f0, v, _ = librosa.pyin(np.asarray(w, dtype=np.float32), fmin=55, fmax=500, sr=sr); p = f0[v]
    if len(p) < 20: return 999.0, 0.0
    return float(np.median(p)), float(np.subtract(*np.percentile(12 * np.log2(p / np.median(p)), [90, 10])))


def gen(path, seed, **k):
    if not os.path.exists(path):
        torch.manual_seed(seed); sf.write(path, m.generate(cfg_value=2.0, inference_timesteps=10, **k), sr)
    return sf.read(path, dtype="float32")[0]


REF = {}
for who, d in S["cast"].items():
    got = []
    for seed in range(5):
        p = f"{out}/design-{who}-{seed}.wav"; hz, rng = pitch(gen(p, 70 + seed, text=f"({d['style']}){d['says']}"))
        got.append((abs(12 * np.log2(hz / d["hz"])) - 0.6 * min(rng, 15), p)); print(who, seed, round(hz), "Hz, range", round(rng, 1), flush=True)
    REF[who] = [(min(got)[1], d["says"])]
if liked: REF["narrator"].append((liked, "Now listen to this, because what happens next is completely ridiculous."))
for row in S["lines"]:
    for v, (ref, said) in enumerate(REF[row["who"]]):
        for k in range(3 if row["who"] != "captain" else 4):
            gen(f"{out}/{row['id']}-v{v}-{k}.wav", 300 + k, text=row["text"], prompt_wav_path=ref, prompt_text=said, reference_wav_path=ref)
    print("done", row["id"], flush=True)
