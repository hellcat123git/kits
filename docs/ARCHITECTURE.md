# Architecture

## Decisions
- **One repo, kits as folders** (`kits/<name>/`), plus external kits pinned by commit (`kits/index.json`).
  One entry point for agents, shared installer and tests. A kit can move to its own repo later.
- **Skills are the portable unit.** Kit skills use only the Agent Skills portable frontmatter
  (`name, description, license, compatibility, metadata, allowed-tools`) so they work in Claude Code, Codex and others.
  SKILL.md stays under 500 lines; details live in `references/` and logic in `scripts/`.
- **`AGENTS.md` is the shared instruction file.** Claude Code reads AGENTS.md only when there is no CLAUDE.md, so
  the installer puts `@AGENTS.md` in CLAUDE.md. Kit instructions go in managed sections:
  `<!-- kits:begin kit:<name> -->` … `<!-- kits:end kit:<name> -->` (HTML comments are stripped from context).
- **Files are copied into the project** (`.claude/skills`, `.claude/agents`, `.agents/skills`), not installed globally.
  Cloud sessions ignore `~/.claude`, so project files are what works everywhere.
- **Plugins are not the primary channel**: they can't install CLI tools, write AGENTS.md or set keys, and cloud
  sessions ignore repo-declared marketplaces. A generated plugin marketplace can be added later as an extra channel.
- **MCP is optional.** Every MCP server costs context on every turn. The research kit reaches DeepWiki and Exa through
  `web.sh` (plain curl JSON-RPC), so `--with-mcp` is only a convenience.
- **Scripts over frameworks.** bash + curl + jq + git, Python stdlib for the installer. No package installs needed.
- **Heavy toolchains stay per project, pinned.** The shorts kit needs a renderer (HyperFrames + headless Chrome), GSAP,
  fonts and a TTS venv. `new.sh` installs them into each video folder (`shorts/<slug>/`) at exact versions from
  `scripts/versions.env` (mirrored in `pins.json`); nothing global, nothing at install time. Its scripts are stdlib Python.
- **Measure, then critique, then a human.** Media kits gate on numbers first (layout, safe zone, loudness, motion),
  then a fresh critic agent that sees only rendered evidence, then human review. Human-locked choices live in
  `critique/decisions.md` so later critics don't re-open them.

## kit.json
| field | meaning |
|---|---|
| `name`, `version` (CalVer), `title`, `summary`, `use_when[]` | identity and routing |
| `harnesses` | support level per harness |
| `skills[]`, `agents[]` | folders in `skills/`, files in `agents/` |
| `output_styles[]` | files in `output-styles/` → `.claude/output-styles/` (Claude Code only) |
| `instructions` | markdown file merged into the project's AGENTS.md as a managed section |
| `mcp.servers` | `.mcp.json` entries (`type` is required) |
| `gitignore[]` | lines appended to the project's .gitignore |
| `tools[]` | `{name, check, required, why, install{apt,brew,uv,...}}` for `kits doctor` |
| `keys[]` | optional env vars and why |
| `hosts[]` | network hosts the kit uses (for sandboxed environments) |

## kits.lock (in each project)
`schema, kits_repo, source_version, generated_at, kits{name: {version, commit, harness, source, installed_at,
files{path: {sha256}}, blocks{file: {id, sha256}}, mcp[]}}, shared{...}`. `sha256` is the hash of what kits
wrote, so `status`/`sync` can tell your edits from upstream changes.

## Sync rules
| disk vs lock | upstream changed? | action |
|---|---|---|
| missing | – | create |
| unchanged | yes | update |
| edited | no | keep yours |
| edited | yes | keep yours, write `*.kits-new` (or `--merge`: 3-way with conflict markers) |
| file dropped upstream | – | remove if unedited, else keep and report "orphan" |
