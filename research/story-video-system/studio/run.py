#!/usr/bin/env python3
"""run.py <video dir> <work dir> --narrator ref.wav --blender <python with bpy> --tools <python with faster-whisper, pillow>

One command from script to finished short. Each stage is skipped if its output already exists, so a failed run resumes.
  1 voice   narration takes and music on a Kaggle GPU      4 finish  captions, numbers, sound, encode
  2 pick    best take per line, word timings               5 check   automatic quality gates
  3 render  every frame on a Kaggle GPU (or --local)
"""
import argparse, glob, os, subprocess, sys, zipfile
import kaggle

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("work")
ap.add_argument("--narrator", required=True)
ap.add_argument("--blender", default=sys.executable); ap.add_argument("--tools", default=sys.executable)
ap.add_argument("--local", action="store_true", help="render here instead of on Kaggle")
ap.add_argument("--samples", default="48")
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
name = os.path.basename(os.path.abspath(a.video))
W = os.path.abspath(a.work)
os.makedirs(W, exist_ok=True)
at = lambda *p: os.path.join(W, *p)


def sh(*cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def job(slug, script, out):
    kaggle.push(slug, script)
    s = kaggle.wait(slug)
    kaggle.download(slug, out)
    if s["status"] != "complete":
        sys.exit(f"{slug} ended as {s}; logs are in {out}")


if not glob.glob(at("takes", "*-0.wav")):
    sh(sys.executable, os.path.join(here, "voice_job.py"), os.path.join(a.video, "spec.json"), a.narrator, at("voice_kernel.py"))
    job(f"{name}-voices", at("voice_kernel.py"), at("takes"))
if not os.path.exists(at("timing.json")):
    sh(a.tools, os.path.join(here, "pick.py"), a.video, at("takes"), W)
for m in glob.glob(at("takes", "music-*.wav")):
    if not os.path.exists(at(os.path.basename(m))):
        os.link(m, at(os.path.basename(m)))
if not glob.glob(at("frames", "*.jpg")):
    if a.local:
        sh(a.blender, os.path.join(here, "render.py"), a.video, at("timing.json"), at("frames"), "--samples", a.samples)
    else:
        sh(sys.executable, os.path.join(here, "render_job.py"), a.video, at("timing.json"), at("render_kernel.py"), "--samples", a.samples)
        job(f"{name}-render", at("render_kernel.py"), at("render"))
        zipfile.ZipFile(at("render", "frames.zip")).extractall(at("frames"))
final = at(name + ".mp4")
sh(a.tools, os.path.join(here, "finish.py"), a.video, W, at("frames"), final)
sh(a.tools, os.path.join(here, "check.py"), a.video, W, final)
print("finished:", final)
