# Lane: prior-art        Run: 2026-12-24   Calls used: ~19/~15 tool calls (Exa about 10 vs max 5: over budget)
## Questions
- Which design skills/plugins/MCP exist and what do they do? — answered
- Is there evidence they improve results? — partly (two small, non-independent-of-model tests; no rigorous study found)
- Why might a skill not fire? — answered (kit-specific cause found)
## Queries run
- gh search: design skill claude stars:>500 | topic:claude-skills design | ui taste skill stars:>200 | anti-slop ui | figma mcp stars:>500 | screenshot to code stars:>1000 | design review agent claude → ~100 rows, useful
- exa: "frontend design skill benchmark comparison" → 2 useful; "Claude Code design skill not triggering subagent" → docs; "tested taste-skill impeccable hallmark comparison same prompt" → 1 strong
- hn: "frontend design skill" → nothing relevant
## Candidates
Stars/pushed/license from gh-scout on 2026-12-24.
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| frontend-design | github.com/anthropics/skills | prose guidance: plan tokens, self-review against listed AI defaults, then build | 211346 (whole repo) | 2026-12-22 | skill LICENSE.txt Apache-2.0 | 3 | use (pin SHA 719bc4d) | PA1 PA9 |
| taste-skill | github.com/Leonxlnx/taste-skill | deals a design direction from a library, lint + browser check; sub-skills | 132954 (created 2026-02) | 2026-12-24 | MIT | 3 | trial; runs scripts; tag v2.6.0 (7de35f0) | PA5 PA9 |
| impeccable | github.com/pbakaus/impeccable | 1 skill, 24 commands, detector hook, 5 agents | 130219 | 2026-12-24 | Apache-2.0 | 2 | keep for critique/polish; tag skill-v4.13.20 (d2467a4) | PA2 PA3 PA9 |
| hallmark | github.com/Nutlope/hallmark | 50 themes, browser lint, reviewer | 72371 (created 2026-04) | 2026-11-11 | MIT | 2 | alternative; no release tag seen, pin SHA 04977e1 | PA6 PA9 |
| ui-ux-pro-max | github.com/nextlevelbuilder/ui-ux-pro-max-skill | "design intelligence" database skill | 168696 | 2026-12-23 | MIT | 1 | reference; not inspected | PA11 |
| tastemaker | github.com/codeswithroh/tastemaker | grounds UI in real reference images + per-developer taste | 673 | 2026-12-07 | MIT | 2 | reference | PA11 |
| unslop | github.com/heydamir/unslop | redesign skill | 33314 | 2026-12-18 | CC-BY-4.0 | 1 | avoid for now: created 2026-10-29 (<60 days), very high stars = fake-star risk | PA11 |
| design-review agent | github.com/OneRedOak/claude-code-workflows | Playwright review subagent + slash command | 3933 | 2026-10-09 | MIT | 2 | copy the idea (critique pass) | PA8 |
| Figma-Context-MCP | github.com/GLips/Figma-Context-MCP | Figma layout data to agent; needs a Figma design | 16478 | 2026-12-20 | MIT | 1 | only if a designer has Figma | PA11 |
| screenshot-to-code | github.com/abi/screenshot-to-code | standalone app, screenshot to HTML/React; needs API keys | 81923 | 2026-11-15 | MIT | 1 | not needed inside Claude Code | PA11 |
| 21st magic-mcp | github.com/21st-dev/magic-mcp | MCP that returns real UI components with code | 7219 | 2026-12-23 | ISC | 2 | hand to oss lane; hosted service terms UNVERIFIED | PA11 |
| playwright-mcp | github.com/microsoft/playwright-mcp | screenshots (already in kit) | 41390 | 2026-12-23 | Apache-2.0 | 3 | keep | PA11 |
| shadcn-ui/ui (registry, MCP) | ui.shadcn.com/docs/mcp | registry + MCP; page content not extracted | 131439 | 2026-12-23 | MIT | 2 | oss lane to verify | PA11 |

## Findings (each with a source)
- KIT ROOT CAUSE: ui-builder.md has `tools: Read, Write, Edit, Glob, Grep, Bash, mcp__playwright__*` and no `skills:` field [PA10]. Claude Code docs: "To prevent a subagent from invoking skills entirely, omit `Skill` from the tools list" [PA7]. So the subagent that builds UI could not invoke Impeccable at all, and nothing was preloaded. The agent text "If the Impeccable skill is installed, use it" then silently falls back to DESIGN.md alone. Fix: add `skills:` preload (full content injected at startup) and/or `Skill` to tools. Not tested live.
- Same file: model sonnet, no reference images, no design plan or critique step; the check is "compare with DESIGN.md", so a bland DESIGN.md passes [PA10].
- kickoff uses /impeccable init and document for DESIGN.md [PA10]; `document` captures an existing visual system, so on a greenfield repo it has little to capture (inference) [PA2].
- Impeccable says it is strongest on existing interfaces; building new pages is its "harder mode" [PA2]. SKILL.md description covers design/redesign/critique/polish; it runs a setup script and loads playbooks, so reading it as plain text is not equivalent to invoking it [PA3].
- Impeccable plugin ships 5 agents and a hooks.json detector under plugin/ [PA4]. Its finish reviewer has no browser and reviews supplied captures [PA4].
- frontend-design names current AI defaults: cream+serif+terracotta, near-black+acid accent, broadsheet hairlines, identical SaaS cards, eyebrow labels/arrows; asks for a two-pass plan-then-build and screenshot self-critique; "the brief's own words always win" [PA1].
- Blog test (one author, Sonnet via claude -p, 2 briefs, 14 pages), default habits per page out of 6: none 5; impeccable 4; hallmark 3.5; frontend-design 3; taste-skill 1.25. Cost/time per page: none $0.27/60s; frontend-design $0.33/83s; hallmark $0.43/86s; taste $0.60/224s; impeccable $0.62/173s [PA9].
- Same test: banning defaults only moved Claude to its next default; a specific direction worked. All four skills auto-triggered in the main session. frontend-design reused one font pair across briefs. Copy stayed generic under every skill [PA9].
- Small benchmark (24 stars, 3 tasks): frontend-design 18/18 assertions vs 5/18 without; assertions largely mirror the skill's own rules, so weak evidence [PA12].
- Skill `description` + `when_to_use` is truncated at 1,536 characters in the listing; descriptions drive auto-invocation [PA13].
## Counter-evidence / problems found
- Skill linters favour their own house style (taste lint passed own pages, failed others; impeccable detector flagged impeccable pages most) [PA9].
- impeccable kept the default layout on one of two briefs [PA9]; its README images claiming improvement are self-reported [PA2].
- Star counts across these skills are very large for their age; treat stars as weak quality signal. taste-skill and impeccable run scripts on your machine [PA9].
- The kit's earlier research advised one design skill only and noted no quality comparison existed [PA10]; PA9 is a first, thin comparison.
## Gaps and suggested depth checks
- Live test: does ui-builder see Skill/Impeccable? Then A/B Sonnet vs Opus, taste-skill vs frontend-design, with and without reference screenshots.
- Model effect (Opus vs Sonnet) not tested by any source here.
- shadcn MCP, registries, 21st pricing/terms not verified.
- taste-skill body, scripts and network behaviour not audited; audit before adding.
- Whether plugin hooks fire on subagent edits: UNVERIFIED.
## Sources
- PA1 https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md — repo — 2026-12-24 — api
- PA2 https://github.com/pbakaus/impeccable — repo — 2026-12-24 — api
- PA3 https://github.com/pbakaus/impeccable/blob/main/.claude/skills/impeccable/SKILL.md — repo — 2026-12-24 — api
- PA4 https://github.com/pbakaus/impeccable/tree/main/plugin — repo — 2026-12-24 — api
- PA5 https://github.com/Leonxlnx/taste-skill — repo — 2026-12-24 — api
- PA6 https://github.com/Nutlope/hallmark — repo — 2026-12-24 — api
- PA7 https://code.claude.com/docs/en/sub-agents — docs — 2026-12-24 — fetch
- PA8 https://github.com/OneRedOak/claude-code-workflows/tree/main/design-review — repo — 2026-12-24 — api
- PA9 https://reposquare.com/claude-code-website-design-skill/ — blog — 2026-12-24 — fetch
- PA10 https://github.com/hellcat123git/hackathon-kit — repo — 2026-12-24 — local file read
- PA11 https://api.github.com/search/repositories — registry — 2026-12-24 — api
- PA12 https://github.com/dani-z/frontend-design-skill-benchmark — repo — 2026-12-24 — api
- PA13 https://code.claude.com/docs/en/skills — docs — 2026-12-24 — fetch
