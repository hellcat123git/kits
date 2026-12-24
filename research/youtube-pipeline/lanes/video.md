# Lane: video        Run: 2026-12-24   Calls used: ~12/10 budget (lead allowed ~12; several shell calls bundle many sub-calls); 2 transcripts; 1 page fetch failed

## Questions
- Q1 Remotion / HyperFrames + Claude Code workflows: layout, prompts, hand fixes — answered for Remotion (2 transcripts + 1 description); HyperFrames titles only
- Q2 2.5D parallax / camera moves tutorials — partly (titles found, no transcript; craft lane covers the technique)
- Q3 Kurzgesagt-style craft and Shorts retention editing — partly
- Q4 Faceless case studies with analytics — weak (self-reported only)

## Queries run
- yt-search: remotion claude code explainer; claude code youtube shorts pipeline; 2.5D parallax multiplane tutorial; how kurzgesagt animations made; faceless channel analytics 2026; hyperframes claude code video; depth map parallax tutorial; shorts editing retention analytics; faceless channel 90 days analytics
- yt-dlp metadata/descriptions for shortlisted videos (date, channel, views); stream hosts were proxy-blocked, metadata still returned
- exa: faceless case study analytics -> 2 results; exa Kurzgesagt query -> rate limit, not retried
- WebSearch: Kurzgesagt production process; fetch kurzgesagt.org/youtube -> host not allowed (needs network allow-list)

## Candidates (videos; views live 2026-12-24)
| title | channel | date | views | note | link |
|---|---|---|---|---|---|
| Vox-Style Motion Graphics, Claude Code & Remotion | MoSidd | 2026-06-28 | 313,528 | TRANSCRIPT READ | youtu.be/7wuYBfE131U |
| Everything Claude Code + Remotion Can Do in 2026 | Andy Lo | 2026-05-30 | 49,099 | TRANSCRIPT READ | youtu.be/OX80FZjHJ7o |
| Claude Can Make Kurzgesagt-Style Animations | Meerimo AI Animation | 2026-11-05 | 5,134 | description only: 3 free prompts | youtu.be/fq7sfIYvtRw |
| claude-video-starter: One Real Run (HyperFrames) | DIY Smart Code | 2026-10-16 | 358 | description: 53 min work for a 28 s explainer | youtu.be/3qUIR-5vl3o |
| Claude AI FREE Videos (Hyperframes), 63 min | Sabrina Ramonov | 2026-07-03 | 42,253 | not watched | youtu.be/ncpA7rRk2Is |
| Claude Opus 5.5 INSANE at Vox-Style | RandomAI | 2026-10-19 | 128,047 | not watched | youtu.be/uIHJvUVaB34 |
| Motion Graphics with Claude Code + Remotion | Zinho Automates | 2026-01-28 | 143,610 | not watched | youtu.be/MAhkbZHcbLA |
| Claude Code Automate Videos (Remotion) | Roboverse | 2026-10-01 | 144,924 | not watched | youtu.be/6_rCyryA6hg |
| Faceless Shorts with Claude (free skill) | Nafay 3D | 2026-11-01 | 1,276,820 | not watched | youtu.be/n1N_ZIP5x3M |
| How to Make a Kurzgesagt Video in 1200 Hours | Kurzgesagt | 2020-02-16 | 9,214,374 | first-party, old | youtu.be/uFk0mgljtns |
| 3D Parallax Effect Rig (After Effects) | Camp Keyframe | 2020-05-07 | 243,029 | translatable rig, not watched | youtu.be/FnoWQSqn0nw |
| 3D Parallax Effect in After Effects (2026) | DeVisuals | 2026-05-18 | 96,180 | 111 s, not watched | youtu.be/1uhGRj_wa9s |
| Depth Maps in After Effects | Matt Dombrowski | 2024-02-25 | 44,430 | depth-map displacement talk, not watched | youtu.be/PfVBb4ZEhq8 |
| Terrible Truth About Retention Editing | Cutting Concepts | 2023-03-30 | 107,853 | counterpoint, not watched | youtu.be/nlWcTZwKsas |
| Faceless Channel YouTube Won't Demonetize | vidIQ | 2026-08-10 | 316,218 | not watched (CM/RK) | youtu.be/d_csri5M9xw |

## Findings (each with a source)
### Vox-style explainer workflow (47 s piece) [VD1]
1. Script first; voice-over is the timeline. A beat table maps each VO line to foreground and midground assets plus an image prompt for each.
2. Lock a visual system: one shared background in every scene, same fonts and accent palette; only midground/foreground cutouts change, so it reads as one continuous shot.
3. Each scene is 3 layers: background, midground (black-and-white halftone cutouts of people), foreground (structures). Offset red marker stroke behind cutouts gives a 3D/paper feel.
4. Layout: one folder per scene holding its cutouts and the shared background; one scene file per scene; then a master sequence.
5. Motion uses only Remotion spring + interpolate. Plain-English prompt: spring the building up first, then the two people, staggered.
6. Ask Claude for prop controls (x, y, scale) on every element, tune in Remotion Studio, SAVE the values.
7. Add VO, prompt "each scene should start and end on its own narration"; then music/foley; render 1080p. Studio audio can stutter while scrubbing but renders clean.
- Fixed by hand: first scene "not actually the best", an error to fix, scale and position of every cutout.
- Not free as shown: image generator via paid-looking Higgsfield/Magnific MCP, ElevenLabs voice, a stock green-screen ocean clip. Free swaps (local image gen + background removal, Kokoro) are my inference.
- Demo shows real political figures as cutouts: likeness/rights and disclosure risk (my inference, check in RK).
### Remotion + libraries [VD2]
- Install official skills first (`npx skills add remotion-dev/skills`; transcript garbled, matches PA6). Creator says same prompt without it gives generic layout and bad timing.
- Keep it simple: many moving elements and fancy transitions get messy; good results are a simple skeleton refined 3-4 times in the same session.
- GSAP for fixed choreography; Framer Motion is for interaction; D3 for animated data charts and self-drawing diagrams; Lottie for small icon animations (usually right first try); Three.js for camera orbit/3D, vanilla for simple scenes because React Three Fiber can add timing inconsistency.
- To give a custom motion path, draw a line on a white image and attach it.
- Transparent overlays: ProRes 4444 XQ with PNG image format, else alpha can flatten.
- Creator sells a community; claims not independently tested.
### Kurzgesagt-style prompts [VD3]
- 3 staged prompts: (1) Remotion project 1920x1080 30 fps canvas, 10 s test with slow push-in; (2) attach style screenshots, ask Claude to write style rules (colour, glow, lit/shade side, label pop, camera never stops) and apply to every scene, style guide only, draw everything itself; (3) add voice.mp3, land each change on its word, synthesise pops/whooshes/hum in Python, keep under voice.
- About 2 hours for the free route (creator claim, voice via ElevenLabs). A "what went wrong" section exists at 4:45, content not retrieved.
### Explainer craft
- Kurzgesagt says about 1,200 hours per video (research, script, illustration, animation, narration, music) [VD4]. Visual metaphors are settled in sketching before illustration (search summary of the studio page, page not read) [VD5].
### Case studies (self-reported, UNVERIFIED independently)
- One creator, long-form "America Grows": monetized in 30 days after video 9 (600k views), monthly revenue about $600, $9,949, $15,575, just under $8,000; over $40k in 6 months; RPM just under $7; 52.7% of views on TV; about $50 per video. He calls it not average. Survivorship and course-seller bias likely. [VD6]
- A blog claims month 1 $5.04 -> month 6 $1,559 AdSense, 12 -> 78 videos, tool cost $87-124/month, and says it cannot be independently verified. RPM $22.80 is above its own "typical" range. [VD7]

## Counter-evidence / problems found
- Tutorials mostly funnel to paid communities; "fully automated" demos still need manual layout tuning [VD1].
- No tutorial read shows Shorts (9:16) safe-area handling or retention data.
- VD1 contradicts "no tools needed": image gen and voice are external.

## Gaps and suggested depth checks
- No transcript read for HyperFrames, parallax/depth tutorials or Shorts retention editing.
- No verified Shorts-specific case study with Studio analytics.
- kurzgesagt.org must be allowed in network settings to read the studio's process page.
- Test on M5: VD1 three-layer scene with free image gen + Kokoro + word timing.

## Sources
- VD1 https://www.youtube.com/watch?v=7wuYBfE131U — video — 2026-12-24 — fetch (transcript)
- VD2 https://www.youtube.com/watch?v=OX80FZjHJ7o — video — 2026-12-24 — fetch (transcript)
- VD3 https://www.youtube.com/watch?v=fq7sfIYvtRw — video — 2026-12-24 — api (description)
- VD4 https://www.youtube.com/watch?v=uFk0mgljtns — video — 2026-12-24 — api (description)
- VD5 https://kurzgesagt.org/youtube/ — docs — 2026-12-24 — search-snippet
- VD6 https://www.youtube.com/watch?v=KWv8frWx70A — video — 2026-12-24 — search-snippet
- VD7 https://skterry.tistory.com/entry/How-I-Built-a-1000Month-Faceless-YouTube-Channel-Using-Only-AI-Tools-2026-Breakdown — blog — 2026-12-24 — search-snippet
