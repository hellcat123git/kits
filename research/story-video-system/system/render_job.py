"""render_job.py <timing.json> <out_kernel.py> [--samples 32] [--size 1280x720] [--fps 12]
Packs this system plus the timing into one Kaggle script that renders every frame on both T4s."""
import argparse, base64, io, os, tarfile
ap = argparse.ArgumentParser(); ap.add_argument("timing"); ap.add_argument("out"); ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--size", default="1280x720"); ap.add_argument("--fps", type=int, default=12); a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__)); buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as t:
    for f in ["lib.py", "toon.py", "motion.py", "sets.py", "shots.py", "director.py", "fetch_assets.sh", "fetch_polyhaven.py"]: t.add(os.path.join(here, f), f)
    t.add(a.timing, "timing.json")
kernel = f'''import base64, io, os, subprocess, tarfile, time, glob, zipfile
os.makedirs("/kaggle/tmp/sys", exist_ok=True); os.chdir("/kaggle/tmp/sys")
tarfile.open(fileobj=io.BytesIO(base64.b64decode("{base64.b64encode(buf.getvalue()).decode()}")), mode="r:gz").extractall(".", filter="data")
def sh(c): print("+", c, flush=True); subprocess.run(c, shell=True, check=True)
sh("pip install -q uv==0.8.17")
sh("uv venv -q -p 3.13 /kaggle/tmp/v && uv pip install -q --python /kaggle/tmp/v/bin/python bpy==5.2.6 pillow==11.3.0")
sh("apt-get install -y -qq libxrender1 libxi6 libxxf86vm1 libxfixes3 libxkbcommon0 libsm6 >/dev/null 2>&1 || true")
sh("bash fetch_assets.sh /kaggle/tmp/assets")
t0 = time.time(); procs = []
for i in range(2):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(i))
    procs.append(subprocess.Popen(f"/kaggle/tmp/v/bin/python director.py /kaggle/tmp/assets timing.json /kaggle/tmp/frames --gpu --fps {a.fps} --size {a.size} --samples {a.samples} --part {{i}}/2 > /kaggle/working/render-{{i}}.log 2>&1", shell=True, env=env))
while any(p.poll() is None for p in procs):
    time.sleep(300); print(len(glob.glob("/kaggle/tmp/frames/*.jpg")), "frames after", int(time.time() - t0), "s", flush=True)
    for i in range(2): sh(f"grep -E 'FRAME|GPU|Error' /kaggle/working/render-{{i}}.log | tail -2 || true")
with zipfile.ZipFile("/kaggle/working/frames.zip", "w", zipfile.ZIP_STORED) as z:
    for f in glob.glob("/kaggle/tmp/frames/*"): z.write(f, os.path.basename(f))
codes = [p.returncode for p in procs]; print("exit codes", codes, "frames", len(glob.glob("/kaggle/tmp/frames/*.jpg")))
assert codes == [0, 0], "a render process failed; see render-*.log"
'''
open(a.out, "w").write(kernel)
