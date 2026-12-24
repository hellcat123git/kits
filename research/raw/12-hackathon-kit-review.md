# Review: hellcat123git/hackathon-kit (the user's existing kit)

Reviewed 2026-12-24 at commit 8d3f74b (last push 2026-11-30). Private repo, 71 files, ~690 KB.

## What it is
Generic Claude Code tooling for a **two-person hackathon team** (frontend lane + backend lane, two Claude accounts) that builds one product in parallel through a shared OpenAPI contract. No product code (keeps it legal under MLH-style "start from scratch" rules). Installed into ONE repo per event; nothing global.

## Inventory
- `BOOTSTRAP.md`: instructions for Claude: check git, ask lane + contract owner, dry-run preview, ask before plugins, install, commit, restart.
- `CLAUDE.md` (≤150 lines): lanes, model-routing table, delegation rules, phases, commands, "Never" list.
- 8 skills, all user-invoked ops (`/kickoff /contract /sync /checkpoint /demo-check /pitch /submit /escalate`).
- 10 subagents routed by model tier: haiku (explorer, test-runner, log-summarizer), sonnet (reviewer, ui-builder, demo-verifier, writer), opus (architect, security-reviewer, escalation-debugger). Strict "output contracts" (e.g. explorer returns ≤20 lines `path:line — fact`).
- 8 hooks with tests (`tests/hooks.test.sh`): lane guard, contract guard, secrets guard, dangerous-bash guard, post-edit format/typecheck, stop check, session-start.
- Statusline: role, branch, model, context %, cost, time-to-freeze.
- `.mcp.json`: Playwright + Context7 only.
- Scripts: `install-into.sh` (copy-if-missing, `--dry-run`, `--force`, single labeled commit), `new-project.sh`, `install-third-party.sh` (ponytail, superpowers, impeccable at project/local scope; graphify, RTK opt-in), `setup.sh`, `gh-labels.sh`.
- Docs: COORDINATION, TIMELINE, DEMO, RULES_CHECK, TOKEN_ECONOMY, DESIGN, PRODUCT_PATTERNS, MODEL_ROUTING_PRODUCT, SYSTEM_PLAN, KIT_CHANGELOG.
- Its own research: "Winning hackathon playbook" and "Prebuilt hackathon agent systems" (rules regimes, config packs, orchestration, winner architectures), with sources.

## Verdict
It is already a mature, opinionated **hackathon kit**: further along than anything round 1 found (Stackathon is archived with 0 stars). Don't rebuild it. **Register it in `kits` as the hackathon kit**, and have the monthly updater refresh it too.

Integration options:
1. **External kit, pinned (recommended now):** `kits/index.yaml` entry with `source: github:hellcat123git/hackathon-kit@<sha>` and `entry: BOOTSTRAP.md`. The kits installer clones at the pinned SHA and hands off to its BOOTSTRAP.md. The monthly update bumps the SHA after checks pass. The kit keeps its own history and tests.
2. Later, optionally move it into `kits/hackathon/` (git subtree) once the shared installer and manifest format are stable.

## Patterns to adopt across ALL kits (borrowed from hackathon-kit)
1. **BOOTSTRAP.md for the agent**, README for humans. Short numbered steps; ask only the questions that matter; dry-run preview before anything is written.
2. **Repo-scoped by default, nothing global**; machine-wide tools strictly opt-in and labeled.
3. **Copy-if-missing installer** with `--dry-run`, `--force`, `--no-commit`, one labeled commit.
4. **"Checked against Claude Code X.Y.Z on DATE" changelog** (`KIT_CHANGELOG.md`) listing deviations and unverified items. This is exactly what the monthly update should refresh.
5. **Model-routed subagents with output contracts** (haiku for search/tests/logs, sonnet for build/review, opus for architecture/escalation) plus an escalation ladder.
6. **Ops skills are `disable-model-invocation: true`** so they cost no per-turn context; CLAUDE.md ≤150 lines; ≤5 MCP servers.
7. **Hooks with a test script**; deny rules as a second safety layer.
8. **Third-party tools installed from official sources, never vendored**, with source URLs and "checked on" dates in the script header.

## Gaps worth fixing in hackathon-kit (later, in that repo)
- Third-party plugins install at `@latest`/marketplace head. Pin to versions/SHAs given the Dec 2026 skills.sh malware campaign (see 09).
- Assumes exactly 2 people/2 lanes. A solo mode would widen its use.
- No AGENTS.md, so it's Claude-only. Fine for now; the kits generator can add Codex output later.
- No scheduled self-update; it would join the kits monthly update.
