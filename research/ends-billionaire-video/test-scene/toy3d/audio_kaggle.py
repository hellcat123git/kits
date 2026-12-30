# Private audio bake-off: two open TTS models and one music model. Outputs land in /kaggle/working.
import subprocess, sys, textwrap
def pip(*a): subprocess.run([sys.executable, "-m", "pip", "install", "-q", *a], check=False)
def step(name, code):
    open(f"/tmp/gen_{name}.py", "w").write(textwrap.dedent(code))
    r = subprocess.run([sys.executable, f"/tmp/gen_{name}.py"], capture_output=True, text=True)
    open(f"/kaggle/working/{name}.log", "w").write(r.stdout[-6000:] + "\n--- stderr ---\n" + r.stderr[-6000:])
    print(name, "exit", r.returncode, r.stderr[-1500:], flush=True)

LINES = '''
CAST = {
 "narrator": ("A warm, lively male storyteller in his thirties, expressive, playful, clear American accent", "Now listen to this, because what happens next is completely ridiculous."),
 "pip": ("A cheeky, excited teenage boy, bright voice, fast and confident", "Okay, okay, hear me out, I have the best deal you will ever get!"),
 "oduya": ("A dry, witty older woman, low warm voice, slow and unimpressed", "Child, I have been selling bread since before your mother was born."),
}
LINES = [
 ("n1", "narrator", "playful, building suspense", "Pip has an offer. And honestly? It sounds harmless."),
 ("p1", "pip", "excited, pitching a deal", "One penny, today! Just one."),
 ("p2", "pip", "sly, leaning in", "Then tomorrow... you double it."),
 ("o1", "oduya", "amused and smug", "Ha! Deal."),
 ("n2", "narrator", "dramatic, amazed", "By day thirty, she owes him more than five million dollars!"),
]
'''
pip("voxcpm==2.0.3")
step("voxcpm", LINES + '''
import soundfile as sf, torch
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
sr = m.tts_model.sample_rate
import librosa, numpy as np
def pitch(w):
    f0, v, _ = librosa.pyin(np.asarray(w, dtype=np.float32), fmin=65, fmax=500, sr=sr)
    return float(np.median(f0[v])) if v.any() else 999.0
TARGET = {"narrator": 140, "pip": 290, "oduya": 180}
CAST["oduya"] = ("An elderly grandmother, deep low-pitched husky voice, slow, dry and unimpressed", CAST["oduya"][1])
for who, (design, sample) in CAST.items():
    best = None
    for seed in range(7, 15):
        torch.manual_seed(seed)
        w = m.generate(text=f"({design}){sample}", cfg_value=2.0, inference_timesteps=10)
        d = abs(pitch(w) - TARGET[who])
        if best is None or d < best[0]: best = (d, w)
    sf.write(f"/kaggle/working/ref-{who}.wav", best[1], sr)
    print(who, "reference picked, off by", best[0], flush=True)
for lid, who, style, text in LINES:
    ref = f"/kaggle/working/ref-{who}.wav"
    for take in range(6):
        torch.manual_seed(200 + take)
        w = m.generate(text=text, prompt_wav_path=ref, prompt_text=CAST[who][1], reference_wav_path=ref, cfg_value=2.0, inference_timesteps=16)
        sf.write(f"/kaggle/working/vox-{lid}-{take}.wav", w, sr)
''')
pip("diffusers==0.44.0", "accelerate")
step("music", '''
import torch, soundfile as sf
from diffusers import AceStepPipeline
pipe = AceStepPipeline.from_pretrained("ACE-Music/acestep-v15-xl-turbo-diffusers", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
P = {"bed": "playful cartoon comedy underscore, pizzicato strings, marimba, clarinet, light percussion, bouncy, instrumental, clean studio recording, 108 bpm",
     "rise": "comedic orchestral build up, pizzicato accelerating into brass and timpani climax, cartoon, instrumental, 120 bpm"}
for name, prompt in P.items():
    for seed in (1, 2):
        a = pipe(prompt=prompt, lyrics="[Instrumental]", audio_duration=30.0, generator=torch.Generator("cpu").manual_seed(seed)).audios[0]
        sf.write(f"/kaggle/working/music-{name}-{seed}.wav", a.T.cpu().float().numpy(), pipe.sample_rate)
''')
