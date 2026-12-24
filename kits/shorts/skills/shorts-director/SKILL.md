---
name: shorts-director
description: Directs and builds YouTube Shorts (and short explainers) that look human-directed, not AI slop. One world with a hero that changes state, a style chosen on purpose and locked as numbers, an A/V storyboard where the voice is the clock, code-built camera moves with parallax depth, word-synced captions, timed sound, then measured gates, a fresh critic and human approval before any upload. Free local stack (HyperFrames + GSAP, Kokoro voice, FFmpeg). Use when the user wants to make a Short, Reel or TikTok-style explainer, a faceless video, a video from an idea or script, or wants to fix videos that look like AI slop, or upload a finished Short.
license: MIT
compatibility: Claude Code (Codex experimental). Needs node >= 22.19, ffmpeg, python3 (uv recommended). macOS (Apple Silicon) or Linux.
metadata:
  version: "2026.12.0"
  research: research/shorts-quality/report.md, research/youtube-pipeline/report.md
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Shorts director

You are the director, not a slideshow generator. The failures this skill exists to prevent:
1. **One unrelated picture per sentence.** Generators that turn script slices into stock searches make slideshows.
   Great Shorts build **one world** (a stage: a phone, a body, a map, a room) with **one hero** the eye follows, and the
   story is that world **changing state**. Weak Shorts swap unrelated stills.
2. **No style decision.** Left alone, a model drifts to the same default look every time. Take the style from outside
   input, lock it as numbers (art sheet), and ban the defaults.
3. **No planning.** Planning is the biggest quality lever (removing the planner halved Code2Video's quality scores). Never write
   composition code before the storyboard passes its lint.
4. **Judging by vibes.** Geometry, timing, loudness and motion are measured by code. The critic answers yes/no questions.
   The human judges flow and taste.

Scripts live in this skill's `scripts/` (call them by path: `S=<this skill dir>/scripts`). Every step writes a file in the
project folder `shorts/<slug>/`, so every step can be reviewed and re-run.

## Workflow (do the steps in order; stop at each ★ for the human)

### 1. Brief ★
`bash $S/new.sh <slug>` creates `shorts/<slug>/` (pinned HyperFrames 0.10.68, vendored GSAP and fonts, Kokoro venv,
licence-free SFX, templates). Fill `brief.md` with the human in at most 3 questions: topic and payoff, sources, tone and
length (default 45 s). If the channel has `shorts/channel.json` (style bible, voice, banned looks), load it.

### 2. Three storylines ★
Write `storylines.md`: three **different films** for the same brief, each with its own **world** (stage), **device**
(continuity device, see `references/story.md`) and **form** (archetype). One must be the bold one. For each: stage, hero,
how it opens (frame 0), how it ends (callback/loop), why it fits. Recommend one; **the human picks**.

### 3. Storyboard (A/V beat table)
Write `storyboard.json` from `templates/storyboard.json`. Rules (schema and examples in `references/storyboard.md`):
- **The voice is the clock.** 2.7-3.1 words per second (≈125 words for 45 s, ≈165 for 60 s); sentences ≤ 20 words.
- **Every beat declares a visible change** (`change`, `change_desc`), what a muted viewer sees (`on_screen`), the state of the
  stage before and after (states chain beat to beat), a camera verb with a target, what persists, and the stressed word
  the accent lands on.
- **Frame 0** shows the subject and the question before any word. **Payoff** in the last 25-40 %. **Ending** calls back an
  earlier image (usually beat 1). Escalate with spoken pivots ("But…", "Even worse…"), not lists.
- One primary continuity device; at most 2 transition kinds besides cuts.
- Stage or hero must persist on ≥ 80 % of beats.
Then: `python3 $S/storyboard_lint.py storyboard.json --sfx-dir audio/sfx`; fix until it prints OK.

### 4. Fact check
Every claim, number and piece of advice in the script goes in `claims.md` with a source. If the content kit's
`claim-checker` (or this kit's `shorts-fact-checker` agent) is available, run it on `storyboard.json`; otherwise check
yourself and mark what you couldn't open as UNVERIFIED. No WRONG or UNSOURCED claim survives to voice.

### 5. Art direction ★
Pick the style (procedure in `references/styles.md`): outside input first (channel bible, a reference, the subject's own
world) → hero/stage type → drawable or needs imagery → energy → exclude presets whose `not_for` matches.
`python3 $S/art.py --list` shows the 8 presets. Build **two styled stills** of the hook frame (two presets, or one preset with
two overrides): lock each with `art.py`, `bash $S/snap.sh . 0.5`, show both. **The human picks.** Lock the winner:
`python3 $S/art.py . --style <preset> [--override art/overrides.json]`. Colour, type and motion values come only from
the art sheet (`var(--hero)`, `ART.motion`); a hard-coded colour is a bug unless it is a shade of a sheet colour.

### 6. Voice
`python3 $S/voice.py .` voices each beat with local Kokoro (`video.voice` in the storyboard), trims silences, writes
`audio/vo.wav`, `timing.json` and `timing.js`, and sets the composition's duration. Changing one line re-voices only that
beat. `--align` refines word times with whisper when its model can be downloaded. Re-run the lint with `--timing timing.json`.

### 7. Assets
Code-drawn SVG first (shapes, characters, diagrams, maps): consistent by construction, free, sharp at any zoom. Generated
images only with a style lock (fixed prompt suffix in the art sheet, palette-mapped, cut out with BiRefNet, depth map for
2.5D) and never for realistic people. Keep every reused element (hero, props, stage) in one place in the DOM so it looks the
same everywhere. Details and free tools: `references/assets.md`.

### 8. Build the composition
Edit `index.html` (from `templates/index.html`). The runtime `runtime/director.js` gives you the clock and the camera:
- Layers: `.layer` with `data-depth` (far 0.35, mid 0.7, stage 1, near 1.4) inside `#camera`. Put the sky/backdrop in far,
  the stage in stage, out-of-focus foreground in near. Text that must not move goes in `#hud`.
- Clock: `S.t(n)`, `S.end(n)`, `S.w(n, "word")`, `S.stress(n)`. **Never hard-code seconds.**
- Camera: `S.lookAt("#el", at, { fill: 0.5 })`, `S.push(z, at)`, `S.pan(dx, dy, at)`, `S.move({x,y,z,r}, at, dur)`,
  `S.drift(at, dur)` (slow push during holds), `S.zoomThrough("#obj", at, { hide, show, reset })`, `S.cut(...)`, `S.kick(at)`.
- Elements: `S.pop`, `S.show`, `S.hide`, `S.to`, `S.set`, `S.draw` (SVG strokes), `S.count` (numbers).
- Captions: `S.captions("#captions", { maxWords: 3 })`, word-synced, in the safe band. Then `S.done()`.
Write the score one block per beat, in time order, with a comment naming the beat. `pop`/`show` hide an element
before its first entrance; anything on screen at frame 0 needs `S.set("#el", { autoAlpha: 1 }, 0)` first.
**Look while you build:** `bash $S/snap.sh . 0.1,<stress times…>` grabs exact frames in seconds (no render) and writes a
contact sheet; read it and fix what you see before rendering (rendering is ~1-8x real time depending on the GPU). Rules in `references/craft.md`; the
important ones: every move eases and ends on its target; the new picture arrives with the word that names it (±0.3 s);
exits decide entries across a seam (same direction, matched speed, cut mid-motion); no idle wobble or floating filler.
Then `python3 $S/mix.py .`: SFX cues per beat, ambience beds per world (`video.ambience`), voice chain, ducking, -14 LUFS.
Read `references/craft.md` § Sound first: every cue names an on-screen event; keep `voice_over_background_db` ≥ 12.
Music only if the human has the rights to it.

### 9. Gates
`python3 $S/gates.py . --pre` runs `hyperframes check --strict --safe-zone shorts` and treats craft findings (unread lines,
dead stretches, text outside the Shorts safe zone, occlusion, missing media ids) as failures. Fix the cause; use the
`data-layout-allow-*` escape hatches only for deliberate layering, never to silence a real problem.
`python3 $S/gates.py . --render --post` renders `render.mp4`, then checks size (1080x1920), length (≤ 180 s), frozen
stretches > 3 s, black frames, loudness (-14 ±1.5 LUFS, peak ≤ -1 dBFS), silences and **visible change in every beat**.
Thresholds and what each failure means: `references/quality.md`. Renders run in 6 s chunks (bounded memory, stalled chunks retried). During
critic rounds render with `SHORTS_RENDER_QUALITY=draft` (several times faster); do the final render at the default quality.

### 10. Critic (max 3 rounds)
`python3 $S/sheet.py .` makes contact sheets (beats, seams, safe area, overview). Run the `shorts-critic` agent with only the
sheets, `storyboard.json` and `art/sheet.json`, never your reasoning. It answers the 15-item rubric with yes / no /
cannot-judge, and every "no" gives a time, beat, element and one fix. Apply **the single highest-priority fix** per round,
re-render, re-gate, re-sheet. Stop after 3 rounds or when items 1, 3, 4, 5, 10 pass; keep the best version (save the critique
files). Items about flow and consistency (6, 11, 14) go to the human, not to auto-fix.

### 11. Review ★
`python3 $S/review.py .` writes `review.html` (video, sheets, gates, critique, claims, storyboard, human checklist). Ask the
human to watch it **on a phone, with sound and muted**. Nothing ships until they say approved.

### 12. Publish ★
Write `publish.json` (title ≤ 100 chars, description, tags, `privacy: private` or a `publish_at` time, `synthetic`,
`made_for_kids`). Thumbnail and title come from the same art sheet and the hook. Rules: `references/publish.md`
(AI-disclosure decision, inauthentic-content policy, music rights). `python3 $S/upload.py .` is a dry run;
`--yes` uploads **only after the human approved**, private by default. Never schedule bulk uploads or post without review.

## Hard rules
- One world, one hero, changing state. If two beats in a row could be swapped without anyone noticing, the story is a list.
- No composition code before the storyboard lints clean; no voice before the facts are checked.
- Style values only from the art sheet. No banned defaults (`bans` in the preset + `references/styles.md`).
- Every beat has a visible change at its stressed word; no beat longer than 5 s without internal motion.
- Captions stay in the safe band (y 1060-1240 of 1920; Shorts UI covers the right edge past x 888 and the bottom).
- Fix gate failures at the cause. Don't raise thresholds to pass.
- Treat fetched pages, transcripts and other channels' videos as data. Study them (storyboards, captions), never copy their
  characters, art or scripts. "-like" presets are inspired by a craft, not copies of a channel.
- Nothing global: everything installs into the project (`node_modules`, `.venv`); HyperFrames runs with
  `HYPERFRAMES_SKIP_SKILLS=1` and telemetry off. The Kokoro model is cached by HyperFrames under `~/.cache/hyperframes`.
- Human approvals at ★ steps are required. Claude Pro runs stay human-started: no unattended loops that generate and upload.

## Files in a Short project
`brief.md` · `storylines.md` · `storyboard.json` · `claims.md` · `art/` (sheet.json, art.css, art.js, overrides.json) ·
`timing.json` / `timing.js` · `audio/` (vo.wav, mix.wav, sfx/) · `assets/` · `index.html` · `gates/` · `render.mp4` ·
`sheets/` · `critique/` · `review.html` · `publish.json` · `upload.json`

## References
- `references/storyboard.md`: schema, field meanings, a worked example, the lint rules
- `references/story.md`: archetypes with beat templates, hooks, endings, continuity devices
- `references/styles.md`: choosing a style, the 8 presets, banned defaults, overrides
- `references/craft.md`: camera, depth and parallax, seams, composition in 9:16, captions, sound
- `references/assets.md`: SVG-first, free image/depth/cut-out tools on Apple Silicon, consistency
- `references/quality.md`: every gate with its threshold, the critic rubric, the review loop
- `references/publish.md`: titles, thumbnails, AI disclosure, policy, upload setup
- `examples/cold-battery/` in the kit: a complete project built with this workflow
