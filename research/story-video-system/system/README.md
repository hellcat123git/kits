# Story video system

Script in, finished cartoon story video out, using free tools only. Built for "The Number"; the parts that are specific to
that story are `shots.py`, `make_emotions.py` and the sets it uses.

## Stages

| # | Stage | Command | Output |
|---|---|---|---|
| 1 | Assets (CC0, pinned) | `bash fetch_assets.sh <assets>` | characters, animation clips, furniture, HDRI |
| 2 | Direction of the voices | edit `make_emotions.py`, then `python3 make_emotions.py` | `emotions.json` |
| 3 | Voices (Kaggle T4) | `python3 voices_job.py <script.json> emotions.json job.py` then `python3 kaggle_push.py <slug> job.py <kernel with ref-*.wav>` | 4 takes per line |
| 4 | Pick takes and mix | `../../ends-billionaire-video/the-number/{judge.py,mix.py}` | `timing.json`, `mix.wav` |
| 5 | Shot plan | edit `shots.py` | one entry per cut, with what the viewer must understand |
| 6 | Review loop | `bash review.sh <assets> timing.json <work>`, then run the `agents/frame-critic.md` agent; fix; repeat | contact sheets |
| 7 | Render (Kaggle T4 x2) | `python3 render_job.py timing.json job.py` then `kaggle_push.py` | `frames.zip` |
| 8 | Finish | `python3 compose.py <frames> timing.json mix.wav out.mp4` | captions, floating numbers, sound |

Local Blender: `pip install bpy==5.2.6` (Python 3.13). No GPU is needed for stills.

## Rules learned the hard way

- Look at every shot as a still before any full render. The first pass had 30+ broken frames that the code could not know about.
- Characters from VRM files are unlit and look pasted on until their materials respond to the room light (`toon.lit`).
- The animation library idles with bent knees, chin down, half-closed fists and feet apart. `director.py` corrects each.
- Frame from the character's real eye position, never from fixed camera coordinates.
- A number above a head needs headroom: widen the shot instead of pushing the face down.
- Give each character a different silhouette or hair colour, or viewers confuse them.
- Judge voice takes blind: an audio model told the wanted emotion just repeats it.

## Third-party pieces

| What | Source | Licence |
|---|---|---|
| Characters | madjin/vrm-samples (VRoid samples) | CC0 per each file's metadata |
| Animation clips | J-Ponzo/gltf-universal-animation-library (Quaternius) | CC0 |
| Furniture, plants, HDRI | polyhaven.com | CC0 |
| Renderer | Blender 5.2 (`bpy`) | GPL (tool only; renders are yours) |
| Voices | IndexTTS-2 | bilibili Model Use License: commercial use allowed below 100M monthly users and RMB 1bn revenue |
| Music | ACE-Step 1.5 | MIT |

Not done yet: hair and cloth do not move on their own, there is no real crouch or sit-down transition, and the street,
porch and bedroom are built from simple blocks, so they are plainer than the kitchen.
