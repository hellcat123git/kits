# Changelog

CalVer: `YYYY.M.PATCH`. Each entry says what it was checked against.

## Unreleased
### Changed
- `learning` kit `tutor` skill: 3-5 question diagnostic, 0-5 mastery levels with a progress map and a final assessment,
  after Jane Street's `socratic-tutor` (`research/socratic-tutor/report.md`, checked 2027-01-01).
### Added
- `learning` kit (beta), built from `research/learning-kit/` (COMPOSE): `tutor` skill (hint ladder, attempt-first,
  explain-back, exercises with tests and hidden solutions, quizzes, drill, FSRS review queue via pinned `fsrs==6.3.4` with a
  Leitner fallback, Anki TSV export), `learn-codebase` skill, `quiz-maker` and `fact-checker` subagents, `tutor` output style.
  Learner data in `learning/`, gitignored by default.
- `content` kit (beta), built from deep research in `research/content-kit/` (COMPOSE): `write` skill (interview-first
  workflow, critique-first edits, precedence rules, advice check, channel formats with dated sources, video script
  structure, Diátaxis + style cheat sheet), `voice` skill + `voice_stats.py`, vendored `humanizer` v5.0.2 (MIT, pinned
  772ddef), `editor` and `claim-checker` agents, `lint.sh` (Vale 3.33.1 + write-good/Readability/ai-tells, markdownlint-cli2
  0.25.0, TODO check, optional lychee) and `count.py` (X-weighted length, LinkedIn/YouTube limits, chapter check).
  Fixes from a scripted writing session (thread separators, edit-only and short-piece paths, no-subagent fallback, lint noise).
- `shorts` kit (beta), built from `research/shorts-quality/` and `research/youtube-pipeline/`: `shorts-director` skill
  (12-step directed workflow with human gates; `director.js` runtime: camera rig over depth layers, lookAt/push/drift/
  zoomThrough, word-timed captions, state-change helpers; 8 locked style presets; `storyboard_lint.py`, per-beat
  `voice.py` (Kokoro via HyperFrames 0.10.68), `mix.py` (SFX at stressed words, ducking, two-pass -14 LUFS),
  `gates.py` (HyperFrames check with craft findings escalated, then freeze/black/loudness/per-beat motion on the MP4),
  `snap.sh`, `sheet.py`, `review.py`, `upload.py` (private by default, dry run unless `--yes`), generated SFX),
  `shorts-critic` and `shorts-fact-checker` agents, worked example `cold-battery`.
- Shorts kit after 4 critic rounds on the example (score 6 → 11/15): chunked rendering with per-chunk timeout/retry,
  synthesized SFX library + ambience beds (`sfx.py`), voice chain and sidechain ducking (`mix.py`), `-2 dBTP` AAC
  headroom, `critique/decisions.md` for human-locked choices, every sheet listed in `sheets/index.json`.
- `hackathon` kit pin 8d3f74b → c261204 (merged hellcat123git/hackathon-kit#1: team size setup, lanes, handoff check).
  Diff reviewed by hand; SkillSpector not available in this session (UNVERIFIED scan).
- Validator: `versions.env` must match `pins.json` (shorts toolchain).
- Context: AGENTS.md/CLAUDE.md kit list and shorts notes, ARCHITECTURE (per-project toolchains, gates → critic → human),
  MONTHLY + `refresh-kits` step for shorts pins, 3 media candidates in CANDIDATES.md, research OVERVIEW status.
- Installer: `output_styles` in kit.json → `.claude/output-styles/`. Validator checks them.
- Tests: kits CLI 68 cases (shorts install, scaffold, storyboard lint accepts the example and rejects a slideshow);
  earlier: 60 cases (learning and content installs side by side, review queue, Anki export, Codex target, length and voice checks).

## 2026.12.0 - 2026-12-24
Checked against: Claude Code 2.1.357, Codex CLI 0.180.0 (experimental), SkillSpector 2.14.0.

### Added
- `research` kit: `tech-research` skill (probe → brief → plan → scouts → reflect → report → verify; quick/standard/deep
  effort; stop rules; scouts sequential by default), `github-scout` skill, `research-scout` and `research-verifier`
  subagents, keyless scripts `gh-scout.sh` (search/meta/score/code/readme/tree/tags), `web.sh` (Exa, DeepWiki,
  HN, YouTube, npm, PyPI, MCP registry, Jina) and `probe.sh`. All recipes live-tested 2026-12-24.
- `hackathon` kit registered as an external kit (hellcat123git/hackathon-kit @ 8d3f74b; now c261204).
- `scripts/kits`: list, show, plan, install, doctor, status, check, sync (keeps local edits; `--merge` 3-way), uninstall.
  Claude Code and Codex (`.agents/skills`, experimental) targets.
- Daily update-check SessionStart hook for installed projects.
- Monthly refresh: `pins.json`, `scripts/check-drift.py` (+ `--lint`), GitHub workflow, `refresh-kits` skill.
- Tests: installer (43 cases), manifest/skill validation, lint, shellcheck.
- Research notes: `research/OVERVIEW.md`, `research/raw/01-13`, `research/recipes/`.

### UNVERIFIED
- Codex skill folder `.agents/skills` and Codex MCP config (official docs were not reachable).
- Exa keyless rate limit (observed to throttle after ~7-11 calls in a burst).
