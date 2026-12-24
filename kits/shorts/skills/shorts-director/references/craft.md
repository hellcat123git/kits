# Craft rules (camera, depth, seams, composition, captions, sound)

Practitioner defaults gathered in research/youtube-pipeline (craft) and research/shorts-quality; numbers are starting
values, not research results. All of these are built into director.js helpers.

## Camera
- Every move eases in and out and **ends on its subject** (`S.lookAt`). Moves that drift nowhere read as screensavers.
- Slow push on stills (Ken Burns done right): 10-25 % over 6-8 s; `S.drift` is 3 % per hold.
- Camera moves 0.8-1.8 s (`ART.motion.dur.camera`); accents land on the stressed word.
- **No idle wobble.** Shake only as a one-shot impact (`S.kick`) on a hit word.
- Zoom-through: accelerate in (power3.in), swap scenes on the last frames, land inside slightly zoomed and settle out.
- Declare camera moves in time order; relative helpers build on the previous move.

## Depth (the fix for flat images)
- Four layers: far 0.35, mid 0.7, stage 1, near 1.4. The speed difference **is** the parallax.
- Far layer: softer and desaturated (atmospheric perspective; `.layer.far`). Near layer: out of focus, partly framing.
- Text that must stay readable sits in `#hud`, not in a moving layer.
- Depth-map parallax (one image → 2.5D): small offsets only, and fill behind cut-outs so edges don't tear.

## Seams between beats
- The exit decides the entry: same axis, same direction, matched speed; cut mid-motion.
- Hard cuts are fine inside the same world. Between worlds use the primary continuity device (`story.md`).

## Composition in 9:16 (1080x1920)
- Shorts safe box: x 48-888, y 288-1248. The right edge past 888 and the bottom are covered by YouTube's buttons and text.
- Hero mid-frame (y 500-1050); big numbers or titles at the top (y 300-560); captions in the band y 1060-1240.
- One focal element per frame. Draw information (meters, arrows, comparisons) rather than writing it.
- Minimum text 28 px tall (HyperFrames floor: 2.6 % of the short side); labels 38-52 px; titles 90-130 px.

## Captions
- Word-synced, 2-3 words per group for high energy (break on punctuation or a pause ≥ 150 ms); active word in the hero
  colour; heavy stroke or shadow for contrast. `S.captions` marks the box as a HyperFrames captions track.
- Captions never cover the hero's key moment: move the hero, not the captions.

## Sound
- SFX on the frames where motion lands (`sfx` cues at the stressed word); whoosh on camera travel, pop on appear, thud on
  impacts, riser into a reveal. Keep them 6-14 dB under the voice.
- Music under the voice, ducked (sidechain), faded at the end. Only tracks you have the rights to.
- Loudness: -14 LUFS integrated, true peak ≤ -1 dBFS (community consensus for YouTube; not an official spec).

## Why AI video reads as slop, and the fixes
| symptom | fix |
|---|---|
| unrelated image per sentence | one world, changing state (`story.md`) |
| nothing moves / Ken Burns on everything | camera moves with targets; layered parallax; state changes on stressed words |
| no depth | four depth layers; far soft, near out of focus |
| jumpy slideshow cuts | seams with matched motion; one continuity device |
| uncanny AI clips | avoid generated video; if used, ≤ 1.5-3 s, one action, no hands, no faces |
| robotic pacing | per-beat voice with pauses after reveals; accents on stressed words |
| same template every video | three storylines per brief; vary world and archetype, keep only the brand |

## Lessons from the worked example (critic round 1, cold-battery)
- A state meter (bar, needle) must reach its new value **on the stressed word**, not drift there over the beat.
- Hero among a crowd: hero ≥ 1.6x the crowd's size, crowd at ≤ 60% opacity, so tile focus is unambiguous.
- Interiors need structure the hero interacts with (slabs it leaves and docks into), or they read as a particle void.
- HUD text ≥ 46 px at 1080 wide; a gauge or meter ≥ 40% of frame width.
- Frame the hero above the caption band (centre y ≈ 640), and end on the exact framing of frame 0.
