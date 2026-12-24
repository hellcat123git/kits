# Monthly refresh

## Automatic (1st of each month, 05:23 UTC)
`.github/workflows/monthly-refresh.yml`:
1. `python3 scripts/check-drift.py --out drift` (free): compares every entry in `pins.json` with npm, PyPI and git;
   checks MCP endpoints respond; slices the Claude Code changelog; flags `pins.json` older than 40 days.
2. Only if something drifted: Claude (Sonnet, max 40 turns, strict tool allowlist) runs the `refresh-kits` skill and
   opens ONE PR. It never merges and cannot edit workflows.
3. You review, merge, then tag: `git tag v$(cat VERSION) && git push --tags`. Installed projects see the new tag
   within a day (update-check hook) and update with `kits sync`.

**One-time setup:** repo Settings → Secrets → Actions: `ANTHROPIC_API_KEY` (API billing) or `CLAUDE_CODE_OAUTH_TOKEN`
(from `claude setup-token`, uses your Claude subscription). Optional `KITS_BOT_TOKEN` (fine-grained PAT with
contents + pull requests write) so CI runs on the bot's PR. Install the Claude GitHub app (`/install-github-app`).
Protect `main` (required review). Manual run: Actions → Monthly kit refresh → Run workflow (tick "force").

Alternative without GitHub Actions: a Claude Code scheduled task (or just you, monthly) running
`/refresh-kits` in this repo.

## Checklist (PR template)
1. Every drift row is bumped or listed under "Held back" with a reason.
2. Claude Code changelog slice read; changes to skills, subagents, hooks, settings/permissions, `.mcp.json`, plugins,
   CLAUDE.md/AGENTS.md handling reflected in kits and `research/raw/08-build-reference-claude-codex.md`.
3. Codex: version, AGENTS.md handling, skills folder rechecked (still experimental).
4. MCP endpoints alive; ≤3 MCP servers per kit.
5. External kits: diff of SKILL.md/agents/hooks/scripts/settings reviewed + SkillSpector clean before bumping the SHA
   (in both `pins.json` and `kits/index.json`).
6. Up to 5 new candidate tools added to `docs/CANDIDATES.md` (never auto-added to a kit).
7. `bash tests/run-all.sh` green; `python3 scripts/check-drift.py --lint` clean.
8. `VERSION`, changed `kit.json` versions, `pins.json` `checked_at`/`checked_against`, CHANGELOG entry.
9. Prune instructions the agents now handle natively (`/doctor prompt-audit` in Claude Code).
10. Shorts kit: bump HyperFrames/GSAP/Kokoro/fontsource in `pins.json` **and** `scripts/versions.env` together; read the
    HyperFrames changelog for `check`/`render`/`tts` flag changes, the skills-install default and telemetry; smoke test
    `new.sh` + `art.py` + `gates.py --pre` on `examples/cold-battery`. Recheck the dated facts in
    `references/publish.md` (YPP thresholds, AI disclosure rules, API quota) and `references/assets.md` (model licences).
