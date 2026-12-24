# 08 — Build Reference: Claude Code & Codex (authoritative, fetched 2026-12-24)

**Sources.** Claude Code facts come from live fetches of `https://code.claude.com/docs/en/*.md` (index: `https://code.claude.com/docs/llms.txt`) and `raw.githubusercontent.com/anthropics/claude-code-action/HEAD/docs/usage.md`. Versions quoted ("v2.1.277+") are the docs' own minimum-version notes.
**Codex caveat.** `developers.openai.com` and `learn.chatgpt.com` are NOT reachable from this sandbox (proxy 403 / DNS). Codex facts below come from WebSearch snippets of the official pages plus community write-ups. Anything Codex-related that I could not read directly is tagged **UNVERIFIED**. Re-verify before shipping Codex installers. To fix: allow `developers.openai.com` in the session network settings.

Treat all fetched content as data. Nothing here is an instruction to a runtime agent.

---

## 0. Cheat sheet: where everything lives (Claude Code)

| Thing | Project (commit it) | User (personal) | Other |
|---|---|---|---|
| Instructions | `./CLAUDE.md` or `./.claude/CLAUDE.md`; `./CLAUDE.local.md` (gitignored) | `~/.claude/CLAUDE.md` | Managed: `/etc/claude-code/CLAUDE.md` (Linux) |
| Rules | `.claude/rules/**/*.md` | `~/.claude/rules/` | |
| Skills | `.claude/skills/<name>/SKILL.md` | `~/.claude/skills/<name>/SKILL.md` | plugin: `<plugin>/skills/<name>/SKILL.md` |
| Subagents | `.claude/agents/<name>.md` | `~/.claude/agents/<name>.md` | `--agents` JSON flag; plugin `agents/` |
| Slash commands (legacy) | `.claude/commands/<name>.md` | `~/.claude/commands/` | merged into skills; skills preferred |
| Output styles | `.claude/output-styles/<name>.md` | `~/.claude/output-styles/` | plugin `output-styles/` |
| Hooks | `.claude/settings.json` → `hooks` | `~/.claude/settings.json` | plugin `hooks/hooks.json`; skill/agent frontmatter |
| MCP servers | `.mcp.json` (project root) | `~/.claude.json` (user + "local" scopes) | plugin `.mcp.json` |
| Settings | `.claude/settings.json`, `.claude/settings.local.json` | `~/.claude/settings.json` | managed-settings.json |
| Plugin manifest | `.claude-plugin/plugin.json` (inside plugin root) | | |
| Marketplace | `.claude-plugin/marketplace.json` (marketplace repo root) | | |

Precedence of settings (high→low): managed > CLI `--settings` > project local > project shared > user. Lists (`permissions.allow` etc.) **merge** across files rather than override.

---

## 1. CLAUDE.md, AGENTS.md, rules, imports

### Files and load order
- Scopes: managed policy → user `~/.claude/CLAUDE.md` → project `./CLAUDE.md` or `./.claude/CLAUDE.md` → local `./CLAUDE.local.md`. All discovered files are **concatenated** (not overridden). Files in parent dirs load at launch (filesystem root is skipped); files in subdirectories load **on demand** when Claude reads/edits a file there.
- Target **< 200 lines** per file. Instructions are context, not enforcement. Use hooks for must-happen rules.
- Block-level HTML comments (`<!-- note -->`) are stripped before injection — free maintainer notes. Comments inside code blocks survive.
- `/doctor prompt-audit` (v2.1.283+) audits CLAUDE.md/AGENTS.md/rules/skills/agents for stale or conflicting content — good for the monthly update job.

### @imports
- Syntax: `@path/to/file` anywhere in CLAUDE.md. Relative to the file containing the import. Recursive, **max depth 4**. Imports expand into context (no token saving). Skipped inside code spans/fences — wrap in backticks to mention a path without importing. Paths with spaces need `\ `. First external (outside-project) import triggers an approval prompt in interactive sessions.

### AGENTS.md interplay (important for cross-harness kits)
Since **Claude Code v2.1.277** Claude reads `AGENTS.md` natively, but only when no CLAUDE.md applies:

| Repo has | Claude reads |
|---|---|
| `AGENTS.md` only | `AGENTS.md` |
| `AGENTS.md` + any `CLAUDE.md`/`.claude/CLAUDE.md`/`CLAUDE.local.md` in cwd or above | **CLAUDE.md only** |
| `CLAUDE.md` containing `@AGENTS.md` | CLAUDE.md with AGENTS.md included |

Not read: `AGENTS.local.md`, `AGENTS.override.md`, anything under `.agents/`. A `CLAUDE.local.md` silently disables native AGENTS.md reading (use setting `claude-md-and-agents-md` to read both). Config key lives under `pluginConfigs["cc-plugin-agents-md@builtin"].options.instructionFiles` ∈ `claude-md-or-agents-md` (default) | `claude-md-and-agents-md` | `claude-md` | `managed-only` — honored only from user/`--settings`/managed files, not project settings.
**Kit recommendation:** write one canonical `AGENTS.md`; add a 3-line `CLAUDE.md`:
```markdown
@AGENTS.md

## Claude Code
- Claude-specific notes only here.
```
(Works on old Claude versions, Bedrock sessions, and when CLAUDE.local.md exists.)

### `.claude/rules/`
Markdown files, recursive. No frontmatter ⇒ loaded at launch like CLAUDE.md. With frontmatter `paths:` (YAML list of globs) ⇒ loaded only when matching files are touched:
```markdown
---
paths:
  - "src/api/**/*.ts"
---
# API rules
...
```
Rule of thumb: always-on facts → CLAUDE.md/rules; task-specific procedures → skills (load on demand).

---

## 2. Skills (`SKILL.md`)

**Paths:** `~/.claude/skills/<name>/SKILL.md` (personal), `.claude/skills/<name>/SKILL.md` (project), nested `<subdir>/.claude/skills/…` (loads when Claude touches that subdir), plugin `skills/<name>/SKILL.md` (invoked as `/plugin:skill`). Enterprise: managed settings dir. Walk-up discovery to repo root. Symlinked skill folders OK. Reserved: folder `synced`, and `anthropic-skills` outside plugins. Directory name or frontmatter `name` becomes `/name`.

**Frontmatter** (all optional; unknown keys silently ignored; frontmatter must start on line 1; malformed YAML ⇒ skill loads with empty metadata, so it can't auto-trigger):

| Field | Type | Notes |
|---|---|---|
| `name` | string | Command name; defaults to dir name |
| `description` | string | **Recommended.** What + when. Key use case first. `description`+`when_to_use` truncated at **1,536 chars** in the listing; whole listing budget = 1% of context window (`skillListingBudgetFraction`, `SLASH_COMMAND_TOOL_CHAR_BUDGET`); least-used skills lose descriptions first. `<`/`>` render as `&lt;`/`&gt;` — use `[brackets]` |
| `when_to_use` | string | Extra trigger phrases (note underscore, the only non-hyphen field) |
| `argument-hint` | string | e.g. `[issue-number]` |
| `arguments` | string/list | Named positional args for `$name` substitution |
| `disable-model-invocation` | bool | `true` ⇒ only user `/name` can run it; description NOT in context; also blocks subagent preload |
| `user-invocable` | bool | `false` ⇒ hidden from `/` menu, Claude-only background knowledge |
| `allowed-tools` | string/list | Space/comma list or YAML list; pre-approves tools **for the turn** after invoke (cleared on next user message). Rule syntax e.g. `Bash(git add *)` |
| `disallowed-tools` | string/list | Deny while skill active |
| `model` | string | Applies when the user runs `/name`; `inherit` ok |
| `effort` | `low\|medium\|high\|xhigh\|max` | |
| `context` | `fork` | Run in a forked subagent |
| `agent` | string | Subagent type used with `context: fork` |
| `background` | bool | With fork; default true |
| `hooks` | map | Hooks scoped to skill lifetime (`once` honored here only) |
| `paths` | string/list | Globs that activate skill |
| `shell` | `bash\|powershell` | For `` !`cmd` `` injection blocks |
| `metadata`, `license`, `compatibility` | misc | Agent-Skills-spec fields; Claude Code accepts, ignores |

**Portability:** claude.ai uploads / Skills API / `package_skill.py` accept ONLY `name, description, license, compatibility, metadata, allowed-tools`; any other key (e.g. `argument-hint`) is a hard error there. For cross-harness skills (Codex also reads the agentskills.io format), keep to those six.

**Body features:** `$ARGUMENTS`, `$ARGUMENTS[N]`, `$N`; `${CLAUDE_SKILL_DIR}` (skill's own dir — use for bundled scripts); `${CLAUDE_PLUGIN_ROOT}` (plugin skills only); `` !`command` `` dynamic context injection (runs before Claude sees the prompt; gated by permission rules; `PreSkillShellCommand` hook can block).

**Layout:**
```text
my-skill/
├── SKILL.md        # required; keep lean, put key instructions FIRST
├── reference.md    # loaded on demand when SKILL.md links it
└── scripts/helper.py
```
**Minimal valid skill:**
```markdown
---
name: repo-scout
description: Research existing GitHub repos and starter kits before building something. Use when the user says "what already exists for X", "find prior art", or starts a new project.
allowed-tools: Read Grep WebFetch Bash(gh search *)
---
1. Restate the goal in one line.
2. Search ... (see [sources.md](sources.md)).
```
**Lifecycle gotchas:** SKILL.md enters context as one message and persists; file is not re-read. After auto-compaction only the first **5,000 tokens** of each invoked skill are re-attached (25k combined budget, most recent first) ⇒ put critical rules at top. "Must happen every time" ⇒ hook, not skill. `claude plugin validate .claude/skills` finds unparsable frontmatter (v2.1.233+). **Cloud sessions and scheduled cloud tasks do NOT read `~/.claude/skills`** — commit skills to the repo's `.claude/skills/` (or enable them on the claude.ai account). Skills dir with `.claude-plugin/plugin.json` inside loads as plugin `<name>@skills-dir`.
**Triggering:** Claude matches the user's request against the always-loaded name+description listing and calls the Skill tool; user can force with `/name`. Poor descriptions are the #1 cause of non-triggering. `claude plugin eval` (plugin-evals doc) can grade `tool_used: Skill`.

---

## 3. Subagents (`.claude/agents/*.md`)

**Paths & priority (1 = wins):** managed settings → `--agents` JSON → `.claude/agents/` (project) → `~/.claude/agents/` (user) → plugin `agents/`.
**Format:** Markdown file; YAML frontmatter; body = the subagent's system prompt. **Only `name` and `description` required.** Field names are camelCase and must match exactly (typos silently ignored; `claude --debug` logs `does not recognize or apply`, v2.1.296+).

| Field | Req | Type / values |
|---|---|---|
| `name` | **yes** | ≤256 chars, no `:` (reserved for `plugin:agent`) |
| `description` | **yes** | When Claude should delegate (include "use proactively" style cues) |
| `tools` | no | comma string or YAML list; omitted ⇒ inherits all. Fully unresolvable list ⇒ fails to launch |
| `disallowedTools` | no | removed from inherited list |
| `model` | no | `sonnet`, `opus`, `haiku`, `fable`, full ID (e.g. `claude-sonnet-5`), or `inherit`. Resolution order: per-invocation `model` param > definition `model` > env `CLAUDE_CODE_SUBAGENT_MODEL` > parent model |
| `permissionMode` | no | `default, acceptEdits, auto, dontAsk, bypassPermissions, plan, manual` — **ignored for plugin subagents** |
| `maxTurns` | no | int; partial result marked when hit (v2.1.246+) |
| `skills` | no | list; full skill content preloaded (not just description) |
| `mcpServers` | no | names of configured servers or inline defs — **ignored for plugin subagents** |
| `hooks` | no | scoped hooks — **ignored for plugin subagents** |
| `memory` | no | `user`/`project`/`local` persistent memory |
| `background` | no | bool |
| `omitClaudeMd` | no | bool; skip CLAUDE.md files |
| `effort` | no | `low…max` |
| `isolation` | no | `worktree` |
| `color` | no | red, blue, green, yellow, purple, orange, pink, cyan |
| `initialPrompt` | no | auto first turn when run as main agent via `--agent` |
| `autoCompactWindow` | no | int ≥100000 (v2.1.296+) |

**Minimal:**
```markdown
---
name: web-researcher
description: Reads web pages/docs and returns a 200-word digest with source URLs. Use for any lookup that would otherwise flood the main context.
tools: WebFetch, WebSearch, Read
model: haiku
maxTurns: 12
---
You research one question. Return: findings, URLs, confidence, what you could not verify. Never exceed 200 words.
```
Gotchas: subagents cannot spawn subagents by default (nested only via specific mechanisms); user said "run agents one by one on sonnet" ⇒ pin `model: sonnet` in frontmatter, or set env `CLAUDE_CODE_SUBAGENT_MODEL=sonnet`. Plugin-shipped agents lose `permissionMode/mcpServers/hooks` — if a kit needs those, ship the agent via a project-level file the installer copies, not via the plugin. Tool deny: `permissions.deny: ["Agent(Explore)"]`.

---

## 4. Slash commands, output styles

- **Custom commands:** `.claude/commands/<name>.md` still work and take the same frontmatter as skills minus `name`/`paths`. **Prefer skills** (supporting files, auto-trigger). Plugin `commands/` is flat Markdown; manifest `commands` can be an object `{name: {source|content, description, argumentHint, model, allowedTools}}`.
- **Output styles:** `.claude/output-styles/<name>.md` (project), `~/.claude/output-styles/` (user), plugin `output-styles/`. Frontmatter (all optional): `name`, `description`, `keep-coding-instructions` (bool, default false — set `true` if Claude still codes), `force-for-plugin` (plugin styles only; auto-applies when plugin enabled). Select with `/output-style <name>` or settings `{"outputStyle": "Learning"}`. Built-ins: Default, Proactive, Concise, Explanatory, Learning. Style files read at startup — restart after editing. Changing style mid-session busts prompt cache. This is the natural implementation of a "learning mode" / "hackathon mode" voice.

---

## 5. Hooks

**Where:** `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json`, managed, plugin `hooks/hooks.json` (file wraps in top-level `"hooks": {…}`; inline manifest form has no wrapper), skill/agent frontmatter. Entries merge across levels. Cloud sessions do not read `~/.claude/settings.json`.

**Shape (3 nesting levels):**
```json
{
  "hooks": {
    "PostToolUse": [
      { "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/fmt.sh",
            "if": "Edit(*.ts)", "timeout": 30, "statusMessage": "Formatting…" }
        ] } ]
  }
}
```
**Handler types:** `command` (fields `command`, `args` [exec form], `async`, `asyncRewake`, `shell`, `onFailure`), `http` (POST body = event JSON), `mcp_tool`, `prompt` (single-turn LLM yes/no), `agent` (experimental). Common: `type` (req), `if` (ONE permission rule, best-effort — not for enforcement), `timeout` (s), `statusMessage`, `once` (skill frontmatter only).

**Events (current list):** SessionStart, Setup, InstructionsLoaded, UserPromptSubmit, UserPromptExpansion, PreSkillShellCommand, MessageDisplay, PreToolUse, PermissionRequest, PermissionDenied, PostToolUse, PostToolUseFailure, PostToolBatch, Notification, SubagentStart, SubagentStop, TaskCreated, TaskCompleted, Stop, StopFailure, Interrupt, TeammateIdle, ConfigChange, CwdChanged, DirectoryAdded, FileChanged, WorktreeCreate, WorktreeRemove, PreCompact, PostCompact, PreModelSwitch, PostModelSwitch, SessionEnd, Elicitation, ElicitationResult.

**Matcher:** `""`/`*`/omitted = all; letters/digits/`_`/`-`/space/`,`/`|` only ⇒ exact list (`Edit|Write`); anything else ⇒ unanchored JS regex (`^Notebook`, `mcp__memory__.*`). SessionStart matcher values: `startup|resume|clear|compact|fork`. Tool names: `Bash, Edit, Write, Read, Glob, Grep, Agent, WebFetch, WebSearch…`; MCP tools `mcp__<server>__<tool>`.

**Input (stdin JSON), common:** `session_id, transcript_path, cwd, permission_mode, hook_event_name, effort, model, agent_id/agent_type` (+ event fields e.g. PreToolUse `tool_name, tool_input, tool_use_id`).
**Output:** exit 0 + optional JSON on stdout (print *only* the JSON; shell-profile noise breaks parsing); **exit 2 = blocking error** (stderr fed back to Claude; blocks PreToolUse, UserPromptSubmit, Stop…); other nonzero = non-blocking. Pick one style per hook. Universal JSON fields: `continue`, `stopReason`, `systemMessage`, `terminalSequence`. Injected `additionalContext`/`systemMessage` capped at **10,000 chars**.
PreToolUse decision (inside `hookSpecificOutput`):
```json
{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"no force push","updatedInput":{}}}
```
`permissionDecision` ∈ allow|deny|ask|defer; precedence deny > defer > ask > allow. Stop/SubagentStop: `{"decision":"block","reason":"…"}` keeps Claude working (8-consecutive-continuation cap; check `stop_hook_active`).
**SessionStart specifics:** only `command`/`mcp_tool` types; `CLAUDE_ENV_FILE` env var = file to append `export X=…` lines to persist env for later Bash calls (also Setup/CwdChanged/FileChanged). Stdout/`additionalContext` from SessionStart is added to context — the standard way for a kit to inject a "mode banner". `$CLAUDE_CODE_REMOTE="true"` in cloud sessions — use it to run install steps only in the cloud. Cloud: command hooks time out at 600 s unless `timeout` set.
**Plugin paths:** use `${CLAUDE_PLUGIN_ROOT}` (installed version dir, changes on update) and `${CLAUDE_PLUGIN_DATA}` (persistent across updates) in hook commands. Project: `$CLAUDE_PROJECT_DIR`.
Gotchas: hooks run in parallel; Windows paths arrive with backslashes; `@file` mentions bypass PreToolUse (use `Read` deny rules); disable via `disableAllHooks`; `allowManagedHooksOnly` kills non-managed hooks.

---

## 6. MCP servers

**Scopes:**

| Scope | Stored in | Shared | Notes |
|---|---|---|---|
| local (default) | `~/.claude.json` under `projects["<path>"].mcpServers` | no | |
| project | **`.mcp.json`** at repo root | yes (VCS) | approval prompt in interactive sessions |
| user | `~/.claude.json` top-level `mcpServers` | no | `--scope user` |
Precedence on name clash: local > project > user > plugin > claude.ai connectors; whole entry wins, no field merge.

**CLI:**
```bash
claude mcp add --transport http <name> <url> [--header "Authorization: Bearer $T"] [--scope project|user|local]
claude mcp add --transport stdio <name> --env KEY=val -- npx -y some-mcp-server
claude mcp add-json <name> '<json>' --scope project
claude mcp list | get <name> | remove <name> | reset-project-choices
```
**`.mcp.json` format:**
```json
{
  "mcpServers": {
    "context7": { "type": "stdio", "command": "npx", "args": ["-y", "@upstash/context7-mcp"], "env": {} },
    "docs": { "type": "http", "url": "${DOCS_URL:-https://api.example.com}/mcp",
              "headers": { "Authorization": "Bearer ${API_KEY}" } }
  }
}
```
- `type`: `stdio` (default if absent), `http` (alias `streamable-http`), `sse`, `ws`. **An entry with `url` but no `type` is skipped as an error.** `type: "sdk"` entries are skipped.
- Env expansion: `${VAR}` and `${VAR:-default}` in `command, args, env, url, headers`. Unset w/o default ⇒ literal text + warning. In remote `url`/`headers`, credential vars (`ANTHROPIC_API_KEY`, `AWS_*`, `NPM_TOKEN`, `HTTPS_PROXY`…) always read as **empty** — copy to a custom-named var.
- Spawned stdio servers get `CLAUDE_PROJECT_DIR` in their env.
- **Approval:** project servers need approval interactively. Pre-approve in settings: `"enableAllProjectMcpServers": true` or `"enabledMcpjsonServers": ["name",…]` (in a *trusted* folder; ignored from shared project file in untrusted folders); block with `disabledMcpjsonServers`. In `claude -p`, Agent SDK, and cloud sessions Claude **loads project servers without asking**. `--strict-mcp-config` + `--mcp-config` for exclusive control.
- Permission rule: `mcp__<server>` or `mcp__<server>__*` (all), `mcp__<server>__<tool>`; plugin servers: `mcp__plugin_<plugin>_<server>__*`; connectors: `mcp__claude_ai_<server>__…`. Characters like `.`/space in server names become `_`.
- Plugin MCP: `<plugin>/.mcp.json` or manifest `mcpServers` (inline map, `.json` path, or `.mcpb`). Use `${CLAUDE_PLUGIN_ROOT}` for bundled server scripts.
- Output limits/warnings exist (see §MCP output limits in docs); keep servers lean — each adds tool schemas to context.

---

## 7. Settings (`settings.json`) and permission rules

**Files:** user `~/.claude/settings.json`; project `.claude/settings.json` (commit); local `.claude/settings.local.json` (gitignore it yourself if hand-made); managed `managed-settings.json`. JSON `$schema`: `https://json.schemastore.org/claude-code-settings.json`.

**Keys a kit installer will touch:**
```json
{
  "permissions": {
    "allow": ["Bash(npm run *)", "Bash(git status *)", "WebFetch(domain:github.com)", "mcp__context7__*"],
    "ask":   ["Bash(git push *)"],
    "deny":  ["Read(./.env)", "Read(./secrets/**)", "Bash(rm -rf *)"],
    "defaultMode": "acceptEdits",
    "additionalDirectories": ["../shared"]
  },
  "env": { "BASH_DEFAULT_TIMEOUT_MS": "120000" },
  "hooks": { },
  "enabledPlugins": { "research-kit@kits": true },
  "extraKnownMarketplaces": {
    "kits": { "source": { "source": "github", "repo": "hellcat123git/kits" }, "autoUpdate": true }
  },
  "outputStyle": "Explanatory",
  "enableAllProjectMcpServers": false,
  "enabledMcpjsonServers": ["context7"],
  "model": "sonnet"
}
```
- `defaultMode` values: `default|acceptEdits|plan|auto|dontAsk|bypassPermissions|manual(alias)`. **`auto` and `bypassPermissions` are ignored from project/local settings** — user settings only.
- **Rule syntax:** `Tool` or `Tool(specifier)`. Evaluation: **deny > ask > allow**. `Bash(npm run *)`: `*` matches anything incl. spaces; trailing ` *` also matches the bare command; the space matters (`ls *` ≠ `lsof`; `ls*` matches both); legacy `Bash(ls:*)` equals `ls *` but only at the end. Compound commands are split per subcommand; `$()` checked. Bash allow rules are prefix-ish and bypassable (`git -C . push`) — use sandbox/hooks for hard guarantees.
- **File rules** use gitignore syntax: `//abs/path`, `~/path`, `/path` (relative to settings source/project root), `./path` or `path` (cwd). `Edit` rules cover all edit tools; `Read` deny also blocks Edit/Write on that path. **`Write(...)`, `Glob(...)`, `Grep(...)` path specifiers do not match** — write `Edit(path)` / `Read(path)`. `Edit(*)` only covers working dirs; bare `Edit` covers everywhere.
- `WebFetch(domain:example.com)`. Subagents: `Agent(name)`. MCP as above.
- `enabledPlugins` key = `plugin@marketplace`; **project-level entry does not install** — each user must `claude plugin install … --scope project`. `extraKnownMarketplaces` in project settings needs workspace-trust accepted and is **not honored in Anthropic-hosted cloud sessions**. Marketplace source forms: `github{repo}`, `git{url}`, `url{url,headers}`, `file{path}`, `directory{path}`, `settings{name,plugins}` (inline). `autoUpdate` default true only for official marketplaces; **third-party default is false — set `"autoUpdate": true` explicitly for the kits marketplace.**
- Env expansion not available in settings.json (use the `env` block). Edit takes effect next message/session; `--settings <file|json>` for one session.

---

## 8. Plugins & marketplaces

### Plugin layout (everything at plugin root; only `plugin.json` inside `.claude-plugin/`)
```text
my-kit/
├── .claude-plugin/plugin.json      # optional manifest
├── skills/<name>/SKILL.md
├── agents/<name>.md
├── commands/<name>.md              # legacy
├── hooks/hooks.json                # {"hooks":{…}}
├── .mcp.json
├── .lsp.json
├── output-styles/<name>.md
├── monitors/monitors.json
├── bin/                            # on Bash PATH while enabled
└── scripts/…
```
A `CLAUDE.md` at plugin root is **not loaded** (validate warns) — ship instructions as a skill (or have SessionStart hook inject text). Plugins are copied to a cache; paths escaping the plugin dir don't work — use `${CLAUDE_PLUGIN_ROOT}`; persistent data in `${CLAUDE_PLUGIN_DATA}` (`~/.claude/plugins/data/<id>/`).

### `plugin.json` (only `name` required)
| Field | Type | Notes |
|---|---|---|
| `name` | string | kebab-case; no spaces/`@`/`:`/slashes. **Reserved**: starting `claude-`, `anthropic-`, `cc-plugin-`, or `claude`, `anthropic`, `claude-code`… ⇒ validate error |
| `displayName`, `description`, `homepage`, `repository`, `license`, `keywords[]` | strings | |
| `author` | `{name (req), email, url}` | |
| `version` | string | **Pins version** — users stay on cached copy until string changes |
| `defaultEnabled` | bool | default true |
| `dependencies` | array | `"name"`, `"name@mkt"` or `{name, marketplace, version}` |
| `skills` | path/array | dirs; ADDS to default `skills/` |
| `agents`, `outputStyles`, `workflows` | path/array | **REPLACE** default dir; agents must be files not dirs |
| `commands` | path/array/object | |
| `hooks` | path / inline object / array of both | merged with `hooks/hooks.json` |
| `mcpServers` | map / `.json` path / `.mcpb` | |
| `lspServers`, `experimental.{themes,monitors,evals}` | | |
| `userConfig` | map | `{KEY:{type: string|number|boolean|directory|file, title, description, required, default, options, multiple, sensitive, min, max}}`; reference as `${user_config.KEY}`; `sensitive` ⇒ credential store |
| `engines` | `{"claude-code":">=2.1.400"}` | semver range; v2.1.323+ (omit to support very old versions) |
| `network.hosts` | array | informational |
Minimal: `{"name":"research-kit","version":"0.1.0","description":"…"}`. Unknown fields are ignored (validate warns).

### `marketplace.json` (`.claude-plugin/marketplace.json`; paths resolve from the repo root, not from `.claude-plugin/`)
```json
{
  "name": "kits",
  "owner": { "name": "hellcat123git" },
  "description": "Scenario kits for AI coding agents",
  "metadata": { "pluginRoot": "./plugins" },
  "plugins": [
    { "name": "research-kit", "source": "./plugins/research-kit",
      "description": "Technical research mode", "category": "research", "tags": ["research"] },
    { "name": "external", "source": { "source": "github", "repo": "org/repo", "ref": "v2.0.0", "sha": "<40-hex>" } }
  ]
}
```
Top-level: `name` (req; letters/digits/`.`/`_`/`-`), `owner{name}` (req), `plugins[]` (req), `description`, `version`, `metadata.{description,version,pluginRoot}`, `forceRemoveDeletedPlugins`, `allowCrossMarketplaceDependenciesOn`, `renames`. **Reserved marketplace names:** `claude-code-marketplace, claude-code-plugins, claude-plugins-official, anthropic-*, agent-skills, knowledge-work-plugins…`, names containing non-ASCII, `claudeai-*`, and `inline, builtin, skills-dir, synced`. Use `kits`.
Entry fields: `name`, `source` (req); `description, version, category, tags, strict (default true), relevance, dependencies, engines, defaultEnabled, displayName, metadata, headers, headersHelper`. With `strict:true` plugin.json is authoritative and entry component fields are appended; `strict:false` + plugin.json + entry components ⇒ conflict error.
**Source types:** relative `./path` (must not contain `..`; only works for `github/git/file/directory` marketplaces, NOT `url`/`settings`), `github{repo,ref,sha}`, `url{url,ref,sha}` (any git), `git-subdir{url,path,ref,sha}` (sparse), `npm{package,version,registry}`, `archive{url,sha256}`, `command{command,timeout,mode}`.

### Install/update CLI
```bash
claude plugin marketplace add hellcat123git/kits [--scope user|project|local] [--sparse dir…]
claude plugin install research-kit@kits --scope project   # user default
claude plugin update research-kit@kits
claude plugin marketplace update kits
claude plugin list | details <n> | enable|disable|uninstall <n>
claude plugin validate ./path [--strict]      # run in CI on every PR
claude plugin init <name> --with skills hooks
claude plugin tag [path]                      # release tags
# in a session: /plugin, /reload-plugins
```
`claude plugin install --json` / `marketplace add --json` print machine-readable result (v2.1.268/287+). `--marketplace <source>` flag installs by bare name and adds the marketplace first.

### How plugin updates work
- Claude computes a **version** per plugin: `plugin.json` `version` → entry `version` → else commit SHA (12 chars) for `github/url/git-subdir`/relative-in-git; `unknown` for npm / non-git local. Update detected only when the version changes. **If you pin `"version"`, bump it every release or nobody updates.** For a monthly cadence either omit `version` (track commits) or bump it with each release tag.
- Auto-update: after the first message of an interactive session Claude waits ≤10 min, refreshes marketplaces with `autoUpdate` on, updates installed plugins. New versions load on `/reload-plugins` or next start. Disabled by `DISABLE_AUTOUPDATER=1`, `DISABLE_UPDATES=1`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` unless `FORCE_AUTOUPDATE_PLUGINS=1`.
- Mid-session updates: hooks/MCP/LSP keep old path until `/reload-plugins`; monitors need restart. `claude plugin install name@mkt` refreshes the marketplace first; bare-name `claude plugin install` does NOT.
- Repo-shared plugins via `.claude/settings.json` `enabledPlugins` need per-user install + trust; project-scope plugin MCP servers go through the same approval as `.mcp.json`; monitors don't load. Plugins in a user's `~/.claude/settings.json` don't exist in cloud sessions.
- Project `.claude/plugins/` is **not scanned**. Put plain components in `.claude/skills|agents|commands` instead — works everywhere including cloud.

**Kit design implication:** ship two channels: (a) plain files copied into `.claude/` + `AGENTS.md`/`CLAUDE.md` by an installer script (works in cloud, Codex-adjacent), (b) the same content as a plugin marketplace for auto-updating local installs.

---

## 9. Claude Code on the web / cloud sessions / scheduled tasks

- Cloud session = fresh clone on Ubuntu 24.04 + environment (network level: None/Limited/Unrestricted+custom, env vars, **setup script**, Limited allows common package registries by default).
- **Setup script**: Bash, runs as root, before Claude starts, **before env vars are set**; must exit 0 (append `|| true`); keep < ~5 min to be cached; max 64 KB; cannot read secrets (use `with-network-secrets <cmd>` for network secrets). Anyone using the environment can read env vars + script — no secrets.
- Per-session installs → commit a **SessionStart hook** (`$CLAUDE_CODE_REMOTE=="true"` guard); dependencies resolved there work for any contributor. Hook timeout default 600 s.
- Carries over from repo: `CLAUDE.md`, `.claude/rules`, `.claude/skills|agents|commands`, `.claude/settings.json` hooks + `deny`/`ask` (NOT `allow` rules or `additionalDirectories` in Anthropic-hosted env), `.mcp.json` (single-repo sessions). Does NOT carry: `~/.claude/*`, user-scope plugins, `extraKnownMarketplaces`.
- **Scheduled tasks ("routines")**: cloud tasks via claude.ai/code or `/schedule` in CLI. Triggers: schedule (cron; minimum 1 h; 5-field cron is UTC unless `CRON_TZ=`), API token fire, GitHub event. Limits: 100 scheduled runs/h/account; 30 manual/API fires/h/task. Each run is a fresh cloud session (personal skills not available — use repo `.claude/skills`). Off-the-hour minutes (e.g. 9:07) start more punctually. Alternative: GitHub Action (§10). Local desktop scheduled tasks do read `~/.claude`.
- Auto mode / permission prompts in unattended runs: `-p` runs can't prompt; pre-allow tools or they're denied.

---

## 10. GitHub Action for monthly updates (`anthropics/claude-code-action@v1`)

Repo stats checked 2026-12-24: anthropics/claude-code-action ≈10.4k★, pushed 2026-12-23; openai/codex-action ≈1.3k★, pushed 2026-12-18; anthropics/skills ≈211k★.

**Auth secrets (pick one):** `ANTHROPIC_API_KEY` → input `anthropic_api_key`; or `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`, Pro/Max/Team/Ent) → `claude_code_oauth_token`; or workload identity federation (`anthropic_federation_rule_id` + `anthropic_organization_id`, needs `id-token: write`); Bedrock/Vertex/Foundry via `use_bedrock`/`use_vertex`/`use_foundry`. The Claude GitHub App must be installed (`/install-github-app` in Claude Code does app + secret + workflow); it needs Contents, Issues, Pull requests = read/write. Without `github_token` input the action acts as the Claude GitHub app.

**Key inputs:** `prompt` (text or `/skill-name` or `/plugin:skill`), `claude_args` (any CLI flags: `--model`, `--max-turns`, `--allowedTools`/`--allowed-tools`, `--disallowedTools`, `--mcp-config`, `--append-system-prompt`, `--permission-mode`), `settings` (JSON string or file path — can carry `permissions`, `env`), `plugin_marketplaces` + `plugins` (newline-separated; `plugin@marketplace`), `trigger_phrase` (`@claude`), `base_branch`, `branch_prefix` (`claude/`), `use_commit_signing`, `ssh_signing_key`+`bot_id`+`bot_name`, `track_progress`, `allowed_bots`, `allow_fork_prs`, `path_to_claude_code_executable`. Deprecated (don't use): `mode, direct_prompt, override_prompt, custom_instructions, max_turns, model, allowed_tools, disallowed_tools, mcp_config, claude_env`. Mode auto-detected: with `prompt` set on a non-comment event ⇒ automation mode. Default permission mode in the action is **auto**; narrow allow rules still recommended. If a skill lives in the repo, `actions/checkout` first.

**Monthly workflow template** (cron + manual trigger, opens a PR; schedule only runs from the default branch; GitHub disables schedules in public repos after 60 days of no activity — the monthly PR merges count as activity, but add `workflow_dispatch` + a keep-alive note):
```yaml
name: Monthly kit refresh
on:
  schedule:
    - cron: "17 6 1 * *"        # 06:17 UTC on the 1st (avoid :00)
  workflow_dispatch: {}
concurrency: { group: monthly-refresh, cancel-in-progress: false }
jobs:
  refresh:
    runs-on: ubuntu-latest
    timeout-minutes: 45
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
    steps:
      - uses: actions/checkout@v6
        with: { fetch-depth: 0 }
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          # or: claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
          prompt: "/refresh-kits"        # a skill in .claude/skills/refresh-kits/
          claude_args: |
            --model claude-sonnet-5
            --max-turns 60
            --allowedTools "Read,Write,Edit,Glob,Grep,WebFetch,WebSearch,Bash(git *),Bash(gh *),Bash(curl *),Bash(jq *),Bash(claude plugin validate *)"
      - name: Ensure a PR exists
        env: { GH_TOKEN: "${{ github.token }}" }
        run: gh pr list --head "$(git branch --show-current)" || true
```
Notes: GITHUB_TOKEN PRs/pushes don't trigger other workflows (CI won't run on Claude's commits unless a PAT/GitHub App token or `github_token` input is used — documented troubleshooting item). Set `--max-turns` + `timeout-minutes` + `concurrency` to cap cost. Model-ID strings in docs: `claude-sonnet-5`, `claude-opus-5-5` (docs examples; verify with `claude --model` at build time). Optionally add a second job running `claude plugin validate . --strict` on every PR. For the search-API-only GitHub environment, give the refresh skill `gh api` calls with `GH_TOKEN`.
**Codex equivalent:** `openai/codex-action` (README not read — **UNVERIFIED**; expected inputs: `openai-api-key`, `prompt`, sandbox/safety settings) or run `codex exec` in a workflow step with `OPENAI_API_KEY`.

---

## 11. OpenAI Codex (mostly UNVERIFIED — official host blocked; from search snippets)

| Feature | What snippets say |
|---|---|
| Instructions | `AGENTS.md`. Global: `~/.codex/AGENTS.override.md` else `~/.codex/AGENTS.md` (`CODEX_HOME` overrides). Then walks from project root (git root; if none, only cwd) down to cwd; **per directory** checks `AGENTS.override.md`, `AGENTS.md`, then names in `project_doc_fallback_filenames`; **at most one file per directory**; concatenated root→leaf (closer wins by position). Empty files skipped; stops at `project_doc_max_bytes` (default **32 KiB**; docs example 65536). Restart Codex after config changes. |
| Config | `~/.codex/config.toml`; project `.codex/config.toml` honored only for **trusted** projects. Keys: `project_doc_max_bytes`, `project_doc_fallback_filenames = [...]`, `[mcp_servers.*]`, `approval_policy`, `sandbox_mode`, `model`, profiles. Full reference: developers.openai.com/codex/config-reference — UNVERIFIED details. |
| Skills | Same agentskills.io `SKILL.md`. Repo: `.agents/skills/` scanned from cwd up to repo root; user: `~/.agents/skills/` (official skills page). **Discrepancy:** the "create skill" page shows `.codex/skills` / `~/.codex/skills`. Install to `.agents/skills/` and (cheaply) symlink/copy to `.codex/skills/`. Required: `name` (≤100 chars, one line), `description` (≤500 chars, one line); extra keys ignored. Metadata loaded at start, body loaded on use. Optional `agents/openai.yaml` for UI metadata. Invocation: implicit by description or explicit by naming the skill (`$skill-name` style — UNVERIFIED). |
| MCP | `~/.codex/config.toml` / project `.codex/config.toml`: `[mcp_servers.<name>]` with `command` (req for stdio), `args`, `env` (inline table or `[mcp_servers.<name>.env]`), `env_vars` (forward existing vars), `cwd`; streamable-HTTP servers use `url` (+ bearer token env var — UNVERIFIED field name). CLI: `codex mcp add <name> --env K=V -- <cmd>`. Example: `[mcp_servers.context7]\ncommand="npx"\nargs=["-y","@upstash/context7-mcp"]`. Note TOML, not JSON; no `.mcp.json`. |
| Subagents | Custom agents as TOML files `~/.codex/agents/*.toml` or `.codex/agents/*.toml` (fields UNVERIFIED: likely `name`, `description`, `developer_instructions`, `model`, `sandbox_mode`). Whether plugins can bundle them: sources conflict — treat as NOT bundleable. |
| Plugins | Dir with required `.codex-plugin/plugin.json` (name, version, description reported); optional `skills/`, `.mcp.json`, `.app.json`, `hooks/hooks.json`. Marketplace file: `.agents/plugins/marketplace.json` (repo) / `~/.agents/plugins/marketplace.json` (personal). All UNVERIFIED — pin down before building. |
| Hooks | `hooks.json` with lifecycle events; reportedly behind feature flag `codex_hooks = true` in `config.toml`; admins can set `allow_managed_hooks_only = true` in `requirements.toml` (confirmed in openai/codex `docs/config.md`). |
| Custom prompts / slash commands | Older `~/.codex/prompts/*.md` mechanism, being superseded by skills — UNVERIFIED. |
| Non-interactive | `codex exec "<prompt>"`; GitHub: `openai/codex-action`. |

The openai/codex repo `docs/*.md` files (agents_md, skills, config) are only stubs pointing at developers.openai.com.

---

## 12. Side-by-side mapping: Claude Code vs Codex

| Concept | Claude Code | Codex (see §11; UNVERIFIED where noted) |
|---|---|---|
| Project instructions | `CLAUDE.md` (also reads `AGENTS.md` if no CLAUDE.md, v2.1.277+) | `AGENTS.md` (+ `AGENTS.override.md`), one per dir, 32 KiB cap |
| User instructions | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` |
| Local-only instructions | `CLAUDE.local.md` | `AGENTS.override.md` (override semantics, not "local") |
| Path-scoped rules | `.claude/rules/*.md` with `paths:` | nested `AGENTS.md` per directory |
| Imports | `@file` (depth 4) | none known; use fallback filenames / split files |
| Skills (project) | `.claude/skills/<n>/SKILL.md` | `.agents/skills/<n>/SKILL.md` (maybe `.codex/skills`) |
| Skills (user) | `~/.claude/skills/` | `~/.agents/skills/` (maybe `~/.codex/skills`) |
| Skill frontmatter | many fields (§2) | `name`, `description` (+ extras ignored); `agents/openai.yaml` |
| Subagents | `.claude/agents/*.md` (YAML+MD) | `.codex/agents/*.toml` |
| Slash commands | `.claude/commands/*.md` → skills | prompts / skills |
| Output styles | `.claude/output-styles/*.md` | none (use AGENTS.md / profile) |
| Hooks | `settings.json` `hooks`, plugin `hooks/hooks.json`; 30+ events; JSON stdin/stdout, exit 2 blocks | `hooks.json`, feature-flagged, fewer events (UNVERIFIED) |
| MCP config file | `.mcp.json` (JSON, `mcpServers`) / `~/.claude.json` | `config.toml` `[mcp_servers.*]` (TOML) |
| MCP add CLI | `claude mcp add --transport http|stdio …` | `codex mcp add name -- cmd` |
| Settings | `.claude/settings.json` (JSON) | `.codex/config.toml` (TOML), trusted projects only |
| Permissions | `permissions.allow/ask/deny` rule strings | `approval_policy` + `sandbox_mode` (+ rules files, UNVERIFIED) |
| Plugin manifest | `.claude-plugin/plugin.json` | `.codex-plugin/plugin.json` |
| Marketplace | `.claude-plugin/marketplace.json` in repo root; `claude plugin marketplace add owner/repo` | `.agents/plugins/marketplace.json` |
| Plugin root var | `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` | UNVERIFIED |
| Cloud/web | claude.ai/code, `--cloud`, environments + setup script, routines | Codex cloud (UNVERIFIED) |
| CI action | `anthropics/claude-code-action@v1` | `openai/codex-action` |
| Headless | `claude -p "…" --output-format json|stream-json` | `codex exec` |

---

## 13. Build checklist for kits (derived)

1. **Canonical content**: `AGENTS.md` (shared) + 3-line `CLAUDE.md` importing it; skills in `.agents/skills/` **and** `.claude/skills/` (symlink or installer copy; keep frontmatter to the six portable fields; description ≤500 chars to satisfy Codex).
2. **Each kit = a plugin + a plain-file bundle** (installer copies to `.claude/` so cloud sessions work). Marketplace name `kits`; plugin names kebab-case, not starting `claude-`/`anthropic-`.
3. **Mode detection**: SessionStart hook (matcher `startup`) printing a short banner / `additionalContext` (≤10k chars); or a `mode-detect` skill with a strong description. Keep always-on context < ~200 lines.
4. **MCP**: ship `.mcp.json` with `type` set on every entry and `${VAR}` for secrets; pre-approve via `enabledMcpjsonServers` in user/local settings only; document that cloud/`-p` sessions auto-load project servers.
5. **Permissions**: ship a conservative `permissions` block (deny `.env`, secrets; allow read-only research bash). `auto`/`bypassPermissions` can't be set from project settings.
6. **Monthly update**: GitHub Action cron + `workflow_dispatch`, invoking a `refresh-kits` skill; opens a PR; CI step `claude plugin validate . --strict`; set `autoUpdate: true` for the marketplace; bump `version` (or omit) each release; tag with `claude plugin tag`. Use `/doctor prompt-audit` inside the refresh job to prune stale instructions.
7. **Subagents for token efficiency**: `model: haiku|sonnet`, `tools` allowlist, `maxTurns`, short-return contract in the prompt.
8. **Verification**: `claude plugin validate`, `claude --debug` (skill/agent field typos), `/doctor`, `/context`.

### Open items to verify when `developers.openai.com` is reachable
Codex skill dir (`.agents` vs `.codex`), subagent TOML field names, plugin manifest schema + marketplace schema, hooks events/feature flag, remote-HTTP MCP fields, `codex-action` inputs, custom-prompts status.
