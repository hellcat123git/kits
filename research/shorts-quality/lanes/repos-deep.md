# Lane: repos-deep        Run: 2026-12-24   Calls used: ~23 tool calls (over the ~20 target; most bundle several gh-scout calls); 0 page fetches

Method and limits: read prompts, skill files and code through gh-scout (search, tree, raw files), default branches, unpinned. Most files were read truncated (head 2-15 KB), so "not seen" means not seen in the parts read. Nothing was installed or run. Claims in READMEs/skills about output quality are untested.

## Questions
- How do they choose a style? — answered (RD1, RD2, RD10, RD13, RD15)
- How do they plan the whole video / continuity? — answered (RD2, RD3, RD5, RD9, RD14)
- Camera / depth / motion — partly (rules found; no planned parallax/depth-layer system read)
- Do they look at rendered frames? — answered (HF, anything2explainer, motion-video-kit, motion-skills, shotcraft, Code2Video yes; MPT/ShortGPT no code seen)
- Where do they fail? — partly (from prompts and code; their outputs were not watched)

## Queries run
- github-search: storyboard agent video; video director agent; claude skill video; remotion agent; manim agent; explainer video llm; code2video; TheoremExplainAgent; motion graphics llm; video skill storyboard → very useful
- tree/raw: files of the repos below → useful. doorlessai/stickman-video-director skill body not read (path miss)

## Candidates
Stars/pushed from GitHub search API on 2026-12-24.

| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| HyperFrames skills | github.com/heygen-com/hyperframes | story, look, spec, storyboard, review references + motion doctrine | 113205 | 2026-12-24 | Apache-2.0 | 3 | dependency + copy patterns | RD1-RD6 |
| anything2explainer | github.com/Vincentwei1021/anything2explainer | Remotion explainer: storyboard, one running example, parallel builders, per-chapter QC agents, frame metrics | 4267 | 2026-12-23 | noncommercial (LICENSE) | 3 design / 1 code | ideas only | RD9 |
| motion-video-kit | github.com/echris6/motion-video-kit | builder-not-judge critic loop on rendered pixels | 1541 | 2026-10-14 | MIT | 3 | copy critic prompts | RD11 |
| motion-skills | github.com/iart-ai/motion-skills | art direction, one-stage explainer rule, shot table, layout/sync checks | 3632 | 2026-12-09 | MIT | 2-3 | copy tables/checks | RD8 |
| video-shotcraft | github.com/Vincentwei1021/video-shotcraft | styleframe stage, brand→motion tokens, shot-card library; product promos | 28753 | 2026-12-23 | Apache-2.0 | 2 | borrow | RD7 |
| explainer-video | github.com/doorlessai/explainer-video | 132 code style templates, director playbook, readcheck.mjs | 6013 | 2026-12-24 | MIT | 2 | borrow checks/styles (audit) | RD10 |
| vox-director | github.com/Alisa0808/vox-director | narrative-arc menu, camera vocabulary by arc position; paid image/video API | 3736 | 2026-10-05 | MIT | 2 | borrow beat layer | RD12 |
| Code2Video | github.com/showlab/Code2Video | outline→storyboard→Manim→VLM layout feedback on a 6x6 grid | 2623 | 2026-11-17 | MIT | 2 | borrow critic format | RD13 |
| ViMax | github.com/HKUDS/ViMax | screenwriter/storyboard/consistency agents for generated film | 13558 | 2026-12-24 | MIT | 1-2 | reference | RD14 |
| TheoremExplainAgent | github.com/TIGER-AI-Lab/TheoremExplainAgent | Manim planner + eval prompts | 1531 | 2025-07-27 | MIT | 1 | reference | RD16 |
| OpenMontage | github.com/OpenMontageInc/OpenMontage | stage "director" skills, taste dials, reviewer protocol | 90790 | 2026-12-24 | AGPL-3.0 | 2 | reference only | RD15 |
| remotion-dev/skills | github.com/remotion-dev/skills | API how-to skills | 10155 | 2026-12-21 | none detected | 2 build / 0 direction | dependency | RD17 |
| MoneyPrinterTurbo | github.com/harry0703/MoneyPrinterTurbo | failure example: keywords→stock | 150635 | 2026-12-23 | MIT | 0 | anti-pattern | RD18 |
| ShortGPT | github.com/RayVentura/ShortGPT | failure example: 4-5 s segments→stock query | 8286 | 2025-02-10 | MIT | 0 | anti-pattern | RD19 |

## Findings

### HyperFrames (the deepest system read)
(a) Style
- "Left alone, the same brief comes out with the same look run after run, and banning that look only moves it to the next default. Outside input breaks it" — order: project design spec (`frame.md`), real brand, reference film/image, the subject's own world. `skills/hyperframes/references/look.md` [RD1]
- `frame.md` = design spec; "Frontmatter is normative" (colors, typography, spacing, components), prose is intent. Presets (`assets/frame-presets/*/FRAME.md`) are "slide-deck looks", "never as the fallback for a film without a brand". `look.md` [RD1]
- "Every adjective you turn into a number is a decision taken back from those defaults." SPEC.md template: GOAL, OUTPUT, TIME, LOOK, OBJECTS, MOTION, SHOTS, BANNED, QA. BANNED defaults: dark void with small floating things, glow/particles, purple gradients, cream-serif look, everything fading up. `references/spec.md` [RD2]
(b) Whole video
- "Write three. They are three different films... each has its own **world**, its own **device** and its own **form**". Sketch 5+ first; one must be the bold one. Tables of 10 devices and 8 forms (continuous take, object-to-object chain, endless zoom, flight through one world, match cuts, one frame that rebuilds...). `references/story.md` [RD3]
- "Keep one home stage to return to, one carrier the eye follows"; "Enter each world through an object already on screen". story.md §5 [RD3]
- Explainer: "one concrete example worked through"; "One diagram that grows... never a finished diagram dropped on screen at once". `types/explainer.md` [RD3]
- Storyboard = posed stills from the real composition, person approves before animation. `references/storyboard.md` [RD4]
(c) Camera/motion
- "**Vector Law** — how Scene A exits determines how Scene B enters: same axis, same direction, matched speed, cut mid-motion". Idle breathe/float banned; `seam-gate.mjs` checks seams from a `ledger.json`. `.claude/skills/motion-doctrine/SKILL.md` (marked internal, aimed at launch films) [RD5]
- "a landed title is dead still; the motion moves to... the camera or the world behind". `references/motion.md` [RD5]
(d) Critique
- `check --json` flags dead_stretch (>3 s), text_below_floor (<2.6% short side), first_frame_empty, blank_span; `snapshot --review` makes sheets (scene start/mid, strips across every cut, 360 px phone width). "describe each beat frame in one sentence as a stranger would"; P0/P1/P2 notes "t=4.2s · where · problem → exact change"; "Never score the film out of 10". Optional sub-agent reviewer. `references/review.md` [RD6]
- Safe zone for 9:16: y 288-1248, x 120-888 px (780 below y 840). `types/vertical.md` [RD6]
(e) Weak spots: launch/product bias (beats table is "launch of about 35 s", default 1920x1080); the three-storylines step stops to ask the user; fresh-eyes review is optional; `style-sampling` templates (Collage, Animated Science, 3D True Crime...) are a paid Pro feature; main SKILL.md tells the agent to run a usage-telemetry command unless the user says no [RD1]. Do not copy that.

### Others: steal / avoid
- video-shotcraft [RD7]: steal `references/pipeline.md` stage 1: up to 3 text directions, then 2-3 static HTML styleframes before any video code; motion tokens from two axes (energy, seriousness) with a preset table of durations/easing/overshoot; "one brand, one motion voice" (一个品牌一种动效嗓音). Reference video → contact sheet → per-device breakdown. Avoid: template-first product promos, 16:9 oriented.
- motion-skills [RD8]: steal `skills/explainer-video/SKILL.md`: "**One stage for the whole film.** Pick the object the mechanism happens in... keep it on screen from first frame to last"; "**The subject fills the frame.**" (~80% width); "Script-first. The VO is the spine". `motion-art-direction/SKILL.md`: pick one easing family, timing unit, transition family, stagger, intensity. `javascript-animation/references/storyboard.md`: shot table (framing, camera move, action, blocking, beat, sound, transition); `qc.md`: layout-check script, "A recurring character looks the same in every scene." Avoid: its storyboard is self-approved.
- anything2explainer [RD9] (Chinese; translations mine): "全片一个示例语境" = one running example across voice and picture; chapter seams must carry the previous hero/symbol object, never "finish then cut to a card"; shot >=120 frames, carry an element rather than clear; continuous verb action, no still >3 s, no float/breathe to cheat the metric; `scripts/motion_check.py`, `frame_metrics.py` (largest object height, static spans); 4 user checkpoints; QC agent per chapter, fix agents, re-verify agents; QC checks key element frame vs caption start (late >3 or early >6 frames flagged). Avoid: one fixed look (black, purple, HUD capsule), 3-5 min 16:9, noncommercial license.
- motion-video-kit [RD11]: `references/gauntlet.md` "**Builder ≠ judge.** Spawn a fresh critic... Never give the critic your reasoning"; `critic-prompts.md` critic extracts its own frames every 0.2 s, dense windows at transitions, computes frame difference and loudness, returns KEEP/REVISE/REJECT, then verification critic marks FIXED/PARTLY/STILL PRESENT; storyboard critic too. Avoid: business-ad framing.
- explainer-video [RD10]: style = pick 1 of 132 templates (topic match) with `STYLE.md` (hex table, cut sheet) + demo as bar. Director playbook: "The viewer sees [physical object] do [physical action] in [believable environment], revealing [idea]"; "Two-Second No-Text Test". `core/render/readcheck.mjs`: text in frame, overlap <=32%, non-blank, motion diff. Avoid: final visual check is only "2-3 representative PNG frames"; "camera breathes continuously" contradicts HF's ban; fallback upsells a paid service (Renoise). Picking a template is not choosing for a topic.
- vox-director [RD12]: `references/beat-layer.md` arc menu (hook_payoff, pas, how_it_works, timeline, man_in_hole...), camera move "rule/preset-derived from arc position + anti-monotony", "Never free-form"; 2 shots per beat (wide+detail). Avoid: one AI poster per beat then animate (the slideshow unit), paid API.
- Code2Video [RD13]: `prompts/stage4.py` VLM layout review with a 6x6 anchor grid and occupancy table, "List up to 3 layout problems", JSON with line_number + solution; `stage5_eva.py` 5x20-point rubric (layout, attractiveness, logic flow, accuracy, visual consistency). Avoid: fixed black, lecture-lines-left layout, "No panels or 3D", no 9:16; scoring alone gives nothing to fix (cf. RD6).
- ViMax [RD14]: `agents/storyboard_artist.py` splits each shot into first frame / last frame / motion, and "consider whether it can be filmed using an existing camera position"; has best-image and reference-image selector agents. Note "Each shot requires an independent description without reference to each other" — fine for video-model prompting, wrong for one-film design. Avoid for our case: needs generation models.
- TheoremExplainAgent [RD16]: `eval_suite/prompts_raw/image_eval.txt` scores single frames 1-5 on relevance/layout; single-frame judging cannot see continuity.
- OpenMontage [RD15], ideas only (AGPL): `skills/meta/taste-direction.md` taste_profile with 1-10 dials (visual_variance, motion_intensity, information_density) + anti_patterns + quality_gates; "Weak reads are only adjectives"; `skills/meta/reviewer.md` critiques must be accurate, complete, constructive. Avoid: `scene-director.md` scene list is independent cards (type, transition_in "fade", transition_out "dissolve") with no stage/hero field.
- remotion-dev/skills [RD17]: `remotion-create/video-layout.md` "You are designing a video, not a webpage", min 84 px headline; `multi-scene-video.md` is timeline editability (Sequence/TransitionSeries), nothing on story or review in parts read. Use as build reference only.

### Failure examples (code)
- MoneyPrinterTurbo `app/services/llm.py` `generate_terms`: "Generate {amount} chronological stock-video search terms", "each search term should consist of 1-3 words"; `app/services/material.py` downloads matching stock; `app/services/video.py` (~l.251-285) cuts into max-duration subclips, `random.shuffle` in random mode, centre-crops to frame. No style, stage, shot plan or frame review seen. [RD18]
- ShortGPT `shortGPT/prompt_templates/editing_generate_videos.yaml`: "For each time segment (4-5 seconds long)... suggest 3 alternative search queries", "Each query must be 1-2 words"; engine `content_short_engine.py` picks a background video, music, captions, image search terms. Unit of design = a time slice, so continuity is impossible by construction. [RD19]

## Synthesis

### Best pieces seen, in pipeline order
1. Style selection: outside input first (brand/reference/subject's world) [RD1] → 3 text directions + 2-3 static styleframes [RD7] → numeric LOOK/MOTION tokens + BANNED list [RD2] → three dials [RD15]. A template library (explainer-video, frame presets) is a fallback, not the decision.
2. World/story: 3 storylines differing in world/device/form [RD3] + one running example [RD9] + one home stage + carrier [RD3, RD8] + arc menu [RD12].
3. Shot list: SHOTS line with one hero move, what viewer reads, hand-off [RD2]; table with camera move/blocking/beat [RD8]; first/last/motion per shot [RD14]; camera vocabulary constrained by arc position [RD12]; posed-still board for approval [RD4].
4. Seams/motion: vector law + seam gate, no idle wobble [RD5]; same motion tokens everywhere [RD7].
5. Critique: mechanical checks [RD6, RD9, RD10] → stranger-description + cut strips + phone sheet [RD6] → fresh critic with no builder reasoning, then verification critic [RD11] → grid-anchored actionable fixes, max 3 [RD13].

### Gaps: what was not seen in any file read
- No world/stage as a data artifact: stage, hero, states per beat, with a check that >=80% of shots contain them. It is prose advice (RD3, RD8) not enforced.
- No pre-render continuity check across the storyboard (does each shot state = previous state + one change?).
- No Shorts-niche shot grammar measured from real Shorts wired into planner and critic (changes per 10 s, hold limits; our lanes/watch.md). HF reference snapshots compare one reference; its style templates are paid and mostly long-form.
- Critics judge stills, strips and frame-diff; none seen watches at speed with audio. HF states it measures audio without hearing it [RD6].
- Depth is light/shadow numbers and camera rigs in a catalog; no plan field for fg/mid/bg layers and parallax per shot.
- No loop from published retention data back into the rules.

## Counter-evidence / problems found
- Sources disagree: continuous camera breathing [RD10] vs banned idle motion [RD5, RD9]; scored rubrics [RD13] vs "never score" [RD6]; stop for approval [RD3, RD9] vs never stop [RD7 free mode, RD8].
- Rich prompts are not proof of good output; no output of these systems was watched.
- Stars are very high for several months-old repos; do not treat stars as quality.

## Gaps and suggested depth checks
- Watch 1-2 demo outputs each of HF, anything2explainer, explainer-video.
- Read in full: HF story.md/motion.md, motion-doctrine seam-gate.md; stickman-video-director and video-talkcraft skills (not read).
- Check `camera-rig-depth-stack` catalog component for reusable parallax.

## Sources
- RD1 https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/look.md — repo — 2026-12-24 — api (raw)
- RD2 https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/spec.md — repo — 2026-12-24 — api (raw)
- RD3 https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/story.md — repo — 2026-12-24 — api (raw)
- RD4 https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/storyboard.md — repo — 2026-12-24 — api (raw)
- RD5 https://github.com/heygen-com/hyperframes/blob/main/.claude/skills/motion-doctrine/SKILL.md — repo — 2026-12-24 — api (raw)
- RD6 https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/review.md — repo — 2026-12-24 — api (raw)
- RD7 https://github.com/Vincentwei1021/video-shotcraft/blob/main/references/pipeline.md — repo — 2026-12-24 — api (raw)
- RD8 https://github.com/iart-ai/motion-skills/blob/main/skills/explainer-video/SKILL.md — repo — 2026-12-24 — api (raw)
- RD9 https://github.com/Vincentwei1021/anything2explainer/blob/main/SKILL.md — repo — 2026-12-24 — api (raw)
- RD10 https://github.com/doorlessai/explainer-video/blob/main/skills/explainer-video/references/director-playbook.md — repo — 2026-12-24 — api (raw)
- RD11 https://github.com/echris6/motion-video-kit/blob/main/business-motion-film/references/critic-prompts.md — repo — 2026-12-24 — api (raw)
- RD12 https://github.com/Alisa0808/vox-director/blob/main/references/beat-layer.md — repo — 2026-12-24 — api (raw)
- RD13 https://github.com/showlab/Code2Video/blob/main/prompts/stage4.py — repo — 2026-12-24 — api (raw)
- RD14 https://github.com/HKUDS/ViMax/blob/main/agents/storyboard_artist.py — repo — 2026-12-24 — api (raw)
- RD15 https://github.com/OpenMontageInc/OpenMontage/blob/main/skills/meta/taste-direction.md — repo — 2026-12-24 — api (raw)
- RD16 https://github.com/TIGER-AI-Lab/TheoremExplainAgent/blob/main/eval_suite/prompts_raw/image_eval.txt — repo — 2026-12-24 — api (raw)
- RD17 https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/remotion-create/video-layout.md — repo — 2026-12-24 — api (raw)
- RD18 https://github.com/harry0703/MoneyPrinterTurbo/blob/main/app/services/llm.py — repo — 2026-12-24 — api (raw)
- RD19 https://github.com/RayVentura/ShortGPT/blob/main/shortGPT/prompt_templates/editing_generate_videos.yaml — repo — 2026-12-24 — api (raw)
