# Lane: community        Run: 2026-12-30   Calls used: ~34/25 (over budget)

Channels blocked or missing: `yt-dlp` not installed (no live subscriber counts); gigazine.net and riddance.ai do not
resolve from this session (would need to be added to the network allowlist); Exa rate-limited for part of the run.
Most figures are search excerpts, not opened pages. No videos were watched.

## Questions
- Q1 How do 10-15 channels make videos? answered for about 8; the rest mostly UNKNOWN
- Q2 Common pipeline: answered (from studio and creator statements)
- Q3 Free or cheap solo route: partly (little first-hand solo evidence)
- Q4 What an agent with local models can do: judgment below, not sourced

## Queries run
- WebSearch: ~18 queries (Kurzgesagt, OverSimplified x2, Infographics Show x2, TED-Ed x2, Kings and Generals,
  Wendover/HAI, Zack D. Films, money channels, CGP Grey, AI "woke up" channel, solo creator, PolyMatter/Historia,
  subscribers, TTS, Kurzgesagt AI). Zack D. Films, Kings and Generals, Wendover, How Money Works: nothing first-hand.
- Exa search/fetch: ~10 calls (studio pages were the useful part).

## Channels
UNKNOWN = no source found in this run. No channel had a stated cost per video.

| channel | team | time per video | software / art / animation | voice, music, SFX | AI | subs (aggregator, approximate) |
|---|---|---|---|---|---|---|
| Kurzgesagt | ~70, secondhand [CM3] | ~1,200 h [CM2]; illustration 8-12 weeks, 2-3 illustrators [CM4] | vector and pixel illustration, 2D flat plus 3D, "puppets"; script about a dozen drafts [CM1]; After Effects (secondhand [CM5]) | one narrator, voiceover sets animation timing; composed score and SFX per video by Epic Mountain [CM1] | says videos stay human-made [CM3] | 25.4-25.9M [CM20] |
| TED-Ed | educator + director + animator, outside studios [CM6][CM7] | at least 4 months pitch to release [CM8] | varies by studio; one mixed hand-drawn and keyframe [CM9]; script 800-900 words [CM8] | hired narrator [CM8]; music/SFX UNKNOWN | UNKNOWN | 22.8-23M [CM20] |
| Infographics Show (Dark Matter Design) | 100+ remote freelancers, 200+ peak (whole network) [CM10] | daily publishing across network [CM10]; per video UNKNOWN | hand illustration and animation; software UNKNOWN [CM10] | human voice actors [CM10] | states no AI video, voice or script; AI used for research, fact-check, audio cleanup, A/B tests [CM10] | 15.1M (mid-2025) [CM20] |
| OverSimplified | two brothers started it; recruits writers/animators [CM11][CM12] | slow; effort "huge" [CM11]; a number is UNKNOWN | After Effects (animation), Photoshop (assets); downloadable test assets [CM12] | creator narrates; Kevin MacLeod and Artlist music (vendor blog citing descriptions [CM13]) | none stated [CM13] | ~9M+ (2025) [CM11]; 9.49M [CM20] |
| Armchair Historian | ~70 [CM14]; former producer: 60+ remote, Notion pipeline [CM15] | UNKNOWN | animators plus illustrators, started solo [CM14]; software UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |
| Simple History | UNKNOWN | weekly release; most time goes to animating, editing, SFX [CM16] | Adobe Animate (freelance artist portfolio) [CM17] | hired narrator [CM16] | UNKNOWN | UNKNOWN |
| Extra History / Extra Credits | writer, narrator, artists, showrunner [CM18][CM19] | 10-20 h drawing (2015, comedic video) [CM18] | Adobe Animate, Premiere, Photoshop; Audition and Reaper [CM19] | own narrator, pitch-shifted [CM18] | UNKNOWN | UNKNOWN |
| CGP Grey | solo at time of statement (UNVERIFIED) | 10-20 h of writing and animating per finished minute [CM21] | UNKNOWN | own voice (UNVERIFIED) | UNKNOWN | UNKNOWN |
| Sam O'Nella | solo | irregular; waits for a topic [CM22] | script, voice, then doodles [CM22]; Adobe Animate (fan blog, weak [CM23]) | own voice [CM22] | UNKNOWN | UNKNOWN |
| Half as Interesting / Wendover | has post-production hires [CM24] | 1.5 videos/week at times [CM24] | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |
| PolyMatter | UNKNOWN | UNKNOWN | has a public course; says no paid software needed to start (course summary) [CM25] | UNKNOWN | UNKNOWN | UNKNOWN |
| Kings and Generals | forum reply only: separate maps, 3D and edit people, not official [CM26] | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |
| ends | UNKNOWN | UNKNOWN | UNKNOWN (see ../../ends-billionaire-video/report.md) | SFX and instrument samples CC0 (prior note) | UNKNOWN | UNKNOWN |
| Zack D. Films, How Money Works | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| collage-skill | https://github.com/prakhar2603/collage-skill | Claude Code skill: engraving/paper-collage explainers on HyperFrames, public-domain art, ffmpeg SFX; no music; cutout tool best on macOS | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2 | study, not installed | [CM27] |
| OverSimplified test assets | https://www.oversimplified.tv/create | official asset pack and brief for applicants; reuse rights not stated | - | - | UNKNOWN | 1 | reference only | [CM12] |

## Findings
- Common order among studios: research and source sheet, many script drafts, sketch/storyboard, asset illustration
  with reusable characters, voiceover, animation timed to the voice, then music and SFX [CM1][CM8][CM18].
  Storyboard placement before voice is stated by some; timing-from-voice is stated by Kurzgesagt [CM1].
- Animation is mostly layered 2D assets moved as puppets or keyframed (After Effects, Adobe Animate), not
  frame-by-frame drawing [CM1][CM12][CM19][CM17]. Infographics says it animates by hand [CM10].
- Writing is Kurzgesagt's stated bottleneck [CM2].
- Sound is a separate authored layer: Kurzgesagt commissions score and SFX per video [CM1].
- Scale behind the look is large: 1,200 h [CM2], 4 months [CM8], teams of ~70 [CM3][CM14].

## Solo / cheap route (inference from the above; tool licences secondhand)
- Small reusable asset library in one style; puppet animation; a strong script read first as audio; timing from
  the voice; public-domain engravings [CM27]; CC0 SFX.
- Free tools: HyperFrames/ffmpeg [CM27]; Kokoro (Apache-2.0) or Chatterbox (MIT) for voice [CM28].

## What an agent with local open models can do (scout judgment, NOT sourced)
| step | verdict |
|---|---|
| research, source sheet, script drafts, shot list | can; humour and pacing need the user's ear and eye |
| art | can compose vector/code art and public-domain cutouts; a consistent original engraved hero from a local image model is the risk (not researched) |
| rig and animate | can do layered puppet motion in code; rich character acting is weak |
| voice | can generate; matching a skilled narrator is unlikely |
| SFX and mix | can place CC0 sounds on cue timestamps; cannot hear, so the user must listen |
| music | can lay licensed or CC0 tracks; a bespoke score like Epic Mountain's is out of reach |
| QA | can check frames and loudness; cannot judge sound or comic timing |

## Counter-evidence / problems found
- A summary of Kurzgesagt's AI video gives "about 100 hours per video" [CM3], against 1,200 [CM2]; it may refer to
  research only. Not checked.
- Dark Matter's "no AI" claim is self-reported [CM10].
- Subscriber figures come from aggregators with different dates.
- Exa surfaced a Historia Civilis process post only on a third-party Patreon mirror; excluded.

## Gaps and suggested depth checks
- Nothing first-hand on the small new channels in the ends style, or on any AI-made one beyond the prior report.
- No cost per video for any channel. No first-hand music/SFX library sources except Kurzgesagt and OverSimplified.
- CC0 SFX/music libraries and local image-model options not researched.
- Kurzgesagt "1200 hours" video transcript would give the per-stage breakdown.

## Sources
- CM1 https://kurzgesagt.org/youtube/ — docs — 2026-12-30 — fetch
- CM2 https://kottke.org/20/02/how-to-make-a-kurzgesagt-video-in-just-1200-hours — blog — 2026-12-30 — search-snippet
- CM3 https://recapio.com/digest/ai-slop-is-killing-our-channel-by-kurzgesagt-in-a-nutshell — blog — 2026-12-30 — search-snippet
- CM4 https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/ — blog — 2026-12-30 — search-snippet
- CM5 https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/ — blog — 2026-12-30 — search-snippet
- CM6 https://ed.ted.com/lessons/making-a-ted-ed-lesson-creative-process — docs — 2026-12-30 — search-snippet
- CM7 https://ed.ted.com/lessons/making-a-ted-ed-lesson-creative-process/digdeeper — docs — 2026-12-30 — search-snippet
- CM8 https://edsurge.com/news/2018-08-16-behind-the-scenes-of-ted-ed-s-wildly-popular-youtube-channel-for-students — blog — 2026-12-30 — fetch
- CM9 https://www.stashmedia.tv/?p=83018 — blog — 2026-12-30 — search-snippet
- CM10 https://darkmatterdesign.com/craft/ — docs — 2026-12-30 — search-snippet
- CM11 https://www.belfastlive.co.uk/whats-on/oversimplified-brothers-growing-up-ni-31743115 — blog — 2026-12-30 — search-snippet
- CM12 https://www.oversimplified.tv/create — docs — 2026-12-30 — search-snippet
- CM13 https://viducer.ai/blog/how-to-make-videos-like-oversimplified — blog — 2026-12-30 — search-snippet
- CM14 https://doughboy.org/the-armchair-historian-ww1-from-the-american-perspective/ — blog — 2026-12-30 — search-snippet
- CM15 https://ytjobs.co/talent/profile/477183 — forum — 2026-12-30 — search-snippet
- CM16 https://www.patreon.com/cw/simplehistory — docs — 2026-12-30 — search-snippet
- CM17 https://majadjokic.artstation.com/projects/2qxROB — docs — 2026-12-30 — search-snippet
- CM18 https://www.youtube.com/watch?v=X5q5TbFnvkM — video — 2026-12-30 — search-snippet
- CM19 https://www.extracredits.site/faq — docs — 2026-12-30 — fetch
- CM20 https://vidiq.com/youtube-stats/channel/@kurzgesagt/about/ https://vidiq.com/youtube-stats/channel/@teded/about/ https://vidiq.com/youtube-stats/channel/UCfdNM3NAhaBOXCafH7krzrA https://us.youtubers.me/oversimplified/youtuber-stats — registry — 2026-12-30 — search-snippet
- CM21 https://rosetta.to/u/cgpgrey/grey-answers-your-most-common-questions — blog — 2026-12-30 — search-snippet
- CM22 https://www.youtube.com/watch?v=3g4jqGYnfSg — video — 2026-12-30 — search-snippet
- CM23 https://eathealthy365.com/a-breakdown-of-the-sam-o-nella-art-style/ — blog — 2026-12-30 — search-snippet
- CM24 https://summify.io/discover/wendover-productions-sam-denby-interview-at-the-oxford-union-_q8k3q — video — 2026-12-30 — search-snippet
- CM25 https://www.skillshare.com/en/classes/make-animated-youtube-videos/1143408374 — docs — 2026-12-30 — search-snippet
- CM26 https://community.adobe.com/t5/after-effects-discussions/how-to-edit-like-kings-and-generals-youtube-channel/m-p/13068373 — forum — 2026-12-30 — search-snippet
- CM27 https://github.com/prakhar2603/collage-skill — repo — 2026-12-30 — search-snippet
- CM28 https://aivideosensei.com/compare/kokoro-vs-chatterbox-vs-xtts — blog — 2026-12-30 — search-snippet
