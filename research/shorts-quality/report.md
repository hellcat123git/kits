# Why AI Shorts look like slop, and a design for a generator that doesn't (2026-12-24, very deep)

Builds on ../youtube-pipeline/report.md (tools, policy, money). This report is about quality only.
Evidence: 6 lanes (watch, repos-deep, papers, style, story, quality), ~105 sources, 20 videos (14 Shorts from known channels,
6 other or weak videos) "watched" through
storyboard frames (~1 fps) and captions. Nothing has been rendered yet: every threshold below is a starting value to test.

## TL;DR
1. **Your generator failed for a structural reason, not a prompt reason.** Popular generators assemble footage from
   keywords: ShortGPT asks for stock queries per 4-5 s slice of the captions [RD19]; MoneyPrinterTurbo asks for 5-8
   search terms for the whole script, cuts the matching stock into clips of at most 5 s and shuffles them by default
   [RD18]. Neither code path read has a recurring hero or stage. The result resembles the weak videos in our sample
   [WT17-WT20] (inference: those were not shown to come from these tools). Good Shorts design **one world**: a recurring hero on
   one home stage (globe, map, room, body) that changes state with the story [WT1, WT7, WT12-WT14].
2. **Planning is the biggest lever.** In Code2Video's ablation, removing the planner dropped aesthetics 79 → 38 and the
   learning score 82 → 41. Removing the critic: 72.5 / 61. Removing the layout grid: 69 / 55 [PP1].
3. **Style must come from outside, then be locked as numbers.** Left alone, a model picks the same default look every
   time, and banning it just moves it to the next default; outside input (brand, reference, the subject's own world) breaks
   this [RD1]. Then turn adjectives into numbers and list banned defaults [RD2, ST].
4. **Gate in code what code can measure; ask Claude only about taste.** Vision models miss overlaps and occlusion [PP12],
   and in one benchmark the
   LLM scores for logical flow (judged from transcripts) and visual consistency (judged from video) barely matched humans
   (Spearman 0.16 and 0.17; Claude was not the judge) [PP5]. So geometry, contrast, frozen
   frames and loudness are checked by scripts; a fresh critic answers yes/no questions; you judge flow.
5. **Recommendation: BUILD a "shorts-director" kit on top of HyperFrames** (Apache-2.0; it already has a style spec,
   storylines, seam rules and `check`) [RD1-RD6, QL1]. Add what nobody has [RD synthesis]: an enforced stage/hero/state
   model, Shorts rules measured from real videos, a per-shot camera and parallax plan, and a critic wired to those rules.

## What great Shorts do (measured from storyboards and captions) [WT, SY]
| Rule | Number / pattern |
|---|---|
| Frame 0 | shows the subject and the question or action, before any word is spoken |
| Visible change | about every 1-3 s (about 1 s in 3D stories, 1.5-3 s in designed explainers); cut count alone isn't quality |
| Picture ↔ voice | the new picture arrives with the sentence that names it (within about 1 s); strong learning evidence in lessons, not Shorts (Mayer d≈1.2-1.3, by edition) [SY4] |
| Narration | 2.7-3.1 words/s (≈125 words per 45 s, ≈165 per 60 s); sentences 10-19 words |
| Escalation | spoken pivots ("But…", "Even worse…", "Craziest of all…") with new stakes, not a list |
| Colour | the palette shifts per section or time period; the hero's colour never changes |
| Layout 9:16 | hero mid-frame, big numbers or titles on top, small captions at about 60-78% height |
| Ending | calls back the hook (same image resolved), a wry button line, or a replay |
| Information | drawn (meters, arrows, comparisons), not only written |

**6 archetypes** (beat templates in lanes/story.md): what-if ladder · twist story · mechanism demo · why-here map ·
template tour · one-object puzzle [WT].

## Style: how the kit chooses one [ST, RD1, RD2]
Procedure:
1. Outside input first: your channel bible, a reference video or image, or the subject's own world.
2. Pick the hero and stage type.
3. Can the topic be drawn as vectors, or does it need imagery?
4. Set energy and seriousness.
5. Exclude presets whose "not for" list matches the topic.
6. Render the 2 best presets as stills and compare them.
7. Lock a per-video **art sheet** (tokens.json + MOTION.md, motionhub format, MIT).

8 starting presets: night-vector (science and what-ifs) · data-exhibit · field-atlas (maps) · paper-collage (history and
money) · marker-notebook (mechanisms) · cold-reconstruction (true events) · toy-world (stories) · terminal (tech and AI).
Each preset is a palette with roles, a type scale, stroke and texture, **motion verbs**, camera habits, **bans** and a
"not for" list. Banned defaults: an empty dark void with floating particles, purple gradients and glow, card grids,
cream + terracotta serif, black + acid accent, everything fading up [RD2, ST9].

## Pipeline design: "shorts-director" kit
Each step writes a file, so every step can be reviewed and re-run.

| # | Step (who) | Output | Gate |
|---|---|---|---|
| 1 | Brief and channel bible (you + Claude) | brief.md, channel/bible.json | you |
| 2 | **Three storylines**: different world, device and form; one bold [RD3] | storylines.md | **you pick one** |
| 3 | Script as an A/V beat table: voice is the clock; every beat states `change`, `state_before/after`, camera verb and target, persists, transition [SY] | storyboard.yaml | lint: word budget ±10%, beats ≤5 s, stage or hero persists on ≥80% of beats, states chain, open loops paid, payoff in the last 25%, ≤2 transition kinds |
| 4 | Fact check (claim-checker agent, from the content kit) | claims.md | no WRONG or UNSOURCED |
| 5 | Art direction: style chooser → 2 still frames → lock the art sheet | art/sheet.json, stills | **you pick** |
| 6 | Voice (Kokoro) → word timings (whisper.cpp) → beat times | vo.wav, words.json | sync check |
| 7 | Assets: code-drawn SVG first; generated images only with a style lock (fixed prompt suffix, palette map, cut-outs, depth for 2.5D); registry of hero, props and stage [PP7] | assets/, registry.json | style check |
| 8 | Build the HyperFrames composition from the storyboard: camera rig, parallax stack, seam rules ("exit decides entry") [RD5], word-synced captions in the safe box, SFX on stresses | composition/ | `hyperframes check --json --strict`, with craft warnings escalated; `check`'s built-in 9:16 safe zone (`--safe-zone shorts`, a warning: escalate it); own DOM checks for hero overlap and kit-specific text sizes |
| 9 | Render → FFmpeg gates [QL] | render.mp4 | frozen stretch >3 s (freezedetect at -80 dB), black frames (pix_th 0.03), loudness ≈-14 LUFS (community value, not official) and true peak, silence, cut rhythm from scene detection |
| 10 | **Fresh critic** (sees only frames, contact sheets and the storyboard, never the builder's reasoning) runs the 15-item yes/no rubric; "no" needs a time, beat, element and a fix; one prioritised fix per round, max 3 rounds, keep the best version [QL, PP16-PP19] | critique-N.md | items 1, 3, 4, 5, 10 auto-fix; 6, 11, 14 go to you |
| 11 | Review page: video, contact sheet, checklist, claims | review.html | **you approve** |
| 12 | Title, description, AI-disclosure decision, thumbnail from the same art sheet → upload private or scheduled | upload.json | **you approve** |

What to reuse (licences checked live): HyperFrames 0.10.68 (Apache-2.0) as the engine and its `check`; motion-video-kit
critic prompts and scripts (MIT); motionhub style format (MIT); video-shotcraft styleframes and motion tokens
(Apache-2.0); motion-skills principles (MIT); vox-director arc menu (MIT). Ideas only: anything2explainer
(non-commercial) and OpenMontage (AGPL).

## First test (before trusting any of this)
Build 2 Shorts from the same brief: (a) the naive way (one image per sentence) and (b) through the kit. Compare contact
sheets and the critic rubric side by side, then upload both privately to check the safe box and caption height on a phone.
Tune the thresholds from that.

## Risks and limits
- All thresholds are untested starting values; no audio was analysed; the 1 fps storyboards miss motion between frames.
- Papers were read as abstracts and search excerpts (arxiv and Semantic Scholar blocked here). The Code2Video ablation
  numbers have no independent second source, and its scores are themselves AI-judge scores on 16:9 lessons.
- Newer kits narrow the "nobody has" claim (created Oct-Nov 2026, only READMEs or file lists read, output not watched):
  howznguyen/shorts-kit (MIT, Remotion; channel-measured rules, fact ledger, approved shot storyboard),
  BubbleBrainBB/BB-Video (MIT; style library, pre- and post-render checks), kineticvideo/kinetic-skill (MIT; word-timed
  narration, join checks). Compare them before building; no enforced stage/hero/state model was seen, but they were not
  read deeply enough to rule it out.
- Captions: HyperFrames' Shorts safe zone ends at y 1248 (65% of height), so the 60-78% caption heights observed in
  others' videos go below it in part. Keep captions inside the zone and check on a phone.
- The seam rules live in HyperFrames' repo-internal `motion-doctrine` skill (marked `internal`, aimed at launch films);
  copy what is needed instead of assuming it installs with the public skills.
- HyperFrames is young and fast-moving; pin the version and turn telemetry off (`HYPERFRAMES_NO_TELEMETRY=1`).
- Several presets are "-like" (Kurzgesagt-like, Vox-like): inspired by, never copies of, those channels' characters or art.
- Retention evidence for hooks and loops is weak; treat those as craft defaults, not proven growth levers [SY3, SY10, SY11].

## Coverage
Lanes: watch (WT1-WT20), repos-deep (RD1-RD19), papers (PP1-PP21), style (ST1-ST17), story (SY1-SY12), quality (QL1-QL14).
Tool: tools/storyboard.sh. Sources: sources.jsonl.
