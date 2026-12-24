# Lane: story        Run: 2026-12-24   Calls used: ~14/14 (3 caption/storyboard batches, 8 searches kept + 2 context, 1 failed fetch)
## Questions
- Q1 Script structure, pace, hooks, loops — answered for pace/sentences (measured); hook types and loop value = practice + inference
- Q2 Writing for visuals — answered (Mayer, A/V script, observed coupling)
- Q3 Continuity devices — answered as a menu; "when to use" is design judgment, not tested
- Q4 Rhythm vs voice/music — weak: two studies on cut-to-beat, none for Shorts
- Q5 Retention evidence — weak: one official YouTube quote; rest vendor/anecdote

## Queries run
- storyboard.sh + auto-caption .vtt parsing (WT captions; 3 Zack Shorts re-run: no captions, googlevideo/google blocked) -> useful
- WebSearch: "YouTube Shorts retention viewed vs swiped away Creator Insider loops" -> no Creator Insider source
- WebSearch: "Mayer temporal contiguity signaling effect size" -> useful
- WebSearch: "Kurzgesagt script storyboard process visuals" -> process order only
- WebSearch: "Guo 2014 video engagement speaking rate" -> useful, not Shorts
- WebSearch: "color script animation Pixar emotional arc" / "match cut types sound bridge editing" / "two-column AV script format explainer" -> definitions
- WebSearch: "audiovisual synchrony cuts beat research viewers" -> thin but real
- WebSearch: "Todd Sherman Shorts hook length advice" / "short video first seconds retention study" -> one official quote, vendor data
- WebFetch techcrunch.com -> blocked by session network settings (not retried, no other fetches)

## Findings
### Measured from auto-captions (word onsets; n=9 narrated Shorts; punctuation is YouTube's automatic guess) [SY1]
| video | words / speech span | words/s | mean / max words per sentence |
|---|---|---|---|
| Kurzgesagt spin (WT1) | 218 / 2.5-80.8 s | 2.8 | 14.5 / 26 |
| Kurzgesagt soil (WT2) | 199 / 2.2-75 | 2.7 | 15 / 30 |
| Kurzgesagt two hearts (WT3) | 212 / 3.0-72.7 | 3.0 | 19 / 32 |
| Cleo planets (WT8) | 222 / 2.6-83.4 | 2.75 | 10.6 / 21 |
| Cleo lightning (WT7) | 196 / 2.0-67.8 | 3.0 | 16 / 34 |
| 3b1b ants (WT11) | 127 / 1.9-42.8 | 3.1 | 13 / 23 |
| RealLifeLore x2 (WT5, WT6) | 135, 146 | 2.7, 2.8 | 22-29 (long-form clips) |
| Fireship Big O (WT9) | 225 / 1.7-58.6 | 4.0 | n/a (unpunctuated) |
- Default narration 2.7-3.0 words/s (160-180 wpm); Fireship-style comedy ~4. Budgets at 2.8: 30 s ≈ 80 words, 45 s ≈ 125, 60 s ≈ 165, 85 s ≈ 235. [SY1]
- Long onset gaps are mostly ~0.8-1.8 s and often fall after a number or punchline (Cleo planets: 1.7 s after "125", 1.6 s after "225"; Kurzgesagt: ~1 s between consequences). Cleo lightning has a 4.4 s caption gap at 56.7 s over lightning footage with "1.8+ MILLION" on screen (silence vs uncaptioned audio UNVERIFIED). [SY1]
- (Caption first-word time is probably late: auto captions can drop opening words; do not read 2-3 s as "silent start". UNVERIFIED) [SY1]
- Coupling check, Kurzgesagt spin: "Earth twice as fast?" 2.5 s over the title poster; "speed up the planet's rotation" 4.5 s cuts to mountain landscape; "turn into splats" 13.8 s the bird mascot is hit/flung; "twice as many sunsets" 78.5 s sunset tableau. The new picture arrives with the sentence that names it (±1 s). [SY2]

### Hooks, open loops, endings (from the sample; a taxonomy, not tested)
| hook type | frame 0 + first line | example |
|---|---|---|
| what-if question | poster: hero + title | WT1 "What happens if we spin the Earth twice as fast?" |
| claim + superlative | subject/place marked | WT7 "lightning capital of the world ... 140 to 300 days a year" |
| paradox / contrast | two states side by side | WT8 "on one you'd be ancient, on another a baby" |
| you-scenario challenge | viewer put in it | WT9 "you need to know Big O, imagine you have a shuffled deck" |
| in-medias-res | action already running | WT12/13 |
| puzzle | object + rules | WT11 "16 tiny ants are placed on a circle" |
- Escalation is explicit in words: "things still get bad" -> "biggest disruption" -> "Even worse" -> "the worst place to be"; planets: "But craziest of all, on Neptune". Each rung starts with But / Even worse / But the worst. These are the re-hooks. [SY1]
- Endings seen: (a) callback that re-answers the hook ("So really, you're always a baby somewhere", WT8; "extra heart ... extra life", WT3); (b) wry button ("at least we get to enjoy twice as many sunsets", WT1); (c) sequel open loop + CTA ("But why does the US have so many more tornadoes...? To see why, subscribe", WT7; WT8 similar); (d) effect replayed (WT12, visual loop-friendly). None could be confirmed as a seamless audio loop from storyboards. [SY1, SY2]
- Loop endings: guides link >100% average percentage viewed to rewatching [SY3]; no evidence found that seamless loops raise distribution. Make them optional, never at the cost of the payoff.

### Writing for visuals
- Temporal contiguity (narration and matching animation at the same time) is one of the strongest multimedia results: Mayer median d≈1.22 (9/9 tests, 2014) or 1.31 (8/8). Signaling (highlight what to look at) is smaller: d≈0.41 (24/28) or 0.70 in a later table. Lab transfer tests on lessons, not Shorts retention. [SY4]
- A/V (two-column) script: audio (VO, SFX, music) in one column, what is on screen for that exact audio in the other, optionally timing and delivery notes (pause, slow). This is the artifact to enforce. [SY5]
- Kurzgesagt order: research -> script -> sketching (find the visual metaphor per scene) -> illustration -> animation; they call script the bottleneck. [SY6]
- Kit rules (inference from SY1-SY6): one idea per beat (1 sentence or clause, ~1.5-5 s, 5-14 words); every beat names a visible change that would be understood muted; the noun is on screen when spoken (±0.3 s as a target, tighter than the ±1 s observable); abstract line with no picture = rewrite the line, not add stock; sentences ≤ 20 words (sample means run to 19, so this is deliberately stricter); numbers rounded and drawn, not only said.

### Continuity devices
- Match cut = two shots joined by shared shape/composition (graphic), action (match on action) or sound (sound bridge; J-cut audio leads, L-cut audio trails). [SY7]
- Color script = small colour thumbnails mapping the whole emotional arc before storyboards; Pixar practice. For the kit: one swatch row per section, approved with the storyboard. [SY8]

| device | use when | how in code | misuse |
|---|---|---|---|
| Persistent stage, changing states (default) | mechanism, what-if, one place | one root scene, state per beat | stage is mere background wallpaper |
| Camera travel on one canvas | items have spatial relation (map, orbit, timeline) | world coords + camera keyframes | travel between unrelated items |
| Zoom-through (into object = next scene) | change of scale: whole -> inside | target object scales to frame, child scene inside it | more than 1-2 times; no scale logic |
| Graphic match cut | two things are alike / comparison / time jump | same bbox+shape at cut frame | shapes only roughly aligned |
| Morph | X literally becomes Y | path/shape interpolation | decorative morph between unrelated things |
| Match on action / throw | hero motion carries into next shot | exit velocity = entry velocity | direction flips |
| Recurring hero/mascot | abstract topic needs a viewpoint | one component, pose props | redesigned per scene (slop) |
| Motif object/HUD counter | accumulation, stakes | persistent layer: meter, day counter, dot | never changes value |
| Same-template tour | N parallel items | one layout component, data per item; escalate | no escalation = listicle |
| Color script | every video | palette token per section; hero colour fixed | random hue per scene |
| Sound bridge (J/L) | any hard cut between sections | start next SFX/VO 0.2-0.4 s early (starting value) | every cut |
| Bookend / loop | ending | last frame = hook layout filled in, or = frame 0 | loop that truncates payoff |
Pick 1 primary (stage, canvas, or template) + at most 2 transition kinds; hard cut is the default.

### Rhythm
- Cuts aligned to musical accents were rated more pleasurable than slightly shifted ones (Neuroscience Letters 2022, snippet only); on/off-beat music videos differ in attention (Projections 2021); perceived synchrony is tolerant and one 2026 poster found having audio mattered more than exact alignment. Effects subtle, none about narrated Shorts. [SY9]
- Kit rule (inference): voice is the clock. Visual accents land on the stressed noun/number from word timestamps (lead 0-3 frames); music beat only snaps section changes when it is within ~0.15 s of the word; after a payoff number or punchline, pause 0.5-1.5 s and hold the frame while something small keeps moving (watch.md: no tile-identical stretch >2 s). [SY1, SY9]

### Retention evidence, graded
- Official (strongest, but a quote not data): Todd Sherman, YouTube Shorts lead: "I really do think you have one second to hook someone, especially on Shorts" (YouTube blog). [SY10]
- Official definition: "viewed vs swiped away" = share who watched rather than swiped; YouTube publishes no good/bad threshold. [SY3]
- Vendor/anecdote (weak): first ~3 s decide; speech in first 3 s helped retention (Emplifi, Facebook Reels, not Shorts); Shorts hooks median 11 words (Overseeros, method unchecked). [SY11]
- Academic, off-domain: faster speech went with longer engagement in MOOCs (Guo et al. 2014; 6.9M sessions; thresholds in secondary summaries differ) and shorter videos engaged more. [SY12]

## Deliverable 1: script+storyboard schema (kit-enforced; proposal)
```yaml
video:
  duration_s: 60
  wps: 2.8                 # voice-dependent; recompute from TTS timestamps
  archetype: A|B|C|D|E|F
  question: "one sentence the video answers"
  payoff: "the answer / new meaning"        # written BEFORE the hook
  hook: {type: whatif|claim|paradox|you|midaction|puzzle, frame0: "...", line: "≤12 words"}
  open_loops: [{opened_beat: 1, paid_beat: 12}]
  stage: {id: globe, states: [..]}
  hero: {id: red_bird, fixed_colour: "#.."}
  continuity: {primary: stage|canvas|template, transitions: [cut, zoom_through]}
  color_script: [{section: hook, bg: "..", accent: "..", mood: ".."}]
  ending: {type: callback|button|replay|loop|sequel, echoes_beat: 1}
beats:
  - n: 1
    role: hook|setup|rung|mechanism|twist|payoff|button
    vo: "spoken words"          # words, t_start, t_end filled from TTS
    stress: "word that triggers the accent"
    pause_after_s: 0.0
    on_screen: "what is visible, muted-readable"
    change: add|move|state|camera|cut     # required
    change_desc: "bird flung onto peak"
    state_before: "..."         # must equal previous state_after
    state_after: "..."
    camera: {verb: hold|push|pull|pan|travel|zoom_through, target: "id"}
    persists: [stage, hero]     # what carries over from previous beat
    transition_in: none|cut|match|morph|travel|zoom_through
    text_overlay: "≤4 words or null"
    sfx: null
```
Lint gates (pre-render, pure code): total words within ±10% of duration×wps; sentence ≤20 words; every beat has change + on_screen; beat ≤5 s unless internal animation listed; stage or hero in persists on ≥80% of beats; state_before == previous state_after; every open loop paid; payoff beat non-empty and starting in the last 25% of runtime, with only button/CTA (≤4 s) after it; ending.echoes_beat set; transition kinds ≤2 + cut; frame0 has subject and question. Thresholds are proposals; an LLM judge should not score "flow" alone (see papers.md PP5).

## Deliverable 2: continuity menu — table above.

## Deliverable 3: beat templates (archetypes from watch.md; times scale with duration)
| arch. | beats (time: role — VO pattern — visual) | ~words | primary device / ending |
|---|---|---|---|
| A what-if ladder 75 s | 0-4 hook "What happens if X?" poster; 4-14 immediate effect, mascot hit; 14-25 "Do it gently and still..." rung 1; 25-37 rung 2 (personal); 37-60 rung 3 mechanism then consequence; 60-72 "But the worst..." twist; 72-75 wry button tableau | 205 | stage (+zoom-through) / button or callback |
| B twist story 50 s | 0-3 mid-action + odd detail; 3-18 clue close-up; 18-20 transition into flashback (palette 2); 20-40 history; 40-47 reveal on diagram; 47-50 opening object re-seen | 135 | recurring object + palette = time / callback |
| C how-it-works 25 s | 0-4 show effect; 4-7 again "watch the hand"; 7-18 three macro steps with arrows, slow-mo; 18-22 viewer's view; 22-25 effect again, last words lead into first | 65 | one room / loop |
| D why-here map 60 s | 0-4 "[superlative] place" map+target; 4-18 name it with numbers, routes draw; 18-40 "And it happens because..." mechanism, layers/cross-section; 40-52 accumulation meter; 52-56 big number + 1 s hold; 56-60 callback or next-question | 165 | canvas + meter / callback or sequel |
| E template tour 75 s | 0-6 paradox hook, all items with "?"; 6-12 rule that explains; 12-62 items at 6-10 s, same layout, escalating, "But...", pause after each number; 62-72 "craziest of all"; 72-75 filled hook graphic + one-line callback | 205 | template + travel / bookend |
| F one-object puzzle 45 s | 0-4 object; 4-25 rules demonstrated one per sentence; 25-35 zoom to key event; 35-42 "Here's the question" ; 42-45 run it, counter live, no answer | 125 | stage / open question |

## Counter-evidence / problems found
- Sentence length in good channels is longer than "punchy" advice: means 10-19, max 30+. Short sentences are not required; one visual event per clause is what matters.
- Hooks need not be questions; several open on a claim or scenario.
- Sequel open loop + "subscribe" (Cleo) ends without a seamless loop, against common loop advice.
- Mayer effects come from learning tests; do not present them as retention evidence.
- Sample is from strong channels with human voice; TTS may need slower rate and explicit pause tags.

## Gaps and suggested depth checks
- No audio analysis: stress timing, music beats, SFX, true loop seamlessness unmeasured (would need audio; video hosts blocked).
- No captions for Zack D. Films (WT12-14), so 3D-narration pace is unverified.
- YouTube Help/Creator Insider and techcrunch.com not fetchable (techcrunch.com would need allowing in session network settings).
- Sources SY3-SY12 are search-result summaries, not read in full.

## Sources
- SY1 auto-captions of youtube.com/shorts/{hCkyIuXEGGk,Lz9FwIaCNIE,_ak28Nr7JAU,d2jE022Zg6M,vVvPtfCukBE,FRxrnyYaNuc,dF_f92aW2TI,d702dwHwPa0,WbF2bLbAUik} — video — 2026-12-24 — yt-dlp vtt
- SY2 https://www.youtube.com/shorts/hCkyIuXEGGk (+vVvPtfCukBE sheet 3) — video — 2026-12-24 — storyboard
- SY3 https://support.google.com/youtube/answer/12220281 ; https://www.creatoressentials.com/glossary/viewed-vs-swiped-away/ — docs/blog — 2026-12-24 — search-snippet
- SY4 https://www.cambridge.org/core/books/abs/multimedia-learning/temporal-contiguity-principle/2236655CB3759154DF148595FF2EC1FC — docs — 2026-12-24 — search-snippet
- SY5 https://www.studiobinder.com/templates/av-scripts/two-column-script-template/ — blog — 2026-12-24 — search-snippet
- SY6 https://kurzgesagt.org/youtube/ — docs — 2026-12-24 — search-snippet
- SY7 https://www.studiobinder.com/blog/match-cuts/ — blog — 2026-12-24 — search-snippet
- SY8 https://www.ted.com/ideas/how-color-helps-a-movie-tell-its-story/ — blog — 2026-12-24 — search-snippet
- SY9 https://escholarship.org/content/qt1rq255xj/qt1rq255xj.pdf ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6711538/ — docs — 2026-12-24 — search-snippet
- SY10 https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/ — blog (official) — 2026-12-24 — search-snippet
- SY11 https://emplifi.io/?p=23678 ; https://www.overseeros.com/blog/youtube-shorts-hooks-study — blog — 2026-12-24 — search-snippet
- SY12 https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf — docs — 2026-12-24 — search-snippet
