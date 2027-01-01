#!/usr/bin/env python3
"""voices.py <script.json> <old narrator.wav> <out_kernel.py>: Kaggle script that designs one voice per character from a
written description (nobody's voice is copied), records every line in several takes, and composes the music."""
import base64, json, sys
GEN = '''
import json, numpy as np, soundfile as sf, torch, librosa
from voxcpm import VoxCPM
S = json.load(open("/kaggle/working/script.json"))
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False); sr = m.tts_model.sample_rate
def pitch(w):
    f0, v, _ = librosa.pyin(np.asarray(w, dtype=np.float32), fmin=55, fmax=500, sr=sr); p = f0[v]
    if len(p) < 20: return 999.0, 0.0
    st = 12 * np.log2(p / np.median(p)); return float(np.median(p)), float(np.percentile(st, 90) - np.percentile(st, 10))
REF = {}
for who, d in S["cast"].items():
    got = []
    for seed in range(14):
        torch.manual_seed(70 + seed)
        w = m.generate(text=f"({d['style']}){d['says']}", cfg_value=2.0, inference_timesteps=16)
        hz, rng = pitch(w); got.append((abs(12 * np.log2(hz / d["hz"])) - 0.6 * min(rng, 15), seed, hz, rng, w))
    got.sort(key=lambda g: g[0])
    for i in (0, 1): sf.write(f"/kaggle/working/ref-{who}-{i}.wav", got[i][4], sr); print(who, i, got[i][1:4], flush=True)
    REF[who] = [(f"/kaggle/working/ref-{who}-{i}.wav", d["says"]) for i in (0, 1)]
REF["narrator"].append(("/kaggle/working/ref-liked.wav", "Now listen to this, because what happens next is completely ridiculous."))
for row in S["lines"]:
    for v, (ref, said) in enumerate(REF[row["who"]]):
        for k in range(5):
            torch.manual_seed(300 + k)
            w = m.generate(text=row["text"], prompt_wav_path=ref, prompt_text=said, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=20)
            sf.write(f"/kaggle/working/{row['id']}-v{v}-{k}.wav", w, sr)
    print("done", row["id"], flush=True)
'''
MUSIC = '''
import json, torch, soundfile as sf
from diffusers import AceStepPipeline
S = json.load(open("/kaggle/working/script.json"))
pipe = AceStepPipeline.from_pretrained("ACE-Music/acestep-v15-xl-turbo-diffusers", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
for seed in (1, 2, 3):
    a = pipe(prompt=S["music"], lyrics="[Instrumental]", audio_duration=45.0, generator=torch.Generator("cpu").manual_seed(seed)).audios[0]
    sf.write(f"/kaggle/working/music-{seed}.wav", a.T.cpu().float().numpy(), pipe.sample_rate)
'''
KERNEL = '''import base64, subprocess, sys
def pip(*a): subprocess.run([sys.executable, "-m", "pip", "install", "-q", *a], check=False)
def step(name, code):
    open(f"/tmp/{name}.py", "w").write(code)
    r = subprocess.run([sys.executable, f"/tmp/{name}.py"], capture_output=True, text=True)
    open(f"/kaggle/working/{name}.log", "w").write(r.stdout[-6000:] + "\\n--- stderr ---\\n" + r.stderr[-6000:])
    print(name, "exit", r.returncode, r.stdout[-900:], r.stderr[-1500:], flush=True)
open("/kaggle/working/script.json", "w").write(%r)
open("/kaggle/working/ref-liked.wav", "wb").write(base64.b64decode(%r))
pip("voxcpm==2.0.3")
step("voice", %r)
pip("diffusers==0.44.0", "accelerate")
step("music", %r)
'''
s, ref, out = sys.argv[1:4]
open(out, "w").write(KERNEL % (json.dumps(json.load(open(s))), base64.b64encode(open(ref, "rb").read()).decode(), GEN, MUSIC))
