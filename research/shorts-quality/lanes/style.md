# Lane: style        Run: 2026-12-24   Calls used: ~19/~16 (slightly over)
## Questions
- Q1 how studios define a style: answered in part. No official Kurzgesagt/Vox/TED-Ed style bible found; rules below come from measured clones, third-party files and frames.
- Q2 how to choose a style: answered (proposed procedure, synthesis; not tested)
- Q3 tokens: answered (two open token formats exist)
- Q4 asset consistency: answered in part (mflux LoRA support confirmed from README; no quality test)

## Queries run
- WebSearch: Kurzgesagt style guide; Vox collage interview; TED-Ed styles; Kurzgesagt art director; Johnny Harris/Kurzgesagt interview; consistent AI style LoRA; AI slop tells -> weak on primary studio bibles, useful on slop tells
- exa: style bible/design tokens video; vox collage skill; Harris maps / Fern / 3b1b -> useful; rate-limited on 3rd burst
- gh-scout: "vox style video skill", "motion graphics style presets"; trees/files of motionhub, vox-style-video, explainer-video
- yt: fern, minutephysics; storyboards AuHCS-BfgRU, 6ai2QFxStxo; transcript Fa1_VWuIElE
- motionhub.dev is refused by the session proxy; read the same files from GitHub raw instead

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| motionhub | github.com/motionhubdev/motionhub | open format for video "looks": MOTION.md + DTCG tokens.json + Remotion/HyperFrames bindings; 30 tokens files seen (first 30 listed) | 1 | UNVERIFIED (created 2026-11-02) | MIT repo; each motion declares own text/code licence (example CC-BY-4.0/MIT) | 3 | borrow (adopt format) | ST1-ST4 |
| vox-style-video | github.com/SousekiL/vox-style-video | frame-measured collage style system, Remotion primitives, theme bake-off | 17 | 2026-12-01 | MIT | 2 | borrow | ST5,ST6 |
| vox-director | github.com/Alisa0808/vox-director | topic -> collage video; beat-map gate + style bake-off gate | 3736 | 2026-10-05 | MIT | 2 | borrow gates only (paid API) | ST7 |
| explainer-video styles | github.com/doorlessai/explainer-video | 132 STYLE.md files incl. kurzgesagt-cosmos, fern-3d-crime-room, several map styles | 6015 | 2026-12-24 | MIT | 1 | reference (each is one demo's cut sheet, not a reusable bible) | ST8 |
| anthropics frontend-design | github.com/anthropics/skills | named default looks to avoid | n/a | n/a | UNVERIFIED | 2 | borrow ban list | ST9 |

## Findings

### How good makers hold a style
- Johnny Harris: a new art direction PER VIDEO, written as "art ingredients" (how archive is treated, what the map looks like, typography, on-camera set), with reference frames collected while writing. He calls it laborious and does not recommend it, but the form (a short per-video sheet on top of a house manner) is what a generator needs. [ST10]
- His story filter: pick topics with a visual that shows the tension at a glance. [ST10]
- TED-Ed: animation directors choose style per project; the information decides whether a choice works (search summary of a Lisa LaBracio interview; which result URL carried it is UNVERIFIED, ST11 is the closest candidate). [ST11]
- Kurzgesagt: no official style guide found; voiceover sets the animation timing (studio page via search summary). Palette hexes online are fan-made: do not quote them as theirs. [ST12]
- Fern (frames, one long-form video): 3D scenes; cold desaturated blue-grey; warm accent reserved for the subject (body, a jacket, a red map marker); shallow depth of field; macro push-ins; small condensed white caps for facts set beside the object; same subject revisited from new angles; map as a lit 3D table; archive footage keeps its own grade. [ST13]
- Minute Physics (frames, 2011 landscape video): white ground, black marker stick figures, real hand; drawing ACCUMULATES on one canvas; colour appears only in the inserted footage/data. The motion is the stroke. [ST14]
- Vox-like collage, measured: six colour roles (page, paper, ink, one saturated accent at 1-8% area, flat pastels 5-15%, photo greyscale/duotone/halftone 10-45%); motion on a held clock (12 fps grid while composition is 30 fps), pop-in scale table 0.28, 0.81, 1.21, 1.28, 1.17, 1.07, 1.0; next prop 10 frames later. [ST5,ST6]
- 3Blue1Brown/Manim defaults: background #333333, BLUE_C #58C4DD, YELLOW_C #FFFF00 (library config; the channel may override). [ST15]
- Kurzgesagt/Fireship/Vox shot behaviour is in watch.md; not repeated.

### A style is more than a palette
- motionhub splits "look" (ground, colour, type, how things arrive/change/leave) from film (story, scenes, timing), and each motion says what it is NOT for (fit.for / fit.not). That `not` field is the missing chooser signal. [ST1,ST2]
- Its role names are the same across the motions sampled: bg, panel, panel2, border, text, muted, faint, data, grad, op, good, bad, warn. One component set can be re-skinned by swapping tokens. [ST3]
- Motion personality is written as verbs plus bans, per look: data-brief "Quick and exact, then still... Nothing bounces, spins or scales; cuts are hard" (0.6-1 s guide moves, in-out quartic); field-atlas "The camera is the motion" (logarithmic zoom, easeInOutSine, >=3 s for five zoom steps, north always up); clay-world squash keeps volume, overshoot once and settle within 0.5 s, camera 2-5 s easeInOutSine; night-diagram light strikes <0.2 s, decay >1 s. [ST3,ST4]

### Default AI look (ban list)
- Anthropic's skill names: cream #F4F1EA + high-contrast serif + terracotta (~#D97757); near-black + single acid-green or vermilion accent; SaaS card kit (identical rounded cards, one radius, same soft grey shadow, gradient washes); accenting one word of a headline; big number + small label + gradient accent; fade-and-slide-up on everything; numbered markers on non-sequences. [ST9]
- Community lists add Inter and purple-to-blue gradients. [ST16]
- Banning one default moves output to the next default (critique seen in search) [ST16]; so require a positive, subject-derived choice, not just bans.
- From watch.md slop: unrelated stock per sentence, letterboxing, drifting AI characters.

## Choosing: decision procedure (PROPOSED, synthesis of ST1,ST7,ST10 + repos-deep)
0. Outside input wins (brand, reference video, the subject's own world).
1. Name the thing that must be on screen for the whole film (stage + hero). Its kind picks the family:
   place/route -> S3; quantity/comparison -> S2; mechanism, body, space, what-if -> S1 or S5; documented event/person/money history -> S4; real incident reconstruction -> S6; character story/fable -> S7; code/software/AI behaviour -> S8.
2. Asset test: can hero + stage be drawn in SVG/canvas? Yes -> code-drawn preset. Needs faces/real places -> S4 or S6 with one shared grade. Neither -> change the hero, not the style.
3. Tone: two dials, energy and seriousness (repos-deep, shotcraft) set easing, overshoot, cut rate.
4. Reject presets whose `not` matches the topic (e.g. a data exhibit for a character story).
5. Bake-off: render the hardest beat (not the title) in 2 presets as stills; vision critic picks against "readable muted, hero obvious, would another topic look the same?" [ST7]
6. Write the per-video art sheet: accent from the subject, motif, archive/map treatment, type, 3 banned moves. Lock; no per-scene style decisions after this.
7. Across a channel: keep type, caption system and hero rules fixed; vary ground and accent per video.

## Token sheet (what each preset must define)
- colour: bg, hero, accent(data), text, muted, danger(bad), good; accent area <=8% [ST5]; hero colour constant across shots, ground hue may change per section (watch.md)
- type (1080x1920): display cap height ~100-150 px, 1-4 words; captions ~50-70 px (watch.md eye estimates); max 2 families + 1 mono
- shape: radius, stroke px, corner style; depth: none | hard offset shadow | glow | blur/DoF; texture: none | grain | paper | halftone, one for the whole film
- motion: clock (30 fps or held 12), in/move/out durations, easing name, overshoot %, stagger, idle motion rule
- camera: allowed moves + one "never"; transitions: max 2 kinds; asset strategy; `not`
- gate (proposed): compute contrast of text on bg, >=4.5:1 (WCAG AA body value, from memory, UNVERIFIED this run)

## Presets
Hex from a cited file unless marked (P) = my proposal. Durations marked (P) are untested defaults.

S1 night-vector (science what-if, space, body)
- colour: bg #050A20, panel #101C44, accent #7FE9FF, warm #FFB65C, text #FFFFFF [ST3]; per-section ground swaps (P)
- shape/type: filled rounded vector forms, little or no outline, glow; heavy rounded sans e.g. Nunito/Baloo (P)
- motion: floaty but never frozen (breathe/drift, particles); grow from base; light flashes <0.2 s; camera = one eased change of scale [ST4]
- assets: all SVG/canvas; one mascot rigged once. not: news, finance, biography. Sources ST3,ST4,ST8
S2 data-exhibit (numbers, rankings, economics, AI benchmarks)
- bg #F3F4F1, text #14171C, muted #5F666E, accent #1F44E0, good #1D7F55, bad #C93C2A; Hanken Grotesk + JetBrains Mono; 3 px ink rules, square bar ends, no cards/shadows [ST3]
- motion: exact then still; bars grow, counters tick; 0.6-1 s in-out quartic; hard cuts; no bounce [ST3]
- assets: code charts only, source line on screen. not: stories, characters. NB 62 px headline is a 16:9 value; scale up for 9:16 (P)
S3 field-atlas (geography, history routes, geopolitics)
- bg #ECE7DC, land panel #FAF7EF, water #D3E1E3, text #22262B, route #C23B26, second #B98432 [ST3]
- motion: camera is the motion (log zoom, easeInOutSine), routes draw, regions fill when named, north never rotates [ST4]
- assets: vector geodata (Natural Earth, used by vox-style-video [ST6]); no AI maps. not: abstract ideas, software
S4 paper-collage (history, money, culture, "why is X like this")
- paper #ECECEC, ink #111310, accent #E55F3C, pastels #DBEED1 #F4A493; greyscale cut-outs, contrast x1.25 [ST6]
- motion: stepped 12 fps, pop 1.28 peak, 10-frame stagger, camera smooth and never frozen [ST5,ST6]
- assets: public-domain/Commons photos or mflux images -> BiRefNet cut-out -> same halftone. not: precise mechanisms. Note: cream+terracotta is a listed AI tell [ST9]; keep the measured white paper + halftone or change accent by subject (P)
S5 marker-notebook (how it works, maths, science principles, consumer finance)
- paper #FBFAF5 on #D9D5C9, ink #1B2A47, blue #2F67A8, red #CF4F33, highlight #F2C14E (lab-notebook tokens) [ST3]
- motion: stroke-by-stroke draw on one accumulating canvas; camera pans to free space; result boxed [ST2,ST14]
- assets: SVG path draw-on, hand-drawn font (P: Kalam/Caveat). not: people/places stories, maps [ST2]
S6 cold-reconstruction 2.5D (true events, mysteries, disasters)
- (P, read from frames, not measured) bg #0E141B, mid #3B4A5A, text #E8ECF0, warm subject accent #C8553D; condensed caps labels; grain; depth of field
- motion: slow push-ins and orbits, ~3-4 s holds (P), hard cuts, one warm object per frame [ST13]
- assets: generated stills + DA-V2 depth parallax, or three.js/Blender diorama; full Fern-grade 3D is out of reach of a simple pipeline (judgment). not: cheerful facts, code
S7 toy-world story (fables, narrated anecdotes, kid-safe facts with a character)
- bg #CFE4DF, panel #EAD7BC, text #3A2A2C, red #E0533D, blue #6EA2D4, green #7BB257 (clay-world) [ST3]
- motion: form/drop/squash, one overshoot settling <0.5 s, one jolt per impact, camera 2-5 s sine; no fades [ST4]
- assets: simple 3D primitives or layered vector; ONE character model reused. not: data, serious news
S8 pixel/terminal quest (tech, AI, programming, "levels")
- bg #111925, panel #1A2233, text #F4ECD6, accent #FFC83D, good #5BE3B0, bad #F2564B (pixel-quest) [ST3]
- motion: snappy, stepped, hard cuts ~1-1.5 s (Fireship rate, watch.md), recurring progress chart/level label; meme insert optional, sparing
- assets: code-drawn sprites, real code/terminal text. not: history, emotional stories

## Asset consistency (order of preference)
1. Draw in code (S1,S2,S3,S5,S8): consistency is free.
2. Generate a character/prop ONCE, cut out, rig and reuse; never re-prompt it per shot (WT19 drift).
3. If many images: one fixed style suffix + one model + recorded seeds + optional style LoRA. mflux lists LoRA support (multi-LoRA), LoRA finetuning, Z-Image LoRA formats, and reference-image editing on other models (FLUX.2, FLUX 3 Klein up to 10 refs) [ST17]; licence/RAM of those models UNCHECKED. A seed alone does not hold style across different prompts (judgment, UNVERIFIED).
4. Always post-process every raster through one grade: greyscale/duotone/halftone or palette map [ST6]; this hides generator variance more reliably than prompting (judgment).

## Counter-evidence / problems
- No primary style bible from Kurzgesagt, Vox or TED-Ed obtained; presets are "-like", built from clones and third-party tokens. Do not market them as those studios' styles.
- motionhub: 1 star, months old; format good, maturity low. Pin a commit and vendor tokens with attribution; check per-motion licence and font licences (CREDITS.md).
- explainer-video's 6015 stars within its short life is unusual (not audited); its STYLE.md files describe single 24 s demos.
- Preset libraries can recreate sameness: every video in one preset looks alike; steps 6-7 are the mitigation, untested.
- Token values come mostly from 16:9 work; 9:16 sizes need a render check.

## Gaps and suggested depth checks
- Render S1/S2/S3 at 9:16 from motionhub tokens and judge; test the chooser on 10 topics.
- Read motionhub SPEC sections 11-12 and HyperFrames binding.
- No storyboard of a Johnny Harris / RealLifeLore beyond watch.md; no Kurzgesagt interview; Wendover not examined.
- Compute contrast ratios for all presets.

## Sources
- ST1 https://github.com/motionhubdev/motionhub — repo — 2026-12-24 — api
- ST2 https://github.com/motionhubdev/motionhub/blob/main/SPEC.md — docs — 2026-12-24 — fetch
- ST3 https://github.com/motionhubdev/motionhub/tree/main/motions/@motionhub — repo — 2026-12-24 — api
- ST4 https://github.com/motionhubdev/motionhub/blob/main/motions/@motionhub/night-diagram/MOTION.md — docs — 2026-12-24 — api
- ST5 https://github.com/SousekiL/vox-style-video/blob/main/style/collage-motion/05-motion.md — docs — 2026-12-24 — api
- ST6 https://github.com/SousekiL/vox-style-video/blob/main/style/collage-motion/01-color.md — docs — 2026-12-24 — api
- ST7 https://github.com/Alisa0808/vox-director — repo — 2026-12-24 — search-snippet
- ST8 https://github.com/doorlessai/explainer-video — repo — 2026-12-24 — api
- ST9 https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md — docs — 2026-12-24 — api
- ST10 https://www.youtube.com/watch?v=Fa1_VWuIElE — video — 2026-12-24 — fetch
- ST11 https://girlswritenow.org/author/lisa-labracio/ — blog — 2026-12-24 — search-snippet
- ST12 https://kurzgesagt.org/youtube/ — docs — 2026-12-24 — search-snippet
- ST13 https://www.youtube.com/watch?v=AuHCS-BfgRU — video — 2026-12-24 — storyboard
- ST14 https://www.youtube.com/watch?v=6ai2QFxStxo — video — 2026-12-24 — storyboard
- ST15 https://github.com/3b1b/manim/blob/master/manimlib/default_config.yml — docs — 2026-12-24 — api
- ST16 https://github.com/Laith0003/ux-skill/wiki/Anti-AI-slop-ban-list — blog — 2026-12-24 — search-snippet
- ST17 https://github.com/filipstrand/mflux — repo — 2026-12-24 — api
