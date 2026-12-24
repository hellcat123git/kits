# Adding a kit

1. **Research first.** Run the research kit in this repo: "research what already exists for a <scenario> kit for AI
   agents". Put the report under `research/` and decide build / reuse / compose.
2. Create `kits/<name>/` with `kit.json`, `instructions.md` (≤15 lines, goes into AGENTS.md), `skills/<skill>/SKILL.md`
   (+ `references/`, `scripts/`), and `agents/<agent>.md` (Claude Code subagents: `name`, `description`, `tools`,
   `model`, `maxTurns`; give each a short output contract). Optional `output-styles/<name>.md` (Claude Code output
   styles: `name`, `description`, `keep-coding-instructions`) listed in `output_styles`.
3. Skill descriptions say WHAT and WHEN (trigger phrases), under 1024 characters. Ops-only skills that should never
   auto-trigger belong in a project's own `.claude/skills` with `disable-model-invocation: true`, not in portable kits.
4. Pin every third-party thing in `pins.json` (exact version or 40-char SHA). No `@latest`, no `curl | sh`.
5. Add the kit to `kits/index.json` (`name, type, path, summary, use_when, status`).
6. Existing kit in its own repo? Register it as `type: external` with `repo`, `ref`, `sha`, `entry` and add a matching
   `github-branch` pin with `scan: true`.
7. `bash tests/run-all.sh`, then try `scripts/kits plan <name> --target /tmp/x` and a real install in a scratch repo.
8. CHANGELOG entry; bump `VERSION` if releasing.
