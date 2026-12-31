# Voices and music for "The Number". Narrator and Leo reuse approved reference voices from earlier private kernels.
import subprocess, sys, textwrap, json, glob
def pip(*a): subprocess.run([sys.executable, "-m", "pip", "install", "-q", *a], check=False)
def step(name, code):
    open(f"/tmp/gen_{name}.py", "w").write(textwrap.dedent(code))
    r = subprocess.run([sys.executable, f"/tmp/gen_{name}.py"], capture_output=True, text=True)
    open(f"/kaggle/working/{name}.log", "w").write(r.stdout[-6000:] + "\n--- stderr ---\n" + r.stderr[-6000:])
    print(name, "exit", r.returncode, r.stdout[-800:], r.stderr[-1500:], flush=True)
open("/tmp/script.json", "w").write(__SCRIPT__)
pip("voxcpm==2.0.3")
step("voices", '''
import json, glob, shutil, numpy as np, soundfile as sf, torch, librosa
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
sr = m.tts_model.sample_rate
find = lambda n: sorted(glob.glob("/kaggle/input/**/" + n, recursive=True))[0]
def pitch(w):
    f0, v, _ = librosa.pyin(np.asarray(w, dtype=np.float32), fmin=65, fmax=500, sr=sr)
    p = f0[v]
    if not len(p): return 999.0, 0.0
    st = 12 * np.log2(p / np.median(p))
    return float(np.median(p)), float(np.percentile(st, 90) - np.percentile(st, 10))
REF = {"narrator": (find("ref-narrator.wav"), "Now listen to this, because what happens next is completely ridiculous."),
       "leo": (find("ref-c.wav"), "Wait, wait, wait. Before you say no, just listen to me for one second, because this is honestly the best deal you will ever hear!")}
MUM = "Good morning, love. I made pancakes, and no, you cannot have them in your room. Come and sit with me for a minute."
best = None
for seed in range(40, 52):
    torch.manual_seed(seed)
    w = m.generate(text="(A warm, gentle mother in her forties, natural, affectionate, a little playful, clear American accent)" + MUM, cfg_value=2.0, inference_timesteps=16)
    p, r = pitch(w)
    score = abs(12 * np.log2(p / 205)) - 0.3 * min(r, 12)
    if best is None or score < best[0]: best = (score, w)
sf.write("/kaggle/working/ref-mum.wav", best[1], sr)
REF["mum"] = ("/kaggle/working/ref-mum.wav", MUM)
for who, (path, _) in REF.items():
    if who != "mum": shutil.copy(path, f"/kaggle/working/ref-{who}.wav")
for row in json.load(open("/tmp/script.json")):
    ref, said = REF[row["who"]]
    takes = 6 if len(row["text"].split()) < 6 else 4
    for k in range(takes):
        torch.manual_seed(500 + k)
        w = m.generate(text=row["text"], prompt_wav_path=ref, prompt_text=said, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=16)
        sf.write(f"/kaggle/working/{row['id']}-{k}.wav", w, sr)
    print("done", row["id"], flush=True)
''')
pip("diffusers==0.44.0", "accelerate")
step("music", '''
import torch, soundfile as sf
from diffusers import AceStepPipeline
pipe = AceStepPipeline.from_pretrained("ACE-Music/acestep-v15-xl-turbo-diffusers", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling()
P = {"mystery": "mysterious curious cinematic underscore, soft pizzicato strings, celesta, light clarinet, gentle pulse, animated film, instrumental, 96 bpm",
     "tense": "tense anxious underscore, ostinato strings, low piano, ticking clock percussion, building unease, cinematic, instrumental, 110 bpm",
     "sad": "tender emotional solo piano with soft warm strings, slow, bittersweet, intimate film score, instrumental, 68 bpm",
     "hope": "hopeful uplifting build, piano and strings gradually adding light drums and glockenspiel, warm, heartfelt animated film, instrumental, 92 bpm"}
for name, prompt in P.items():
    for seed in (1, 2):
        a = pipe(prompt=prompt, lyrics="[Instrumental]", audio_duration=60.0, generator=torch.Generator("cpu").manual_seed(seed)).audios[0]
        sf.write(f"/kaggle/working/music-{name}-{seed}.wav", a.T.cpu().float().numpy(), pipe.sample_rate)
''')
