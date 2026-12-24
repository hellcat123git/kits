# Lane: community        Run: 2026-12-24   Calls used: 27/16 (over budget; 5 page fetches on 3 URLs)
## Questions
- Q1 After July 2025 update — answered (official statement + press; format "survival" is anecdotal)
- Q2 Earnings — partly (one 274-channel vendor dataset; no per-niche table extracted beyond Education/Gaming/Entertainment)
- Q3 Niches/growth — partly (small first-hand samples; no controlled evidence)
- Q4 LLM + Remotion/Manim workflows — answered (3 write-ups)
- Q5 Slop markers — partly (see also lanes/craft.md)
- Q6 AI voice / disclosure — partly (academic, not YouTube retention)
## Queries run
- hn: "YouTube AI slop"; "faceless YouTube channel"; "manim Claude video"; "Remotion Claude video"; "AI voice YouTube"; "manim LLM"; "made with Claude animation video"; "YouTube demonetized AI channel"; "YouTube revenue RPM channel"  → mostly weak except slop threads
- hn-top-comments: 45504156, 45426596
- exa: inauthentic content demonetized; CEO letter AI slop; Shorts RPM earnings (x2); automated channel Claude Remotion; AI voiceover retention study; AI channels demonetized 2026; AI vs human narration; small explainer channel growth; viewers AI video survey; Manim Claude lessons
## Findings (each with a source)
### Policy aftermath
- YouTube (July 2025): not a new policy; "repetitious" clarified to include mass-produced. AI channels stay eligible. Examples of ineligible: narrated stories with only superficial differences; slideshows with the same narration. Commentary/clips/reaction still monetize with significant original commentary or value. [CM1]
- Mohan letter (Jan 2026): YouTube is "actively building on" spam/clickbait systems to "reduce the spread of low quality AI content" and repetitive content; says AI is a tool, over 1M channels used its AI creation tools daily in December. [CM2, CM4]
- Jan 2026: at least 16-18 channels on Kapwing's AI-slop list deleted or emptied; YouTube confirmed 11 removed for spam/deception/scam violations, 1 suspended from YPP. Slop remains prevalent. [CM3, CM4]
- Hollywood Reporter (June 2026): faceless operators report lower earnings and demonetization; some now hire on-camera hosts; a creator saw AI-looking fiction channels gain subscribers but then get few views. One operator says narrow educational sub-niches (e.g. WWII) work. All anecdotal; the claim that the algorithm now rewards faces is one operator's opinion, UNVERIFIED. Morris's $250k/month loss was a copyright dispute, not the AI policy. [CM5]
- Format "survived vs died" is therefore inference: died/at risk = templated story narration, same-narration slideshows, mass slop [CM1, CM3]; eligible = original commentary/explainers with visible value [CM1].
### Earnings
- AIR Media-Tech, 274 channels, YouTube Analytics API (vendor, MCN): Shorts RPM mostly $0.07-0.20 per 1,000 views; Shorts RPM is 3-14% of long-form in most niches; 11,000-34,000 Shorts views equal 1,000 long-form views. [CM6]
- Same source: Shorts RPM by country US $0.328, UK $0.166, Canada $0.165; Education long-form RPM $14.97-18.23; a Gaming example $1.79 long / $0.17 Shorts; Entertainment channels' long-form RPM $4.58 in months without Shorts vs $1.84 with (correlation only). Low-CPM audiences (Nigeria, Pakistan, Philippines) get $0.20-1.50 CPM. [CM6]
- YPP thresholds double on 2027-02-01 for new applicants (8,000 watch h or 20M Shorts views) — from services lane [SD3].
- Automated channel, Claude Code + Remotion + VOICEVOX + Pexels/Wikimedia: 500+ Shorts on 2 channels (agriculture ~276, finance ~256), YouTube revenue 0 yen. [CM7]
- Claude Code x Remotion (Japan): 7 of first 8 videos got near-zero impressions; after 2 weeks 14,000 views, 200 watch hours, 100 subs; not monetized. Self-reported, article also promotes the method. [CM8]
- Survivor examples (pre-crackdown, not faceless-AI): software engineer 3,012 subs, 154k views, 75 uploads, monetized in 5 months [CM9]; codeSTACKr 1,000 subs in 3 months, 4,000 h in 5, $197 then $545 then $830/month (2019-20) [CM10]. Not representative.
### Practitioner lessons
- [CM7] Automated: topic pick (deduped against a log), asset fetch with attribution, script as JSON scenes {on-screen text, narration, asset}, TTS, Remotion render, frame-by-frame AI visual QA, upload, weekly analytics report. Human: strategy changes, incident handling, re-auth.
- [CM7] Same 25 s structure: retention 89% (ripening banana, two clips that show before/after) vs 32% (parasite topic, only raw fish footage); single-asset videos 13% and 24%. Rules: at least 2 assets that show the contrast; drop topics you cannot show; "no good asset = no post". Small n, not controlled.
- [CM7] "Familiar food/animal x visual surprise" beat abstract rules/law topics; on finance, "N items compared" got about 3.3x the views of single news.
- [CM7] Failures: duplicate publish from concurrent runs; file overwritten mid-publish; wrong footage (pea shown for potato sprout); OAuth expiry; Mac crash from 11 parallel renders (now max 3).
- Manim + Claude side project: code did not run out of the box; Manim Text failed (moved to MathTex); 3D scenes and text placement were weak; better with doc references and a reference scene. 2025, older models. [CM11]
- Kurzgesagt tried AI for a script and could not verify about 20% of its "facts" (as relayed in an HN comment on their video). [CM12]
### Viewers, AI voice, disclosure
- Animoto survey (vendor, marketing video context): 83% believe they can spot AI video; cues: mechanical movement 67%, artificial audio 55%, static emotion 51%. "Trust" 77.9% human-led vs 3.5% fully AI (question wording unclear). [CM13]
- ICIS 2026 experiment (short video): disclosure condition changed trust in content (p=.009) and creator (p=.010) but not immediate (p=.395) or continued engagement intention (p=.622); trust in content still predicts engagement. Intention, not retention. [CM14]
- 214 students: natural voices gave better recall than a synthetic voice on one text; TTS engine unspecified, limited. [CM15]
- No YouTube retention A/B test of TTS vs human found: UNVERIFIED either way.
## Design rules for the pipeline
1. Every video needs an original claim/analysis/visual that could not be swapped into the next one; vary structure and narration (CM1).
2. Script = scenes, each with a visual that proves the sentence; reject topics that cannot be shown (CM7).
3. Fact gate with sources before render; LLM facts are not trusted (CM12).
4. AI visual QA on rendered frames plus human approval before publish; fail closed; run lock; render one at a time (CM7).
5. Long-form is the revenue unit, Shorts are discovery (CM6); YPP bar rises Feb 2027 (SD3).
6. Spend effort on voice; A/B own voice against TTS in own analytics (CM13, CM15; inference).
7. Weekly analytics report; human decides strategy changes (CM7).
8. Don't auto-publish daily volume; 500 uploads earned nothing (CM7).
## Ranked niche shortlist (judgment, from the evidence above)
1. Visual science/"how it works" explainers (code-made diagrams): Education has the highest RPM (CM6), narrow educational niches reported working (CM5), visuals can prove claims (CM7). Risk: fact burden (CM12), Kurzgesagt-level competition.
2. Tech/AI/coding explainers and tips: code-made visuals are native; software channel reached monetization in 5 months, with a person behind it (CM9). Risk: stale fast, crowded (assumption, not researched).
3. History/geography map animation, one sub-niche: WWII example (CM5); maps suit Remotion (inference). RPM UNVERIFIED.
4. Data comparisons / "N things compared" (CM7 3.3x on finance Shorts). Finance accuracy risk; RPM for finance not extracted, UNVERIFIED.
Avoid: AI story narration, TTS listicles over stock clips (CM1, CM3, CM5, CM7).
## Counter-evidence / problems found
- AI use itself is allowed (CM1, CM2); the problem is sameness and weak visuals.
- RPM data comes from one MCN's clients (selection bias); Education has no Shorts channels in its sample.
- All growth stories are self-reported; zero-result channels rarely write (except CM7).
## Gaps and suggested depth checks
- Per-niche long-form RPM table from CM6 (finance, tech, science) not captured.
- No verified post-2025 success story of a small code-animated faceless channel.
- Share of AI channels demonetized: unknown.
## Sources
- CM1 https://support.google.com/youtube/thread/356734251/response-to-creator-questions-about-ypp-policies-july-2025 — docs — 2026-12-24 — search-snippet
- CM2 https://blog.youtube/inside-youtube/the-future-of-youtube-2026/ — docs — 2026-12-24 — search-snippet
- CM3 https://www.theverge.com/news/869684/youtube-top-ai-channels-removed-kapwing — blog — 2026-12-24 — search-snippet
- CM4 https://www.tubefilter.com/2026/01/29/youtube-ai-slop-channel-crackdown-bans/ — blog — 2026-12-24 — search-snippet
- CM5 https://www.hollywoodreporter.com/business/digital/faceless-creators-youtube-ai-damage-1236617586/ — blog — 2026-12-24 — fetch
- CM6 https://air.io/en/air-data-findings/youtube-shorts-rpm-vs-long-form-how-much-do-shorts-earn-in-2026 — blog — 2026-12-24 — fetch
- CM7 https://note.com/clear_slug2337/n/nb02f5e592bbc — blog — 2026-12-24 — fetch
- CM8 https://note.com/royal_sheep7622/n/n97a66fa89ff2 — blog — 2026-12-24 — search-snippet
- CM9 https://blog.andreyfadeev.com/p/the-first-year-on-youtube-as-a-software — blog — 2026-12-24 — search-snippet
- CM10 https://www.freecodecamp.org/news/how-to-grow-your-youtube-channel/ — blog — 2026-12-24 — search-snippet
- CM11 https://cram9030.github.io/2025/04/18/failed-vibes.html — blog — 2026-12-24 — search-snippet
- CM12 https://news.ycombinator.com/item?id=45504156 — forum — 2026-12-24 — api
- CM13 https://animoto.com/blog/news/what-people-think-about-ai-video — blog — 2026-12-24 — search-snippet
- CM14 https://aisel.aisnet.org/icis2026/social/social/19 — docs — 2026-12-24 — search-snippet
- CM15 https://doi.org/10.17323/1813-8918-2026-2-241-252 — docs — 2026-12-24 — search-snippet
