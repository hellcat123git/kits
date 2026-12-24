# Critique 4: cold-battery

Note: no overview sheet was present; judged from beats, seams and safe sheets. Px values are estimates at 1080x1920.

| # | answer | t | beat | element | problem | fix |
|---|--------|---|------|---------|---------|-----|
| 1 | no | 0.0-0.3 (first tile is 0.27) | 1 | phone, frost, battery readout | Reads as "phone on a snowy night, battery 43%". The frost is too faint to pose a threat or question. | From frame 0, draw bright frost over the lower third of the phone and make the battery icon blink. Show 40% from the start instead of counting down from 43%. |
| 2 | yes | - | - | - | Q: why does a phone die in the cold at 40%? A: cold slows the ions, voltage sags, the phone shuts off, warming restores it. Matches the storyboard. | - |
| 3 | no | 37.6 (35.3-38.6) | 11 | inside-battery scene | "Warm it up in your pocket" has no pocket, hand or phone; only an orange glow at the bottom edge. | At 35.3, pull out to the phone sliding into a coat pocket (about 1 s), then dive back in so the ions speed up on "speed". |
| 3 | no | 33.1 | 10 | shutdown lights-out | On "shuts" the scene is only slightly dimmer. It is fully dark at 35.1, two seconds later. | Drop the darkness to full within 0.2 s of 33.06 and snap a small dead-phone icon over the gauge. |
| 3 | no | 2.1-2.5 | 2 | frost on phone | "Then the cold hits": 1.99 and 2.1 look the same as beat 1, with no visible cold arriving. | On "cold", sweep frost in from the screen edges and tint the screen icy blue, completing before "dies". |
| 4 | no | 22.7-26.3 | 8 | COLD label, two meters, hero ion | Text, two panels and the ion compete, and the demand panel slides over the hero ion (22.7). | Hide "COLD" at 22.75, keep the two bars together, and move the hero ion at least 200 px below the lower panel. |
| 5 | yes | - | - | - | Hero ion keeps its shape, colour, highlight and "Li+". | - |
| 6 | yes | 6.6 | 3 | phone vs snow hill | One phone and one battery world. Minor: the phone's base is behind the snow in beats 1-2 and in front of it in beats 3-4. | Keep the same layer order (hill in front of the phone base) in every phone beat. |
| 7 | yes | - | - | - | Ion, gauge or battery is carried across seams. Weakest is 38.7: liquid cuts to x-ray and the hero ion disappears. | Keep the hero ion on screen at 38.7 and shrink it into one of the battery dots. |
| 8 | yes | - | - | - | State or camera changes run through the beats (zoom, follow, warm to cold, meters, gauge, relight). | - |
| 9 | yes | - | - | - | Meters, gauge, speed streaks and percentage carry the information. | - |
| 10 | no | 0.3-7.6, 40.7-42.4 | 1-3, 12 | snow foreground, phone | The bottom ~40% is blank snow, the phone sits high and its top is above the safe box. | Lower the hill crest from about y=1080 to y=1350, move the phone down 180 px, and let the caption overlap the lower phone body. |
| 11 | no | 22.7-26.3 | 8 | camera emoji in meter label | A system emoji clashes with the flat vector style. | Replace it with an inline SVG camera in the accent colour. |
| 12 | yes | - | - | - | Snow, frost, battery cross-section and ions are specific to this topic. | - |
| 13 | yes | - | - | - | None of the banned looks. | - |
| 14 | yes | - | - | - | Warm, cold, burst, sag, shutdown raises the stakes. | - |
| 15 | yes | 40.7 | 12 | phone at 40% | Returns to the opening image, relit. | - |

Smaller things:
- 12.0-19.2, beats 5-6: the two battery walls are never identified. Label them "one side" and "other side" on "side".
- 29.1, beat 9: the needle is not near red and has no reference. Add a faint ghost needle at its old high position.
- 38.8, beat 12: a white snow dot sits inside the battery outline. Clip snow out of the battery.

TOP FIX: Make frame 0 show the threat: 40% already on screen, heavy frost creeping up the phone, battery icon blinking.

FOR THE HUMAN:
- 6: Yes, it reads as one stage (phone, then inside its battery); only the snow layering flips.
- 11: Palette and type hold; the emoji is off-style, and captions use dark pills where the sheet specifies a 10px stroke.
- 14: Escalates through the shutdown; the recovery in beats 11-12 is short and calm, so check that it feels like relief.

SCORE: 10/15

---
## Applied (round 4, human asked to fix everything)
- Fixed: frost arrives on "cold"; COLD label leaves in beat 8 and the hero is centred below the panels; ghost needle at the
  old reading; full dark within 0.15 s of "shuts"; no snow inside the x-ray battery at the seam.
- Kit fixes from this round: sheet.py now lists every sheet in index.json (this critic never saw the overview);
  `critique/decisions.md` lets the human lock choices so fresh critics judge execution, not re-open them.
- Locked instead of changed (see decisions.md): countdown 43→40, boxed captions, no pocket cut-away, phone above the
  caption band. "Camera emoji" was a misread: it is an inline SVG in the accent colour.
- Stopped here: scores went 6 → 11 → 10 with critics contradicting earlier rounds; the remaining calls are taste.
