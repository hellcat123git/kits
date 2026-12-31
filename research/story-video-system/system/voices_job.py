"""voices_job.py <script.json> <emotions.json> <out_kernel.py>: build the Kaggle script that voices every line with IndexTTS-2."""
import json, sys
rows = json.load(open(sys.argv[1])); emo = json.load(open(sys.argv[2]))
for r in rows: r["emo"] = emo[r["id"]]
GEN = r'''
import json, glob, random, numpy as np, torch
from indextts.infer_v2 import IndexTTS2
ROWS = json.load(open("/kaggle/working/rows.json"))
tts = IndexTTS2(cfg_path="checkpoints_2/config.yaml", model_dir="checkpoints_2", use_fp16=True, use_cuda_kernel=False, use_deepspeed=False)
tts.normalizer.normalize = lambda text, *a, **k: text  # its English normaliser turns "it\'s" into "it is"; the script already spells numbers out
REF = {w: sorted(glob.glob(f"/kaggle/input/**/ref-{w}.wav", recursive=True))[0] for w in ("narrator", "leo", "mum")}
for row in ROWS:
    for k, scale in enumerate([0.8, 1.0, 1.0, 1.25]):
        random.seed(40 + k); np.random.seed(40 + k); torch.manual_seed(40 + k)
        try:
            tts.infer(spk_audio_prompt=REF[row["who"]], text=row["text"], output_path=f"/kaggle/working/{row['id']}-s{k}.wav",
                      emo_vector=[min(0.9, x * scale) for x in row["emo"]], use_random=False, verbose=False)
        except Exception as e:
            print("FAIL", row["id"], k, repr(e)[:300], flush=True)
    print("done", row["id"], flush=True)
'''
KERNEL = '''import subprocess, os, json, shutil
def sh(c, **kw): print("+", c, flush=True); subprocess.run(c, shell=True, check=True, **kw)
sh("pip install -q uv==0.8.17")
os.environ["GIT_LFS_SKIP_SMUDGE"] = "1"
sh("git clone -q https://github.com/index-tts/index-tts /kaggle/tmp/index-tts && cd /kaggle/tmp/index-tts && git checkout -q d9e41aac89fd00b3d71497fddb287b7f24613712")
os.chdir("/kaggle/tmp/index-tts")
sh("uv sync -q")
sh("uv run python -c \\"from huggingface_hub import snapshot_download as d; d('IndexTeam/IndexTTS-2', revision='740dcaff', local_dir='checkpoints_2')\\"")
open("/kaggle/working/rows.json", "w").write(%r)
open("gen.py", "w").write(%r)
sh("uv run python gen.py")
'''
open(sys.argv[3], "w").write(KERNEL % (json.dumps(rows), GEN))
