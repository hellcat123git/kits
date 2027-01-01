#!/usr/bin/env python3
"""render_job.py <video dir> <timing.json> <out_kernel.py> [--size 1080x1920] [--samples 48]
Packs the renderer, the video's scenes and the timing into one Kaggle script that renders on both T4 GPUs."""
import argparse, base64, io, os, tarfile

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("timing"); ap.add_argument("out")
ap.add_argument("--size", default="1080x1920"); ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--shot", help="comma-separated shots to (re)render; default all")
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as t:
    for f in ("render.py", "kit.py", "craft.py"):
        t.add(os.path.join(here, f), f)
    for f in ("scenes.py", "beats.py"):
        t.add(os.path.join(a.video, f), "video/" + f)
    t.add(a.timing, "timing.json")
KERNEL = '''import base64, glob, io, os, subprocess, tarfile, time, zipfile
os.makedirs("/kaggle/tmp/sys", exist_ok=True); os.chdir("/kaggle/tmp/sys")
tarfile.open(fileobj=io.BytesIO(base64.b64decode("@DATA@")), mode="r:gz").extractall(".", filter="data")
def sh(c): print("+", c, flush=True); subprocess.run(c, shell=True, check=True)
sh("pip install -q uv==0.8.17")
sh("uv venv -q -p 3.13 /kaggle/tmp/v && uv pip install -q --python /kaggle/tmp/v/bin/python bpy==5.2.6")
sh("apt-get install -y -qq libxrender1 libxi6 libxxf86vm1 libxfixes3 libxkbcommon0 libsm6 >/dev/null 2>&1 || true")
t0 = time.time(); procs = []
for i in range(2):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(i))
    procs.append(subprocess.Popen(f"/kaggle/tmp/v/bin/python render.py video timing.json /kaggle/tmp/frames --gpu --size @SIZE@ --samples @SAMPLES@ --part {i}/2 @SHOT@ > /kaggle/working/render-{i}.log 2>&1", shell=True, env=env))
while any(p.poll() is None for p in procs):
    time.sleep(240); print(len(glob.glob("/kaggle/tmp/frames/*.jpg")), "frames after", int(time.time() - t0), "s", flush=True)
with zipfile.ZipFile("/kaggle/working/frames.zip", "w", zipfile.ZIP_STORED) as z:
    for f in glob.glob("/kaggle/tmp/frames/*.jpg"): z.write(f, os.path.basename(f))
codes = [p.returncode for p in procs]; print("exit codes", codes, "frames", len(glob.glob("/kaggle/tmp/frames/*.jpg")))
assert codes == [0, 0], "a render process failed; see render-*.log"
'''
open(a.out, "w").write(KERNEL.replace("@DATA@", base64.b64encode(buf.getvalue()).decode()).replace("@SIZE@", a.size).replace("@SHOT@", f"--shot {a.shot}" if a.shot else "").replace("@SAMPLES@", str(a.samples)))
