# Changelog

CalVer: `YYYY.M.PATCH`. Each entry says what it was checked against.

## Unreleased
### Added
- `learning` kit (beta), built from `research/learning-kit/` (COMPOSE): `tutor` skill (hint ladder, attempt-first,
  explain-back, exercises with tests and hidden solutions, quizzes, drill, FSRS review queue via pinned `fsrs==6.3.4` with a
  Leitner fallback, Anki TSV export), `learn-codebase` skill, `quiz-maker` and `fact-checker` subagents, `tutor` output style.
  Learner data in `learning/`, gitignored by default.
- Installer: `output_styles` in kit.json → `.claude/output-styles/`. Validator checks them.
- Tests: kits CLI 53 cases (learning install, review queue, Anki export, Codex target).

## 2026.12.0 - 2026-12-24
Checked against: Claude Code 2.1.357, Codex CLI 0.180.0 (experimental), SkillSpector 2.14.0.

### Added
- `research` kit: `tech-research` skill (probe → brief → plan → scouts → reflect → report → verify; quick/standard/deep
  effort; stop rules; scouts sequential by default), `github-scout` skill, `research-scout` and `research-verifier`
  subagents, keyless scripts `gh-scout.sh` (search/meta/score/code/readme/tree/tags), `web.sh` (Exa, DeepWiki,
  HN, YouTube, npm, PyPI, MCP registry, Jina) and `probe.sh`. All recipes live-tested 2026-12-24.
- `hackathon` kit registered as an external kit (hellcat123git/hackathon-kit @ 8d3f74b).
- `scripts/kits`: list, show, plan, install, doctor, status, check, sync (keeps local edits; `--merge` 3-way), uninstall.
  Claude Code and Codex (`.agents/skills`, experimental) targets.
- Daily update-check SessionStart hook for installed projects.
- Monthly refresh: `pins.json`, `scripts/check-drift.py` (+ `--lint`), GitHub workflow, `refresh-kits` skill.
- Tests: installer (43 cases), manifest/skill validation, lint, shellcheck.
- Research notes: `research/OVERVIEW.md`, `research/raw/01-13`, `research/recipes/`.

### UNVERIFIED
- Codex skill folder `.agents/skills` and Codex MCP config (official docs were not reachable).
- Exa keyless rate limit (observed to throttle after ~7-11 calls in a burst).
