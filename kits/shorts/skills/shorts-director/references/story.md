# Story: making 30-90 s feel like one film

Evidence: 14 high-view Shorts watched through storyboard frames + captions, plus scriptwriting and learning research
(research/shorts-quality lanes watch, story, papers). Retention evidence for specific hooks or loops is weak; treat
these as craft defaults, not proven growth levers.

## Measured on good Shorts
- Narration 2.7-3.1 words/s; mean sentence 10-19 words.
- Something visibly changes about every 1-3 s (≈1 s in 3D story narration, 1.5-3 s in designed explainers).
- The new picture arrives with the sentence that names it (±1 s). Learning research: temporal contiguity d ≈ 1.2-1.3.
- Frame 0 shows the question or action. Endings: callback to the hook image, a wry button line, a sequel question, or a replay.
- Palette shifts by section or time period; the hero's colour never changes.
- Escalation is spoken: "But…", "Even worse…", "Craziest of all…".

## Archetypes (pick one per Short)
| archetype | world | beat template |
|---|---|---|
| **whatif-ladder** | one hero in one place | hook "What if X?" → rung 1 small consequence → rung 2 bigger → rung 3 absurd/extreme → payoff (the real answer) → button |
| **twist** | one scene seen twice | normal scene → clue → flashback palette → reveal recolours the first image → button |
| **mechanism** | one machine/body/device | visible symptom → "but" → zoom inside → how it works (warm/normal) → what breaks it → consequence → fix → back outside (callback) |
| **why-here** | one map/terrain | "Why is X here?" → layer 1 (terrain) → layer 2 (water/route) → layer 3 (people/trade) → the answer appears where the layers meet |
| **template-tour** | the same layout per item | hook with the ranking/claim → item card ×N (same layout, new state) → the surprising last item → button |
| **one-object** | one object, almost no cuts | puzzle on frame 0 → the object turns, opens, scales → the trick → loop to frame 0 |

## Hooks
claim ("Your phone says 40 %."), what-if, visual paradox (something impossible on frame 0), "you" (the viewer's own
situation), mid-action (start in the middle of the event), puzzle. The hook line is ≤ 12 words and frame 0 already shows it.

## Continuity devices (pick one primary)
| device | use when | how in code |
|---|---|---|
| home stage | most explainers | one stage element that never leaves; states change on it |
| zoom-through | going inside something | `S.zoomThrough("#obj", at, {hide, show, reset})`; land inside on a shape that echoes the object |
| continuous camera | a journey or a scale | one long `S.move` path across a big world; no cuts |
| match cut | comparing two things | same shape, position and size across the cut |
| morph | A becomes B | tween the SVG path or the shape properties between states |
| recurring hero | stories | the hero is in every beat, same colour and shape |
| colour script | mood and time | `color_script` sections; tween the stage colours on the section's first beat |
| grow-one-diagram | mechanisms, data | never drop a finished diagram: draw it piece by piece on the stressed words |
| sound bridge | a cut between places | SFX or the line starts 0.2-0.4 s before the picture changes |
| callback ending | most Shorts | the last beat re-uses beat 1's image, now changed or resolved |
| loop | one-object, replays | last frame matches frame 0 in position and colour |
| template | rankings | the same layout per item, so the change is the information |

## Writing rules
- Write question and payoff first, then the hook, then the beats. Read it aloud at 2.8 words/s.
- One idea per beat. If the beat has no visible change, merge it or give it one.
- Concrete over abstract: "40 %" beats "some charge". Name the thing on screen when it appears.
- Sentences ≤ 20 words. No "In today's video", "Let's dive in", "You won't believe".
- Don't promise what the video doesn't deliver: the payoff must answer the hook.
