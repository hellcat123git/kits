# 01 - Skills, plugins and the agent-harness extension ecosystem (as building blocks for kits)

Researched 2026-12-10. Sources: raw GitHub READMEs/manifests (fetched live), code.claude.com docs (fetched live), web search snippets. NOTE: the GitHub REST API, shields.io and agentskills.io were blocked from this sandbox, so **star counts below are UNVERIFIED** (taken from search snippets / aggregators) unless stated otherwise. Activity was verified via CHANGELOGs or manifest contents where possible.

## TL;DR

- **SKILL.md is now the cross-harness lingua franca.** Agent Skills (folder + `SKILL.md` with YAML `name`/`description`, optional `scripts/ references/ assets/`) was published as an open standard Dec 2025 and donated to the Agentic AI Foundation (announced 2026-10-22). Anthropic claims 70+ platforms adopted it (Cursor, Copilot, VS Code, Codex, Gemini CLI, OpenCode, Antigravity, Kiro, Pi, Hermes...). A kit should ship skills in this format first and treat harness-specific packaging (Claude plugin, Codex plugin, Gemini extension) as thin wrappers.
- **Claude Code plugins are the right "kit" unit for Claude Code.** A plugin bundles skills, agents, commands, hooks, MCP servers, LSP servers, output styles and `userConfig` prompts; a marketplace is just a git repo with `.claude-plugin/marketplace.json`. Plugins support **`dependencies`** on other plugins (incl. cross-marketplace), and projects can pin `extraKnownMarketplaces` + `enabledPlugins` in `.claude/settings.json`. That is exactly the primitive needed for "agent reads repo, installs a scenario kit".
- **Universal installer exists:** `npx skills add <owner/repo> [--skill X] [-a claude-code] [-g]` (vercel-labs/skills, supports ~80 agents, catalog at skills.sh). Use it as the cross-harness install path.
- **Official marketplace (`claude-plugins-official`) has 316 plugins today** and already contains research building blocks: `exa`, `tavily`, `firecrawl`, `brightdata-plugin`, `nimble`, `youdotcom-agent-skills`, `context7`, `sourcegraph`, `github`, `playwright`, `chrome-devtools-mcp`, `browser-use`, plus Anthropic's `frontend-design`, `feature-dev`, `claude-code-setup`, `skill-creator`, `plugin-dev`, `learning-output-style`, `champion-kit` (hackathons!).
- **"Taste skill" = `Leonxlnx/taste-skill`** (MIT, v2.5.1 on 2026-11-07, anti-slop website builder with browser-verified checker). Strong alternatives: `pbakaus/impeccable` (1 skill, 20+ commands, 62 deterministic slop rules, critique/audit), Anthropic `frontend-design`, `emilkowalski/skills` (animation/UI taste), `nextlevelbuilder/ui-ux-pro-max-skill` (design-system generator).
- **"Ponytail" = `DietrichGebert/ponytail`** (MIT, v5). Not a design skill: it is a "lazy senior dev" skill that makes agents write less code (reuse existing code/stdlib/native platform). Project claims ~53-54% less code; JetBrains' independent 80-task test measured ~15% less code, ~10% lower cost, ~11% faster. Good default for hackathon kits.
- **Best research building blocks:** `mvanhorn/last30days-skill` (very active, v4.10.0 released today; Reddit/X/YouTube/HN/arXiv/GitHub recency research), `199-biotechnologies/claude-deep-research-skill` (scoped multi-phase cited reports), `collaborative-deep-research/agent-papers-cli` (paper + search CLIs + 4 skills), `lingzhi227/agent-research-skills` (31 academic + repo-analysis skills), Repomix Explorer skill and DeepWiki MCP for repo analysis.
- **No one has built "scenario kits" in the sense the user wants.** Closest: SuperClaude (modes incl. Deep Research), `davila7/claude-code-templates` (1,980+ components, installs "stacks" with one command), `wshobson/agents` (93 plugins, one Markdown source -> adapters for 7 harnesses), `affaan-m/everything-claude-code` (ECC), Anthropic's own `champion-kit`/`claude-code-setup`, and many single-stack "starter kits". This is the gap the kits repo fills.

## 1. Agent Skills standard

- **Spec:** https://agentskills.io/specification (source: `agentskills/agentskills` repo, `docs/specification.mdx`). Anthropic's reference skills: https://github.com/anthropics/skills (Apache-2.0 for most; `spec/` and `template/` dirs).
- **Format:** directory with `SKILL.md`. Frontmatter fields: `name` (required, <=64 chars, lowercase/digits/hyphens), `description` (required, <=1024 chars, says what + when), `license`, `compatibility` (<=500 chars, environment requirements), `metadata` (string map), `allowed-tools` (experimental). Optional `scripts/`, `references/`, `assets/`.
- **Progressive disclosure:** ~100 tokens of metadata loaded at startup per skill; full body (<5000 tokens recommended) loaded on activation; references/scripts loaded only when needed. Implication for kits: installing many skills is cheap in context, but *descriptions must be precise* or skills misfire (Tessl's review of taste-skill criticized its trigger wording).
- **Governance:** donated to Agentic AI Foundation (claude.com changelog 2026-10-22). 70+ adopting platforms per Anthropic; 26+ per a Strapi blog (older count).
- **Harness support (from READMEs of impeccable/ponytail/superpowers/wshobson, cross-checked):** Claude Code, Codex CLI/App, Gemini CLI (via extensions; skills since ~Mar 2026), Cursor (skills + plugin marketplace launched ~Feb 2026), GitHub Copilot (CLI + VS Code), OpenCode, Google Antigravity, Kiro, Devin, Factory Droid, Pi, Hermes Agent, Qoder, Qwen Code, Kimi Code, Grok Build, Mistral Vibe, Trae, Windsurf/Cline (instruction-only via AGENTS.md/rules). UNVERIFIED claim from one blog: consumer Gemini CLI moving to Antigravity CLI mid-2026.
- **Anthropic repo plugin bundles** (`/plugin marketplace add anthropics/skills`): `document-skills` (xlsx, docx, pptx, pdf), `example-skills` (algorithmic-art, brand-guidelines, canvas-design, doc-coauthoring, frontend-design, internal-comms, mcp-builder, skill-creator, slack-gif-creator, theme-factory, web-artifacts-builder, webapp-testing), `claude-api`, `academy-guide`, `discernment-nudge`.
- **Universal installer:** https://github.com/vercel-labs/skills — `npx skills add vercel-labs/agent-skills --skill web-design-guidelines -a claude-code` (Node >=22.20). Project-scope by default, `-g` for global. `npx skills find` to search. Directory/leaderboard: https://skills.sh. Other registries: tessl.io (quality scoring), claudemarketplaces.com, claudepluginhub.com, skillsmp.com, aitmpl.com.

## 2. Claude Code plugins and marketplaces

- **Docs:** https://code.claude.com/docs/en/plugin-marketplaces, https://code.claude.com/docs/en/plugins-reference, https://code.claude.com/docs/en/discover-plugins.
- **Plugin layout:** `.claude-plugin/plugin.json` (manifest) + `skills/`, `agents/`, `commands/`, `hooks/hooks.json`, `.mcp.json`, `.lsp.json`, `output-styles/`, `monitors/monitors.json` at plugin root. Manifest keys include `userConfig` (prompts the user for values, e.g. API keys, on enable), `defaultEnabled`, **`dependencies`** (`"name"`, `"name@marketplace"`, or `{name, marketplace, version}`; dependencies auto-enable), `mcpServers`, `hooks`, `lspServers`, `outputStyles`, `experimental.{themes,monitors,evals}`.
- **Marketplace:** repo with `.claude-plugin/marketplace.json` listing entries (`name`, `source` = relative path / git URL+sha / GitHub). Install id is `<plugin>@<marketplace>`.
- **CLI (scriptable, important for autonomous kit install):**
  ```bash
  claude plugin marketplace add owner/repo        # or ./local-dir or URL
  claude plugin install my-plugin@my-marketplace
  claude plugin validate ./my-marketplace          # check before publishing
  claude --plugin-dir ./my-plugin                  # dev without a marketplace
  ```
  In-session equivalents: `/plugin marketplace add ...`, `/plugin install ...`, `/plugin update`.
- **Project-level pinning** in `.claude/settings.json`: `extraKnownMarketplaces` (applies after folder trust) and `enabledPlugins`. In Anthropic-hosted multi-repo sessions only these two keys are read from each repo's settings. This lets a kit repo declare "this project uses these plugins" declaratively.
- **Anthropic marketplaces:**
  - `claude-plugins-official` (auto-added): https://github.com/anthropics/claude-plugins-official — **316 plugins** (counted from live marketplace.json today). Anthropic-authored: agent-sdk-dev, champion-kit, claude-code-setup, claude-md-management, claude-security, code-modernization, code-review, code-simplifier, commit-commands, cwc-makers, explanatory-output-style, feature-dev, frontend-design, hookify, learning-output-style, math-olympiad, math-proof, mcp-apps, mcp-server-dev, mcp-tunnels, playground, plugin-dev, pr-review-toolkit, project-artifact, ralph-loop, receipts, security-guidance, session-report, skill-creator, theme-examples, *-lsp plugins.
  - `claude-community`: `/plugin marketplace add anthropics/claude-plugins-community` (read-only mirror; submit via form).
  - Demo: `/plugin marketplace add anthropics/claude-code`.
- **Relevant official-marketplace plugins for kits:**
  - Web research: `exa` (search + "deep research", people/company/papers), `tavily` (search/extract/crawl/research), `firecrawl` (scrape/crawl to markdown), `brightdata-plugin`, `nimble`, `youdotcom-agent-skills`, `browser-use`, `playwright`, `chrome-devtools-mcp`.
  - Code/repo research: `context7` (up-to-date library docs), `sourcegraph` (cross-repo code search), `github`, `gitlab`, `lumen` (local semantic code search).
  - Meta/setup: `claude-code-setup` (analyzes a codebase and recommends hooks, skills, MCP servers, subagents: very close to the kit idea), `claude-md-management`, `skill-creator`, `plugin-dev`, `hookify`.
  - Scenario-flavored: `champion-kit` (run hackathons and office hours, AI maturity report), `learning-output-style` / `explanatory-output-style` (learning mode), `learn-with-coursera`, `feature-dev`, `superpowers`, `ralph-loop` (autonomous loops), `frontend-design`, `superdesign`, `figma`, `playground`, `session-report` (token/cost report; useful to prove "few tokens").
- **Other harness equivalents:** Codex plugins (Mar 2026; `codex plugin marketplace add owner/repo`, `codex plugin add x@y`), Gemini CLI extensions (git-distributed; bundle MCP, commands, skills, hooks, themes; gallery at geminicli.com/extensions), Cursor plugin marketplace (curated). Many repos now ship both `.claude-plugin/` and `.codex-plugin/` manifests from one source (taste-skill, ponytail, wshobson/agents).

## 3. Subagents, slash commands, hooks (kit-relevant notes)

- **Subagents** (`agents/*.md` with frontmatter `name`, `description`, `tools`, `model`): the main token-saving lever for a research kit. Fan out web/repo searches to cheap subagents (haiku/sonnet), return only distilled findings to the main context.
- **Slash commands:** being folded into skills (skills are user-invocable as `/name`; ECC calls its commands "legacy shims"). New kits should author skills, not commands.
- **Hooks** (`hooks/hooks.json`: SessionStart, PreToolUse, PostToolUse, Stop, etc.): use SessionStart to print kit status / check deps; PreToolUse to block unsafe installs. `hookify` plugin generates hooks from conversation patterns. Output styles (`learning-output-style`) are useful for a "learning" kit.

## 4. Curated lists (discovery sources for the research kit)

| List | Link | Focus | Stars (UNVERIFIED) |
|---|---|---|---|
| awesome-claude-code | https://github.com/hesreallyhim/awesome-claude-code | skills, hooks, commands, agents, plugins, workflows; editorialized | ~53k |
| ComposioHQ/awesome-claude-skills | https://github.com/ComposioHQ/awesome-claude-skills | skills by category (research, design...) | ~73k |
| VoltAgent/awesome-agent-skills | https://github.com/VoltAgent/awesome-agent-skills | 1,000+ cross-harness skills | ~31k |
| travisvn/awesome-claude-skills | https://github.com/travisvn/awesome-claude-skills | skills, smaller/curated | UNVERIFIED |
| punkpeye/awesome-mcp-servers | https://github.com/punkpeye/awesome-mcp-servers | MCP servers (README is 1.8 MB: grep it, never read whole) | very high |
| ComposioHQ/awesome-claude-plugins | https://github.com/ComposioHQ/awesome-claude-plugins | plugins | UNVERIFIED |
| jqueryscript/awesome-claude-code | https://github.com/jqueryscript/awesome-claude-code | alt list (static star counts) | UNVERIFIED |
| davila7/claude-code-templates / aitmpl.com | https://github.com/davila7/claude-code-templates | 1,980+ installable components | UNVERIFIED |

All READMEs fetched fine via raw.githubusercontent.com. Token tip for the kit: grep these lists by keyword (as done here) instead of reading them.

## 5. (a) Research-oriented skills, plugins and agents

1. **last30days** — https://github.com/mvanhorn/last30days-skill. Researches a topic across Reddit (top comments + upvotes, no key), X, YouTube (transcripts/comments), HN, Polymarket, arXiv, Techmeme, GitHub, web for the last 30 days; scores by community signal. **v4.10.0 released 2026-12-10** (very active). Some sources need keys (X/xAI; older versions needed OpenAI for Reddit). Install: `/plugin marketplace add mvanhorn/last30days-skill` + `/plugin install last30days`, or `npx skills add mvanhorn/last30days-skill -g`. *Why:* exactly the "forums / what people actually use" leg of the bird's-eye report.
2. **claude-deep-research-skill** — https://github.com/199-biotechnologies/claude-deep-research-skill. Pipeline Scope > Plan > Retrieve (parallel search + agents) > Triangulate > Outline > Synthesize > Critique (loop-back) > Refine > Package. Modes Quick (2-5 min) / Standard / Deep / UltraDeep (20-45 min). Citations persisted in `sources.json` (survives compaction), credibility scoring. Optional `search-cli` aggregates Brave/Serper/Exa/Jina/Firecrawl. Install: `git clone ... ~/.claude/skills/deep-research`. *Why:* best general report-writer template; adopt its "Quick" mode for token thrift.
3. **agent-papers-cli** — https://github.com/collaborative-deep-research/agent-papers-cli. `pip install agent-papers-cli` gives `paper` (read/skim arXiv/local PDFs, cached) and `paper-search` (Google, Scholar, Semantic Scholar, PubMed, webpage extract) + 4 skills (deep-dive, literature review, fact-check). *Why:* CLI-first = token-cheap; good for academic leg.
4. **agent-research-skills** — https://github.com/lingzhi227/agent-research-skills. 31 skills for the paper lifecycle (search to slides) plus **GitHub repository analysis for research topics**; Semantic Scholar key optional. `npx skills add lingzhi227/agent-research-skills -g -a claude-code`. Heavier; scripts assume global install.
5. **Exa / Tavily / Firecrawl / You.com / Bright Data plugins** (official marketplace) — MCP + research skills; need API keys (Exa, Tavily, Firecrawl have free tiers; UNVERIFIED current limits). Pick one primary search API, Firecrawl for extraction.
6. **Repo analysis:** Repomix Explorer skill (https://repomix.com/guide/repomix-explorer-skill; packs local/remote repo into one file in /tmp), DeepWiki MCP (`claude mcp add -t http deepwiki https://mcp.deepwiki.com/mcp`; ask questions about any public repo without cloning: most token-efficient), gitingest skills (community), `context7` for library docs, `sourcegraph` plugin for cross-repo search.
7. **SuperClaude** — https://github.com/SuperClaude-Org/SuperClaude_Framework. `/sc:research` with Quick/Standard/Deep/Exhaustive depths, Tavily for search, Context7 for docs. Many forks with differing feature sets; heavyweight.
8. Others seen: `Agents365-ai/365-skills` (semanticscholar, paper-fetch; note paper-fetch includes a Sci-Hub fallback: legal risk, exclude), `K-Dense-AI/scientific-agent-skills` (large science skill set), `KalarisLabs/research-agent-skills` (280+ academic), `WenyuChiou/ai-research-skills`, `ScrapeCreators/social-media-research-skills`, `GiaSip/giasip-research`, `mims-harvard/ToolUniverse` literature deep research. Anthropic also ships a `deep-research` skill (orchestrates research subagents) in claude.ai/Cowork-style environments; not found in the public anthropics/skills repo (UNVERIFIED whether it is published).

## 6. (b) "Taste" / design-quality skills (and what "ponytail" is)

1. **Taste Skill** — https://github.com/Leonxlnx/taste-skill (MIT; v2.5.1, 2026-11-07; site tasteskill.dev; desktop app TasteCode). One skill `design-taste-frontend` that builds company websites "at figma.com / x.ai level": classifies business type, plans screen by screen, one design system, real photos (bundled Wikimedia set), real brand icons, motion rules, and a **browser-run checker + finish gate**. Needs Node 22+ and Chrome/Chromium; no API keys. Older variants (high-end-visual-design, minimalist-ui, industrial-brutalist-ui, gpt-taste, v1) moved to `Leonxlnx/taste-skill-classics`; image-gen skills to `Leonxlnx/imagegen-skills`. Install:
   ```
   npx skills add https://github.com/Leonxlnx/taste-skill --skill "design-taste-frontend"
   /plugin marketplace add Leonxlnx/taste-skill && /plugin install taste-skill@taste-skill
   codex plugin marketplace add Leonxlnx/taste-skill && codex plugin add taste-skill@taste-skill
   ```
   Stars: 8k-28k per third parties (UNVERIFIED). Very likely the "taste skill" the user meant.
2. **Impeccable** — https://github.com/pbakaus/impeccable (Paul Bakaus; site impeccable.style). Started from Anthropic's frontend-design; now 1 skill with ~20-23 subcommands (`/impeccable init|critique|audit|polish|bolder|typography|color|motion...`), 62 deterministic slop-detection rules, `critique` (heuristic scoring) and `audit` (a11y/perf/theming/responsive, P0-P3). Install `npx impeccable install` (detects harnesses; supports ~19 incl. Claude Code, Codex, Gemini CLI, Copilot, Cursor-family). Best "reviewer" complement to taste-skill. Stars ~63k (UNVERIFIED, aggregator).
3. **Anthropic frontend-design** — official marketplace plugin `frontend-design` and `anthropics/skills/skills/frontend-design`. Lightweight baseline; no scripts.
4. **emilkowalski/skills** — https://github.com/emilkowalski/skill (Emil Kowalski, ex-Vercel/Linear). Animation and UI-craft taste (`/emil:animate`, `/emil:review-animations`). `/plugin marketplace add emilkowalski/skills` + `/plugin install emil@emilkowalski`.
5. **UI UX Pro Max** — https://github.com/nextlevelbuilder/ui-ux-pro-max-skill. Design-system generator (patterns, palettes, typography by industry), multi-platform.
6. Others: `vercel-labs/agent-skills` `web-design-guidelines`, `h3nryprod01/design-taste` (merge of emil + impeccable + taste), `educlopez/ui-craft`, `bitjaru/styleseed`, `0design/unslop-skill`, `superdesign` plugin.
7. **Ponytail** — https://github.com/DietrichGebert/ponytail (MIT, v5, npm `@dietrichgebert/ponytail`, site ponytail.dev). "The lazy senior dev": one SKILL.md (+ compact `AGENTS.md`) that makes agents reuse existing components/stdlib/native platform features before writing code; modes `/ponytail lite|full|ultra|off`, `/ponytail-review`, `/ponytail-debt` (ledger of deliberate shortcuts). Install `/plugin marketplace add DietrichGebert/ponytail` + `/plugin install ponytail@ponytail`; Codex equivalent; others copy AGENTS.md. Claims -53% code/-41% time; JetBrains blog (2026-07) measured ~-15% code, -10.3% cost, -11% time over 80 paired tasks. Not a design skill, but sounds like what the user heard. Warn: only install from the original repo (author warns about impostor copies shipping binaries).

## 7. (c) Existing kit / bundle / profile / mode systems

| System | What it bundles | Scenario/profile notion | Notes |
|---|---|---|---|
| Anthropic `claude-code-setup` plugin | analyzer | recommends hooks/skills/MCP/subagents for a codebase | closest official analog to "agent configures itself" |
| Anthropic `champion-kit` | skills | hackathons, office hours, AI-adoption report | only official "hackathon" artifact found |
| `davila7/claude-code-templates` (aitmpl.com) | 1,980+ skills/agents/commands/hooks/MCP/settings | `--agent ... --command ... --mcp ...` "stacks" in one npx line; PRs scanned by NVIDIA SkillSpector | best catalog to source components from |
| `wshobson/agents` | 93 plugins, 199 agents, 185 skills, 103 commands | per-domain plugins | **one Markdown source in Claude plugin format + adapters for Codex, Cursor, OpenCode, Antigravity, Copilot, Pi** (model, permission mapping): architecture to copy |
| `affaan-m/everything-claude-code` (ECC) | 72 agents, 328 skills, hooks, memory, AgentShield scanner | "plan > test > implement > review > verify > remember" system | heavy; Claude-first with Codex/Qoder paths |
| `obra/superpowers` | dev-methodology skills (brainstorming, TDD, subagent-driven dev) | always-on methodology | installs on ~17 harnesses; in official marketplace |
| SuperClaude Framework | commands, agents, 7 modes (Brainstorm, Deep Research, Token-Efficiency...) | **modes ≈ profiles** | fork sprawl |
| `NeoLabHQ/context-engineering-kit` | plugins (sdd, reflexion, review, kaizen) | technique kits | token-minimal design |
| `revfactory/harness` | meta-skill | designs domain-specific agent teams | idea source for kit generator |
| Starter kits (TheDecipherist/claude-code-mastery-project-starter-kit, CaptainCodeAU/claude-code-starter-kit, kumaran-is/claude-code-onboarding, sdvsignal/kit-claude-code-starter, Taiizor/agents-md-cookbook) | CLAUDE.md + skills + .mcp.json templates | per stack / team, not per scenario | none is scenario-driven or self-installing |

Conclusion: nothing found that (1) is a repo an agent reads, (2) detects the scenario, (3) installs a scenario-specific bundle across harnesses. The kit repo is novel; reuse components rather than frameworks.

## Recommendations for the research kit (ranked)

1. **Package format:** author each kit as a Claude Code plugin whose `plugin.json` uses `dependencies` to pull in third-party plugins, with skills in plain Agent Skills format so `npx skills add` works for other harnesses. Generate Codex/Gemini/Cursor wrappers wshobson-style. Ship an `AGENTS.md` fallback for instruction-only harnesses. Validate with `claude plugin validate`.
2. **Research core (install by default):** last30days (community signal), DeepWiki MCP (repo Q&A without cloning; cheapest), one search API plugin (Exa *or* Tavily; Firecrawl only if extraction needed), context7. Write our own thin `tech-landscape-research` skill borrowing 199-biotechnologies' pipeline + `sources.json` citation persistence, defaulting to a "Quick/Standard" budget and subagent fan-out.
3. **Optional research add-ons:** agent-papers-cli (academic), Repomix Explorer (deep single-repo dive), gh CLI. Skip SuperClaude/ECC as dependencies (too heavy, overlapping); mine them for ideas.
4. **Build/hackathon kits:** taste-skill (generate) + impeccable (critique/audit) for websites; ponytail (lite/full) to keep code small; superpowers or Anthropic `feature-dev` for workflow; `champion-kit` for organizing hackathons.
5. **Learning kit:** `learning-output-style`, `explanatory-output-style`, Bloom tutoring skill (Li-Evan/Bloom), learn-with-coursera.
6. **Discovery inside the kit:** grep (not read) awesome-claude-code, VoltAgent/awesome-agent-skills, awesome-mcp-servers, the official marketplace.json (`jq` over 316 entries), and skills.sh / `npx skills find`.

## Open questions / risks

- Star counts and install figures are UNVERIFIED (API blocked here); re-check before ranking publicly.
- **Supply-chain risk:** skills run scripts with the agent's permissions. Ponytail and ECC both warn of impostor copies. Pin plugin sources to commit SHAs (marketplace `source.sha`), prefer official/known authors, consider scanning (NVIDIA SkillSpector, ECC AgentShield). Exclude Sci-Hub-using skills.
- API keys: Exa/Tavily/Firecrawl/X need keys; plugin `userConfig` can prompt, but an autonomous install flow must handle "no key" gracefully (DeepWiki, Reddit/HN via last30days, arXiv work keyless).
- Skill trigger collisions: installing taste-skill + impeccable + frontend-design together may cause overlapping activation; namespacing (plugin skills are `plugin:skill`) helps but descriptions should be tuned.
- Harness parity: hooks, subagents and `userConfig` are not portable; Gemini CLI's future (Antigravity transition) is UNVERIFIED.
- `extraKnownMarketplaces` only applies after the user trusts the folder; fully autonomous install still needs one human trust step.
