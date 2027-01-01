# studio: script in, finished vertical short out

One command runs every stage. Each stage is skipped when its output already exists, so a failed run resumes.

```bash
python3 run.py videos/fold <work dir> --narrator ref.wav --blender <python with bpy> --tools <python with faster-whisper, pillow>
```

| Stage | File | What it does |
|---|---|---|
| voice | `voice_job.py` | Six takes of each line (VoxCPM2, cloned from `--narrator`) and three music tracks (ACE-Step) on a Kaggle GPU |
| pick | `pick.py` | Transcribes every take, keeps the best one per line, lays out the shots and records when each word is said |
| render | `render.py`, `render_job.py` | Blender Cycles frames at 1080x1920 on two Kaggle GPUs; `--local` renders here instead |
| finish | `finish.py` | Captions, on-screen numbers, sound effects made in code, music choice and ducking, loudness |
| check | `check.py` | Size, length, missing, black or frozen frames, speech still understood in the mix, loudness, voice over music, number of effects |

Use a narrator recording only with the speaker's permission.

## Make another video
A video is a folder under `videos/` with three files:
- `spec.json`: title, music description and the lines. Each line names its shot and the pause before it.
- `scenes.py`: one function per shot. It builds the set once and returns `update(t, duration, words)`, which poses it at time `t`.
- `beats.py`: when things happen in each shot. Picture, numbers and sound all read it, so they stay in step.

`kit.py` has geometry, materials and lights; `craft.py` has the papercraft props (clouds, stars, mountains, planets,
facades, desk items). The on-screen numbers and the sound cues in `finish.py` are written for `videos/fold`, so a new
video needs its own versions of those.

## Work on one shot
- Stills: `render.py <video> <timing.json> <out> --shot moon --at 0.1,0.9 --size 405x720 --samples 12`
- Redo some shots on Kaggle: `render_job.py <video> <timing.json> <kernel.py> --shot moon,mug`, then copy the new frames over the old.

## What the checks cannot tell you
They catch broken output, not dull output. Look at a contact sheet, name the three weakest things, fix them, repeat.
Nobody has listened to the sound until a person has.
