# Storyboard schema (`storyboard.json`)

The storyboard is the film on paper: an A/V table where every row is a beat of narration plus exactly what the viewer
sees change. `scripts/storyboard_lint.py` enforces the rules below; thresholds are starting values from
research/shorts-quality (watch + story lanes) and get tuned on real uploads.

## `video`
| field | meaning |
|---|---|
| `question` | the one sentence the Short answers. Write it first. |
| `payoff` | the answer or new meaning. Write it **before** the hook: the hook promises this. |
| `hook` | `type` (claim, whatif, paradox, you, midaction, puzzle), `frame0` (what is on screen at 0.0 s, before a word), `line` (≤ 12 words) |
| `archetype` | one of the forms in `story.md` (whatif-ladder, twist, mechanism, why-here, template-tour, one-object) |
| `stage` | `id` of the element that is the home world, `desc`, `states` (the list of states the world goes through) |
| `hero` | `id` of the thing the eye follows, `fixed_color` (an art-sheet role; the hero's colour never changes) |
| `continuity` | `primary` device (stage, canvas, template) and `transitions` (≤ 2 kinds besides cut) |
| `open_loops` | questions opened early and paid later: `{opened_beat, paid_beat}` |
| `color_script` | palette per section: `{beats: [from, to], bg, mood}`; the hero colour stays fixed across sections |
| `ending` | `type` (callback, button, replay, loop, sequel) and `echoes_beat` |
| `style`, `voice` | preset name; Kokoro voice id and speed |
| `duration_target_s`, `wps` | length and words per second (2.8 default; recompute after voicing) |

## `beats[]`
| field | meaning |
|---|---|
| `n`, `role` | 1..N in order; hook, setup, context, turn, mechanism, rung, twist, payoff, button |
| `vo` | the spoken words (sentences ≤ 20 words) |
| `stress` | the word the visual accent lands on (must appear in `vo`) |
| `pause_after_s` | silence after the line (0.15-0.4 s; longer after a reveal) |
| `on_screen` | what a muted viewer sees |
| `change`, `change_desc` | add, move, state, camera, cut, reveal, count, draw: the visible change and its description |
| `state_before`, `state_after` | stage states; `state_before` must equal the previous beat's `state_after` |
| `camera` | `verb` (hold, push, pull, pan, travel, zoom_through, follow, reveal, tilt, kick) and `target` element id |
| `persists` | ids carried over from the previous beat (stage and/or hero on ≥ 80 % of beats) |
| `transition_in` | none, cut, match, morph, travel, zoom_through, whip, wipe |
| `text_overlay` | ≤ 4 words of fixed text, or null (captions are separate) |
| `sfx` | `[{name, at: stress|start|end|word:<w>|<seconds>, offset, db}]` |
| `internal_motion` | required if the beat lasts > 5 s: what keeps moving inside it |

## Lint (errors fail; warnings need a reason)
- Words within ±10 % of `duration_target_s × wps` (error beyond ±25 %); Shorts ≤ 180 s.
- Sentences ≤ 20 words (error > 24). Narration clichés warn ("let's dive in", "you won't believe", …).
- Every beat: valid `change`, non-empty `on_screen`, stress word in `vo`, camera verb + target (unless hold).
- States chain; stage or hero persists on ≥ 80 % of beats; ≤ 2 transition kinds besides cut.
- Beat 1 is the hook and `hook.frame0` is set; a payoff beat exists (warn if before 60 % of runtime or > 6 s of tail after it).
- `ending.echoes_beat` names a beat; every open loop is paid by a later beat.
- Same camera move 4 beats running warns; no spoken pivot in ≥ 6 beats warns (list, not story).
- Beats > 5 s need `internal_motion`. SFX names must exist in `audio/sfx`.

A complete example: `examples/cold-battery/storyboard.json` in the kit.
