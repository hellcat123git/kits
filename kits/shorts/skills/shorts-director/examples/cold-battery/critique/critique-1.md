# Critique 1: cold-battery (px values are in the 1080x1920 frame)

| # | answer | t | beat | element | problem | fix |
|---|--------|---|------|---------|---------|-----|
| 1 | no | 0.0 | 1 | phone screen | Only a small battery icon. No "40%", no frost, no tension. | Show "40%" at 220px above the icon from frame 0 (same lockup as 40.7s) and scale the phone to 1.25x. |
| 2 | yes | - | all | captions, 40% | Question (cold phone dies, charge still there) and answer (slow ions, sag, shutdown) come through, mostly via captions. | - |
| 3 | no | 1.1 | 1 | #40% | "forty" is spoken and no number is on screen; the storyboard's count-down is absent. | Count 47→40 on the screen, landing on 40 at 1.11s. |
| 3 | no | 12.0 | 5 | ions, liquid | "swim ... one side to the other" looks like dots hovering. No direction, no 'liquid' label. | Stream ions left wall to right wall with short trails; hero crosses fully by 14.9s; add a 46px "liquid" label. |
| 3 | no | 16.3 | 6 | supply bar | On "fast" the bar is empty and the ions look no faster than before. It fills only by 19.2s. | Fill the bar to 100% by 16.3s and stretch each ion's trail to about 3x its diameter. |
| 3 | no | 29.1 | 9 | voltage needle | On "sags" the needle still points to the high side; it drops during beat 10. | Start the drop at 28.6s and have it at about 30% of the arc by 29.1s; reach red on "empty". |
| 4 | no | 10.0-19.2 | 4-6 | hero ion vs other dots | The hero is small (~90px) among ~25 similar amber dots, plus two blurred blobs. | Scale the hero to 160px, set other ions to 60% opacity, delete the blurred blobs. |
| 5 | yes | 10.0-38.6 | 4-11 | hero ion | Same amber Li+ disc with highlight throughout. | - |
| 6 | yes | all | all | phone → battery interior | Reads as one world, entered and left through the phone. | - |
| 7 | no | 38.7-39.2 | 11→12 | whole frame | Cut goes to a flat navy screen with only a caption; nothing is carried across. | Reverse the zoom: scale the interior down into the battery rect on the phone, with phone and snow visible from 38.68s. |
| 8 | no | 19.5-33 | 5-10 | camera, ions | Beats 5-10 are near-identical stills; the planned follow and pushes barely register. | Make moves visible: follow hero in b5 (x +300px), push 1.4x on hero on "syrup", pan/push 1.6x to the gauge on "sags". |
| 9 | yes | 16-33 | 6-10 | bars, gauge | Supply vs demand and voltage are drawn. | - |
| 10 | no | 0-42 | 1,2,12 | phone, snow | Bottom ~35% is blank snow while the phone is small and half buried behind captions. | Move the phone group down 200px and scale 1.3x; keep captions below it, around y=1400. |
| 10 | no | 16-33 | 6-10 | meter labels, gauge | "power the battery can give / camera needs" and "voltage" are unreadable at phone width; meters are crammed top left. | Labels at 46px, bars 700px wide x 40px, gauge 2x and centred at y=520. |
| 11 | no | 9-39 | 4-11 | electrode walls, ions | Purple electrode blocks are not an art-sheet role; hero amber is used on every ion, diluting the hero. | Recolour walls with `muted`/`bg2`; recolour non-hero ions with `warm` (cold: `cold`). |
| 12 | yes | - | all | frost, ions, phone | The treatment comes from this subject. | - |
| 13 | no | 9-38 | 4-11 | interior | Flat fields with small floating dots and blurred filler come close to the banned "particle field / void with small floating things". | Draw real electrodes (layered anode and cathode slabs that ions leave and dock into), double ion size, remove blobs. |
| 14 | no | 19.5-33 | 7-10 | stage | Stakes rise in the voice, but the picture stays the same; only small HUD items change. | On "burst", jam ions into a pile at the far wall and shake; on "sags", zoom the gauge to fill half the width. |
| 15 | yes | 40.7 | 12 | phone, 40% | Returns to the phone in the snow with 40%. It will land harder once frame 0 also shows 40%. | - |

Other defects seen:
- 25.4s, b8: caption sits on the hero ion. Move the hero up to about y=850.
- 38.6s, b11: hero ion is cut off by the right edge. Clamp it to x ≤ 900.
- 24-27s, b8: a stray white frost stroke pokes in at top right. Complete the frost on all edges or remove it.
- 23-26s, b8: nothing says "camera". Add a camera shutter icon beside the demand bar.

TOP FIX: Put a large "40%" on the phone from frame 0 with the phone at 1.3x and lower in the frame. It fixes the hook, beat 1 and the empty snow, and makes the ending callback exact.

FOR THE HUMAN:
- 6 (yes): phone-to-battery works as one stage; check that the interior reads as "inside a battery", as the walls are unlabelled.
- 11 (no): purple walls and all-amber ions depart from the palette roles; decide whether that is acceptable.
- 14 (no): beats 7-10 look like one held shot with a changing HUD; decide how much spectacle the shutdown deserves.

SCORE: 6/15

---
## Applied (round 1)
- TOP FIX: the 40% was missing at frame 0 because of a runtime bug (a first-appearance hide keyed on the whole selector
  list). Fixed in director.js. The phone is now framed at 1.2x, centred at y≈640 above the caption band, and the ending
  uses the same framing (exact callback).
## Not yet applied (next rounds / for the human)
- Beats 5-10 interior reads as "dots on a field": bigger hero, dimmer crowd, ions dock into slab electrodes, follow-cam in b5.
- Beat 6 the supply bar fills late; beat 9 the needle drops late: move both to the stressed word.
- HUD labels too small at phone width (46 px+), gauge 2x.
- Ending seam 11→12 starts from a flat navy frame: start the pull-out with phone + snow already visible.
