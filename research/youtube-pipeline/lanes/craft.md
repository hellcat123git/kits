# Lane: craft        Run: 2026-12-24   Calls used: ~18/18 tool calls (several shell calls bundle multiple script sub-calls); 1 page fetch attempted, failed

## Questions
- Q1 Camera language (moves, durations, easing) — answered (values are practitioner defaults, not research)
- Q2 Depth layering / 2.5D parallax — answered; "how far before it breaks" only qualitative
- Q3 9:16 composition, safe areas, style — answered for safe zone (third party citing Google's ad spec); style bible partly
- Q4 Motion design principles, captions — answered
- Q5 Retention editing, sound — partly (retention evidence weak; no primary YouTube data found)
- Q6 Why AI video reads as slop — answered (vendor/practitioner guides)
- Q7 Encoding as components — answered (examples exist; none covers an explainer shot grammar in JSON end to end)

## Queries run
- exa: YouTube Shorts safe zone pixels; Shorts retention hook study; 2.5D parallax depth inpainting limits; why AI video looks slop; Ken Burns effect speed guidelines; loudness YouTube -14 LUFS ducking; captions words per line shorts; Remotion camera motion blur parallax component; AI slop aesthetic tells video → useful
- exa: pattern interrupt B-roll cadence shorts → rate-limited
- web search: Shorts editing pattern interrupts retention data 2026 (vendor only); 2.5D parallax artifacts how much movement (weak); J-cut L-cut whoosh riser (basics); AI slop video signs (generic)
- github-search: remotion parallax; depth parallax remotion; video shot list json schema; DepthFlow parallax → small repos only (one result was tagged backdoor/RAT, ignored)
- github raw: motion-skills, video-shotcraft, hyperframes, remotion-dev/skills, DepthFlow, depth-parallax files
- fetch: www.43frames.com → DNS failure (outside allowed domains); not retried by another route. Only its search snippet is used.

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| motion-skills | github.com/iart-ai/motion-skills | easing/spring library, 12 principles with numbers, tone presets, art direction | 3629 | 2026-12-09 | MIT | 3 | reference / copy tables | CR1, CR2, CR3 |
| HyperFrames motion-doctrine | github.com/heygen-com/hyperframes | scene-seam rules, no idle wobble, seam gate script | (see OS) | - | Apache-2.0 | 3 | reference (repo-internal skill, aimed at launch videos) | CR4 |
| video-shotcraft | github.com/Vincentwei1021/video-shotcraft | camera Rig, handheld noise, multiplane, crash zoom, SFX frame table; docs in Chinese | (see PA) | - | Apache-2.0 | 2 | borrow code | CR5, CR6, CR7 |
| depth-parallax | github.com/KaelLintott/depth-parallax | DA-V2-Small depth + focus-plane shader, fg/bg split, Remotion renderer | 0 | 2026-12-05 | Apache-2.0 | 2 | borrow code (audit; unproven) | CR9 |
| DepthFlow | github.com/BrokenSource/DepthFlow | parallax renderer with presets | 1614 | 2026-11-13 | AGPL-3.0 | 2 | optional external tool | CR8 |
| simple-video | github.com/simple-post/simple-video | agent CLI: JSON recipe + depth motion to MP4 | 0 | 2026-12-23 | MIT | 1 | schema example (unproven) | CR10 |
| @remotion/motion-blur CameraMotionBlur | remotion.dev/docs/motion-blur/camera-motion-blur | shutter-angle motion blur | - | - | Remotion licence | 2 | dependency (if Remotion) | CR11 |
| Remotion Basic Captions element | github.com/remotion-dev/skills | caption component | - | - | see PA | 2 | dependency (if Remotion) | CR12 |

## Findings (each with a source)
### Camera
- Ken Burns: smooth when slow. One tool's default is 25% zoom over 8 s (3.1% of frame/s) with ease in/out; constant speed suits long slides. Larger zoom crops more (25-30%+ needs a centred subject; slides move toward an off-centre face). [CR13]
- Practitioner rule: scale change 10-20% (below ~8% invisible, above ~30% the viewer watches the camera), still held 6-8 s. [CR14, search snippet only]
- Derived for Shorts (my inference, not sourced): 2-4 s shots at the same %/s give about 6-12% scale change.
- Easing: ease-out to enter (e.g. 0.16,1,0.3,1), ease-in to exit, ease-in-out to move on screen (0.65,0,0.35,1). Springs: snappy stiffness 300/damping 30; no-bounce 500/50; heavy 120/20 (Framer Motion units, not Remotion-tested). [CR1]
- Crash zoom: 6-frame ease-in push (1 to 2.6), 3-4% pull-back anticipation 6-8 frames before, then 3-6% overshoot settle or decaying shake (14 px); >=30 f hold before, >=45 f after; motion blur only on the push. [CR6]
- Handheld: deterministic sum of sines at unrelated frequencies, amplitude ~0.012 world units. Never Math.random in renders. [CR5, CR7]
- Motion blur: 180 degree shutter is the default; 5-10 samples; degrades colour. [CR11]

### Depth
- Multiplane pan: parallax factors far 0.35x / mid 0.7x / near 1.4x, text layer 0x (static title over moving world); adjacent layers differ by >=2x; max ~4 layers. [CR5]
- Depth cues are required: far layer blur ~5 px, saturation 0.7, haze; near layer blur ~7 px with shadow; main reading layer sharp. Without them layers look like floating stickers. Blurring a full-screen layer per frame is very slow (3x+ render time reported); blur small elements or pre-bake. [CR5]
- A pan needs an end point (compute travel so the subject lands centred, then lift it); uniform endless pan reads as screensaver. [CR5]
- Depth-map parallax: put the focus plane on the subject; small offsets only; large offsets give "rubber" fringes at hard edges. Fix: split fg/bg, fill behind the subject, feather alpha, mirror-fill the frame edges. Its demo drift is 0.008. [CR9]
- Research method for disocclusion is layered-depth inpainting; it fails on thin/complex structures and reflections. [CR15]
- DepthFlow presets use offset up to 0.8 with isometric 0.6, plus Circle 0.5, Orbital 0.5, Dolly, smooth ZoomIn/Out (tool units, not pixels). [CR8]
- No source gave a numeric "safe parallax" limit: UNVERIFIED; test per image.

### Composition 9:16
- Google's vertical-ad safe zone on 1080x1920: keep clear top 288, bottom 672, left 48, right 192 px, so safe box x 48-888, y 288-1248 (840x960), centre x=468 not 540. It is an ad spec, used here as conservative proxy for Shorts UI. Player may crop to 1:1 when scrolling. [CR16]
- Art direction: write a one-line brief and exactly 3 mood adjectives, then pick one motion preset (easing, base duration, stagger, max travel, hold) and keep it per channel. E.g. calm+sharp: 0.4 s base, 60 ms stagger, travel <=24 px, scale 0.96 to 1. [CR2]
- Rule of thirds / negative space / colour hierarchy: no new source gathered (gap).

### Motion design
- Easing first; follow-through with 40-60 ms cascade; anticipation (scale 0.95 over 80 ms); stage one thing at a time (dim others to 40%); arcs not diagonals. [CR3]
- "PowerPoint" fix (HyperFrames house law): no idle breathe/float/wobble; every phase does a job (staged reveal, or a camera path wide, travel, arrive). Exit and entry share axis, direction and speed, cut mid-motion; one dominant direction per video; push answered by push (scale sign). Pause 0.3-0.75 s before a payoff; single entry <=800 ms, total stagger <=500 ms. [CR4] Note: push/pull and wobble rules conflict with generic "slow drift" advice (CR13, CR9).
- Hold after key info lands; one motion idea per shot; creator feedback in that repo was always "slower". [CR7]
- Captions: 2-4 words per line, one line, word highlight; break at natural phrase points, never mix sentences; >= ~0.3 s per word; place inside the safe box. [CR17, CR16]

### Retention and sound
- Early drop-off: preprint on 2,597 Shorts (11 channels): on "promise" channels, more drop-off at 10-20% of runtime went with ~39% fewer views/day (partial r=-0.28); observational, mostly 2 channels. Open with a promise and pay progress before the 20% mark. [CR18]
- Cuts every 2-4 s: vendor claim only; a "82/71/58% retention" study has no visible method: UNVERIFIED. [CR19]
- J-cut/L-cut: lead next scene's audio in early / carry it over; L-cuts suit narration montage; ~0.5-1 s for slow VO; room tone between narration segments. [CR20, CR21]
- SFX: whoosh on camera moves, impact on landing, riser to build; align the SFX peak (not file start) to the frame; keep one central {from, src, volume} table; riser, impact, sparkle as a shot-ending phrase. [CR22]
- Loudness: target about -14 LUFS integrated, true peak <= -1 dBTP; YouTube publishes no target (-14 is community-measured; it turns down, never up). [CR23] Music ducking: one calculator says >=20 dB under voice. [CR24]

### Why it reads as slop, and fixes
- Generated clips degrade over time: trim to the clean 1.5-3 s; give each shot room tone plus 1-2 synced SFX; duck music. [CR25]
- Tells: hand morphs, background/light inconsistency across cuts, same flat light, oversaturation, over-smooth motion. Fixes: no hands in frame, fixed light/palette per video, grade down, add slight shake/grain (grain is my inference). [CR26]
- Prompt causes: anything unnamed (camera, background) gets averaged; an unnamed camera drifts. Name camera and subject motion separately, one action per shot, few subjects. [CR27, CR28]
- Implication (inference): generate STILLS and animate them with code camera moves instead of generating video; this avoids most motion/morph tells.

### Components to build (inference from the above)
1. `motion-tokens.ts`: easings, springs, durations, stagger, one tone preset per channel (CR1, CR2).
2. `CameraRig`: named moves (push_in, pull_out, pan, truck, crash, static+handheld), keyframes, end point (CR5-CR7).
3. `ParallaxStack`: layers with factor, blur, saturation, haze, pre-baked blur (CR5).
4. `DepthImage`: depth-map shader plus fg/bg split mode (CR9).
5. `Captions` (word highlight, 2-4 words) and `SafeArea` (CR16, CR17).
6. `Seam`: cut / whip / zoom-through sharing one direction "current" (CR4).
7. `SfxTrack` + duck + loudnorm post step (CR22-CR24).
8. `shotlist.json`, validated: {id, vo, dur, layers[], camera{move,amount,ease}, seam{type,vector}, sfx[{at,name}], caption_style, focal}.
9. `lint-shots` gate: fails on static shot > N s, mirrored seam vector, text outside safe box, >4 words/line, idle loops.

## Counter-evidence / problems found
- HyperFrames bans idle drift; Ken Burns guides recommend slow drift. Reconcile: drift allowed only when it goes somewhere (ends on the subject).
- video-shotcraft and HyperFrames doctrine target product-launch videos, not narrated explainers.
- Retention numbers are vendor or a single observational preprint.

## Gaps and suggested depth checks
- No numeric parallax breaking point; test depth-parallax/DepthFlow on 10 images.
- No primary YouTube retention or Shorts UI safe-zone document (official hosts blocked).
- Composition theory, hook wording formats, loop endings, School of Motion / film grammar references: not sourced.
- None of the code was run; no video watched or listened to.
- www.43frames.com needs to be allowed in network settings to read the full Ken Burns article.

## Sources
- CR1 https://github.com/iart-ai/motion-skills/blob/main/skills/animation-principles/references/easing-curves.md — repo — 2026-12-24 — api
- CR2 https://github.com/iart-ai/motion-skills/blob/main/skills/motion-art-direction/references/direction-playbook.md — repo — 2026-12-24 — api
- CR3 https://github.com/iart-ai/motion-skills/blob/main/skills/animation-principles/references/twelve-principles.md — repo — 2026-12-24 — api
- CR4 https://github.com/heygen-com/hyperframes/blob/main/.claude/skills/motion-doctrine/SKILL.md — repo — 2026-12-24 — api
- CR5 https://github.com/Vincentwei1021/video-shotcraft/blob/main/gallery/source/depth-layer-moves.md — repo — 2026-12-24 — api
- CR6 https://github.com/Vincentwei1021/video-shotcraft/blob/main/gallery/source/crash-zoom-punch.md — repo — 2026-12-24 — api
- CR7 https://github.com/Vincentwei1021/video-shotcraft/blob/main/SKILL.md — repo — 2026-12-24 — api
- CR8 https://github.com/BrokenSource/DepthFlow/blob/main/examples/presets.py — repo — 2026-12-24 — api
- CR9 https://github.com/KaelLintott/depth-parallax — repo — 2026-12-24 — api
- CR10 https://github.com/simple-post/simple-video — repo — 2026-12-24 — api
- CR11 https://www.remotion.dev/docs/motion-blur/camera-motion-blur — docs — 2026-12-24 — search-snippet
- CR12 https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/remotion-captions/display-captions.md — repo — 2026-12-24 — api
- CR13 https://imgmov.com/guides/ken-burns-effect-settings — blog — 2026-12-24 — search-snippet
- CR14 https://www.43frames.com/blog/ken-burns-effect — blog — 2026-12-24 — search-snippet
- CR15 https://arxiv.org/html/2004.04727v3 — docs — 2026-12-24 — search-snippet
- CR16 https://ftcreative.co/tools/youtube-shorts-safe-zone — blog — 2026-12-24 — search-snippet
- CR17 https://capsubs.com/blog/how-many-words-per-caption — blog — 2026-12-24 — search-snippet
- CR18 https://doi.org/10.31235/osf.io/c2evy_v1 — docs — 2026-12-24 — search-snippet
- CR19 https://www.gofaceless.ai/en/blog/high-retention-youtube-shorts-attributes — blog — 2026-12-24 — search-snippet
- CR20 https://www.adobe.com/creativecloud/video/discover/j-cut-and-l-cut — docs — 2026-12-24 — search-snippet
- CR21 https://store.hollyland.com/blogs/creator-hub/make-perfect-transition-audio — blog — 2026-12-24 — search-snippet
- CR22 https://github.com/Vincentwei1021/video-shotcraft/blob/main/references/sound-design.md — repo — 2026-12-24 — api
- CR23 https://metavert.io/loudness-normalization — blog — 2026-12-24 — search-snippet
- CR24 https://www.spokesx.com/tools/video-audio-loudness-lufs-calculator — blog — 2026-12-24 — search-snippet
- CR25 https://rend.ai/blog/make-ai-videos-not-look-like-ai — blog — 2026-12-24 — search-snippet
- CR26 https://www.opus.pro/blog/ai-slop-aesthetic-12-tells — blog — 2026-12-24 — search-snippet
- CR27 https://shotcraft.video/reference/video-defects/ — blog — 2026-12-24 — search-snippet
- CR28 https://aifilmchallenge.com/resources/guides/artifact-field-guide — blog — 2026-12-24 — search-snippet
- Note: the CR19 figures came from a combined search summary; which page holds them is not confirmed.
