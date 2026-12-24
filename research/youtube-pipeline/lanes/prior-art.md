# Lane: prior-art        Run: 2026-12-24   Calls used: 10 shell calls (bundling ~45 script sub-calls; over the ~18 target if counted singly); 4 page fetches

## Questions
- Q1 Which end-to-end open-source generators exist, which steps do they cover? — answered
- Q2 Remotion / Manim / HyperFrames agent skills? — answered
- Q3 Claude skills / MCP for editing and YouTube upload? — answered (MCP registry has mostly hosted/paid entries)
- Q4 Which run on an M5 Mac with no paid APIs? — partly (from READMEs only; nothing was installed or run)
- Q5 Which output avoids slop? — partly (two third-party reviews; no videos watched by this scout)

## Queries run
- github-search: youtube shorts generator AI; faceless video generator; MoneyPrinter; remotion claude; manim LLM video agent; youtube mcp upload; reddit story video maker; video editing claude skill → useful
- github-search: short-video-maker mcp; ShortGPT; manim agent skill; motion canvas LLM; youtube upload skill claude → useful
- mcp-registry: youtube; remotion; ffmpeg; video editing → weak (hosted APIs, x402 paid; "video editing" 0 shown)
- exa: Remotion agent skills Claude Code; HyperFrames license; AI shorts pipeline slop review → useful
- hn: OpenMontage; Remotion Claude Code; MoneyPrinterTurbo; fake GitHub stars → little discussion of these tools

## Candidates
Stars/pushed are live GitHub API values from 2026-12-24. "Mac/free" comes from README text, not tested.

| name | link | what (steps) | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| HyperFrames | github.com/heygen-com/hyperframes | HTML/CSS/JS to MP4 framework + agent skills (visuals, edit, captions, media-use); no upload seen. Free local render; Node 22.19+, FFmpeg | 113185 | 2026-12-24 | Apache-2.0 | 3 | dependency | PA9, PA10 |
| remotion-dev/skills | github.com/remotion-dev/skills | Official skills: markup, captions, render, maps, multimedia | 10154 | 2026-12-21 | none in repo (NOASSERTION/null) | 3 | dependency | PA6, PA7, PA8 |
| Explainer Video skill | github.com/doorlessai/explainer-video | Script, 132 Three.js/Canvas styles, edge-tts voice, captions, SFX, FFmpeg MP4; claims Apple Silicon, no paid keys. No upload | 6002 | 2026-12-24 | MIT | 2-3 | fork base (audit first) | PA11 |
| video-shotcraft | github.com/Vincentwei1021/video-shotcraft | Remotion shot-recipe library (camera moves, beat cut, SFX, frame QA); product promos, not explainers; optional paid publish | 28747 | 2026-12-23 | Apache-2.0 | 2 | reference / borrow recipes | PA12, PA20 |
| iart-ai/motion-skills | github.com/iart-ai/motion-skills | Skills: animation principles, art direction, explainer, Remotion, charts | 3628 | 2026-12-09 | MIT | 2 | reference | PA13 |
| OpenMontage | github.com/OpenMontageInc/OpenMontage | Agentic studio: research, script, TTS (Piper option), images, stock, music, subtitles, render; many paid providers | 90786 | 2026-12-24 | AGPL-3.0 | 2 | reference only | PA4, PA5, PA20 |
| youtube-automation-agent | github.com/darkzOGx/youtube-automation-agent | Topic to script, approval gate, Ollama + Kokoro/Piper, slideshow render, Shorts, review ZIP, distribution | 5809 | 2026-12-21 | MIT | 2 | reference (review-gate UX) | PA14 |
| MoneyPrinterTurbo | github.com/harry0703/MoneyPrinterTurbo | LLM script, Pexels/Pixabay stock, TTS, Whisper subs, music, MP4; publish via paid upload-post.com | 150628 | 2026-12-23 | MIT | 1 | reference only | PA1, PA2, PA20 |
| short-video-maker (MCP) | github.com/gyoridavid/short-video-maker | MCP/REST: Kokoro, whisper.cpp, Pexels, Remotion; macOS listed; English only; no upload | 1549 | 2026-12-01 | MIT | 1-2 | fork base (archived) / reference | PA3 |
| ShortGPT | github.com/RayVentura/ShortGPT | Script, EdgeTTS/ElevenLabs, Pexels/web assets, captions | 8286 | 2025-02-10 | MIT | 0 | reference only (stale) | PA15 |
| video-use | github.com/browser-use/video-use | Edits existing footage from transcripts; requires ElevenLabs key | 32714 | 2026-10-08 | MIT | 0-1 | reference only | PA16 |
| ghost-editor | github.com/kurbaitaev/ghost-editor | Claude Code editing of your footage on Apple Silicon; free Gemini key for B-roll check, ElevenLabs for narrator, social via Zernio | 1541 | 2026-12-21 | MIT | 1 | reference | PA17 |
| claude-animated-shorts | github.com/mromidev/claude-animated-shorts | SKILL.md: 2D characters in 3D (three.js + Remotion) story shorts | 7620 | 2026-11-01 | MIT | 1 | reference only | PA18 |
| youtube-uploader-mcp | github.com/anwerj/youtube-uploader-mcp | Local OAuth upload, schedule, thumbnail, captions, synthetic-content flag | 86 | 2026-11-22 | MIT | 2 | dependency candidate (audit) | PA19 |
| RedditVideoMakerBot | github.com/elebumm/RedditVideoMakerBot | Reddit story video; deliberately no upload | 12574 | 2026-12-21 | GPL-3.0 | 0 | reference only (reused content) | PA21 |
| manim_skill | github.com/adithya-s-k/manim_skill | Manim skills for 3b1b style | 1468 | 2026-01-23 | MIT | 1 | reference | PA22 |
| TheoremExplainAgent | github.com/TIGER-AI-Lab/TheoremExplainAgent | Research agent: long Manim theorem videos | 1531 | 2025-07-27 | MIT | 0 | reference only | PA23 |

Not scored: herk-edit-kit (3776, no usable license, 71 days since push), claude-remotion-skill (1968, MIT), MoneyPrinterV2 (32771, AGPL-3.0, money/outreach automation), FujiwaraChoki/MoneyPrinter (14351, MIT, 2026-03-26), motion-canvas (21600, MIT, library). digitalsamba/claude-code-video-toolkit and manim-community: UNVERIFIED (no metadata returned).

## Findings
- Code-drawn motion design now has strong agent tooling: HyperFrames (Apache-2.0, free local render, no account) [PA9][PA10], official Remotion skills [PA6], and style/recipe libraries [PA11][PA12]. These address camera motion and layering far better than stock-clip assemblers (inference; no output was watched).
- Remotion is free for individuals and teams of up to 3, including commercial use [PA8]. remotion-dev/skills showed no license in the GitHub API [PA7].
- MoneyPrinterTurbo is a "template filler, not an editor": clips cut to length, footage unrelated to words, output "looks like every other faceless short" [PA2]. A second review (video notes) also calls it templated and plain despite the most stars [PA20].
- MoneyPrinterTurbo's bundled 29 MP3s are reportedly from YouTube videos; do not use on a monetised channel [PA2]. Upstream Dockerfile reportedly fails to build [PA2].
- PA20 summary: recipe-card templates are fast and stable but lack a human touch; director-style agent editing has ideas but taste and assets are still on the user.
- short-video-maker is archived by its owner [PA3]. It is stock footage + captions.
- youtube-automation-agent has a script-approval pause, scene repair and a rights/disclosure check before files leave [PA14]: a good pattern to copy.
- edge-tts (used by Explainer Video, ShortGPT, MoneyPrinterTurbo) calls Microsoft's online service, so it is not local [PA2]; prefer Kokoro/Piper.
- MCP registry has no clear free local Remotion/upload server; hits were hosted or paid [PA24].

## Counter-evidence / problems
- Star counts look implausibly fast for several young repos (scorer flagged YOUNG_HIGH_STARS on explainer-video and claude-animated-shorts; the latter was created and last pushed the same day, 7620 stars). Fake-star economy is a documented issue [PA25]; no proof for any specific repo here. Do not use stars as a quality signal.
- Paid lock-in / upsell: MoneyPrinterTurbo (sponsor API links, upload-post.com), OpenMontage (paid providers), video-use (ElevenLabs required), ghost-editor (ElevenLabs, paid Claude plan), HyperFrames Studio Pro (optional).
- Auto-posting risk: publish paths in MoneyPrinterTurbo, video-shotcraft (optional, dry-run), MoneyPrinterV2.
- Explainer Video's selling point is recreating the styles of named channels: risk of derivative/templated look and mass-produced-content policy issues (RK lane).
- Hooks: tree grep for hooks/ and .claude/settings found no agent hook configs in ghost-editor, herk-edit-kit, youtube-automation-agent, OpenMontage (hyperframes hits are React hooks source). Not a security audit; skills and install steps were not read in full.

## Gaps and suggested depth checks
- Watch sample outputs: HyperFrames, Explainer Video, video-shotcraft. Render the same 30 s script in HyperFrames and Remotion on the M5.
- Read Explainer Video and HyperFrames SKILL.md + install scripts before any install; check HyperFrames telemetry and media-use asset licences.
- Confirm HyperFrames camera/2.5D depth support and local TTS/captions.
- YouTube upload: unverified-app private lock and quota apply to any uploader (SD lane).
- LLM-to-Manim / Motion Canvas generators beyond the two skills: thin coverage.

## Sources
- PA1 https://github.com/harry0703/MoneyPrinterTurbo — repo — 2026-12-24 — api
- PA2 https://lancekeay.com/writing/moneyprinterturbo-faceless-video-pipeline/ — blog — 2026-12-24 — fetch
- PA3 https://github.com/gyoridavid/short-video-maker — repo — 2026-12-24 — api
- PA4 https://github.com/OpenMontageInc/OpenMontage — repo — 2026-12-24 — api
- PA5 https://github.com/OpenMontageInc/OpenMontage#readme — docs — 2026-12-24 — api
- PA6 https://www.remotion.dev/docs/agents/skills.md — docs — 2026-12-24 — search-snippet
- PA7 https://github.com/remotion-dev/skills — repo — 2026-12-24 — api
- PA8 https://www.remotion.dev/docs/license/faq — docs — 2026-12-24 — fetch
- PA9 https://github.com/heygen-com/hyperframes — repo — 2026-12-24 — api
- PA10 https://hyperframes.heygen.com/faq — docs — 2026-12-24 — search-snippet
- PA11 https://github.com/doorlessai/explainer-video — repo — 2026-12-24 — api
- PA12 https://github.com/Vincentwei1021/video-shotcraft — repo — 2026-12-24 — api
- PA13 https://github.com/iart-ai/motion-skills — repo — 2026-12-24 — api
- PA14 https://github.com/darkzOGx/youtube-automation-agent — repo — 2026-12-24 — api
- PA15 https://github.com/RayVentura/ShortGPT — repo — 2026-12-24 — api
- PA16 https://github.com/browser-use/video-use — repo — 2026-12-24 — api
- PA17 https://github.com/kurbaitaev/ghost-editor — repo — 2026-12-24 — api
- PA18 https://github.com/mromidev/claude-animated-shorts — repo — 2026-12-24 — api
- PA19 https://github.com/anwerj/youtube-uploader-mcp — repo — 2026-12-24 — api
- PA20 https://ytget.cc/entry/github-video-generation-skills-template-vs-director — blog — 2026-12-24 — fetch
- PA21 https://github.com/elebumm/RedditVideoMakerBot — repo — 2026-12-24 — api
- PA22 https://github.com/adithya-s-k/manim_skill — repo — 2026-12-24 — api
- PA23 https://github.com/TIGER-AI-Lab/TheoremExplainAgent — repo — 2026-12-24 — api
- PA24 https://registry.modelcontextprotocol.io — registry — 2026-12-24 — api
- PA25 https://awesomeagents.ai/news/github-fake-stars-investigation/ — blog — 2026-12-24 — search-snippet
