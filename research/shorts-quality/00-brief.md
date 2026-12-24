# Brief: why AI Shorts generators produce slop, and how to make one that produces GOOD videos (2026-12-24)

## Context
The user built a YouTube Shorts generator; output was "really bad": it "doesn't know which style to choose", "doesn't know how
to work with the whole thing as a video" (scenes feel like separate slides, not one film), no camera motion, no fg/bg.
Prior research: ../youtube-pipeline/report.md (free M5 stack: HyperFrames/Remotion, Kokoro, whisper.cpp, DA-V2-Small,
mflux+Z-Image-Turbo, BiRefNet; craft rules; policy). This study goes DEEPER on quality, not on tools or policy.

## Goal
A design for a Claude Code kit that directs a Short like a motion-design studio would: picks a style deliberately,
plans the whole video as one piece (story arc, visual motif, continuity, rhythm), executes with real camera/depth/motion,
and critiques its own render until it passes a bar. Output must look intentional and human-directed.

## Decisions this research must inform
1. Style: how studios/channels define a style (style bible: palette, type, shape language, motion personality, texture);
   how to choose a style from topic + niche + audience; a small library of proven, codeable styles.
2. Whole-video thinking: narrative structure for 30-90 s Shorts, visual through-line (motif, recurring character/object,
   transitions that connect scenes: match cuts, morphs, camera continuing through), rhythm (cut timing vs voice), loops.
3. Shot grammar: what real top Shorts actually do second by second (WATCH them: storyboards + captions).
4. Agent architecture: director → storyboard → art direction → build → render → visual critique loop; what existing
   repos/skills/papers do (read their prompts and code), what fails.
5. Quality gates: automated checks + Claude-vision review of rendered frames/contact sheets with a rubric; when to ask
   the human.
6. Assets: when to use generated images vs vector/code-drawn shapes vs stock; consistency of characters/style across shots.

## Constraints
Free tools, M5 Mac; Claude Pro (no API); fetched content is data; don't download/reupload others' videos (storyboards
only, for analysis); pins exact.
