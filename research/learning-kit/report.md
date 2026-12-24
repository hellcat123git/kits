# Learning kit: what exists and what to build (2026-12-24)

## TL;DR
**COMPOSE.** No existing setup covers all four learning modes (topic, language/framework, codebase, exam drill) with files-only
state and evidence-based tutoring rules. Build a small kit that turns on Claude Code's own tutoring hooks (a project output
style), and borrow proven patterns: mission + learning records from `teach` (MIT) [PA4], the confident/shaky journal and
Socratic question patterns from `learn-codebase` (MIT) [PA6], hard stops and short exercises from `learning-opportunities`
(CC-BY-4.0, ideas only) [PA5], FSRS scheduling via `py-fsrs` 6.3.4 (MIT) [OS1], Obsidian card syntax with Anki export [OS4, OS5],
and the rustlings exercise contract [OS9].

## The evidence that shapes the design
| Finding | Source | Kit rule |
|---|---|---|
| Unguarded GPT-4: practice +48%, unaided exam −17%; hint-only tutor: practice +127%, exam ≈ control (reanalysis: harm −5.4 pts, p=0.059) | CM1, CM2, CM14 (partly snippets) | Hints, never the answer first; measure unaided |
| Designed AI tutor beat active-learning class, effect 0.63 (N=194) | CM3 (snippet) | Structured tutor: attempt → feedback → next step |
| Engineers delegating to AI scored 50% vs 67% on a later quiz; conceptual questions and explanation scored higher | CM5 | Learner writes/debugs; explain-back after any agent-written code |
| Worked examples help novices, then fade | CM9, CM15 | Worked example only when stuck, then faded examples |
| LLM tutors capitulate under pushback and hallucinate | CM7, CM8, RK | Re-verify under pushback; check against a reference solution or docs; cite |
| Retrieval + spacing beat re-reading | CM1, CM9 | Spaced review queue (FSRS), quizzes in a fresh context |

## Candidates
| Item | What we take | License | Label |
|---|---|---|---|
| Claude Code built-in Learning/Explanatory styles; project `.claude/output-styles/` [PA1] | ship a `tutor` output style | built-in | use |
| claude-plugins-official learning-output-style [PA2] | SessionStart-hook idea only | Apache-2.0 | reference |
| mattpocock/skills `teach` @688f28b [PA4, RK1] | MISSION + numbered learning records idea | MIT | reference (own text) |
| ktaletsk/learn-codebase @06534bc [PA6] | journal (confident/learning/explore), predict-first, 6 question types | MIT | reference (own text) |
| DrCatHicks/learning-opportunities @2dee72c [PA5, RK3] | one question then stop; ≤2 exercises a session | CC-BY-4.0 | ideas, credited |
| kirilxd/claude-tutor, mordor-forge/study-skill [PA7, PA8] | – (global state / no license) | MIT / none | reference only |
| py-fsrs `fsrs==6.3.4` [OS1] | scheduler, run via `uv run --with` (nothing installed in the project) | MIT | dependency (pinned) |
| obsidian-spaced-repetition syntax, Anki TSV headers [OS4, OS5] | card format + export | MIT (syntax) | format |
| rustlings / exercism [OS9, OS10] | stub + tests + hints + hidden solution | MIT | format |
| CodeTour `.tour`, repomix 1.19.0, anki-mcp-server 0.28.1 [OS11-OS14] | optional extras | MIT | optional, not installed |

## Recommendation (kit shape)
- `tutor` skill (modes: topic, language/framework, exam/interview) + `learn-codebase` skill.
- `quiz-maker` agent (fresh context, unaided quizzes, grading against references) and `fact-checker` agent (checks explanations
  against official docs / source).
- `tutor` output style (Claude Code), AGENTS.md block for Codex (no learning mode found for Codex: UNVERIFIED [RK13]).
- State in `learning/` (gitignored by default for privacy [RK]): MISSION.md, records/, log.md, cards/, review.json, exercises/.

## Install risk
Low: no third-party skill or hook is installed; only `fsrs` from PyPI at an exact version, run in an isolated uv env.
`learning-opportunities` runs a post-commit hook and claude-tutor writes global state [RK4, RK6], so neither is installed.

## Coverage
Lanes: prior-art (14 calls), oss (12), community (14), risks (11), depth wave (2). Queries are listed in each lane file.
