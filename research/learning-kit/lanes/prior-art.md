# Lane: prior-art        Run: 2026-12-24   Calls used: 14/~15

## Questions
- Q1 What do Claude Code Learning/Explanatory styles and official plugins do, and how are they built — answered
- Q2 Tutor/Socratic/quiz/spaced-repetition skills and plugins — answered (shortlist; long tail not opened)
- Q3 Codex/Cursor/Copilot tutor rules — partly (Copilot answered; Cursor thin; Codex built-in equivalent unknown)
- Q4 Learn-a-codebase onboarding skills — answered
- Q5 Awesome lists for learning skills — unknown (none specific surfaced)

## Queries run
- gh search: socratic tutor skill / claude learning skill / learn codebase skill / tutor claude code / spaced repetition claude -> useful
- gh search: awesome ai learning skills / cursor tutor rules / socratic AGENTS.md / codebase onboarding skill / teach skill agent -> mostly noise, few hits
- gh search: copilot learning mode tutor / codex tutor skill / study mode coding agent -> useful
- exa: Claude Code learning output style plugin; output styles docs; Codex learning mode; Copilot/Cursor tutor; awesome tutor list
- gh tree/file/readme on the top repos

## Candidates
Stars and pushed dates come from live GitHub search API calls on 2026-12-24.
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| Built-in Learning / Explanatory styles | https://code.claude.com/docs/en/output-styles | Insight blocks; Learning also leaves TODO(human) for the user | n/a | n/a | product feature | 3 | dependency | PA1 |
| learning-output-style plugin | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/learning-output-style | SessionStart hook injecting learning + explanatory prompt | 50524 (whole repo) | 2026-12-21 | Apache-2.0 (repo meta; plugin has own LICENSE, not read) | 2 | reference only (built-in covers it) | PA2 PA3 |
| explanatory-output-style plugin | same repo, plugins/explanatory-output-style | SessionStart hook, insights only; README calls the style deprecated | 50524 (repo) | 2026-12-21 | as above | 1 | reference only | PA2 PA3 |
| mattpocock/skills `teach` | https://github.com/mattpocock/skills | Multi-session teaching workspace: MISSION.md, RESOURCES.md, learning-records/, HTML lessons, retrieval/spacing | 356513 | 2026-12-23 | MIT | 3 | fork base | PA4 |
| DrCatHicks/learning-opportunities | https://github.com/DrCatHicks/learning-opportunities | Optional 10-15 min exercises after architecture work; `orient` repo skill; post-commit hook; Claude + Codex plugins | 2653 | 2026-12-20 | CC-BY-4.0 | 3 | dependency (pin) | PA5 |
| ktaletsk/learn-codebase | https://github.com/ktaletsk/learn-codebase | Socratic codebase tutor, predict-first, .claude/learning-journal.md | 130 | 2026-10-18 | MIT | 3 | fork base | PA6 |
| kirilxd/claude-tutor | https://github.com/kirilxd/claude-tutor | Plugin: learn/quiz/review, SM-2, hooks, web dashboard (Node 18+) | 174 | 2026-07-20 | MIT | 2 | reference only | PA7 |
| mordor-forge/study-skill | https://github.com/mordor-forge/study-skill | Study tutor, FSRS scheduling (Go build), restart-safe state; v2 in progress | 56 | 2026-12-16 | none detected | 2 | reference only | PA8 |
| briannajzhang/personal-tutor | https://github.com/briannajzhang/personal-tutor | Courses, quizzes, history in ~/.personal-tutor (global, against our rule) | 17 | 2026-12-02 | Apache-2.0 | 2 | reference only | PA9 |
| Li-Evan/BloomTutor | https://github.com/Li-Evan/BloomTutor | Socratic adaptive tutor; skill plus web app | 390 | 2026-12-02 | MIT | 1 | reference only | PA10 |
| bevibing/tutor-skills | https://github.com/bevibing/tutor-skills | Docs/code to Obsidian vault, then quiz with concept tracking | 1478 | 2026-02-28 | MIT | 2 | reference only | PA11 |
| hluaguo/learn-faster-kit | https://github.com/hluaguo/learn-faster-kit | Coach with syllabi and spaced repetition; Python 3.12+; Codex less strict | 418 | 2026-08-04 | MIT | 2 | reference only | PA12 |
| ZeKaiNie/universal-examprep-skill | https://github.com/ZeKaiNie/universal-examprep-skill | Exam drill from own slides/past exams; cross-session memory | 715 | 2026-12-04 | MIT | 2 (exam mode) | reference only | PA13 |
| EricJujianZou/rederive | https://github.com/EricJujianZou/rederive | Learn a codebase by re-designing it from first principles | 2724 | 2026-11-19 | MIT | 2 | reference only | PA14 |
| mohi-devhub/antivibe | https://github.com/mohi-devhub/antivibe | Explains code into learning docs (explains more than it quizzes) | 1146 | 2026-07-31 | MIT | 1 | reference only | PA15 |
| Copilot learning-to-code instructions | https://docs.github.com/en/get-started/learning-to-code/setting-up-copilot-for-learning-to-code | copilot-instructions.md tutor prompt, inline completions off | n/a | n/a | docs | 1 | reference only | PA16 |

Seen in search only (not opened): DrCatHicks/learning-goal (298, CC-BY-4.0), SenmuuuuW/universal-diagnostic-tutor-skill (310, MIT), smashburger-dev/socratic-workshop (31, MIT), HYH926/smart-learn (52, MIT), Tasihi89/build-to-learn (90, MIT).

## Findings (each with a source)
- Claude Code now has built-in Explanatory and Learning output styles. Learning marks TODO(human), states Context / Your Task / Guidance, then stops and waits [PA1].
- Custom output styles are Markdown files in `.claude/output-styles` with `keep-coding-instructions`; plugins can ship them; a project can select one with `outputStyle` in settings [PA1]. So a kit can ship its own tutor style without a hook.
- The official plugins are only a SessionStart hook that prints `additionalContext` JSON [PA2][PA3].
- `teach` keeps all state in plain files in the workspace and distinguishes fluency from storage strength [PA4]. It says to never trust parametric knowledge and relies on gathered resources, which conflicts with our offline requirement [PA4].
- learning-opportunities enforces a hard stop after each question and caps at 2 exercises per session; its hook fires on `git commit` [PA5]. A PostToolUse(Bash) nudge is a reusable pattern.
- learn-codebase keeps a journal of confident vs. shaky knowledge inside the project [PA6].
- Copilot's official guidance is a plain instructions file, which is the portable fallback for Codex via AGENTS.md (inference) [PA16].

## Counter-evidence / problems found
- The plugin README calls Learning an "unshipped" style while current docs list it as built-in: the plugin README is stale [PA1][PA2].
- The plugin warns of extra token cost [PA2].
- Learning style and learning-opportunities teach only during coding work; neither covers learning a topic with no code [PA1][PA5] (inference).
- CC-BY-4.0 needs attribution and is unusual for code; study-skill has no detected license, so no copying [PA5][PA8].
- Claude-specific features (AskUserQuestion in learn-codebase, disable-model-invocation in teach) need fallbacks for Codex; teach uses frontmatter keys outside this repo's allowed list [PA4][PA6].

## Gaps and suggested depth checks
- Codex built-in learning mode: only `/personality` seen; learn.chatgpt.com is blocked by the session network policy (403), so UNVERIFIED either way.
- No dedicated awesome list for learning/tutor agent skills surfaced; MCP registry not queried.
- Cursor tutor rules: only a forum feature request and small repos.
- Read before forking: teach/LEARNING-RECORD-FORMAT.md, learn-codebase/JOURNAL-TEMPLATE.md, learning-opportunities PRINCIPLES.md.
- Read per-plugin LICENSE in claude-plugins-official.

## Sources
- PA1 https://code.claude.com/docs/en/output-styles — docs — 2026-12-24 — fetch
- PA2 https://github.com/anthropics/claude-plugins-official/blob/main/plugins/learning-output-style/README.md — docs — 2026-12-24 — search-snippet
- PA3 https://github.com/anthropics/claude-plugins-official — repo — 2026-12-24 — api
- PA4 https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md — repo — 2026-12-24 — api
- PA5..PA15 repo URLs as in the table — repo — 2026-12-24 — api
- PA16 https://docs.github.com/en/get-started/learning-to-code/setting-up-copilot-for-learning-to-code — docs — 2026-12-24 — fetch
