# Making a scene in this style in code (research before building)

2026-12-30. Quick mode, inline. Stars and dates are from calls made in this run. Nothing was installed or run.

## Recommendation
Build our own 16:9 scene on the shorts kit's stack (HyperFrames + GSAP + SVG, Kokoro voice). Read other skills for ideas only.

## Closest existing work
| Repo (commit read) | Stars / created / license | Use |
|---|---|---|
| generalizingai/claude-animated-documentary-skill (70419b1) | 45 / 2026-11-25 / MIT | reference: closest (16:9, code rig, parallax sets); Remotion + paid ElevenLabs |
| WinkLore/cartoon-shorts-kit | 262 / 2026-12-12 / MIT | not opened; vertical, three.js; very new for its star count |
| riponcm/CharAI (38bd473) | 57 / 2026-11-25 / Apache-2.0 | not used; README headings and tree only |
| brewed-ops/talking-explainer (3a19bbc) | 94 / 2026-11-02 / unrecognized | not used: license unclear |
| typekpaco2002/claude-cartoon (e3da089) | 4 / 2026-12-08 / MIT | low adoption |
| DanielSWolf/rhubarb-lip-sync | 2981 / 2015 / see repo | only if characters speak on screen |

Install risk: third-party skills would need a static scan first. None is needed for this plan.

## Ideas worth taking (from the documentary skill's SKILL.md)
- One rig function per character; expression, blink, look and pose as parameters.
- Sets as depth layers drawn past the frame edges; every shot has a slow eased camera move.
- Hard cuts on narration words, shots 2-6 s.
- Text sits on objects (signs, papers). Seeded randomness only, so renders are deterministic.
- Check one still per shot before rendering.

## Stack
- Renderer: HyperFrames, Apache-2.0 (npm latest 0.10.82; keep the kit's pin 0.10.68). Remotion 4.0.553 has its own license.
- GSAP: free under its standard "no charge" license, not open source.
- Voice: Kokoro (Apache-2.0, runs on CPU) per web search summary. Expressiveness for storytelling is not tested.
- Lip sync: not needed if only the narrator speaks.

## Work needed in the kit (test project only)
`runtime/director.js`, `director.css` and `gates.py --post` assume 1080x1920; a 16:9 copy is needed.

## Gaps
Exa was rate limited earlier; Reddit blocked; only one sample image was viewed, no output video.
