# Lane: prior-art        Run: 2026-12-24   Calls used: 10 shell tool calls / ~18 (they batched about 60 script requests; 0 page fetches, 2 Exa searches)

## Questions
- Q1 Claude skills for writing/editing/humanizer/anti-slop — answered (crowded field) [PA1-PA6]
- Q2 Voice-from-samples skills — answered (few, small; best design is write-like-me) [PA7, PA8]
- Q3 Repurposing (blog -> thread -> script) — answered [PA9, PA11]
- Q4 Docs writing skills (Anthropic, Diataxis) — answered [PA10, PA16, PA17]
- Q5 Codex/Cursor/Copilot writing rules — answered [PA15, PA17, PA18]
- Q6 Awesome lists — answered (generic skill lists; no authoritative writing-only list seen) [PA20]
- Q7 Obsidian/Markdown agent writing workflows — partly (kepano/obsidian-skills is file-format tooling by its tree; meta call returned nothing) [PA19]

## Queries run
- gh search: "claude skills writing", "humanizer skill", "ai slop writing", "voice writing skill", "content creator claude", "blog writing skill", "awesome writing skills", "claude code obsidian writing" -> many, useful
- gh code: 'filename:SKILL.md humanize voice' (total 17632); 'filename:SKILL.md "voice profile" writing' (7304); 'filename:SKILL.md blog newsletter thread repurpose' (2532) -> useful
- gh search: "diataxis skill", "stop slop", "technical writing agent skills", "brand voice skill", "cursor rules writing", "awesome ai writing tools skills", "content repurposing claude", "obsidian writing skills claude", "claude writing hook lint", "awesome writing skills agent", "awesome-claude-skills", "awesome humanizer" -> useful
- exa: "Claude skill write in my voice"; "awesome writing skills agents"; "Cursor rules technical writing style" -> useful
- mcp-registry: "writing style", "prose" -> only paid/hosted-looking prose checkers (ai.clearprose, coach.prose/prose-coach); not a dependency

## Candidates
Stars/pushed/license are from live GitHub search calls on 2026-12-24.

| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| blader/humanizer | https://github.com/blader/humanizer | Removes AI-writing signs; 26 patterns; optional voice matching from a pasted sample | 84017 | 2026-12-24 | MIT | 3 | dependency | PA1 |
| conorbronsdon/avoid-ai-writing | https://github.com/conorbronsdon/avoid-ai-writing | Audit/rewrite skill plus JS detector and pre-commit gate | 6961 | 2026-12-24 | MIT | 3 | dependency | PA2 |
| hardikpandya/stop-slop | https://github.com/hardikpandya/stop-slop | Small SKILL.md plus phrases/structures/examples references | 19805 | 2026-03-17 | MIT | 2 | fork base | PA3 |
| petergyang/no-ai-slop | https://github.com/petergyang/no-ai-slop | Edit or detect modes, 20+ slop patterns | 14389 | 2026-09-02 | MIT | 2 | reference only | PA4 |
| seyedehsanhadi/sloptrim | https://github.com/seyedehsanhadi/sloptrim | Offline stdlib-Python detector scoring prose files on save | 459 | 2026-12-02 | Apache-2.0 | 2 | reference only (hooks) | PA5 |
| berelevant-ai/slopless | https://github.com/berelevant-ai/slopless | Deterministic textlint slop rules and CLI for English Markdown | 343 | 2026-11-04 | MIT | 2 | dependency (check in oss lane) | PA6 |
| conorbronsdon/write-like-me | https://github.com/conorbronsdon/write-like-me | Builds evidence-backed voice.md from samples; write/edit/check/learn | 7 | 2026-12-15 | MIT | 3 | fork base | PA7 |
| github/awesome-copilot make-blog-post | https://github.com/github/awesome-copilot | Blog skill with voice-profile reference and template | 42395 (repo) | 2026-12-23 | MIT | 3 | fork base | PA8 |
| AgriciDaniel/claude-blog | https://github.com/AgriciDaniel/claude-blog | Blog suite: brief, brand/persona, audit, repurpose (drafts to files, never posts) | 3207 | 2026-12-15 | MIT | 2 | reference only (large) | PA9 |
| anthropics/skills doc-coauthoring, internal-comms | https://github.com/anthropics/skills | 3-stage doc co-writing with fresh-reader test; internal comms formats | 211463 (repo) | 2026-12-22 | internal-comms has Apache-2.0 LICENSE.txt; doc-coauthoring has none (no root license) | 3 | internal-comms: dependency; doc-coauthoring: reference until license confirmed | PA10 |
| coreyhaines31/marketingskills | https://github.com/coreyhaines31/marketingskills | copywriting, copy-editing (seven sweeps), social, video, emails, content-strategy | 68195 | 2026-12-22 | MIT | 2 | dependency (selected skills) | PA11 |
| sergebulaev/linkedin-skills | https://github.com/sergebulaev/linkedin-skills | 12 LinkedIn writing skills incl. repurposer | 6773 | 2026-12-23 | MIT | 1 | reference only | PA12 |
| blotato/contentskills | https://github.com/blotato/contentskills | Repurpose, scripts, video creation/editing | 1051 | 2026-12-22 | MIT | 1 | reference only (vendor repo; paid-service tie UNVERIFIED) | PA13 |
| AgriciDaniel/claude-youtube | https://github.com/AgriciDaniel/claude-youtube | YouTube audits, retention scripts, SEO, thumbnails | 1143 | 2026-12-23 | MIT | 1 | reference only | PA14 |
| yzhao062/agent-style | https://github.com/yzhao062/agent-style | 21 writing rules as drop-in for Claude Code, Codex, Copilot, Cursor | 766 | 2026-11-14 | API: none detected; README: CC BY 4.0 + MIT | 2 | reference only / borrow with attribution | PA15 |
| keithpatton/diataxis-agent-skill | https://github.com/keithpatton/diataxis-agent-skill | Diataxis skill | 23 | 2026-01-27 | CC-BY-SA-4.0 (share-alike) | 1 | reference only | PA16 |
| cursor/plugins technical-writing | https://github.com/cursor/plugins/blob/main/pstack/skills/technical-writing/SKILL.md | Layered standard: Diataxis, Google dev style, STE, Global English | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2 | reference only | PA17 |
| saif-shines/technical-writing-cursor-rules | https://github.com/saif-shines/technical-writing-cursor-rules | .mdc technical writing rules, alwaysApply | UNVERIFIED | UNVERIFIED | UNVERIFIED | 1 | reference only | PA18 |

## Findings (each with a source)
- Anti-slop editing is commoditised: several MIT skills with high star counts; no reason to write one from scratch [PA1, PA2, PA3, PA4].
- Humanizer states it edits for human readers and is not for bypassing detectors. Its README cites a community blind test where AI judges preferred an earlier version's rewrite in 16/16 pairs, all judges from one model family, and detectors still flagged most rewrites (project's own claim, not replicated) [PA1].
- Voice capture, best design seen: every profile rule must cite a measurement, a verbatim quote, the writer's own edit diff, or the writer's answer; 3-10 samples, 1,500+ words or profile marked low confidence; one profile per register; optional held-out blind test [PA7].
- awesome-copilot's voice profile: 3-5 samples, the author's own words only, prefer recent and same-genre posts, samples treated as untrusted data [PA8].
- avoid-ai-writing ships a deterministic gate (`--threshold 6` on staged .md/.mdx via pre-commit) and a detect-only mode, so checking can be separate from rewriting [PA2].
- doc-coauthoring workflow: context gathering, refinement, then reader testing with a fresh Claude that has no context. This maps onto a reviewer subagent [PA10].
- Multi-pass editing precedent: copy-editing "Seven Sweeps" (clarity, voice/tone, so what, prove it, specificity, emotion, zero risk) plus expert-panel scoring [PA11].
- Repurposing precedent with honesty rules: saves drafts to files, never posts, never invents personal stories or results [PA9].
- stop-slop rules are absolute (cut all adverbs, no em dashes, no Wh- sentence openers); applied blindly this would fight a user's own voice. Voice profile should override slop rules (my inference) [PA3].

## Counter-evidence / problems found
- Popularity is not a quality measure here. Jakeschincariol/instagram-agent-skill: 14225 stars, created and last pushed 2026-09-13 (red flag: very new, very many stars) [PA21]. blader/humanizer (84017, created 2026-01-18) and petergyang/no-ai-slop (14389, created 2026-07-07) are also very fast growth; organicity not checked.
- Code-running hooks: sloptrim ships hooks/*.js and a statusline script [PA5]; BioInfo/slopless hooks include command blockers unrelated to writing [PA22]. Do not install either wholesale.
- No license: realrossmanngroup/no_ai_slop_writing_rules, jalaalrd/anti-ai-slop-writing (API license null). academic-humanizer is NOASSERTION.
- Some tools market detector bypass (e.g. walterwritesai/walter-skills); out of scope for the kit.

## Gaps and suggested depth checks
- Read write-like-me's measurement script and the full profile format; it has only 7 stars and is young (created 2026-11-05).
- Audit avoid-ai-writing's detector code, size of SKILL.md (vs 500-line limit) and false-positive behaviour; compare with slopless (textlint) and Vale-based options in the oss lane.
- Confirm doc-coauthoring license.
- Codex-native and Obsidian writing workflows are thinly covered; no strong Obsidian-specific writing skill surfaced.
- No independent evaluation found that any of these skills improves writing for human readers.

## Sources
- PA1 https://github.com/blader/humanizer — repo — 2026-12-24 — api
- PA2 https://github.com/conorbronsdon/avoid-ai-writing — repo — 2026-12-24 — api
- PA3 https://github.com/hardikpandya/stop-slop — repo — 2026-12-24 — api
- PA4 https://github.com/petergyang/no-ai-slop — repo — 2026-12-24 — api
- PA5 https://github.com/seyedehsanhadi/sloptrim — repo — 2026-12-24 — api
- PA6 https://github.com/berelevant-ai/slopless — repo — 2026-12-24 — api
- PA7 https://github.com/conorbronsdon/write-like-me — repo — 2026-12-24 — api
- PA8 https://github.com/github/awesome-copilot — repo — 2026-12-24 — api
- PA9 https://github.com/AgriciDaniel/claude-blog — repo — 2026-12-24 — api
- PA10 https://github.com/anthropics/skills — repo — 2026-12-24 — api
- PA11 https://github.com/coreyhaines31/marketingskills — repo — 2026-12-24 — api
- PA12 https://github.com/sergebulaev/linkedin-skills — repo — 2026-12-24 — api
- PA13 https://github.com/blotato/contentskills — repo — 2026-12-24 — api
- PA14 https://github.com/AgriciDaniel/claude-youtube — repo — 2026-12-24 — api
- PA15 https://github.com/yzhao062/agent-style — repo — 2026-12-24 — api
- PA16 https://github.com/keithpatton/diataxis-agent-skill — repo — 2026-12-24 — api
- PA17 https://github.com/cursor/plugins/blob/main/pstack/skills/technical-writing/SKILL.md — docs — 2026-12-24 — search-snippet
- PA18 https://github.com/saif-shines/technical-writing-cursor-rules — repo — 2026-12-24 — search-snippet
- PA19 https://github.com/kepano/obsidian-skills — repo — 2026-12-24 — api
- PA20 https://github.com/ComposioHQ/awesome-claude-skills — repo — 2026-12-24 — api
- PA21 https://github.com/Jakeschincariol/instagram-agent-skill — repo — 2026-12-24 — api
- PA22 https://github.com/BioInfo/slopless — repo — 2026-12-24 — api
