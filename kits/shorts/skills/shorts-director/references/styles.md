# Styles: choose on purpose, lock as numbers

Left alone, a model picks the same look every run, and banning that look only moves it to the next default. Outside
input breaks this (HyperFrames' look guidance; research/shorts-quality style + repos-deep lanes). A style is not only a
palette: it needs motion verbs, camera habits, bans and a "not for" list.

## Procedure
1. **Outside input first**, in this order: the channel's bible (`shorts/channel.json`), a reference the human gives
   (video, image, brand), the subject's own world (a battery story takes amber and ice from batteries and snow).
2. **Hero and stage type**: character, object, diagram, map, data, document.
3. **Drawable or needs imagery?** If SVG can draw it, draw it (consistent, sharp, free). Imagery only with a style lock.
4. **Energy and seriousness**: playful ↔ grave sets motion personality (bouncy overshoot ↔ slow pushes, no bounce).
5. **Exclude** presets whose `not_for` matches the topic.
6. **Bake-off**: two styled stills of the hook frame side by side; the human picks.
7. **Lock** with `art.py` (preset + `art/overrides.json`). Per-video overrides are expected: palette accents from the
   subject, a cold/warm pair for a colour script. Don't edit `art/sheet.json` by hand.

## Presets (`styles/*.json`)
| preset | best for | motion personality | assets |
|---|---|---|---|
| night-vector | what-if science, space, biology, scale | bouncy, warm; camera glides | SVG; illustrated scenes that **fill** the frame |
| data-exhibit | numbers, comparisons, rankings | precise, no overshoot; bars/counters on the stressed word | SVG charts on one canvas |
| field-atlas | geography, why-here, routes | documentary flights; routes draw on | SVG maps (Natural Earth, public domain) |
| paper-collage | history, money, culture | stop-motion stepped moves, slight rotations | public-domain archive + cut-outs |
| marker-notebook | mechanisms, physics, processes | hand-made: strokes draw on, handwritten labels | SVG on grid paper |
| cold-reconstruction | true events, investigations, timelines | restrained, slow; timestamps type on | SVG evidence board; licensed photos only |
| toy-world | stories, fables, light what-ifs | squash and stretch, anticipation | SVG diorama, one character |
| terminal | tech, AI, coding | snappy cuts, typing, highlight sweeps | SVG + real code you own |

Each preset names its colour roles (`bg bg2 ink hero accent muted danger` + caption colours), fonts (bundled OFL fonts
from npm), type scale for 1080x1920, shape (stroke, radius, shadow), texture (grain), motion (`ease` and `dur` tokens used
by director.js), camera habits, transitions, bans and asset strategy. "-like" means inspired by a craft (e.g. flat
vector science explainers), never a copy of a channel's characters or art.

## Banned defaults (every preset)
Empty dark void with small floating things · particle fields as filler · purple-to-blue gradients · glow on everything ·
glassmorphism cards · dashboard card grids · centred title + emoji · cream + terracotta + serif as the whole look ·
black + acid-green accent · everything fading up from below · random 3D renders · stock footage that doesn't show the
claim · a different look per scene.

## Channel bible (`shorts/channel.json`, optional)
`{"style": "night-vector", "overrides": {...}, "voice": {"id": "am_michael", "speed": 1.0}, "banned": ["..."],
"signature": "recurring element, e.g. the amber ion", "end_card": "how every Short ends"}`. A channel keeps one style
family so viewers recognise it; vary the world and the story, not the brand.
