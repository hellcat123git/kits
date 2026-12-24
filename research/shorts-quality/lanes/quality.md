# Lane: quality (DEEP)        Run: 2026-12-24   Calls used: ~19/14 (tool calls, several bundled; 1 page fetch, 3 web searches)

## Questions
- Q1 DOM-level pre-render gates — answered (HyperFrames `check` covers most; 9:16 safe area and hero overlap need kit code)
- Q2 Frame-level FFmpeg gates — answered; key filters run here on synthetic clips
- Q3 Local perceptual metrics — answered (do not gate on them; not tested on motion graphics)
- Q4 Claude-vision critique — rubric and protocol drafted; untested
- Q5 Human review UX — proposal only; no external source found or searched in depth

## Queries run
- gh-scout: tree hyperframes / anything2explainer / motion-video-kit; code `text_below_floor`, `clipped_text` -> useful
- raw files (read, never run): HF craftAudit.ts, layout-audit.browser.js, checkBrowser.ts, lint-validate-inspect.md; motion-video-kit scripts + critic-prompts.md; a2e agent-qc-rules.md, motion_check.py; explainer-video readcheck.mjs
- npm/pypi registry JSON: versions and licences -> useful
- local: ffmpeg 6.1.1 on lavfi test clips (own commands) -> useful
- note: G11 crop assumes the caption band starts near 57% height; set it from the kit caption position. The sheet select/tile command was not run in that exact form.
- web: "LAION aesthetic predictor graphic design limitations"; "VLM judge checklist yes/no questions video evaluation"; "YouTube loudness normalization -14 LUFS Shorts"
- fetch: platform.claude.com vision docs -> useful

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| hyperframes 0.10.68 (`check`) | npmjs.com/package/hyperframes | lint + layout + motion + contrast + craft audit | see RD | 2026-12-24 (RD) | Apache-2.0 | 3 | dependency, pin | QL1-QL3 |
| motion-video-kit scripts + critics | github.com/echris6/motion-video-kit | frozen-time, loudness, contact sheet, fresh critic prompts | see RD | 2026-10-14 (RD) | MIT | 3 | copy/adapt | QL4 |
| anything2explainer QC | github.com/Vincentwei1021/anything2explainer | motion/hold metrics, QC protocol | see RD | RD | noncommercial | 2 | ideas only | QL5 |
| explainer-video readcheck.mjs | github.com/doorlessai/explainer-video | DOM text bounds/collision + pixel std/diff | see RD | RD | MIT | 1-2 | idea | QL6 |
| colorjs.io 0.7.1 / wcag-contrast 3.0.0 | npm | WCAG contrast | - | - | MIT / BSD-2 | 3 (only if not on HF) | dependency | QL7 |
| apca-w3 0.1.9 | npm | APCA | - | - | Limited W3 licence (web content only) | 0 | avoid for video | QL8 |
| image-reward 1.5 / aesthetic-predictor-v2-5 / pyiqa 0.1.17 / improved-aesthetic-predictor | pypi, GitHub | learned aesthetic scores | - | - | Apache / AGPL / PolyForm-NC / Apache | 0-1 | skip | QL7,QL9,QL10 |
Also on registries: playwright 1.66.1, puppeteer 26.3.0, remotion 4.0.551 (own licence), @remotion/layout-utils 4.0.551 (MIT), scenedetect 0.7.4 (BSD-3) [QL7].

## Findings
### HyperFrames gates (read in code/docs)
- `check --json` = lint + runtime errors + layout + motion + contrast + craft in one browser session; `--samples` (default 9), `--at-transitions`, `--tolerance` (2 px), `--strict`, `--snapshots` (annotated frames + per-finding crops). Findings carry selector, bbox, time, source file. [QL1]
- Layout codes include clipped_text, text_box_overflow, canvas_overflow, container_overflow, content_overlap, text_occluded, canvas_covered, panel_out_of_canvas, canvas_content_at_edge (for <canvas> text, which has no DOM box). Single-sample issues are demoted to info; held ones gate. Waivers: data-layout-allow-overflow/overlap/occlusion. [QL1,QL2]
- Contrast: WCAG AA from pixels at 5 grid points; failures are errors with fg/bg, ratio and a suggested colour. [QL1]
- Craft thresholds (craftAudit.ts): text floor 2.6% of short side (28 px at 1080); read height 30 px; dead stretch 3 s; line hold = 0.75 x (0.5 s + 0.3 s/word), 0.4 s for 1-2 words, final line 2 s; silent film >15 s; blank span 0.5 s; first_frame_empty. All craft findings are WARNINGS even with --strict, so the kit must parse JSON and escalate the ones it cares about. [QL1,QL3]
- Motion sidecar `*.motion.json`: appearsBy, before, staysInFrame, keepsMoving (default maxStaticSec 2). Generate it from the storyboard: each beat's promised change becomes an assertion. [QL1]
- `--caption-zone "x0=0;y0=.82;x1=1;y1=1;severity=error"` flags text entering a band; it is one band, not a safe-area preset. Run it for the bottom; kit code covers top/right. [QL1]
- If `browserSkipped` is true, layout/motion/contrast are empty, not clean: treat as fail. [QL1]
### Other repos
- readcheck.mjs: text outside frame with 14 px pad; text-text overlap >32% of smaller box; pixel std <4.5 = blank; max diff <1.2 = frozen; 8 samples. Text-text only, no hero. [QL6]
- a2e: longest static <=3 s (320x180 grey mean diff <0.35), end-of-shot settled hold >=30 frames, key element vs caption start late >3 or early >6 frames = defect; bans adding float/breathe to pass. QC agent checks boundary frames pairwise at every shot seam. [QL5]
- motion-video-kit: frozen-time.sh (10 fps, 320 px, tblend difference YAVG <0.35), ebur128 with per-second short-term, contact-sheet.sh (tile). Critics: fresh agent, "judge only rendered pixels", ranked defects with timestamps, KEEP/REVISE/REJECT; verification critic FIXED/PARTLY/STILL PRESENT, then SHIP or ONE MORE PASS (<=3 fixes). [QL4]
### FFmpeg calibration (measured here, synthetic clips, ffmpeg 6.1.1) [QL11]
- freezedetect (n=-60dB and -50dB), and tblend YAVG (0.096 < 0.35), call a clip FROZEN when a 40x40 dot crosses a 1080x1920 dark frame. freezedetect n=-80dB did not; mpdecimate kept all 120 frames. So mean-diff gates measure "no large-area change"; small verb actions look static, and word-by-word captions may or may not register. Crop out the caption band and use two levels (-80dB = truly dead; -60dB = nothing large moving).
- blackdetect pix_th=0.10 (default) flags a #050A20 navy background as black for the whole clip; pix_th=0.03 does not. Dark presets need pix_th<=0.03.
- freezedetect, blackdetect, scene select, silencedetect, ebur128=peak=true, loudnorm print_format=json, tile+drawbox all ran and returned the planted events. drawtext filter is present.
### Claude vision [QL12]
- High-resolution tier (Claude 4.7+): long edge <=2576 px and <=4784 visual tokens (28 px patches); standard tier 1568/1568. Over that, images are downscaled. >20 images in a request triggers a stricter per-image limit. Docs: localisation is approximate and counts may be imprecise.
- So a 5x3 sheet of 360x640 tiles (1800x1920, ~4485 tokens) fits the high tier; more tiles means downscaling. Whether Claude Code's Read tool resizes further: UNVERIFIED.
### Judging
- Checklist judges with yes/no/unjudgeable (unjudgeable is not yes) and evidence required for deductions are used in LabInstruct and VideoScience-Judge (search summary only). [QL13] Consistent with PP11-PP13.
### Perceptual models
- LAION-Aesthetics predictor audit (2026): culturally narrow taste; in a style test 65.3% of Cyberpunk vs 2.9% of Y2K images passed a 6.5 cutoff (search summary). [QL9] No evidence any of these models judges layout, typography or motion. Inference: noise for motion graphics; at most an unshown tie-break. Not worth a torch dependency.
### Loudness
- -14 LUFS integrated for YouTube is community consensus; no official YouTube or Shorts spec found. True peak -1 to -2 dBTP suggested. [QL14]

## Gate table (PROPOSED thresholds unless a source is given)
Order: G0 -> G1-G9 (seconds, HTML) -> render -> G10-G17 -> vision -> human. "Block" = no render/publish until fixed.

| gate | tool / command | threshold | fail action | source |
|---|---|---|---|---|
| G0 storyboard lint | own script on YAML (story.md schema) | schema rules in story.md | block build | SY, PP3 |
| G1 runtime/lint | `npx hyperframes@0.10.68 check --json --strict --samples 30 --at-transitions --snapshots` | 0 errors; browserSkipped=false; fonts loaded (`document.fonts.check`) | block | QL1 |
| G2 clip/overflow/overlap/occlusion | same, layout section | 0 held errors; every data-layout-allow-* listed in report | block; waiver needs reason | QL1,QL2, PP12 |
| G3 safe area 9:16 | Playwright/own page.evaluate: getBoundingClientRect of [data-role=title,caption,label,hero-face] per sample | text inside x 120-888, y 288-1248 (x<=780 below y 840), configurable; plus `--caption-zone` for bottom | block | RD6, QL1 |
| G4 hero overlap/size | same script; [data-role=hero] | text covers <=5% of hero box; hero width 40-80% of frame in >=80% of beats; hero present >=80% of beats | block / warn for size | WT grammar, RD8 |
| G5 text size/length | craft text_below_floor (escalate) + DOM computed size | floor 28 px (HF); kit floor caption >=50 px, display >=100 px; display <=4 words | block | QL3, WT |
| G6 contrast | HF contrast (WCAG AA). Non-HF: colorjs.io 0.7.1 `contrast(bg,fg,'WCAG21')` on pixel-sampled bg | >=4.5:1; >=3:1 large text | block, apply suggested colour | QL1, QL7 |
| G7 reading time | craft line_unread (escalate) | HF formula above | fix | QL3 |
| G8 motion intent | generated *.motion.json | every beat change asserted; keepsMoving maxStaticSec 2 | block | QL1, WT |
| G9 frame 0 | craft first_frame_empty + G3 at t=0 | hero and hook text visible at t=0 | block | QL1, WT |
| G10 container | `ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate:format=duration -of json` | 1080x1920, 30 fps, h264 yuv420p, aac, duration within plan ±5% | block | QL11 |
| G11 dead time | `ffmpeg -i v.mp4 -vf "crop=iw:ih*0.57:0:0,freezedetect=n=-60dB:d=2" -map 0:v -f null -` (+ second pass n=-80dB:d=1) | -80dB hit = block; -60dB hit >2 s = critic must look (3 s end hold exempt) | change state/camera; never add idle wobble | QL11, QL5, WT |
| G12 change rate | per-second tile diff (watch lane method); optional `select='gt(scene,0.3)',metadata=print` for hard cuts | inside archetype band (story 7-10, explainer 3-7 changes/10 s; puzzle exempt) | warn only | WT1-14 |
| G13 black/blank | `blackdetect=d=0.5:pix_th=0.03` | none | block | QL11, QL3 |
| G14 loudness | `-af ebur128=peak=true`; fix with two-pass `loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json` | I -14 ±1 LUFS, true peak <=-1 dBTP | auto-fix, re-measure | QL11, QL14, QL4 |
| G15 silence | `-af silencedetect=n=-40dB:d=1.5` on final mix and VO stem | no unplanned gap (planned pause_after_s exempt) | fix timing | QL11, SY |
| G16 caption sync | truth = TTS word timestamps; verify VO with whisper.cpp; DOM: caption containing word visible at its onset | |cue - onset| <=0.1 s; accent element within -6/+3 frames of word. Whisper's own error UNVERIFIED: flag, do not auto-shift | retime from timestamps | QL5, SY |
| G17 seam frames | extract last/first frame each side of every transition | hero/stage present both sides; no jump unless hard cut | critic item | QL5, RD5 |

Sheets (inputs to vision):
- overview: `ffmpeg -i v.mp4 -vf "select='not(mod(n\,45))',scale=360:-1,tile=5x3:padding=8" -fps_mode vfr sheet_%02d.jpg` (1 tile per 1.5 s; label tiles with t/beat id via drawtext or compose in code)
- safe overlay copy: add `drawbox=x=iw*0.111:y=ih*0.15:w=iw*0.711:h=ih*0.50:color=lime:t=2` before scale
- seam strips: 6 frames across each transition; phone view: 360 px wide singles; frame 0 and last frame side by side
- on request: numbered boxes + 6-column grid drawn from DOM bboxes (PP1, PP13)

## Critic rubric draft (answer yes / no / cannot-judge; "no" needs t, beat id, element, one code-level fix; yes = pass)
Run only after G1-G17 pass; do not ask what code already measures.
1. Frame 0 alone: can you say what the subject is and what question or tension it poses? (WT grammar 4; SY10)
2. Muted, frames only: can you state the video's question and answer? Compare with storyboard `question/payoff` afterwards. (PP1; SY4)
3. For each beat, does the frame at the stressed word show the thing being said? (SY4, WT3 rule)
4. Is there one clear focal element in every tile? (PP20; WT layout)
5. Does the same hero look the same everywhere (shape, colour, features)? (ST assets; WT19)
6. Is there a recurring stage or canvas, so consecutive beats read as one place changing, not separate slides? (WT grammar 5; SY continuity)
7. At each seam strip, is something carried across (object, position, direction), or is it a deliberate hard cut inside the same world? (WT grammar 6; SY7)
8. Does each beat show a change of state or camera with a target, not decoration drifting? (WT2 rule; RD5)
9. Is the information drawn (quantity, arrow, meter, comparison) rather than only written? (WT grammar 10)
10. Is the frame composed for 9:16, with no large unintended empty region and hero reading at phone width? (WT grammar 8; RD8)
11. Does every tile follow the art sheet (palette roles, type, one texture, one corner/stroke style)? (ST token sheet)
12. Would this look be wrong for a different topic (accent, motif, treatment derived from the subject)? (ST9, ST10, RD1)
13. Is it free of the banned defaults (dark void with floating bits, purple gradient/glow, card grid, cream-serif, everything fading up)? (ST9; RD2)
14. Do later beats escalate (new stakes, scale or surprise) rather than repeat a list? (SY re-hooks)
15. Does the ending visibly reuse or resolve an earlier image? (WT grammar 11; SY bookend)
Items 6, 11, 14 are flow/consistency judgments, which VLMs score poorly (PP5): surface them to the human, do not auto-gate.
Critical for auto-fix: 1, 3, 4, 5, 10.

Critic prompt skeleton (adapted from QL4):
"You did not build this. Judge only the attached frames and the gate JSON. You are not told the builder's reasoning. Art sheet: <tokens>. First write one sentence per tile as a stranger would describe it. Then answer each item yes/no/cannot-judge. For every no: time, beat, screen region or box number, what is wrong, one fix implementable in code. Rank; name the single most important fix. Do not score out of 10. Do not praise."
The storyboard `question/payoff` is withheld until the critic has answered item 2.

## Review-loop protocol (PROPOSED)
1. G0; storyboard + 3 styleframes approved by human (cheapest place to change direction).
2. Build; G1-G9 loop until clean (not counted as a round; stop after 5 attempts and report).
3. Render draft; G10-G17; make sheets.
4. Round n (max 3): fresh critic (no builder context) -> ONE prioritised fix (or <=3 independent) -> builder applies -> append to fixlog.md -> rerun all code gates.
5. Verification critic: FIXED/PARTLY/STILL for the targeted item + new defects. Pairwise against current best: show old/new sheets labelled A/B in random order, "which is better on item X, and what got worse?" Keep the better one; revert regressions. (PP16-PP19)
6. Stop when critical items pass, or after 3 rounds; unresolved items go to the human, never silently.
7. Human page `review.html` (static, generated, no server): 9:16 player with speed + safe-area toggle; contact sheet (click tile = seek); gate table pass/warn/fail with waivers; rubric answers with timestamps; previous vs current side by side; per-timestamp note box; buttons Approve / Fix, which download or copy `verdict.json` {sha256 of mp4, decision, notes[{t,beat,text}], checks}.
   Human-only checks: watch once at 1x with sound and once muted; music/SFX fit and voice quality; factual claims and asset rights; "would I publish this under my name".
8. Publish gate: script refuses unless verdict.decision=approve AND sha256 matches the file AND no blocking gate failed. The agent never writes verdict.json itself.

## Counter-evidence / problems found
- Passing gates is not quality: they remove defects, not dullness. Plan stage matters most (PP1).
- Mean-difference motion metrics invite gaming by adding wobble, and miss small meaningful actions (QL11, QL5).
- HF safe zone bottom (y 1248 = 65%) conflicts with watch.md captions at ~60-78% height; kit should place captions about y 1100-1248 (check on a real phone).
- HF `check` samples a seek grid (default 9): short transients can slip; raise --samples.
- Critics see stills: rhythm, easing and audio-visual feel are not judged by any gate here.
- hyperframes moves fast (pin exact); Node >=22.19 required.

## Gaps and suggested depth checks
- `check` not run here (install out of scope): verify on a 9:16 sample that JSON codes and thresholds behave as read.
- freezedetect/scene thresholds need calibration on real renders with grain and captions.
- Rubric untested: run on 5 renders the human has ranked, plus one slop control; drop items that never discriminate.
- contrast-measure.js, contrast-audit.browser.js, seam-gate.mjs not read.
- No review-page tool surveyed (e.g. Frame.io-like OSS).

## Sources
- QL1 https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes-cli/references/lint-validate-inspect.md — docs — 2026-12-24 — api (raw)
- QL2 https://github.com/heygen-com/hyperframes/blob/main/packages/cli/src/commands/layout-audit.browser.js — repo — 2026-12-24 — api (raw, grep)
- QL3 https://github.com/heygen-com/hyperframes/blob/main/packages/cli/src/utils/craftAudit.ts — repo — 2026-12-24 — api (raw, partial)
- QL4 https://github.com/echris6/motion-video-kit/tree/main/business-motion-film — repo — 2026-12-24 — api (raw)
- QL5 https://github.com/Vincentwei1021/anything2explainer/blob/main/reference/agent-qc-rules.md (+ template/scripts/motion_check.py) — repo — 2026-12-24 — api (raw, partial)
- QL6 https://github.com/doorlessai/explainer-video/blob/main/core/render/readcheck.mjs — repo — 2026-12-24 — api (raw, partial)
- QL7 https://registry.npmjs.org/ and https://pypi.org/pypi/ — registry — 2026-12-24 — api
- QL8 https://github.com/Myndex/apca-w3/blob/master/LICENSE.md — repo — 2026-12-24 — api (raw, head)
- QL9 https://arxiv.org/html/2601.09896 — paper — 2026-12-24 — search-snippet
- QL10 https://github.com/christophschuhmann/improved-aesthetic-predictor/blob/main/LICENSE — repo — 2026-12-24 — api (raw, head)
- QL11 local: ffmpeg 6.1.1 runs on lavfi test clips — test — 2026-12-24 — own measurement
- QL12 https://platform.claude.com/docs/en/build-with-claude/vision — docs — 2026-12-24 — fetch
- QL13 https://arxiv.org/pdf/2610.14020 and https://arxiv.org/pdf/2512.02942 — paper — 2026-12-24 — search-snippet
- QL14 https://productionadvice.co.uk/youtube-loudness/ (and search results) — blog — 2026-12-24 — search-snippet
