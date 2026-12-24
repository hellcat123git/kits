# Lane: risks        Run: 2026-12-24   Calls used: ~11/~10

## Questions
- Q1 Licenses and borrowing terms, pins — answered
- Q2 Supply chain: age/stars, advisories, hooks/scripts — partly (advisory databases unreachable)
- Q3 Learning-specific risks — answered (evidence reused from community lane)
- Q4 Codex learning mode — partly (search summary only; primary page redirects to a blocked host)

## Queries run
- gh score (9 repos), git ls-remote HEAD (9), LICENSE/hook/script raw reads, gh tree
- exa-fetch github.com/mattpocock/skills -> 342837 stars (cached page), MIT, created 2026-02-03
- npm registry ts-fsrs 5.4.2 / 6.0.1 -> useful
- OSV api -> blocked by proxy (403); GitHub advisories api -> 403
- WebSearch: Codex CLI personality learning mode (developers.openai.com); mattpocock skills security advisory
- WebFetch config-reference.md -> redirect to learn.chatgpt.com (blocked earlier, not retried); codex-manual.md download returned 15 bytes

## Candidates (licenses and pins; SHA = default-branch HEAD on 2026-12-24)
| name | link | stars | created | pushed | license | terms for us | SHA | install risk | evidence |
|---|---|---|---|---|---|---|---|---|---|
| mattpocock/skills | https://github.com/mattpocock/skills | 356518 | 2026-02-03 | 2026-12-23 | MIT (LICENSE read) | copy/adapt; keep "Copyright (c) 2026 Matt Pocock" + permission text | 688f28b1fffc493a91d0d92f4a41ec1a8a853194 | low for `teach` (markdown only) | RK1 RK2 |
| DrCatHicks/learning-opportunities | https://github.com/DrCatHicks/learning-opportunities | 2653 | 2026-02-07 | 2026-12-20 | CC-BY-4.0 | adapt with attribution (below) | 2dee72c8c4a2640d1f8031b1eb3cf534b91b0a93 | low-medium: PostToolUse bash hook | RK3 RK4 |
| ktaletsk/learn-codebase | https://github.com/ktaletsk/learn-codebase | 130 | 2026-01-23 | 2026-10-18 | MIT (LICENSE read) | keep "Copyright (c) 2026 Konstantin Taletskiy" + permission text | 06534bcba81ad14159b372cf4f636abc04d2fe66 | low: no hooks/scripts in tree | RK5 |
| kirilxd/claude-tutor | https://github.com/kirilxd/claude-tutor | 174 | 2026-04-07 | 2026-07-20 | MIT (LICENSE read) | reference only; keep notice if copied | ce194694eca994a50a2dbbd9233c71ec0eee8e85 | medium: 2 node hooks, web server, global state | RK6 |
| mordor-forge/study-skill | https://github.com/mordor-forge/study-skill | 56 | 2026-04-04 | 2026-12-16 | none (no root LICENSE, API null) | reference only, copy nothing | 4a2ae45945a419dc84fbae58d0312962d5896de8 | medium: builds Go binary, uv run Python | RK7 |
| ts-fsrs | https://github.com/open-spaced-repetition/ts-fsrs | 928 | 2023-03-05 | 2026-12-24 | MIT | dependency or vendor with notice | 706df200e3f14bf3abe4a3e083b9d08a71652aa0 (HEAD, not the 5.4.2 tag) | low: no deps or install scripts in 5.4.2 | RK8 |
| obsidian-spaced-repetition | https://github.com/st3v3nmw/obsidian-spaced-repetition | 2644 | 2021-01-30 | 2026-12-23 | MIT | syntax only, no code copied | ff3cbf323459e29e691815c1d04dc4d3c72555dc | n/a | RK9 |
| anthropics/claude-plugins-official learning-output-style | https://github.com/anthropics/claude-plugins-official | 50525 | 2025-11-20 | 2026-12-21 | Apache-2.0 (plugin LICENSE read) | adapt: include license, mark changes, keep notices | c9308d8f85c0dd11919e9c9620743e5246980241 | low: SessionStart prints static JSON (script head read) | RK10 |
| anthropics/claude-code | https://github.com/anthropics/claude-code | 160280 | 2025-02-22 | 2026-12-24 | "All rights reserved", Commercial Terms | do not copy | ff48a07d3757af172f872b73df0d97143f0330d9 | n/a | RK11 |

## Findings (each with a source)
- Star count: the API gives 356518 and a separately served repo page gives 342837, forks 30193, created 2026-02-03. So the figure is what GitHub reports, not a lane error. Whether the stars are organic is UNVERIFIED. Not under the 60-day flag; do not use stars as a quality signal [RK1].
- CC-BY-4.0 s.3(a) when sharing adapted text: name the creator (Dr. Cat Hicks), keep any copyright notice, refer to the license and its warranty disclaimer, link the source, state that we modified it, link https://creativecommons.org/licenses/by/4.0/; no implied endorsement; our license on the adaptation must not block recipients from complying [RK3]. A NOTICE block in the kit plus a header in the adapted file is enough (inference).
- The same README says its measures are CC-BY-SA 4.0 (share-alike): do not copy those [RK3].
- learning-opportunities hook: reads the tool JSON on stdin, greps for git commit, writes a counter in ${TMPDIR:-/tmp}/lo_auto_<session>.state, prints a suggestion, max 2 per session. No network in the lines read. The Codex variant runs the script from ${CODEX_HOME}/plugins/cache/.../1.0.2/, so it only works as a globally installed Codex plugin [RK4].
- claude-tutor: SessionStart reads ~/.claude/learning/*.json; PreToolUse on Write|Edit blocks some writes and forces data into ~/.claude/learning (against our project-only rule). Dashboard is Express with app.listen(PORT) and no host argument, so likely reachable from the LAN (inference from Node default; api.js not read), and runs `open` on macOS [RK6].
- study-skill: Makefile runs uv and go build; skill reads ~/.config/study/book-catalog.json [RK7].
- mattpocock `teach`: folder has only markdown and agents/openai.yaml. Elsewhere the repo has shell scripts. It writes MISSION.md, lessons/, learning-records/ into the current directory and tries to open HTML via a command [RK2]. Third-party scanners (Snyk on skills.sh, Mondoo) rate a different skill in the repo (setup/GitHub-issue reading) medium for indirect prompt injection; no maintainer advisory found (search summary) [RK12].
- ts-fsrs 5.4.2: Node >=20, no dependencies, no install scripts, MIT. 6.0.1: Node >=24, depends on srs-kit 1.0.1. Pin 5.4.2 exactly; the kit must check the Node version and degrade to a simple interval rule without Node (inference) [RK8].
- Privacy: learn-codebase writes .claude/learning-journal.md and its own repo gitignores learning-journal.md [RK5], but that ignore does not carry to the user's project (inference). Kit should gitignore its profile/progress paths by default (scripts/kits already supports a `gitignore` manifest key), keep them free of names/employer details, and let the user opt in to committing (inference).
- Over-reliance: attempt-first, hint ladder, unaided check; evidence in community lane [CM1][CM5]. Exam-harm size is analysis-sensitive [CM14].
- Hallucination: cite repo file:line or official docs, say when unsure, run the reference solution and tests before giving an exercise or judging an answer (inference from [CM1][OS10]).
- Sycophancy: re-verify under pushback; do not concede on insistence; no unearned praise [CM7][CM8].
- Codex: search of developers.openai.com surfaced no learning/explanatory mode; summary says /personality was removed and friendly/pragmatic no longer change style, with developer_instructions / model_instructions_file as config options [RK13] (search summary, page not read: UNVERIFIED). Ship tutor behavior as skill + AGENTS.md section. This updates the prior-art note that /personality was seen.

## Counter-evidence / problems found
- learning-opportunities hook regex can match non-commit commands mentioning git commit (the script says so) [RK4].
- Project-level state conflicts with cross-project learner profiles; upstream tools solve it with global folders, which our rules forbid.

## Gaps and suggested depth checks
- No advisory database reachable (api.osv.dev, GitHub advisories): advisories UNVERIFIED for all candidates.
- No static scan run (SkillSpector not installed, per rules); recommend it before pinning.
- Not read: claude-tutor api.js and enforce-paths.js tail; study-skill scripts; full learning-output-style session-start.sh; commit history / force-pushes.
- Codex config reference page not readable.
- anthropics/claude-code tree showed no output-style or learn plugin paths; the plugins live in claude-plugins-official.

## Sources
- RK1 https://github.com/mattpocock/skills — repo — 2026-12-24 — api
- RK2 https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md — repo — 2026-12-24 — api
- RK3 https://github.com/DrCatHicks/learning-opportunities/blob/main/LICENSE — repo — 2026-12-24 — api
- RK4 https://github.com/DrCatHicks/learning-opportunities/blob/main/learning-opportunities-auto/hooks/post-tool-use.sh — repo — 2026-12-24 — api
- RK5 https://github.com/ktaletsk/learn-codebase — repo — 2026-12-24 — api
- RK6 https://github.com/kirilxd/claude-tutor — repo — 2026-12-24 — api
- RK7 https://github.com/mordor-forge/study-skill — repo — 2026-12-24 — api
- RK8 https://registry.npmjs.org/ts-fsrs/5.4.2 — registry — 2026-12-24 — api
- RK9 https://github.com/st3v3nmw/obsidian-spaced-repetition — repo — 2026-12-24 — api
- RK10 https://github.com/anthropics/claude-plugins-official/tree/main/plugins/learning-output-style — repo — 2026-12-24 — api
- RK11 https://github.com/anthropics/claude-code/blob/main/LICENSE.md — repo — 2026-12-24 — api
- RK12 https://skills.sh/mattpocock/skills/setup-matt-pocock-skills/security/snyk — docs — 2026-12-24 — search-snippet
- RK13 https://developers.openai.com/codex/config-reference — docs — 2026-12-24 — search-snippet
