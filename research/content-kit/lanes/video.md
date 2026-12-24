# Lane: video        Run: 2026-12-24   Calls used: 8/~10 (shell calls, batched: 6 yt-search queries, 11 metadata lookups, 2 transcripts)

## Questions
- Q1 Claude Code / skills writing workflows and voice profiles: answered (creator anecdote)
- Q2 AI YouTube scriptwriting and repurposing: partly (one script transcript, vendor promo; repurposing videos listed, not read)
- Q3 Docs-as-code with AI (Write the Docs): listed only, no transcript read

## Queries run
- yt-search: "Claude Code writing workflow" -> mostly coding tutorials; one writing video (VD1)
- yt-search: "Claude skills writing voice" -> useful
- yt-search: "Claude Code content newsletter 2026" -> useful
- yt-search: "AI YouTube script retention workflow" -> one large video (VD2), rest under 3.1k views except VD3 (not clearly AI)
- yt-search: "Claude repurpose content pipeline" -> mostly small or vendor-style
- yt-search: "Write the Docs AI docs-as-code" -> few views, some relevant
- yt-dlp metadata (upload date, channel); failed for jaOIw-NiEPM and k6zhxfwuFh8
- exa-fetch transcripts: Ip566JVP_30 (cut at about 39.7k chars, end of live demo not read; read in parts), jaOIw-NiEPM (full)

## Findings
### VD1: co-writing system in Claude Code (Alex McFarland, 2025-12-10, 25715 views)
- Layout: CLAUDE.md, three context profiles (voice, ideal reader, business), a skills folder, a knowledge folder of past content, a drafts folder. [VD1]
- CLAUDE.md workflow: pick the relevant profiles, read them before writing, check for a skill for that content type and follow it, use past content when relevant. He notes the past-content rule can be restricted to explicit requests. [VD1]
- Profile creation: a "creator prompt" per profile. Voice: run it with writing samples attached (or write some). Reader and business: the model interviews you and saves a structured (JSON) profile. [VD1]
- Voice profile contents shown: core essence, emotional palette, communication style. [VD1]
- Pitfall: when given a voice profile, the model kept repeating the author's favorite words and phrases; he reworked the profile to describe tone and personality more than vocabulary and says he is still iterating. [VD1]
- One skill per content format (the example is Substack Notes). [VD1]
- The video also promotes his paid community and training; no evaluation of output quality is shown in the part read. [VD1]

### VD2: YouTube scripts with AI (Youri van Hofwegen, 2025-10-18, 175560 views from yt-search)
- Three separate context groups: (1) own past videos for style (he uploads four), (2) script-writing principles, (3) source material for the topic (release notes). The prompt: take style and pacing from 1, apply principles from 2, use 3 as the topic; output a full script that hooks, builds curiosity, delivers value, ends with a CTA. [VD2]
- Hook order: confirm the title/thumbnail promise, show proof, add a twist, say why it matters, plant tension for a later payoff. [VD2]
- Body: strongest point first; reveal points one at a time with open loops; per point: context, how to use it, tie back; a re-hook at each new section; vary emotion and zoom; change something every 30-40 s. [VD2]
- Outro: recap, picture the outcome, name the next problem, point to one next step. [VD2]
- Choose full script (technical, precise) or bullets (stories, news, conversational); bullets make B-roll planning harder. [VD2]
- Pitfall: a topic pasted in with no principles gives flat, generic scripts. [VD2]
- Bias: a promo for the paid tool Poppy AI; the retention claims are the creator's opinion, no data shown. The three-input pattern is tool-independent (files in a repo do the same). [VD2]

### Script -> chapters -> description
- Neither transcript covers it. Use the platform rules in SD12-SD14.

## Candidates (other relevant videos, not read; views from live calls 2026-12-24)
| title | channel | date | views | link |
|---|---|---|---|---|
| How I Actually Write Viral Scripts (argues against formulaic scripting; AI use UNVERIFIED) | Isaac | 2026-02-28 | 353470 | https://youtu.be/cX8c3R2LFd4 [VD3] |
| Claude Cowork + Skills is Your NEW Content System (sponsored link in description) | Grace Leung | 2026-03-14 | 59115 | https://youtu.be/l1y3IeC_eJ0 [VD4] |
| Generate Content for 9 Socials on Autopilot with Claude Code | UNVERIFIED | UNVERIFIED | 56908 | https://youtu.be/4Zaoo0YbYaw [VD5] |
| How to Make AI Write in YOUR Voice (Claude Skill Tutorial); prompts in a gist, not opened | The Nerdy Novelist | 2026-05-04 | 21842 | https://youtu.be/C1snRnGbNRM [VD6] |
| How to Teach Claude to Write Content Like You | Simon Scrapes | 2026-06-06 | 8742 | https://youtu.be/yh_fZZVbNwc [VD7] |
| How to Make Claude Write in YOUR Voice, Complete Setup Guide | Nicholas Scalice | 2026-03-09 | 6580 | https://youtu.be/2XhcBr1DFk0 [VD8] |
| The 4 Claude Skills That Run My Newsletter Every Week | UNVERIFIED | UNVERIFIED | 4166 | https://youtu.be/k6zhxfwuFh8 [VD9] |
| David Hou: Rethinking Docs as Code in the age of vibe coding | API the Docs | 2025-10-21 | 630 | https://youtu.be/4k6pp1DyU40 [VD10] |
| Making documentation AI-ready (WTD Pittsburgh) | Write The Docs Podcast & Meetups | 2026-11-01 | 225 | https://youtu.be/JoHkN-0PKvg [VD11] |
| Using AI and LLMs in docs-as-code pipelines (old) | Alexander Schwartz | 2024-01-27 | 1079 | https://youtu.be/jy5RGdJwSz8 [VD12] |

## Counter-evidence / problems found
- Voice profiles can cause phrase parroting (VD1). Both videos read sell something.

## Gaps and suggested depth checks
- No transcript on repurposing or docs-as-code with AI; no measured results for any workflow. VD10 and VD6 are the next ones to read if needed.

## Sources
- VD1 https://youtu.be/Ip566JVP_30 — video — 2026-12-24 — fetch
- VD2 https://youtu.be/jaOIw-NiEPM — video — 2026-12-24 — fetch
- VD3 https://youtu.be/cX8c3R2LFd4 — video — 2026-12-24 — api
- VD4 https://youtu.be/l1y3IeC_eJ0 — video — 2026-12-24 — api
- VD5 https://youtu.be/4Zaoo0YbYaw — video — 2026-12-24 — api
- VD6 https://youtu.be/C1snRnGbNRM — video — 2026-12-24 — api
- VD7 https://youtu.be/yh_fZZVbNwc — video — 2026-12-24 — api
- VD8 https://youtu.be/2XhcBr1DFk0 — video — 2026-12-24 — api
- VD9 https://youtu.be/k6zhxfwuFh8 — video — 2026-12-24 — api
- VD10 https://youtu.be/4k6pp1DyU40 — video — 2026-12-24 — api
- VD11 https://youtu.be/JoHkN-0PKvg — video — 2026-12-24 — api
- VD12 https://youtu.be/jy5RGdJwSz8 — video — 2026-12-24 — api
