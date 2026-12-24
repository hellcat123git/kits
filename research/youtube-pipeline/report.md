# AI-assisted YouTube pipeline (Shorts + long-form): research report (2026-12-24, very deep)

## TL;DR
1. **Viable, but not as a volume game.** YouTube allows AI, but templated, mass-produced videos are not monetizable
   ("inauthentic content"), slop channels were removed in Jan 2026, and YPP thresholds double for new applicants from
   2027-02-01 (1,000 subs + 8,000 watch hours/year, or 20M Shorts views/90 days) [SD3, SD16-SD19, CM1-CM4]. Shorts pay
   ~$0.07-0.20 per 1,000 views; education long-form ~$15-18 RPM (one vendor's dataset) [CM6]. Plan: **Shorts for discovery, long-form for money,
   few distinct high-quality videos.**
2. **Your slop problem is a visuals problem, and the fix is code-made motion, not AI video.** Build scenes as layered
   motion graphics (background / midground / foreground cut-outs, eased camera moves, depth-map parallax, word-synced
   captions, timed SFX) in **HyperFrames** (HTML + GSAP, Apache-2.0) or Remotion. AI video on free GPUs is slow (one user on a T4:
   ~23 min for 5 s at 1280x704, ~3 min at 864x480 with 3 steps) and looks generated; use it at most for 1.5-3 s hero shots [OS16, CR25].
3. **Everything free, on your M5 Mac:** Kokoro-82M voice, whisper.cpp captions, Depth Anything V2 Small depth, mflux +
   Z-Image-Turbo images, rembg + BiRefNet cut-outs, YouTube Audio Library / ACE-Step 1.5 music, Pexels/Pixabay/NASA/Commons
   stock [OS*, RK]. **Not Kaggle for production**: its terms are non-commercial [SD21].
4. **Upload automation is now easy** (videos.insert = 1 unit from a 100/day bucket; unverified projects no longer forced
   private since 2026-11-02) [SD6-SD8], but keep **you** as the approver before anything goes public, and keep Claude runs
   human-triggered (Claude's consumer terms bar automated access except by API key or where explicitly permitted; whether scheduled
   Pro runs are permitted is unclear) [RK14-RK16].
5. **Recommendation: BUILD a pipeline (compose open parts).** No existing generator was found to produce non-slop output (UNVERIFIED: no outputs were watched); borrow camera
   recipes (video-shotcraft), motion principles (motion-skills), the review-gate pattern, and the uploader MCP.

## Why most AI videos look like slop, and the fixes
| Slop symptom | Fix encoded in the pipeline | Source |
|---|---|---|
| Flat images, nothing moves | Every shot has a camera move that eases and ends on the subject; Ken Burns 10-25% over 6-8 s; no idle wobble | CR4, CR13, CR14 |
| No depth | 3 layers moving at 0.35× / 0.7× / 1.4× of the camera; far layer blurred + desaturated; text static; depth-map parallax with small offsets and the background filled behind cut-outs | CR5, CR9 |
| Jumpy, slideshow edits | Cuts keep axis, direction and speed; cut mid-motion | CR4 |
| Footage unrelated to narration | **Every sentence gets a visual that proves it** (one channel: 89% vs 32% retention, on two different topics) | CM7 |
| Captions covered by UI / unreadable | Safe box on 1080×1920: x 48-888, y 288-1248; 2-4 words per caption, word-highlighted | CR16, CR17 |
| Robotic sound | Music ducked under voice, SFX on the motion frames, ~-14 LUFS | CR22-CR24 |
| Uncanny AI video | AI clips ≤ 1.5-3 s, one action, no hands; prefer animating stills in code | CR25, CR26, CR28 |
| Same template every video | Vary structure; a channel style bible (palette, type, motion tokens) but different shot lists | CM1, VD3 |

## Recommended free stack (M5 Mac)
| Step | Tool | License | Notes |
|---|---|---|---|
| Ideas, research, script, shot list | Claude Code (Pro) | – | human picks topic and approves script; fact sources required |
| Voice | Kokoro-82M (via kokoro / mlx-audio) | Apache-2.0 | Chatterbox (MIT) backup; avoid F5-TTS (non-commercial) |
| Word timings / captions | whisper.cpp 1.9.6 (Metal) | MIT | |
| Images / backgrounds | mflux 0.25.0 + Z-Image-Turbo | MIT / Apache-2.0 | avoid FLUX.1 dev (non-commercial) |
| Cut-outs | rembg 2.0.97 + **BiRefNet** (set explicitly) | MIT | rembg's default model is paid for commercial use |
| Depth for 2.5D | Depth Anything V2 **Small** | Apache-2.0 | Base/Large are non-commercial |
| Compose + render | **HyperFrames 0.10.68** (telemetry off: `HYPERFRAMES_NO_TELEMETRY=1`) or Remotion 4.0.551 | Apache-2.0 / free ≤3 people | headless Chrome + FFmpeg |
| Music / SFX | YouTube Audio Library, ACE-Step 1.5, Freesound CC0 | ACE-Step MIT; others per-track | avoid MusicGen (non-commercial) |
| Thumbnails | HTML render (same engine) + cut-outs | – | |
| Upload | youtube-uploader-mcp v0.3.2 or own script on the Data API | MIT | OAuth "testing" tokens expire in 7 days; installer pulls "latest": pin it |

## Pipeline (each arrow = a file, so every step is reviewable and re-runnable)
idea.md → research.md (sources) → script.md (**human approval**) → voice.wav + words.json → shotlist.json (beat table: line →
visual proof, camera move, layers) → assets/ (images, cut-outs, depth maps, stock) → composition (HyperFrames HTML) →
shot linter (rules above) → render.mp4 → frame QA (fail-closed) → title/description/thumbnail → **human approval** → upload
(private/scheduled) → analytics notes → next idea.

## Niches (judgment from sources; pick ONE to start)
1. Science / how-it-works diagram explainers (education RPM, fits diagrams) [CM5, CM6].
2. Tech / AI / coding explainers (your own knowledge; Claude helps accuracy) [CM9].
3. History / map animation in one narrow sub-niche [CM5].
4. "N things compared" data videos [CM7].
Avoid: AI story narration, TTS stock-footage listicles, anything "fake expert" [CM1, RK9, RK10].

## Risks
- Monetization: inauthentic/templated content, reused content, AI fake experts not monetizable; disclose realistic synthetic
  media (AI help with script/visuals that aren't realistic people/events doesn't need it) [RK9-RK11, SD16-SD19].
- Content ID: Shorts over 1 min with a claim are blocked: use cleared music only [SD1].
- Compute: Kaggle non-commercial [RK18]; AIKosh terms unknown; Claude: human-triggered runs, no 24/7 unattended loop [RK14-RK16].
- Supply chain: young repos with unusually fast star growth (explainer-video, others; no proof of faking), HyperFrames telemetry, unpinned installers [RK3-RK7].
- Scams: most "faceless channel $X/month" content is survivorship bias or course funnels [CM, RK] (UNVERIFIED: judgment, evidence weak).
- Shorts revenue: from 2027-02-01 a channel also needs 10M qualified Shorts views in the trailing 90 days to earn from
  the Shorts pool, including existing partners [SD5].
- HyperFrames now presents itself as an "AI video editor" with a hosted Studio; renders can finish without errors but be
  wrong (third-party reviews; an open issue about media silently left out, both from search summaries, UNVERIFIED), so keep
  frame QA. Its GSAP dependency is under GSAP's own no-charge license, not Apache/MIT: read it.
- Older Google docs still say uploads from unverified API projects are private: confirm with one test upload.
- Earnings timeline: expect months before YPP; treat the first 30 videos as learning.

## Not verified here
All YouTube help/API numbers (pages blocked; search snippets, mostly cross-checked in 03-verification.md), M5 speeds,
reachability of many cited pages, AIKosh eligibility, TTS retention effects, AI-music
Content ID behaviour. A small prototype render and reading the official pages would close most of these.

## Coverage
7 lanes (prior-art, oss, services-docs, craft, community, video, risks; ~150 tool calls incl. batched requests) + depth wave.
Lane files in `lanes/`, all sources in `sources.jsonl`.
