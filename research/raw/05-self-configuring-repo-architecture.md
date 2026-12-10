# 05: Self-configuring repo architecture (cross-harness)

Researched 2026-12-10. Sources: Claude Code docs at code.claude.com (fetched live as markdown), READMEs fetched live from raw.githubusercontent.com (ruler, rulesync, getsentry/dotagents, obra/superpowers, addyosmani/agent-skills, affaan-m/ECC, davila7/claude-code-templates), and web search snippets for OpenAI, Cursor, GitHub and Google docs. Those vendor docs were blocked by this session's network policy, so I could not read them directly. The GitHub API was also blocked, so **star counts and push dates are UNVERIFIED** throughout.

## 1. TL;DR

- **AGENTS.md is now the de facto root instruction file, and Claude Code reads it natively.** Claude Code v2.1.277+ reads `AGENTS.md` when there is no `CLAUDE.md`/`CLAUDE.local.md` in the cwd or above it. Use `@AGENTS.md` inside `CLAUDE.md` as the fallback, because some sessions can't read it directly. Codex, Cursor, Copilot (coding agent since 2026-06-23), Antigravity CLI, Amp, Zed, OpenCode, Factory and Jules all read AGENTS.md.
- **Gemini CLI has been replaced.** Google moved it to **Antigravity CLI (`agy`)** on 2026-06-18. It is still reachable only with paid API keys. Antigravity reads `AGENTS.md` first, `GEMINI.md` as legacy, and `.agents/rules/*.md`. Don't build kits around `GEMINI.md`/`.gemini/` any more.
- **Skills (`SKILL.md`, agentskills.io) are the portable unit of capability.** Locations differ by tool: Claude `.claude/skills/`, Codex/Amp/Zed/Antigravity `.agents/skills/`, Copilot `.github/skills/` plus it also reads `.claude/skills/` and `.agents/skills/`, Cursor `.cursor/skills/`. Claude Code does **not** read `.agents/skills/` (its AGENTS.md docs say "anything under a `.agents/` directory" is not read), so a symlink or a generator is required.
- **Every major harness now has plugins and marketplaces:** Claude (`.claude-plugin/`), Codex (`.codex-plugin/`, `.agents/plugins/marketplace.json`), Cursor, Copilot CLI, Antigravity (`agy plugin install`), Factory and Devin. A cross-vendor **Agent Plugins 1.0** spec (2026-08-06; Amazon, Cursor, Microsoft, OpenAI, Vercel) covers only skills and MCP. Anthropic is not a launch client.
- **Plugins can't do everything a kit needs.** They can't install system CLIs (except through hooks), write the project's AGENTS.md, set secrets, or configure the cloud VM. **Cloud sessions also ignore `extraKnownMarketplaces` in repo settings**, but they do load committed `.claude/skills`, `.claude/agents`, `.mcp.json`, hooks and `CLAUDE.md`.
- **Sync tools to copy or reuse:** `rulesync` (very active, 60+ targets, has Claude plugin packaging targets), `ruler` (`.ruler/` with AGENTS.md and ruler.toml, MCP propagation), and **`getsentry/dotagents`**. dotagents is the closest to what we need: a committed `agents.toml` plus a lockfile, a trust allow-list, `.agents/skills` symlinked into `.claude/skills`, and MCP/hooks/plugins wired into ten agents.
- **Recommendation: hybrid (A + C).** Use **one monorepo as the single source of truth**. Each kit is a self-contained directory that is *also* a valid plugin, and the repo root is a marketplace for every harness. A bootstrap AGENTS.md drives an agent-run installer (`plan → confirm → apply → verify`) that **materializes** files into the target project, writes a lockfile, and falls back to plugin install where that is better. Don't use one repo per kit (B) yet.

## 2. Detailed findings

### 2.1 Instruction files per harness (current state)

| Harness | Root instruction file(s) | Notes |
|---|---|---|
| Claude Code | `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/*.md` (path-scoped with `paths:` frontmatter); **AGENTS.md natively since v2.1.277** | Files are concatenated from the root down to the cwd. Subdirectory CLAUDE.md files load lazily when Claude touches that dir. `@path` imports go up to 4 hops deep, and imports outside the repo trigger an approval dialog. HTML block comments are stripped, which saves tokens. Default `claude-md-or-agents-md` means **if any CLAUDE.md exists, AGENTS.md is ignored** unless the CLAUDE.md imports it or the user setting is `claude-md-and-agents-md` (user/managed settings only, under `pluginConfigs["cc-plugin-agents-md@builtin"]`). `AGENTS.local.md`, `AGENTS.override.md` and `.agents/` are not read. |
| Codex CLI/App | `AGENTS.md` (`AGENTS.override.md` takes precedence per dir), hierarchical | Skills in `.agents/skills` (cwd up to repo root), `~/.agents/skills`. MCP in `.codex/config.toml`. Plugins: `.codex-plugin/plugin.json`; repo marketplace at `.agents/plugins/marketplace.json`; `codex plugin marketplace add owner/repo`. The override precedence comes from third-party sources (UNVERIFIED against OpenAI docs). |
| Cursor | `AGENTS.md` (root and nested); `.cursor/rules/*.mdc` with `description/globs/alwaysApply` frontmatter | A plain `.md` without frontmatter in `.cursor/rules` is ignored per Cursor docs (via search snippet). Plugins and marketplace since 2.5. Team marketplaces on Teams/Enterprise plans. Supports Agent Plugins. Forum reports say AGENTS.md injection is flaky in some session types. |
| GitHub Copilot (coding agent, CLI, VS Code) | `AGENTS.md` (coding agent since 2026-06-23), `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md`, and it also reads `CLAUDE.md` and `GEMINI.md` | Skills: `.github/skills/`, `.claude/skills/`, `.agents/skills/`. Environment: `.github/workflows/copilot-setup-steps.yml` with job `copilot-setup-steps`. CLI plugins: `copilot plugin marketplace add`. |
| Antigravity CLI (`agy`, replaces Gemini CLI) | `AGENTS.md` (preferred), `GEMINI.md` (legacy), `.agents/rules/*.md` | Skills `.agents/skills/<name>/SKILL.md`. Plugins (`plugin.json`, with skills/agents/rules/hooks/MCP): `agy plugin install <git-url>`. Global paths are inconsistent across sources (`~/.gemini/config/` vs `~/.gemini/antigravity-cli/`): UNVERIFIED. |
| Amp, Zed, OpenCode, Factory, Jules, Qwen, Kilo, Goose (`.goosehints`) | Mostly `AGENTS.md` | Per the ruler/rulesync target tables. |

The ruler README table (live) shows Gemini CLI reading `AGENTS.md` with `.gemini/settings.json`. rulesync (live, v44.x) no longer lists Gemini CLI at all and has split Antigravity into `antigravity-ide`/`antigravity-cli`. That matches the shutdown. rulesync also reports **Roo Code EOL (2026-05-15; continuation is "Zoo Code")**, **Firebender shut down (2026-10-31)**, and Tabnine CLI moving to an OpenCode distribution. **Lesson: the harness landscape churns monthly, so don't hand-maintain per-harness files.**

### 2.2 Claude Code project surface (`.claude/` and friends)

- **`.claude/settings.json`** (committed) holds `permissions` (allow/ask/deny), `hooks`, `env`, `enabledPlugins`, and `extraKnownMarketplaces`. **Trust gate:** `permissions.allow`, `additionalDirectories`, `extraKnownMarketplaces` and most `env` values apply only after the user accepts the workspace-trust dialog. A `-p` run doesn't count. `.claude/settings.local.json` is personal and untracked.
- **`.claude/skills/<name>/SKILL.md`** follows the Agent Skills standard. Claude adds extras (invocation control, `context: fork`, hooks in frontmatter). Restrict frontmatter to the six spec fields (`name`, `description`, `license`, `compatibility`, ...) for portability.
- **`.claude/agents/*.md`** holds subagents. **`.claude/commands/`** holds legacy slash commands; skills supersede them.
- **Hooks:** `SessionStart` (matcher `startup|resume|clear|compact`), `PreToolUse`, `PostToolUse`, `InstructionsLoaded`, `Stop`, `SubagentStart`, and more. Use `$CLAUDE_PROJECT_DIR`, and use `$CLAUDE_CODE_REMOTE=true` to detect a cloud run. A SessionStart hook's stdout is injected as context, which makes it a natural "bootstrap check" point. Project-agent frontmatter hooks run only after workspace trust.
- **`.mcp.json`** holds project-scope MCP servers (`claude mcp add --scope project`). Each server stays "Pending approval" until the user approves it interactively.
- **Plugins:** a directory with `.claude-plugin/plugin.json` (only `name` is required) plus `skills/`, `agents/`, `commands/`, `hooks/`, `.mcp.json`, and more. A **marketplace** is `.claude-plugin/marketplace.json` in any git repo; entries can use `"source": "./path"`. Install with `claude plugin marketplace add owner/repo[#ref]` and `claude plugin install name@marketplace --scope project|user`. Since v2.1.292 the one-shot form is `claude plugin install name --marketplace owner/repo`. **`dependencies` with semver ranges** (e.g. `{"name":"db-migrate","version":"^3.0"}`) enable *bundle plugins*: a manifest with only `name` and `dependencies` works as a "meta-kit". Releases resolve against git tags. Auto-update is per marketplace. Project-scope `enabledPlugins` doesn't download anything, so each collaborator still runs install once per clone. Every enabled plugin costs context on every turn (skill names and descriptions), which argues for selective install.
- **Cloud sessions (claude.ai/code):** fresh clone each time, Ubuntu 24.04, root. The **setup script** (stored on the environment, up to 64 KB, must exit 0 and finish in under ~5 minutes to get cached; the snapshot is reused for about 2 days) provisions the VM. **SessionStart hooks** run in both local and cloud sessions. What carries into the cloud: `CLAUDE.md`, `.claude/rules`, `.claude/skills|agents|commands`, `.mcp.json` and settings hooks/deny/ask (single-repo sessions). What doesn't: `allow` rules (no trust), **`extraKnownMarketplaces`**, user-scope plugins, user `~/.claude/*`, and local-scope MCP. Secrets go in as "network secrets" that the proxy injects, never as env vars. Implication: **for the cloud, committed files beat plugins.** Plugin installs must go in the setup script (`claude plugin marketplace add … && claude plugin install …`).
- **Devcontainers:** `"features": {"ghcr.io/anthropics/devcontainer-features/claude-code:1.0": {}}`. There is a reference hardened devcontainer with a firewall in `anthropics/claude-code/.devcontainer`. This is the safe sandbox for letting an agent install things unattended.

### 2.3 Cross-harness packaging standards

- **Agent Skills** (agentskills.io): the `SKILL.md` folder format. Supported nearly everywhere. `npx skills add owner/repo [-a claude-code] [-g]` (vercel-labs/skills, MIT, Node ≥22.20) installs into 70+ agents. addyosmani/agent-skills uses it as the "fastest path, any agent".
- **Agent Plugins 1.0** (agent-plugins.org, 2026-08-06; the 1.1 draft adds portable hooks): a root `plugin.json` (`$schema` plus `name`), `skills/`, and `mcp.json`. It doesn't define agents, commands, hooks (until 1.1), or install/distribution. Clients: VS Code, Cursor, Copilot, Codex, Kiro. **Claude Code is not a native client.** Its manifest is `.claude-plugin/plugin.json`, and the third-party `npx plugins add owner/repo` translates the package. A root `plugin.json` and `.claude-plugin/plugin.json` can coexist in one directory, so a single kit dir can carry both manifests. dotagents does exactly this and prefers native manifests per client.
- **Real multi-harness repos:**
  - **obra/superpowers**: one repo, native install per harness (Claude official marketplace plus its own marketplace, Codex official marketplace, Cursor `/add-plugin`, `agy plugin install`, `droid plugin`, `copilot plugin`, `devin plugins`, Gemini extension). Its "Install separately for each harness" approach proves that the **one repo, many native manifests** pattern works at scale (stars UNVERIFIED; widely cited).
  - **affaan-m/ECC** (everything-claude-code): `npx ecc-universal install --guided`. The wizard inventories existing scopes, **preflights every selection before the first write, and asks for one final confirmation**. It warns "official sources only", ships native Claude, Codex and Qoder plugins, and offers "capability-limited adapters" for others. This is a good UX model for our installer.
  - **addyosmani/agent-skills**: skills CLI, Claude marketplace, and `agy plugin install`. It also has guidance like "put short policies in `.cursor/rules/*.mdc`, don't paste full skills into rules".
  - **davila7/claude-code-templates**: a catalog of 1,980+ components (aitmpl.com) installed with `npx claude-code-templates@latest`, with stacks, plugins and `--health-check`. Claude-only.

### 2.4 Config sync tools (one source of truth → per-harness files)

| Tool | Source of truth | Covers | Notes |
|---|---|---|---|
| **rulesync** (dyoshikawa/rulesync; `npm i -g rulesync`, brew, single binary) | `.rulesync/**` plus `rulesync.jsonc` | rules, ignore, mcp, commands, subagents, skills, hooks, permissions across ~60 targets; **`claudecode-plugin`, `copilotcli-plugin`, `antigravity-plugin` packaging targets**; `import` from existing CLAUDE.md, .cursorrules, copilot-instructions; `convert --from cursor --to copilot,claudecode` | Most complete and very actively maintained (deprecation notes dated Nov 2026). Fast-moving: major v44, and breaking target removals happen. |
| **ruler** (intellectronica/ruler; `npx @intellectronica/ruler apply`) | `.ruler/AGENTS.md`, `.ruler/*.md`, `ruler.toml` | rules (concatenated), MCP propagation, skills (experimental), nested mode (experimental), auto `.gitignore` of generated files | Simpler, rules-first. |
| **getsentry/dotagents** (`npx @sentry/dotagents`, MIT) | `agents.toml` plus **`agents.lock`** (project or `~/.agents/`) | skills (`.agents/skills` symlinked into `.claude/skills`), MCP, hooks, subagents, plugins for Claude, Cursor, Codex, Copilot CLI, Grok, VS Code, OpenCode, Pi, Antigravity, Augment | **`trust` allow-list of sources**, `doctor --fix`, pinned refs (`source@v1.0.0`), rejects symlinks/paths escaping the repo, generates local marketplaces. This is a **package manager**, which is the closest analogue to a "kit installer". |
| yiftahb/agsync, yourconscience/dotagents, chezmoi recipes | various | various | Smaller and less proven (UNVERIFIED maturity). |

## 3. The architecture question: A vs B vs C

**Constraints that decide it:**
1. The agent must be able to *discover* kits from one entry point. That favors one repo.
2. Kits share a lot: a common bootstrap, an installer, shared skills (e.g. `token-frugal-search`), and the harness adapter matrix. Duplicating that per repo rots fast, given the monthly churn.
3. Pure plugins can't install CLIs, write project AGENTS.md, configure cloud setup scripts or secrets, and **don't auto-load in cloud sessions from repo settings**. Pure file-copy has no update channel.
4. Selective install matters. Every enabled skill or plugin taxes context each turn.
5. Safety: an agent installing things must be inspectable, pinned, and confirmable.

| | (A) Monorepo with modes | (B) Repo per kit | (C) Marketplace, kit = plugin |
|---|---|---|---|
| Discovery / bootstrap | One AGENTS.md, one index | Needs a meta-index anyway | Native `/plugin` UI, but per harness |
| Shared code (installer, adapters, shared skills) | Easy | Duplicated or submoduled | Plugin `dependencies` (Claude); others weaker |
| Cross-harness | Generator emits all targets | Same generator × N repos | Claude, Codex, Cursor, Copilot, agy all have marketplaces, but different manifests; Agent Plugins covers only skills+MCP |
| CLI tools, instructions, cloud setup | Installer handles | Installer handles | **Can't** (hooks only, which is hacky) |
| Updates | git pull + lockfile diff | per-repo tags | **Best**: semver tags, auto-update |
| Context cost | Selective materialization | Selective | One plugin per kit; fine |
| Cloud sessions | Committed files work | Same | Must script install in setup script |

**Recommendation: A as the source of truth, C as one output channel. B only later, if a kit becomes popular on its own** (you can split with `git subtree` and keep a marketplace entry pointing to the new repo).

Concretely:
- **One repo `kits/`.** Each `kits/<name>/` is a self-contained, harness-neutral kit *and* a valid Claude plugin and Agent Plugin (both manifests generated).
- The repo root holds `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` (Codex) and the Copilot marketplace, all **generated** from `kits/index.yaml`. That gives users who only want "the skills" a one-liner install, such as `claude plugin install research@kits --marketplace <owner>/kits`, with auto-updates.
- **The full experience is the bootstrap installer.** The agent reads AGENTS.md, then the index. It asks which mode, detects the harness, runs `install --plan`, shows the plan, and asks for confirmation. Then it runs `install --apply` and `verify`. Apply materializes skills, agents and MCP into the **target project** (not the kits repo), appends an instructions block to the target's AGENTS.md/CLAUDE.md between markers, installs CLIs, and writes `kits.lock`.
- **Generation:** author once in a neutral format and generate per-harness output. Start with **rulesync** (`--targets claudecode,codexcli,cursor,copilot,antigravity-cli,agentsmd --features rules,mcp,skills,subagents,hooks` plus `claudecode-plugin`) behind a thin wrapper script, so it can be swapped for a custom generator if rulesync's churn bites. Alternatively, model the installer on dotagents' `agents.toml` and lock schema, or depend on dotagents directly for skill/MCP fan-out. Either way, **commit the generated files** so harnesses that just open the repo work with no build step. Add a CI check to fail on drift (`generate && git diff --exit-code`).

### Proposed layout

```
kits/                                  # repo root
├── AGENTS.md                          # BOOTSTRAP: what this repo is + the install protocol (≤150 lines)
├── CLAUDE.md                          # "@AGENTS.md" + Claude-only notes (covers sessions where AGENTS.md isn't read)
├── README.md                          # humans
├── kits/
│   ├── index.yaml                     # registry: name, one-line purpose, when-to-use, harness support, risk level
│   ├── _shared/                       # shared skills/agents used by several kits (e.g. token-frugal-search)
│   │   └── skills/<skill>/SKILL.md
│   ├── research/                      # FIRST KIT
│   │   ├── kit.yaml                   # manifest: skills, agents, mcp, cli tools (with pinned versions+checksums),
│   │   │                              #   env/secrets required, instructions fragment, cloud setup fragment, deps on _shared
│   │   ├── instructions.md            # block merged into target AGENTS.md between <!-- kits:research --> markers
│   │   ├── skills/<skill>/SKILL.md    # Agent-Skills-spec frontmatter only (portable)
│   │   ├── agents/<agent>.md          # subagents (Claude/Cursor/Codex formats generated)
│   │   ├── mcp.json                   # neutral MCP decls (transport type explicit)
│   │   ├── hooks/                     # optional, scripts + neutral hook decl
│   │   ├── plugin.json                # GENERATED Agent Plugins manifest
│   │   ├── .claude-plugin/plugin.json # GENERATED Claude manifest (+ dependencies on _shared)
│   │   └── .codex-plugin/plugin.json  # GENERATED
│   ├── hackathon/ …
│   └── learning/ …
├── harness/
│   ├── adapters.yaml                  # per-harness paths (skills dir, MCP file, rules file) — the churn lives here
│   └── detect.sh                      # which harness/version am I in? (CLAUDE_CODE_REMOTE, CODEX_*, etc.)
├── scripts/
│   ├── kits                           # installer CLI: list | plan | apply | verify | update | uninstall
│   ├── generate                       # neutral -> per-harness (wraps rulesync or custom)
│   └── cloud-setup.sh                 # composable setup-script body for claude.ai/code envs (exit 0, <5 min)
├── .claude-plugin/marketplace.json    # GENERATED: one entry per kit, source "./kits/<name>"
├── .agents/plugins/marketplace.json   # GENERATED (Codex)
├── .claude/                           # dogfooding: config for developing THIS repo (kit-authoring skills, CI hooks)
│   ├── settings.json
│   └── skills/ -> ../kits/_shared/skills (or generated copies)
├── .devcontainer/devcontainer.json    # sandbox for unattended installs (Claude Code feature + firewall)
└── .github/workflows/ci.yml           # generate-drift check, skill frontmatter lint, link/version checks, evals
```

### Bootstrap protocol (what root AGENTS.md tells the agent)

1. "You are reading a kit repo. Do not modify this repo unless asked. The **target** is the user's project dir (ask if unclear)."
2. Read `kits/index.yaml` only, not every kit. That keeps tokens low. Infer the scenario from the user's request. If ambiguous, ask **one** question listing the kits' one-liners.
3. Run `scripts/kits plan <kit> --target <dir> --harness auto` and show the user the plan: the files to write, CLIs to install, MCP servers and their hosts, secrets needed, and the risk level.
4. On confirmation, run `apply`, then `verify` (smoke test each MCP server, `--version` each CLI, skill lint). Report what's missing, e.g. "set `TAVILY_API_KEY` as a network secret".
5. Tell the user what to restart or reload (`/reload-plugins`, new session, approve `.mcp.json` servers).
6. For cloud sessions, emit a setup-script snippet and offer to save it on the environment.

### Safety

- **Plan/confirm/apply** with a dry-run diff, following ECC's preflight-then-single-confirmation pattern. Never pipe remote scripts straight into a shell. Pin every source (git tag or sha, npm exact version, checksum for binaries) in `kit.yaml`, and record what was installed in `kits.lock`.
- **Trust allow-list** of sources, like dotagents' `trust` command. The installer refuses anything not listed.
- **Least-privilege settings:** prefer `ask` over `allow` in generated `.claude/settings.json`. Remember that `allow` rules and `extraKnownMarketplaces` need workspace trust anyway. Never write secrets to files. Use env, OS keychain, or cloud network secrets.
- **Unattended mode only in the devcontainer or cloud VM.** Hooks run as the user, and so do plugins' MCP servers (Claude plugin security docs).
- **Reversibility:** instructions are inserted between markers, generated files carry a header, and `uninstall` uses the lockfile. ruler's auto-gitignore idea is useful for generated harness files in *target* repos that don't want them committed.

### Updates

- **Plugin channel:** bump `version` and tag the repo. Users with auto-update get it, and Claude `dependencies` ranges keep `_shared` in sync.
- **Materialized channel:** `scripts/kits update` runs `git pull` on the kits source, diffs against `kits.lock`, shows the changes, and re-applies. Optionally add a SessionStart hook in the target that prints one line ("kits: research v1.3 installed, v1.4 available") with no network call by default.

## 4. Recommendations for the research kit (ranked)

1. **Write AGENTS.md first, with CLAUDE.md = `@AGENTS.md`.** Claude, Codex, Cursor, Copilot and Antigravity then all pick up the bootstrap. Keep it short and point to `kits/index.yaml`.
2. **Author the research kit's capabilities as Agent-Skills-spec `SKILL.md`s,** using only portable frontmatter. This is the most portable artifact there is.
3. **Use rulesync (wrapped) to generate per-harness files and plugin manifests, and commit the output.** Tradeoff: rulesync is a fast-moving dependency, but hand-maintaining 6+ harness formats is worse. dotagents is the alternative if you prefer a lockfile-and-trust package-manager model over a generator.
4. **Ship the marketplace at the repo root** so `claude plugin install research@kits --marketplace <owner>/kits` works on day one. That is cheap once the manifests are generated.
5. **Write `scripts/kits` (plan/apply/verify/update) as the real installer,** and model its UX on ECC's guided installer.
6. **Provide `scripts/cloud-setup.sh` and a devcontainer** for unattended and cloud use. Remember that the cloud ignores repo-declared marketplaces.

## 5. Open questions and risks

- **Context bloat:** installing several kits adds skill descriptions to every turn. Should kits be mutually exclusive "modes", or should install be additive with a budget check? (The plugin docs show a "Context cost" estimate for official plugins.)
- **Claude's AGENTS.md precedence trap:** if the target project already has a CLAUDE.md, Claude ignores AGENTS.md. The installer must add `@AGENTS.md` to CLAUDE.md or write the instructions block into both.
- **Agent Plugins vs Claude plugin divergence:** Anthropic is not in the TSC. Expect manifest drift, so generate both and test both.
- **Antigravity paths are unsettled** (global config dirs conflict across sources). Codex `AGENTS.override.md` semantics and Cursor's AGENTS.md reliability are only verified through secondary sources.
- **Bootstrapping from inside the target vs from inside the kits repo:** support both. "Clone kits into `~/.kits` and run the installer against cwd" is safer than vendoring the whole kits repo into each project.
- **Unverified:** GitHub stars and activity for every repo named here (API blocked). Codex, Cursor and Antigravity official docs were not fetched directly (host blocked), so their details come from search snippets.

## Sources

- Claude Code docs (fetched live): memory/AGENTS.md (code.claude.com/docs/en/memory), cloud-environments, plugins/overview, plugins/install, plugins/publish, plugins/dependencies, plugins/security, settings, hooks, skills, mcp, devcontainer.
- READMEs (fetched live): github.com/dyoshikawa/rulesync, github.com/intellectronica/ruler, github.com/getsentry/dotagents, github.com/obra/superpowers, github.com/affaan-m/ECC, github.com/addyosmani/agent-skills, github.com/davila7/claude-code-templates.
- Web search snippets: developers.googleblog.com "Transitioning Gemini CLI to Antigravity CLI"; theregister.com 2026-05-20; github.blog changelog 2026-06-23 "Copilot coding agent now supports AGENTS.md"; docs.github.com "About Agent Skills"; developers.openai.com/codex/skills and /codex/plugins; cursor.com/docs/rules and /docs/plugins; vercel.com/blog/introducing-agent-plugins; thenewstack.io/agent-plugins-open-standard; vercel.com/changelog/introducing-skills-the-open-agent-skills-ecosystem; docs.flutter.dev/ai/antigravity-cli.
