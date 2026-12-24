# Lane: watch        Run: 2026-12-24   Calls used: ~14/20 (storyboard runs batched)
## Questions
- Q3 Shot grammar of real top Shorts — answered from storyboards (limits below)
- Q2 Whole-video devices (through-line, transitions, ending) — answered for the sample
- Slop contrast — partly: contrast videos have very low views and are mostly template slideshows, not modern AI-generator output

## Method and limits
- `tools/storyboard.sh`: ~1 frame/s (Cleo/Zack-trick/RealLifeLore-Singapore 101x180 px tiles, others 50x90); English auto-captions where available. No audio: music/SFX not observed.
- "Changes/10 s" = consecutive tiles whose mean pixel difference (top 68%, caption area excluded) exceeds 30 (strict) to 15 (loose), of 255. It is a rough proxy for cuts + big camera moves: cannot see cuts faster than 1/s; loose figure counts some motion.
- "Morph", "match cut", "continuous camera" are inferences from 1 s samples. Text sizes/positions are eye estimates (about ±5% of frame height).
- Sample is small and not random; views are not evidence that any one device caused success. 7 of 15 good videos have >=1M views; 8 have 115k-405k (several uploaded within 2 months) or 19k (Vox, 3 days old).

## Queries run
- yt-dlp channel /shorts: kurzgesagt, TEDEd, zackdfilms, Fireship, RealLifeLore, 3blue1brown, CleoAbram, Vox -> useful (no views in flat list)
- yt-dlp ytsearch: map/data/AI-animation/story shorts -> mostly long tutorials, little used
- yt-dlp ytsearch: AI cat story / mind blowing facts / what if ai generated -> useful for contrast

## Per-video records
Format: views, length, changes/10 s (strict-loose) -> avg hold | hook | camera/build | layout | palette | transitions | through-line | captions | ending | sync.

### Animated science
- WT1 Kurzgesagt "Spin the Earth twice as fast" — 405k, 82 s, 3.2-5.4 -> 2-3 s. Hook: poster frame (globe centred, huge "EARTH / TWO TIMES FASTER" above and below), held ~5 s while the line "What happens if we spin the Earth twice as fast?" is said; globe itself animates. Camera: pans/push-ins, elements added in place (labels, thermometer filling, sun setting over isometric house). Layout: subject centred; title pill near top; caption ~60-70% height. Palette: navy space = "home"; each consequence gets its own saturated set (green mountains, orange desert, purple bedroom, yellow jungle, cyan sea). Transitions: cuts; returns to the globe between consequences. Through-line: the globe + the same red bird character (splat, bed, hill, jungle, roof). Caption: small white phrase, secondary. Ending: bird on roof in a multi-second tableau; no visible CTA card. Sync: each sentence = one new set or one new element.
- WT2 Kurzgesagt "Secret World Beneath Your Feet" (sponsored-looking product topic) — 300k, 76 s, 3.4-7.1 -> 1.5-3 s. Hook: title over soil cross-section, giant shape dropping in. Camera: dive below ground (surface line stays, roots revealed), zoom into a nodule to bacterium close-up. Palette by idea: purple-maroon underground, orange micro world, pink chemical fertiliser, green/yellow data, lilac rewards. Through-line: green bacterium character + soil cross-section; same root-hug close-up returns at the end (bookend of the micro world). Diagrams build one item at a time (crop icons appear one by one; bars grow). Ending: bacterium hugging root (~3 s), no CTA card seen.
- WT3 Kurzgesagt "Could You Have Two Hearts?" — 1.42M, 74 s, 2.7-3.9 -> 2.5-4 s. Hook: front-facing kid with TWO hearts visible + title "COULD YOU HAVE TWO HEARTS?" on flat yellow. Holds longest of the fast formats but every hold has internal animation (gauge needle, hearts beating, vessel count). Palette alternates yellow (diagram) / deep purple (inside body) / cyan (athlete). Through-line: the two face-bearing hearts as characters + the same human. Video-game framing ("Lv 50 Boss", "1UP") as running motif. Ending: kid at a game/hospital table with "1UP".
- WT4 TED-Ed "3 ways to choose a sunscreen" (landscape animation letterboxed in 9:16) — 167k, 59 s, 1.2-2.5 -> 4-8 s. Hook: beach scene, sunbather, no big title. Camera: mostly locked, slow push-ins; change happens inside the frame (skin turning red, photon particles, clock-like counts). Black bars top/bottom, small caption below picture. Through-line: the same beach man in every section. Ending returns to the opening beach. Counter-example: a repurposed 16:9 cut wastes ~70% of the frame; do not copy the layout.

### Data / maps
- WT5 RealLifeLore "Why Morocco & Algeria Hate Each Other" (clip from long video) — 329k, 56 s, 2.3-5.7 -> 2-4 s. Hook: map already on frame 1 with disputed region coloured. Build: flags/badges pop onto the map one per named country; arrows draw; camera slides east along the SAME map instead of cutting; 2 archive-footage inserts (army, parade). Captions one word at a time, ~72% height. Watermark top-left; dark vignette top and bottom keeps a square-ish working area. Ending: "watch the full video" card.
- WT6 RealLifeLore "Singapore OP geography" — 115k, 57 s, 2.6-5.8. Hook: satellite map + huge tilted "SINGAPORE" over red target. Build: dashed trade routes draw, then dozens of flight arcs accumulate from one dot over ~10 s. Camera: continuous zoom/pan on the satellite map; B/W archive photos for history beats; real footage (plane, airport) for the payoff. One-word captions. Through-line: the red dot "Singapore". Ending: long-video promo card.
- WT7 Cleo Abram "Lightning strikes here 300 days a year" — 378k, 68 s, 3.8-7.8 -> 1.3-2.5 s. Hook: presenter face for ~1 s ("If you were dropped right here") then 3D terrain with pin. Returns repeatedly to ONE 3D terrain model and layers on it: heat glow, wind streams, clouds, then cross-section, then charged particles; a battery icon fills to show charge; then a bar chart. Presenter cut-ins ~3 times. Captions small, ~75%. CTA: "SUBSCRIBE" chip overlaid mid-video and at end, not a separate card.
- WT8 Cleo Abram "How old are you on each planet?" — 1.53M, 84 s, 3.7-5.6 -> 2-3 s. Hook: presenter + planet stack with "?" marks ("How old would you be on each planet?"). Grammar: identical template per planet (planet centred on an orbit line, big age number above, fact label), camera travels planet to planet on the same starfield/orbit line (reads as one continuous camera), background tint changes per planet (amber -> navy -> blue). Huge numbers (30, 125, 48, 16, 2, 1) carry the information. Presenter reacts between planets. Ending reuses the hook's planet stack, now filled with ages (question -> answer bookend), then presenter + subscribe.

### Tech / puzzle / comedy
- WT9 Fireship "Big O explained with a deck of cards" — 1.58M, 59 s, 7.5-8.5 -> ~1.2 s. Hook: footage + big text "IF YOU WANNA GET A JOB AS A PROGRAMMER". Physical metaphor (cards) for every concept; one recurring chart (complexity graph with arrow moving to the current class) + colour-coded label (yellow O(n), red O(n^2)); meme reaction inserts. Big condensed text in top third. No end card seen; ends on the last concept (O(log n)).
- WT10 Fireship "Day in the life of a proompt engineer" — 1.53M, 56 s, 5.8-7.4 -> ~1.5 s. Mockumentary list: title stack hook, then a numbered label template "PROOMPT 1..6" in the same lower-third box; big stat overlays ($369k, x22). Collage/green-screen; consistency comes from the label system and one font, not from one art style.
- WT11 3Blue1Brown "16 ants on a circle" — 386k, 46 s, 0.2-0.9. One object (circle with dots) on dark grey for the whole video; rules shown by animating it; camera zooms into a collision twice and pulls back; live t= counter; answer withheld (puzzle of the month, drives comments — inference). Shows that low cut rate works when the single object is always changing.

### Faceless 3D narration
- WT12 Zack D. Films "How the fake bounce trick works" — 4.85M, 26 s, 7.3-9.6 -> ~1.1 s. Hook: starts mid-action (kid with console over sister's head), no title card. One room, one blue wall, one kid in a magenta shirt, one object. Alternates wide repeat of the trick with macro insert of the hand; explanation phase adds drawn arrows, translucent motion trails, slow motion. Caption 2-4 words, ~75-78% height, small. Ends on the trick performed again from a spectator viewpoint (loop-friendly).
- WT13 Zack D. Films "He accidentally got into his dad's taxi" — 2.87M, 53 s, 8.3-9.8 -> ~1.1 s. Hook: man getting into yellow taxi mid-action. Structure: present (dark car interior, warm/grey) -> ID-badge close-up as clue -> flashback in a brighter daylight palette -> present -> aerial map with markers ("lived a few streets apart") as the payoff. Palette = time period. Same two faces + yellow taxi throughout. Ends back with the taxi.
- WT14 Zack D. Films "The student with the answers" (fable) — 6.77M, 51 s, 7.6-10 -> ~1 s. One classroom, teal walls, same girl/teacher, the paper is the motif (test sheet passes hand to hand). Overlays as visual verbs: warning triangle, red prohibition sign, floating A / F grades, cloud-framed imagined scene. Ends with graduation-cap/F payoff.
- WT15 Vox "Why does soy milk cost more" (presenter + b-roll) — 19k at 3 days, 132 s, 2.6-3.6 (2 s tiles, so under-counted). Yellow title box on hook over soybean macro; alternates talking head / b-roll; keyword highlighted in yellow in the captions; yellow brand end card. Useful for brand-colour discipline, not for faceless kits.

### Contrast (weak / slop)
- WT16 WildPulse "3 animal facts" — 121 views, 53 s. 3 static stock clips for 3 facts (~18 s each), 58% of tiles near-identical, landscape clips pillar/letterboxed into tiny area on black, generic "Nature is full of unbelievable secrets" opener, comment+subscribe outro.
- WT17 "10 amazing mind blowing facts" (oneNOnly) — 1.5k, 60 s, square. One unrelated stock photo per fact, watermark from editor app, no relation between items.
- WT18 "Did you know" (Amazing Book Of Mystery) — 148 views, 63 s, 16:9. Number card -> clip-art on white -> next number; flashing subscribe buttons over content; facts unrelated (some dubious).
- WT19 "Cats Breakup Story" (AI images) — 3 views, 34 s, 4:3. AI anime stills: characters drift (cat-eared girl/man, tails appear and vanish), no captions/narration text, long near-identical frames, UI-like gibberish panels, subscribe sticker over image.
- WT20 "what if ai create own things" (AI images) — 33k, 40 s, 16:9. 5 unrelated AI images (4 cars then a toy dinosaur) each held ~8 s with a faint zoom at most; 75% of tiles near-static; no voice captions, no idea.

## Derived shot grammar (sample-based; defaults for the kit, not laws)
1. Change rate, by mode (strict-loose per 10 s): 3D story narration 7-10; Fireship-style 6-8.5; presenter/data 4-8; Kurzgesagt 3-7; one-object puzzle <1; slop either ~1 (stills) or random swaps. Default: a visible change every 1-1.5 s (story) or 2-3 s (designed explainer). [WT1-WT14]
2. "Change" need not be a cut: add an element, move the camera, change state. Holds up to 4-5 s are fine only if something inside animates. No tile-identical stretch >2 s. [WT3, WT11 vs WT16, WT20]
3. One idea per sentence, one visual event per clause; the noun spoken is on screen in that second. [WT1, WT5, WT12, WT14]
4. Frame 0 already shows the subject and the question: (a) poster with title + hero object, (b) mid-action, or (c) face + object with "?". No fade-in, logo or generic intro. [WT1, WT3, WT8, WT12, WT13]
5. One through-line object/character in >=80% of shots, plus 1 base "stage" the video returns to (globe, map, terrain, room, circle). [WT1, WT6, WT7, WT11-14]
6. Transitions: mostly hard cuts inside one world, or camera travel on one canvas (map pan, planet to planet, zoom into detail). No decorative wipes/crossfade slideshows observed in the good set (1 s sampling). [WT5-WT8]
7. Palette: fixed house style; background hue changes per section/idea/time, hero colour stays constant (red bird, magenta shirt, yellow taxi). [WT1, WT2, WT12, WT13]
8. Layout 9:16: hero centred, occupying roughly 40-70% of width in the middle band (~30-65% height); labels/big numbers top 10-30%; captions ~60-78% height; bottom ~20% and right edge left empty of key content. Full bleed; never letterbox 16:9. [all; WT4, WT16]
9. Text: two tiers. Display (title, numbers) cap height ~5-8% of height (~100-150 px at 1920), 1-4 words. Captions ~2.5-3.5% (~50-70 px), 1 word (maps) or 2-5 words. Titles are part of the art, not the caption track. (eye estimates) [WT1, WT6, WT8, WT9, WT12]
10. Information is drawn, not captioned: numbers huge, arrows, trails, meters, bars, counters that move. [WT7, WT8, WT11, WT12, WT14]
11. Ending: payoff reuses an earlier image (filled-in hook graphic, repeat of the trick, return to taxi/beach/root). CTA is absent or a small overlay chip; full end cards appear mostly on clip-from-long and brand videos. [WT2, WT4, WT8, WT12, WT13]

## Slop vs good
| axis | weak/slop (WT16-20) | good (WT1-14) |
|---|---|---|
| unit of design | one image per sentence/fact | one world, many states of it |
| continuity | unrelated assets, drifting characters | same hero + stage + palette |
| hold | 6-18 s stills | 1-4 s, or longer with internal animation |
| motion | none or uniform faint zoom | build-ons, camera with a target, state change |
| frame use | letterboxed 16:9/4:3 in 9:16 | composed for 9:16, full bleed |
| hook | generic sentence / number card | the question or action visible at frame 0 |
| text | subtitle dump or none; editor watermark, subscribe stickers | display tier + small captions, consistent font/box |
| idea | list of trivia with no question | one question, escalating answers, payoff |
| ending | "like and subscribe" card | answer/callback |

## Archetypes (timelines; T = total)
A. What-if ladder (Kurzgesagt), 70-85 s: 0-5 poster title + hero object | 5-20 immediate violent consequence (mascot) | 20-60 3-4 consequences, each its own colour set, return to hero object between | 60-70 biggest twist | last 6 s tableau with mascot in the changed world. Change every 2-3 s. [WT1, WT3]
B. Twist story (Zack), 45-55 s: 0-3 mid-action + odd detail | 3-18 clue close-up, dialogue | 18-40 flashback in second palette | 40-48 reveal on a diagram/aerial view | 48-53 return to opening object, new meaning. ~1 shot/s, 2-4 word captions. [WT13, WT14]
C. How-the-trick-works, 20-30 s: 0-7 show the effect twice | 7-18 macro inserts + arrows, slow motion, 3 steps | 18-23 viewer's-eye replay | 23-26 effect again (loop). One room, one object. [WT12]
D. Why-here map, 55-70 s: 0-3 map with target and name | 3-20 routes/borders draw | 20-40 one history or mechanism beat (archive or cross-section) | 40-60 accumulation (arcs, charge meter) | 60-65 comparison number/callback. Same map stays home. [WT5-WT7]
E. Same-template tour (planets, Big O), 60-85 s: 0-5 question + all items as "?" | then 5-10 s per item in identical layout, one giant value, camera travels between, escalate weirdness | last 8 s the hook graphic filled in. [WT8, WT9]
F. One-object puzzle, 40-60 s: 0-4 hero object | 4-25 rules demonstrated on it | 25-35 zoom into the key event | 35-45 run it with live counter | ask, don't answer. [WT11]

## Implications for the kit (inference)
- Storyboard schema needs, per video: stage, hero, palette-per-section, hook type, payoff callback; per shot: spoken clause, visual event, camera verb and target, what persists from previous shot.
- Automated gates that match this evidence: max near-static run 2 s; change rate within the chosen mode's band; hero present in >=80% of shots (Claude vision on contact sheet); full-bleed check; frame-0 check. The 1 fps contact sheet + tile-difference script used here already works as a cheap self-critique input.

## Counter-evidence / problems found
- Cut rate is not a quality measure: WT11 works with almost none; WT18 changes often and is bad.
- Low-view contrast videos also differ in channel size, age and language, so views do not isolate craft. No high-view AI slop was captured (the big-view search hits were tutorials).
- Big channels' Shorts include weak practice too (letterboxed TED-Ed WT4; promo end cards WT5/6).

## Gaps and suggested depth checks
- Audio (music, SFX, voice pacing) not observed. Cuts faster than 1 s invisible.
- No tech/AI explainer in a clean motion-graphics style beyond Fireship/3b1b; no data-chart-race Short; no second non-English sample.
- Exact text sizes and safe area need one full-res frame (not available here).

## Sources
- WT1 https://www.youtube.com/shorts/hCkyIuXEGGk — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT2 https://www.youtube.com/shorts/Lz9FwIaCNIE — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT3 https://www.youtube.com/shorts/_ak28Nr7JAU — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT4 https://www.youtube.com/shorts/uDaFgNcTVSE — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT5 https://www.youtube.com/shorts/dF_f92aW2TI — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT6 https://www.youtube.com/shorts/d702dwHwPa0 — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT7 https://www.youtube.com/shorts/vVvPtfCukBE — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT8 https://www.youtube.com/shorts/d2jE022Zg6M — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT9 https://www.youtube.com/shorts/WbF2bLbAUik — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT10 https://www.youtube.com/shorts/H1sXIUbpRCU — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT11 https://www.youtube.com/shorts/FRxrnyYaNuc — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT12 https://www.youtube.com/shorts/f4maj812xzQ — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT13 https://www.youtube.com/shorts/bxVmMexAjII — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT14 https://www.youtube.com/shorts/8H_kI3jisUc — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT15 https://www.youtube.com/watch?v=rUc_e0wXJPA — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT16 https://www.youtube.com/watch?v=9c6m1UE2cU8 — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT17 https://www.youtube.com/watch?v=iSNl1_7DEP0 — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT18 https://www.youtube.com/watch?v=WIZ09MAelRI — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT19 https://www.youtube.com/watch?v=3Loy50pfWTk — video — 2026-12-24 — storyboard+metadata (yt-dlp)
- WT20 https://www.youtube.com/watch?v=edZwhZTfWBk — video — 2026-12-24 — storyboard+metadata (yt-dlp)
