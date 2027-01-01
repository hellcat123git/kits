#!/usr/bin/env python3
"""voice_job.py <spec.json> <narrator.wav> <out_kernel.py>: Kaggle script that records every line (VoxCPM2) and composes a music bed (ACE-Step)."""
import base64, json, sys

spec, ref, out = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
GEN_VOICE = '''
import json, numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM
spec = json.load(open("/kaggle/working/spec.json"))
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
sr = m.tts_model.sample_rate
ref = "/kaggle/working/ref-narrator.wav"
for row in spec["lines"]:
    for k in range(6):
        torch.manual_seed(900 + k)
        w = m.generate(text=row["text"], prompt_wav_path=ref, prompt_text=spec["narrator_ref_text"], reference_wav_path=ref, cfg_value=2.0, inference_timesteps=20)
        sf.write(f"/kaggle/working/{row['id']}-{k}.wav", w, sr)
    print("done", row["id"], flush=True)
'''
GEN_MUSIC = '''
import json, torch, soundfile as sf
from diffusers import AceStepPipeline
spec = json.load(open("/kaggle/working/spec.json"))
pipe = AceStepPipeline.from_pretrained("ACE-Music/acestep-v15-xl-turbo-diffusers", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
for seed in (1, 2, 3):
    a = pipe(prompt=spec["music_prompt"], lyrics="[Instrumental]", audio_duration=75.0, generator=torch.Generator("cpu").manual_seed(seed)).audios[0]
    sf.write(f"/kaggle/working/music-{seed}.wav", a.T.cpu().float().numpy(), pipe.sample_rate)
'''
KERNEL = '''import base64, subprocess, sys
def pip(*a): subprocess.run([sys.executable, "-m", "pip", "install", "-q", *a], check=False)
def step(name, code):
    open(f"/tmp/{name}.py", "w").write(code)
    r = subprocess.run([sys.executable, f"/tmp/{name}.py"], capture_output=True, text=True)
    open(f"/kaggle/working/{name}.log", "w").write(r.stdout[-4000:] + "\\n--- stderr ---\\n" + r.stderr[-6000:])
    print(name, "exit", r.returncode, r.stdout[-600:], r.stderr[-1500:], flush=True)
open("/kaggle/working/spec.json", "w").write(%r)
open("/kaggle/working/ref-narrator.wav", "wb").write(base64.b64decode(%r))
pip("voxcpm==2.0.3")
step("voice", %r)
pip("diffusers==0.44.0", "accelerate")
step("music", %r)
'''
open(out, "w").write(KERNEL % (json.dumps(spec), base64.b64encode(open(ref, "rb").read()).decode(), GEN_VOICE, GEN_MUSIC))
