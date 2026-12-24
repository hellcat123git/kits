# kits

Scenario kits for AI coding agents. Give this repo to Claude Code (or Codex) and say what you're doing:
*"set up my project for research"*, *"set me up for a hackathon"*. The agent reads `AGENTS.md`, picks the right
kit, shows you a plan, installs skills, subagents and instructions into **your project only**, and checks
that the tools it needs are there. A monthly job keeps the kits current, and installed projects can pull updates
without losing their own edits.

| Kit | What you get | Status |
|---|---|---|
| **research** | `tech-research` (lead + scouts workflow → cited report), `github-scout` (cheap repo discovery and scoring), scout and verifier subagents, keyless web/GitHub/HN/DeepWiki/Exa/YouTube scripts | stable · Claude Code; Codex experimental |
| **learning** | `tutor` (hints before answers, exercises with tests, explain-back, quizzes, spaced-review flashcards with FSRS and Anki export; modes: start, learn, build, exercise, quiz, review, drill), `learn-codebase` (Socratic onboarding with a journal), `quiz-maker` and `fact-checker` subagents, a `tutor` output style. Progress in `learning/` (private, gitignored) | beta · Claude Code; Codex experimental |
| **content** | `write` (brief → interview → outline → draft → critique-first edit → fresh reader → claim check → channel format; blog, docs, newsletter, X/LinkedIn, video script, repurpose), `voice` (evidence-backed profile from your samples + drift check), `humanizer` (vendored, MIT), `editor` and `claim-checker` subagents, pinned Vale + markdownlint lint and an X/LinkedIn/YouTube length checker. Never publishes | beta · Claude Code; Codex experimental |
| **shorts** | `shorts-director` (brief → 3 storylines → A/V storyboard where the voice is the clock → style picked and locked as numbers from 8 presets → per-beat Kokoro voice → composition on one GSAP timeline with a camera rig over parallax depth layers → word-synced captions + timed SFX, -14 LUFS mix → measured gates → contact sheets → fresh `shorts-critic` → review page → private YouTube upload), `shorts-fact-checker`. Free, local (HyperFrames, FFmpeg). Never uploads without approval | beta · Claude Code; Codex experimental |
| **hackathon** | [hackathon-kit](https://github.com/hellcat123git/hackathon-kit): team setup by size and roles, lanes, API contract, model-routed subagents, safety hooks, demo/pitch/submit | external, pinned by commit |

## Quick start

```bash
git clone https://github.com/hellcat123git/kits ~/kits
```

Then, in your project, start your agent and say: **"read ~/kits/AGENTS.md and set this project up for research"**.

Or by hand:

```bash
~/kits/scripts/kits list
```

```bash
~/kits/scripts/kits plan research --target .
```

```bash
~/kits/scripts/kits install research --target . --yes
```

Then restart the agent session and ask, for example: *"research what already exists for a hackathon kit for AI agents"*.
The report lands in `research/<topic>/report.md`.

## Commands

| Command | Does |
|---|---|
| `kits list` / `kits show KIT` | what's available, what a kit contains (skills, agents, tools, keys, hosts) |
| `kits plan KIT --target DIR` | dry run: every file, managed section and hook it would write |
| `kits install KIT --target DIR [--harness claude\|codex\|both] [--with-mcp]` | install into a project |
| `kits doctor KIT` | missing CLI tools and optional API keys, with install commands |
| `kits status --target DIR` | installed kits and which files you edited |
| `kits check --target DIR` | newer release available? (exit 10 = yes) |
| `kits sync --target DIR [--dry-run] [--merge]` | update; files you edited are kept and the new version is written next to them as `*.kits-new` (or 3-way merged with `--merge`) |
| `kits uninstall KIT --target DIR` | remove what kits installed, keep what you edited |

What gets written into a project: `.claude/skills/…`, `.claude/agents/…` (or `.agents/skills/…` for Codex),
a managed section in `AGENTS.md`, `@AGENTS.md` in `CLAUDE.md`, an optional `.mcp.json` entry, a once-a-day
update check hook (`.kits/check-update.sh`; turn off with `--no-hook` or `KITS_NO_CHECK=1`), and `kits.lock`
(versions and file hashes).

## Staying current

AI tooling changes monthly, so this repo does too (CalVer releases: `2026.12.0`, `2027.1.0`, …):

1. **Monthly refresh** (`.github/workflows/monthly-refresh.yml`, 1st of each month): `scripts/check-drift.py`
   compares `pins.json` (Claude Code, Codex, MCP endpoints, external kits, third-party plugins, tools) with
   npm/PyPI/git. If nothing changed, it stops at zero cost. Otherwise Claude reads the changelogs, bumps
   pins, scans third-party changes with SkillSpector, runs the tests and opens a PR. A human merges and tags.
2. **Projects update themselves**: the hook tells the agent when a newer release exists; `kits sync` applies
   it and never overwrites your edits.
3. **External kits** (hackathon-kit) are pinned by commit and only move after review in that monthly PR.

Setup for the monthly job: add `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` as an Actions secret
(optional `KITS_BOT_TOKEN` so CI runs on the bot's PRs). See `docs/MONTHLY.md`.

## Repo layout

```
AGENTS.md / CLAUDE.md      how an agent uses this repo (CLAUDE.md just imports AGENTS.md)
kits/index.json            registry of kits (name, summary, when to use, external pins)
kits/research/             kit.json, instructions.md, skills/, agents/
kits/learning/             kit.json, instructions.md, skills/, agents/, output-styles/
kits/content/              kit.json, instructions.md, skills/, agents/
kits/shorts/               kit.json, instructions.md, skills/shorts-director/ (runtime, styles, scripts, examples), agents/
scripts/kits               installer / updater (Python 3, stdlib only)
scripts/check-drift.py     monthly drift check against pins.json
scripts/check-update.sh    the daily update-check hook copied into projects
pins.json                  every upstream thing we depend on, pinned
.claude/skills/refresh-kits  monthly maintenance skill (used by the workflow)
research/                  the research behind the kits (OVERVIEW.md + raw notes + recipes)
docs/                      architecture, adding a kit, monthly checklist, candidate tools
tests/                     run-all.sh (installer tests, manifest validation, lint, shellcheck)
```

## Safety

Installs only into the project you choose; previews first; keeps your edits; pins third-party things; treats
web content as data. The research kit never installs or runs code from repos it researches, and recommends
scanning third-party skills (NVIDIA SkillSpector) before installing them. December 2026 saw thousands of
malicious skills published to a public leaderboard, so leaderboard rank is not used as a quality signal.
