# Lane: community + video        Run: 2026-12-24   Calls used: 15/15 (Exa search 5/5, transcripts 0/2)
## Questions
- Q1 Why is agent UI generic? — answered (CM1, CM2, CM3)
- Q2 Which workflows fix it? — answered, mostly vendor or practitioner reports, little controlled evidence (CM3, CM5, CM6)
- Q3 Do design skills help? — partly: they raise the floor, output can still look generic (CM4, CM7, CM8, CM9)
- Q4 Opus vs Sonnet for design — unknown (CM11)
## Queries run
- hn: "AI slop UI design" → 6, useful; "frontend design skill Claude" → 4
- hn-top-comments: 50865101, 46699260
- exa: "Anthropic prompting frontend aesthetics AI slop"; "Claude Code UI screenshot references workflow"; "design skills don't help, AI UI generic" (opposition); "Anthropic harness design evaluator frontend grading"; "frontend-design skill still generic looking output"
- yt-search: "Claude Code beautiful UI design workflow"; "Claude Opus vs Sonnet frontend design" → titles and views only
- WebSearch: "Opus vs Sonnet UI design quality"; "Claude Code reference screenshots UI results"; "mockup first then Claude Code UI"
- fetch: harness article (ok), frontend-design SKILL.md raw (ok, first 7000 chars), thomas-wiegold.com (blocked)
## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| Separate design critic (pattern) | CM3 | generator/evaluator with 4 criteria | n/a | 2026-03 article | n/a | 3 | adopt pattern | vendor |
| frontend-design skill | CM4 | plan, self-review vs brief, build, critique | UNVERIFIED | UNVERIFIED | see LICENSE.txt | 2 | lane 1 to judge | vendor |
| interface-design | CM8 | skill for consistent app/dashboard UI | UNVERIFIED | UNVERIFIED | UNVERIFIED | 1 | watch | author claim |
| No Slop UI | CM7 | anti-slop skill | UNVERIFIED | UNVERIFIED | UNVERIFIED | 1 | unvetted | HN, mixed |
| StyleSeed | CM10 | design-rules engine | UNVERIFIED | UNVERIFIED | UNVERIFIED | 1 | unvetted | HN 24p |
| linen.ai | CM7 | image-model design before agent (commenter's own product) | n/a | n/a | UNVERIFIED | 1 | idea only | self-promotion |
## Findings (each with a source)
- Root cause per Anthropic: distributional convergence, safe choices dominate training data; unguided output drifts to Inter, purple gradient on white, minimal motion [CM1]. Advice: steer typography, color, motion, backgrounds; give inspirations; name the defaults to avoid [CM2].
- Banning one default moves the model to the next. Cookbook (2025-10) notes Space Grotesk convergence [CM2]. Current SKILL.md lists clusters: cream + serif + terracotta; near-black + one acid accent; broadsheet hairlines; identical rounded SaaS cards; all-caps eyebrows, middle dots, arrows on links [CM4].
- Skill process: token plan (4-6 hex, type roles, layout with ASCII wireframes), then review plan against brief and revise generic parts, then code; brief's own words override; ground in the product's subject matter and real content [CM4].
- Self-grading fails: agents praise their own mediocre work; a separate skeptical evaluator is easier to tune. Evaluator used Playwright MCP, few-shot score calibration, criteria weighted to design quality + originality over craft + functionality; 5-15 iterations, runs up to 4 h. Criteria wording steers output ("museum quality" caused convergence) [CM3].
- Reference images with a stated purpose each (A: page frame, B: list density), all from ONE system; compare render vs reference at same widths; give concrete observed differences, one correction set at a time, not "make it cleaner" [CM5].
- Use an existing design system (shadcn, Carbon) and write user stories before building UI (HN commenter) [CM7].
- Skill alone gives an "improved average"; needs audience, aesthetic direction, constraints per request [CM6]; needs palette, type scale, spacing up front [CM12].
- Constraints should be testable rules (tokens, bans, references, real content), not adjectives; plus persistent skill plus verification loop (practitioner essay) [CM13].
## Counter-evidence / problems found
- HN on No Slop UI (224p, 146c, 2026-12-12): commenters still see slop in the "after"; slop is not only color (redundant content) [CM7].
- Commenter reports the official skill pushes cream/terracotta unprompted [CM8].
- Pro-skill benchmark (18/18 vs 5/18) is 3 tasks and assertions mirror the skill's own rules (no Inter, no purple), so weak evidence of beauty [CM9].
- Opus vs Sonnet: only individual anecdotes, mixed; no controlled design comparison. An observational study snippet: design-oriented prompt 4.5 vs 3.0 visual score (not opened) [CM11].
## Implications for the kit (scout inference)
- docs/design/refs/: 2-4 screenshots from one product, each labelled with what to copy, required before UI code [CM5]
- DESIGN.md: replace mood adjectives with subject, audience, page job, hex values, type roles, wireframe; add review-plan-against-brief gate; extend the Never list with CM4 clusters [CM4, CM13]
- New read-only design-critic subagent (fresh context, stronger model if affordable) scoring the 4 criteria vs refs; ui-builder fixes; keep a small loop cap (CM3 used 5-15, too slow for a hackathon) [CM3]
- Real copy and data before styling; user stories first [CM4, CM7]
## Gaps and suggested depth checks
- No video transcripts (Exa call cap; yt-dlp subs blocked). Candidates: youtu.be/xOO8Wt_i72s (Playwright subagent, 307k views), youtu.be/fDTwHIKltpc (full workflow, 1.6M views)
- thomas-wiegold.com blocked (needs allowing in session network settings); Sonnet 5.5 vs Opus 5.5 design review unread
- v0/Lovable then port: no evidence gathered. Claude Code /design mockup command: headline only [CM14]
- Reddit blocked
## Sources
- CM1 https://claude.com/resources/articles/improving-frontend-design-through-skills — blog — 2026-12-24 — search-snippet
- CM2 https://platform.claude.com/cookbook/coding-prompting-for-frontend-aesthetics — docs — 2026-12-24 — search-snippet
- CM3 https://www.anthropic.com/research/harness-design-long-running-apps — blog — 2026-12-24 — fetch
- CM4 https://raw.githubusercontent.com/anthropics/skills/main/skills/frontend-design/SKILL.md — repo — 2026-12-24 — fetch
- CM5 https://guides.interfacekit.io/make-claude-code-better-at-ui-design — blog — 2026-12-24 — search-snippet
- CM6 https://aierudit.com/tips/claude-code-tip-076-frontend-design-skill — blog — 2026-12-24 — search-snippet
- CM7 https://news.ycombinator.com/item?id=50865101 — forum — 2026-12-24 — api
- CM8 https://news.ycombinator.com/item?id=46699260 — forum — 2026-12-24 — api
- CM9 https://github.com/dani-z/frontend-design-skill-benchmark — repo — 2026-12-24 — search-snippet
- CM10 https://news.ycombinator.com/item?id=48920888 — forum — 2026-12-24 — api
- CM11 https://www.alphaxiv.org/abs/2607.02436 — docs — 2026-12-24 — search-snippet
- CM12 https://www.925studios.co/blog/2026-03-18-claudes-frontend-design-skill-has-277k-installs-heres-how-to-actually-use-it — blog — 2026-12-24 — search-snippet
- CM13 https://portfolio.marccastro.solutions/blog/hacking-claude-for-design/ — blog — 2026-12-24 — search-snippet
- CM14 https://the-decoder.com/claude-code-gets-a-design-command-that-lets-developers-create-ui-mockups-right-in-the-terminal/ — blog — 2026-12-24 — search-snippet
