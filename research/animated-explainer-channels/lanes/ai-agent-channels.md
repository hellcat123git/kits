# Lane: ai-agent-channels        Run: 2026-12-30   Calls used: ~28/30

## Questions
- Q1 named channels with agent-made animation: answered (few have live subscriber counts)
- Q2 tutorial workflows: answered (Matt Loui, Aivxer, Render Goblin read; Niko and Anaam Rasool read in part)
- Q3 public skills/repos: answered
- Q4 Ends Animation paid skill: found, unverified
- Q5 what the best do differently: answered from creators' statements (no video was watched or heard)

## Queries run
- Exa: "I made this YouTube animation with Claude Code"; "my channel is animated entirely by Claude Code"; "YouTube animation Claude Code workflow voice music cost"; "Claude animated history channel" (rate limited); "animated documentary made with Claude Code tutorial channel"; "every video on this channel is made by Claude Code"; "Paper Billions Ends animation made with Claude"; "neuronvisuals RicksClips made with Claude code animation"
- WebSearch: 5 (channels; Ends skill; "this channel" made with Claude Code; Graphite Mind; "I made" animated history; Paper Billions subscribers)
- gh-scout: 2 searches, 3 meta calls, 2 READMEs
- Blocked/missing: yt-dlp not installed; thegraphitemind.com and postiz.com not reachable by WebFetch (exa-fetch worked for the former)

## Channels
Label: PROVEN = the channel's own operator says an agent made it (not independently checked). Several of them sell the kit, so the statement is also an advert.

| channel | label | subs | example / views | who says what |
|---|---|---|---|---|
| [Paper Billions](https://www.youtube.com/@PaperBillionsTV) | PROVEN, operator sells the app (Overnight) | trackers disagree: 9.4K (12 Nov) vs 31.9K (undated) [AG13] | 7.4M views, 14 videos, 7M in last 28 days, as of 10 Dec [AG5]; "Why Bitcoin Just Crashed" (its views UNKNOWN); Nvidia spy video ~1.4M [AG13] | 16:9 drawn films; "every video on it was made in ... Overnight", runs on Claude [AG5][AG6] |
| [The Graphite Mind](https://www.youtube.com/@TheGraphiteMind) | PROVEN, no sale seen | UNKNOWN | "Everything Is Poison" 8:37; views UNKNOWN | own site: every frame drawn by Python that Claude Code wrote [AG2][AG3] |
| [Render Goblin](https://www.youtube.com/watch?v=5nJlx-azMJ4) (tutorial) | PROVEN | UNKNOWN | 42 s cold open; views UNKNOWN | free MIT skill, full cost log [AG4] |
| [Aivxer](https://www.youtube.com/watch?v=j0gLGGolUIY) (tutorial) | PROVEN (self-statement) | UNKNOWN | 2 min "Man Who Sold the Eiffel Tower"; views UNKNOWN | [AG1] |
| [Matt Loui](https://www.youtube.com/watch?v=XHgPVKChP1E) (tutorial, Higgsfield sponsor) | PROVEN | UNKNOWN | 51 s 3D Short; views UNKNOWN | Blender + Higgsfield [AG7] |
| [Anaam Rasool](https://www.youtube.com/watch?v=bUoXHnCDWkU) | PROVEN (self-statement) | UNKNOWN | daily whiteboard Shorts; views UNKNOWN | Claude Code + Make.com upload [AG8] |
| [Mind in Visuals](https://mindinvisuals.com/) | PROVEN, sells kit | UNKNOWN | "Who are you pumping for?" 4.1M on Instagram; ~5M all platforms | stick figures drawn by code [AG9] |
| [@unminutodeporques](https://www.unminutodeporques.com/en/) (Instagram) | PROVEN, sells kit | UNKNOWN | 49M+ views claimed | Claude Code + ElevenLabs [AG10] |
| [mromidev Blender](https://www.youtube.com/watch?v=ZN-Ugd-4HDM) | PROVEN (repo) | UNKNOWN | three films; views UNKNOWN | repo holds the real scripts [AG11] |
| neuronvisuals | CLAIMED by a third party (Postiz search excerpt, page not opened) | 936K followers per that excerpt | UNKNOWN | [AG14] |
| RicksClips | SUSPECTED / UNKNOWN | UNKNOWN | "320M+ views from 35 shorts" per an imitator [AG12] | tutorials copy it; no statement from the channel found |
| [ends](https://www.youtube.com/@endsanimations) | UNKNOWN method | 14.1K, 3 videos [AG15] | 1920 billionaire 5.5M; buffet 288K; fake job 91K | channel says it sells no courses, Claude skills or templates |

## Workflows read

### Paper Billions / Overnight (operator is the seller) [AG5][AG6]
- Claude on your own Pro/Max plan inside a desktop app. Steps: study competitors; pick topic from a proven film ("keep that film's question and order, write every sentence new"); three thumbnails A/B tested; fact sheet before script; check each line against it; voice; scenes; sound; edit; export.
- Voice: ElevenLabs or Fish Audio, own voice, or a free local voice. Characters flat drawn, sets 3D (per [AG4] measurement).
- One film: 358 shots, 1,262 sound effects, 14 music cues, ~18 h topic to 4K master [AG6].
- Price: $67 Standard / $97 Max per month (10 Dec video) on top of the Claude plan.
- Failure modes: only the fact-error risk was in the part read.

### Render Goblin, free Paper Billions style [AG4]
- Prompt to measure five reference videos frame by frame (84,625 frames): flat outlined characters in lit 3D sets, new shot every couple of seconds, cuts land as a line starts, camera rarely still, two-character skit at ~19-29 s, music under everything.
- Facts checked against the SEC order. All pictures three.js; edit in Remotion; voice, music and most SFX ElevenLabs; no video generator.
- Ask for side-by-side stills against the reference and an honest list of what looks worse before full render.
- Went wrong: stiff pose-swap acting, a floating mug, simple sets, British narrator, unwanted slanted font; narrator sped up 12% with ~0.1 s pauses; pitch-shifted lines; clipped first sounds; keyboard invisible. Fixes: keyframed drawings, cut words (106 to 89) with ~0.5 s pauses, no speed-up.
- Cost: 6 h 16 min Claude runs, $128.97 API-equivalent (two cold opens plus skill). Still: "cast moves like puppets", furniture reads as 3D boxes.

### Aivxer [AG1]
- Claude Opus 5.5 then Fable 5.2. ~10 agents on visuals (face, lighting, colour, texture, camera, cut lengths), others on script; wrote a shot-by-shot breakdown before building.
- All code at 30 fps, including night lighting (darken, cut light holes, glow, grade). TTS voice with pronunciation list, checked by speech recognition. Music and SFX synthesised in code, ducked, loudness-set.
- Went wrong: first try had wrong faces, weak snap, flat lighting; first revision mostly just brightened. Fix: blunt comparison with reference, rebuild the style.
- Cost and time: not stated in the part read.

### Matt Loui [AG7]
- Screen-record a viral reference; Claude Code (Opus 5.5, Extra effort); Higgsfield MCP for character sheets, voice, music, SFX; Blender renders; drafts at 480p; independent critic agents; feed notes back into the skill.
- Cost for 51 s: ~$4.57 (41 Higgsfield credits ~$1.11 + ~15% of $100 Max weekly limit ~$3.46). Setup 30-60 min.
- Went wrong: character inconsistency, odd camera moves, framing too tight; critics miss things.

### The Graphite Mind [AG2][AG3]
- Founder picks topic. Opus researches, grades 51 claims A-D with a do-not-say list, locks 92 lines, each with its picture and delivery note. Sonnet writes Python (Pillow, NumPy, ffmpeg) against a shared engine: 33,250 lines, 314 props, 72 animals/plants, 97 character designs.
- Stand-in macOS voice for animatic, then ElevenLabs one take per line; scenes re-timed to real takes. Music and SFX in code. -14 LUFS.
- A fresh Claude session that did not build the video reviews a frame every ~3 s and each line's loudness. Renders on an 8 GB MacBook Air.
- Went wrong: labels too small for phones (below 44 px), wrong drinking-arm pose. Time and cost: not stated.

### Anaam Rasool [AG8] (read in part)
- Screenshots of a style to a Claude skill (whiteboard), Make.com upload, daily schedule, $0 per video beyond subscription. Description says one mistake published a test video three times.

### Bruno, RicksClips-style prompt (X mirror, search excerpt) [AG12]
- Claude script, Kokoro voice with word timestamps, cuts fire on words, three.js world and bean characters, squash and stretch, camera never stops, SFX synthesised, one HTML file with seek(t), Playwright + ffmpeg, 8 key frames before full render. Claimed $2.50.

## Candidates (repos; live gh calls 2026-12-30)
| name | stars | created | pushed | licence | fit 0-3 | note |
|---|---|---|---|---|---|---|
| [doorlessai/stickman-video-director](https://github.com/doorlessai/stickman-video-director) | 15643 | 2026-08-03 | 12-30 | MIT | 1 | stickman; no channel proof checked |
| [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) | 7933 | 2026-12-06 | 12-29 | MIT | 2 | claims 100+ channel styles; not opened |
| [zhuyansen/awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) | 4524 | 2026-09-27 | 12-30 | NOASSERTION | 2 | index of 180 repos (its own description) |
| [mromidev/claude-blender-skills](https://github.com/mromidev/claude-blender-skills) | 487 | 2026-10-25 | 10-25 | MIT | 1 | realistic Blender, not cartoon |
| [sirioberati/YouTube-AI-Motion-Graphics](https://github.com/sirioberati/YouTube-AI-Motion-Graphics) | 329 | 2026-10-27 | 10-27 | MIT | 1 | explainer boards |
| [iart-ai/explainer-video-skills](https://github.com/iart-ai/explainer-video-skills) | 323 | 2026-06-22 | 12-08 | MIT | 1 | |
| [WinkLore/cartoon-shorts-kit](https://github.com/WinkLore/cartoon-shorts-kit) | 262 | 2026-12-12 | 12-13 | MIT | 2 | vertical cartoon |
| [SyedBahjat/claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts) | 79 | 2026-11-09 | 11-09 | MIT | 1 | |
| [generalizingai/claude-animated-documentary-skill](https://github.com/generalizingai/claude-animated-documentary-skill) | 45 | 2026-11-25 | 11-25 | MIT | 2 | 16:9, already noted |
| [rendergoblin-112/animated-money-docs](https://github.com/rendergoblin-112/animated-money-docs) | 3 | 2026-11-24 | 11-27 | MIT | 3 | built by measuring Paper Billions; honest limits; needs ElevenLabs |
| [RohanRatwani/explainer-video-opus-5.5](https://github.com/RohanRatwani/explainer-video-opus-5.5) | 2 | 2026-10-02 | 10-02 | MIT | 1 | low adoption |

## "Ends Animation" skill and similar offers (all UNVERIFIED)
- [Whop listing](https://whop.com/ends-animation/the-claude-ends-animation-skill-could-you-cartoon-story-videos/): $100 (struck-through $200), "100% automated", includes voice, music, SFX, thumbnails [AG16]. It does not claim to be the channel; it says "in the Ends Animation style".
- The ends channel states it sells no Claude skills and warns of impersonators [AG15]. No link between them.
- Render Goblin counted ~30 Paper Billions tutorials in 10 days and 13 copycat channels with 157 videos, almost all under 100 views [AG4] (their count, not checked).

## Findings: what the strong ones do that a plain code-drawn attempt does not
- Measure a reference (cut rate, camera, lighting, beat structure) before building [AG1][AG4].
- A shot per spoken line, cuts on words, camera moving [AG4][AG6][AG12].
- Keyframed acting with held props, snap and overshoot; not pose swaps [AG1][AG4].
- Lighting and grade layer; outlined characters over depth/3D sets [AG1][AG4].
- A large reusable asset library and one rig [AG3].
- Audio: per-line takes, re-time picture to voice, never speed up the narrator, real pauses, music under everything, many placed SFX, loudness per line [AG3][AG4][AG6]. ElevenLabs is the voice in Graphite, Render Goblin and unminutodeporques.
- Separate critic/reviewer session, plus a human giving blunt notes over several rounds [AG3][AG7][AG4].
- Script: fact sheet first, borrow a proven question order, do-not-say list [AG3][AG5].

## Counter-evidence / problems found
- Most "PROVEN" sources sell a kit, app, course or affiliate tool; view claims are theirs.
- Copying a style does not copy the views [AG4].
- Even a careful imitation still looks like rigged puppets [AG4].

## Gaps and suggested depth checks
- No video watched or heard; YouTube subscribers/views mostly unobtainable (channel pages came back empty; no yt-dlp).
- How `ends` is made: UNKNOWN.
- Pinned comments and creator replies not checked.
- Not read: rest of Niko's transcript (voice and sound steps), Render Goblin SKILL.md, doorlessai repos.
