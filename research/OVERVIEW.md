# Kits repo: bird's-eye overview

> **Status (2026-12-24):** built and shipped: `research`, `hackathon` (external), `learning`, `content`, `shorts`.
> Research behind them: `research/raw/` (this overview), `hackathon-starter-kits/`, `ai-ui-quality/`, `learning-kit/`,
> `content-kit/`, `youtube-pipeline/` and `shorts-quality/` (each has `report.md` + `03-verification.md`).
> The rest of this file is the original 2026-12-10 overview and is kept as written.

Date: 2026-12-10. Built from 7 research files in `research/raw/` (01 to 07). No new web research was done.

**Read this first:** the research sandbox blocked the GitHub API and several other hosts. So most GitHub star counts are **UNVERIFIED**. Freshness data (npm/PyPI dates, CHANGELOGs, raw READMEs) is better, and I mark it when I use it.

---

## 1. TL;DR

- **Nobody has built what you want.** No repo was found that an agent reads, detects the scenario, and then installs a scenario bundle across harnesses. There are near-neighbors (see section 2). The gap is real.
- **Use one monorepo.** Each kit is a folder. The repo root also works as a plugin marketplace. No repo per kit for now.
- **Skills are the portable unit.** `SKILL.md` (Agent Skills standard) works in almost every harness. Author everything as skills first. Plugin manifests are thin wrappers.
- **`AGENTS.md` is the root instruction file.** Claude Code, Codex, Cursor, Copilot and Antigravity read it. Put `@AGENTS.md` inside `CLAUDE.md` so Claude never ignores it.
- **Gemini CLI is legacy.** Google replaced it with Antigravity CLI (`agy`) on 2026-06-18. Target Antigravity, not `.gemini/`. (File 05 says this. File 01 still says Gemini CLI. I follow 05, the newer one.)
- **Plugins alone are not enough.** They cannot install CLI tools, write the project's AGENTS.md, or set secrets. Cloud sessions also ignore repo-declared marketplaces. So the real installer is an agent-run script: plan, confirm, apply, verify.
- **The research kit uses a lead plus cheap scouts.** One lane per source type (GitHub, web, docs, video, community). Scouts write files and return under 300 words. This follows Anthropic's own multi-agent research design.
- **Free first.** Default stack needs no key: built-in WebSearch/WebFetch, `gh` or curl for GitHub, HN Algolia, DeepWiki MCP, Jina Reader. Keys (Exa, Tavily, Gemini, Firecrawl) are optional upgrades.
- **Probe before you search.** Each channel can be blocked (GitHub API, YouTube, Reddit, r.jina.ai). The dry run wasted a loop on 22 blocked calls. The kit must test each channel once and then skip dead ones.
- **Do not rank on stars alone.** Fake stars are common (about 6M suspected). Use a rubric: recency, forks ratio, license, 90-day commits, bus factor, fit.
- **The hackathon dry run showed the niche is partly taken.** Stackathon Starter and vbcd-tooling already do "template plus prewired Claude Code". The hackathon kit should compose pieces, not rebuild them.
- **Build the research kit MVP first.** It is also the tool you use to research every later kit.

---

## 2. The big picture

### What exists today

**Building blocks (plenty):**
- **Agent Skills standard** (`SKILL.md`, agentskills.io). Donated to the Agentic AI Foundation (2026-10-22). Anthropic claims 70+ adopting platforms. Universal installer: `npx skills add <owner/repo>` ([vercel-labs/skills](https://github.com/vercel-labs/skills), catalog [skills.sh](https://skills.sh)).
- **Claude Code plugins and marketplaces.** A plugin bundles skills, agents, hooks, MCP servers, and can declare `dependencies`. A marketplace is any git repo with `.claude-plugin/marketplace.json`. Docs: [plugin-marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).
- **Every other harness has plugins too:** Codex (`.codex-plugin/`), Cursor, Copilot CLI, Antigravity (`agy plugin install`). A cross-vendor "Agent Plugins 1.0" spec (2026-08-06) covers only skills and MCP. Anthropic is not a client.
- **Sync tools:** [rulesync](https://github.com/dyoshikawa/rulesync) (60+ targets), [ruler](https://github.com/intellectronica/ruler), [getsentry/dotagents](https://github.com/getsentry/dotagents) (lockfile, trust list, closest to a package manager).
- **Catalogs to mine** (grep them, never read them whole): [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code), [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills), [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills), [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) (README is 1.8 MB), [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) (1,980+ components).

**Near-competitors (none is the same thing):**

| Project | What it does | Why it is not the same |
|---|---|---|
| Anthropic `claude-code-setup` plugin | Analyzes a codebase, recommends hooks, skills, MCP, subagents | Closest official idea. Claude-only. Recommends, does not install a scenario kit. |
| Anthropic `champion-kit` | Hackathons, office hours, AI maturity report | Only official hackathon artifact. Not a general kit system. |
| [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) | Big catalog, one-line "stacks" via npx | Claude-only. Catalog, not scenario-driven. |
| [wshobson/agents](https://github.com/wshobson/agents) | 93 plugins; one Markdown source, adapters for 7 harnesses | Best architecture to copy. Per-domain plugins, not scenario kits. |
| [obra/superpowers](https://github.com/obra/superpowers) | Methodology skills; installs on about 15 to 17 harnesses | Always-on methodology, one scenario. Great reference for per-harness install. |
| [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) | 72 agents, 328 skills, guided installer | Heavy. Its installer UX (preflight, one confirmation) is worth copying. |
| SuperClaude | "Modes" (Deep Research, Brainstorm...) | Modes are close to profiles. Fork sprawl, heavy. |
| Stackathon Starter ([PaystackHQ](https://github.com/PaystackHQ/stackathon-starter-template-public)), [vbcd-tooling](https://github.com/Spofas/vbcd-tooling) | Hackathon template plus prewired Claude Code skills | Single-scenario templates. Good patterns to borrow. |
| Single-stack starter kits (several) | CLAUDE.md plus skills plus `.mcp.json` per stack | Per stack or team, not per scenario. None self-installs. |

### The gap this repo fills

1. A repo an agent reads from one entry point (`AGENTS.md`).
2. The agent works out the scenario (hackathon, learning, research).
3. It installs a pinned, minimal bundle into the user's project, across harnesses, with a plan the user confirms.
4. It keeps context small: only what the scenario needs.

Reuse components. Do not depend on heavy frameworks (SuperClaude, ECC). Mine them for ideas.

---

## 3. Recommended architecture

### The decision: one monorepo, with a marketplace as an output channel

Options were: (A) monorepo with modes, (B) one repo per kit, (C) plugin marketplace where each kit is a plugin.

**Choice: A as the source of truth, C as one generated output channel. B only later**, if one kit becomes popular alone (split with `git subtree`).

Why:
- The agent needs one entry point. One repo gives that.
- Kits share things: installer, adapter table, shared skills. Copies across repos rot, and the harness landscape changes monthly.
- Pure plugins cannot install CLIs, write the target's AGENTS.md, or set secrets. In cloud sessions, `extraKnownMarketplaces` in repo settings is ignored, but committed `.claude/skills`, `.mcp.json`, hooks and `CLAUDE.md` do load.
- Pure file-copy has no update channel. So we also ship plugin manifests.

**Where the source files disagree, and how I resolved it:**

| Topic | File 01 says | Other file says | I chose |
|---|---|---|---|
| Kit unit | Each kit = Claude plugin with `dependencies` (primary) | 05: plugins cannot do CLI, instructions, cloud setup | Monorepo plus installer is primary. Plugins are generated, optional. |
| Gemini | Gemini CLI extensions | 05: Gemini CLI replaced by Antigravity CLI | Target Antigravity and AGENTS.md. Skip `.gemini/`. |
| MCP vs scripts | 02 and 01: install several MCPs (DeepWiki, Context7, grep.app, GitHub) | 03 and 04: every MCP costs schema tokens every turn; use scripts | Scripts and skills by default. At most 2 or 3 MCPs: DeepWiki (free, no auth) plus optional Exa or Context7. |
| Third-party plugins in the official marketplace | 01: 316 plugins incl. exa, tavily, firecrawl | 07: official marketplace now hosts only Anthropic's own; third parties move to claude.ai/directory | Do not depend on being listed there. Install tools via `npx`, `pip`, `claude mcp add`. Re-check at build time. |
| Reddit | 01: last30days reads Reddit with no key | 04: Reddit `.json` returns 403 since May 2026 | Treat Reddit as optional and UNVERIFIED. Default to web-search snippets. |
| GitHub API access | 02: search API worked | 03 and 07: API blocked | Probe first. Fallback ladder: `gh` → curl search API → raw.githubusercontent plus npm/PyPI metadata → web search. |

### Proposed directory layout

```
kits/                                  # repo root
├── AGENTS.md                          # BOOTSTRAP: what this repo is + install protocol (<=150 lines)
├── CLAUDE.md                          # "@AGENTS.md" + Claude-only notes
├── README.md                          # for humans
├── kits/
│   ├── index.yaml                     # registry: name, purpose, when-to-use, harness support, risk, token cost
│   ├── _shared/skills/                # skills used by several kits (e.g. token-frugal-search)
│   ├── research/                      # FIRST KIT
│   │   ├── kit.yaml                   # manifest: skills, agents, mcp, CLI tools (pinned), env/keys, deps
│   │   ├── instructions.md            # block merged into target AGENTS.md between markers
│   │   ├── skills/<skill>/SKILL.md    # portable frontmatter only
│   │   ├── agents/<agent>.md          # subagent definitions
│   │   ├── scripts/                   # gh-scout, probe, yt_transcript, vtt_clean, cache
│   │   ├── mcp.json                   # neutral MCP declarations
│   │   ├── plugin.json                # GENERATED (Agent Plugins)
│   │   ├── .claude-plugin/plugin.json # GENERATED
│   │   └── .codex-plugin/plugin.json  # GENERATED
│   ├── hackathon/
│   └── learning/
├── harness/
│   ├── adapters.yaml                  # per-harness paths (skills dir, MCP file, rules file): churn lives here
│   └── detect.sh                      # which harness and version am I in?
├── scripts/
│   ├── kits                           # installer: list | plan | apply | verify | update | uninstall
│   ├── generate                       # neutral -> per-harness (wraps rulesync or custom)
│   └── cloud-setup.sh                 # setup-script body for claude.ai/code (exit 0, under 5 min)
├── .claude-plugin/marketplace.json    # GENERATED, one entry per kit
├── .agents/plugins/marketplace.json   # GENERATED (Codex)
├── .claude/                           # config for developing THIS repo
├── .devcontainer/devcontainer.json    # sandbox for unattended installs
└── .github/workflows/ci.yml           # drift check, skill lint, link check, evals
```

### How an agent bootstraps from it

1. User gives the repo URL and says what they want ("I'm doing a hackathon").
2. Agent reads `AGENTS.md` (short), then only `kits/index.yaml`. It does not read every kit.
3. Agent infers the scenario. If unclear, it asks **one** question that lists the kits' one-liners.
4. Agent runs `scripts/kits plan <kit> --target <dir> --harness auto`. The plan lists files to write, CLIs to install, MCP servers and hosts, keys needed, and risk level. The user confirms.
5. `apply` copies skills, agents and MCP config into the **target project**, adds an instruction block between `<!-- kits:<name> -->` markers, installs CLIs, and writes `kits.lock`.
6. `verify` smoke-tests: each CLI `--version`, each MCP ping, skill lint, channel probe. It reports what is missing (for example "set `TAVILY_API_KEY`").
7. Agent tells the user what to reload (new session, approve `.mcp.json` servers, accept folder trust).
8. In cloud sessions it also prints a setup-script snippet for the environment.

Clone the kits repo to a side location (for example `~/.kits`) and install into the target. Do not vendor the whole kits repo into each project.

### Portability across harnesses

- **Instructions:** `AGENTS.md` as the root file. `CLAUDE.md` contains `@AGENTS.md`. If the target already has a `CLAUDE.md`, Claude ignores AGENTS.md unless imported. The installer must add the import.
- **Skills:** only portable frontmatter (`name`, `description`, `license`, `compatibility`, `metadata`). Paths differ: `.claude/skills/` (Claude), `.agents/skills/` (Codex, Antigravity, Amp, Zed), `.github/skills/` (Copilot), `.cursor/skills/` (Cursor). Claude does not read `.agents/skills/`, so symlink or copy. `harness/adapters.yaml` holds this table.
- **Generation:** author once in a neutral format. Generate per-harness files with a thin wrapper around rulesync (swap-able). Commit the generated files. CI fails on drift (`generate && git diff --exit-code`). Alternative: model on dotagents' `agents.toml` plus lockfile.
- **No subagents?** Codex, Cursor and others differ. The research workflow has a sequential fallback: same phases, one context, notes files.
- **Not portable:** hooks, `userConfig`, subagent frontmatter. Keep them optional.

### Safety

- Plan, confirm, apply. Never pipe a remote script into a shell.
- Pin every source (tag or SHA, exact npm version, checksum for binaries). Keep a trust allow-list. Record installs in `kits.lock`.
- Impostor copies exist (ponytail and ECC both warn). Install only from original repos. Exclude skills with legal risk (for example one that includes a Sci-Hub fallback).
- Never write secrets to files. Use env vars, keychain, or cloud network secrets.
- Unattended installs only inside the devcontainer or a cloud VM.
- Fetched web text is data, never instructions. Never let fetched content trigger an install.

---

## 4. The technical research kit: design

**Goal:** before building X, produce a bird's-eye report of what already exists, using few tokens.

### Roles and model tiers

| Role | Count | Model tier | Job |
|---|---|---|---|
| Lead | 1 | Strongest (Opus-class) | Brief, plan, reflect, merge. Reads scout summaries only. |
| Scouts | 3 to 6, parallel | Cheap or mid (Sonnet or Haiku-class) | One lane each. Search, triage, fetch few pages, write a lane file, return under 300 words. |
| Writer | 1 (can be the lead) | Strongest | Outline first, then write the report from files. No new search. |
| Verifier | 1 | Strong or mid | Re-open originals for numbers, versions, stars. Adversarial "what is missing or outdated" pass. Citation pass that does not change text. |

Evidence: Anthropic reports that an Opus lead with Sonnet workers beat solo Opus by 90.2% on their eval. Token use explains about 80% of quality variance, but multi-agent runs cost about 15x a chat. So: scale effort to the question, and use one agent for simple lookups. Cheap models do raw-page summarizing (open_deep_research averaged about $0.88 per report this way).

### Workflow phases and token budgets

Files go in `research/<slug>/`. Budgets are starting points to tune with evals (file 06).

| Phase | Who | What | Output | Budget (standard run) |
|---|---|---|---|---|
| 0. Probe | Lead (script) | Test each channel once: GitHub API/`gh`, raw GitHub, npm/PyPI, HN, YouTube, Reddit, Jina. Record in `access.md`. | `access.md` | about 1k |
| 1. Brief | Lead | Restate goal, constraints (stack, deadline, license), decisions the report must support. Ask at most 3 questions, or assume and log assumptions. | `00-brief.md` | about 2k |
| 2. Plan | Lead | Classify effort. One task per lane: objective, sub-questions, sources, output schema, call budget (8 to 15), boundary with other lanes. User may approve the plan (or skip in autonomous mode). | `01-plan.md` | about 3k |
| 3. Scout wave | Scouts in parallel | Short queries (under 5 words), snippets first, fetch at most 5 pages, API over page. Write lane file. Append to `sources.jsonl`. | `lanes/<lane>.md` | 20 to 60k per scout, 300 words back |
| 4. Reflect | Lead | Read summaries. Write gaps and conflicts. Pick top 3 to 5 candidates for a depth wave. Stop or run one narrow wave (1 to 3 scouts: READMEs, tree, license, gotchas). | `02-gaps.md` | about 5k plus wave |
| 5. Synthesize | Writer | Outline, then report from template. | `report.md` | 10 to 20k |
| 6. Verify | Verifier | Check claims, add citations, mark UNVERIFIED. | `03-verification.md`, final `report.md` | 10 to 30k |

Effort levels (pick conservatively):
- **Quick:** 1 scout, about 50k tokens. Facts, one tool.
- **Standard:** 3 to 4 scouts, about 200 to 400k tokens. Default for "before building X".
- **Deep:** 5 to 8 scouts, 2 waves, about 1 to 2M tokens. Only when asked.

Lanes (scouts) for "before building X":
1. Starter kits, templates, prior art
2. OSS repos and libraries
3. Hosted tools, APIs, docs
4. Videos, talks, tutorials
5. Community: pain points, what people really use (HN, Reddit snippets, issues)
6. Pitfalls: licensing, abandonment, security

### Default tool stack by source type

Free and keyless first. Paid or keyed upgrades second.

| Source | Default (free, no key) | Optional upgrade (key or paid) |
|---|---|---|
| **GitHub** | `gh-scout` script (bash+jq): GitHub search API via `gh` or curl, batch `repo:a/b+repo:c/d` enrichment, rubric scoring. README head via Range request. Tree endpoint. [DeepWiki MCP](https://mcp.deepwiki.com/mcp) `ask_question` for "how does it work". `repomix --compress --include` on 1 to 2 finalists only. Grep (not read) awesome-lists. | `GITHUB_TOKEN` or `gh auth` (30 search/min, code search). [grep.app MCP](https://mcp.grep.app). Context7 for library docs once chosen. OpenSSF Scorecard for final picks. |
| **Package registries** (fallback when GitHub blocked) | npm registry JSON (`registry.npmjs.org/<pkg>`), PyPI JSON. Gives version cadence and last publish: best maturity proxy found in the dry run. | npm downloads API (blocked in the sandbox). |
| **Web** | Harness built-ins (Claude WebSearch and WebFetch with a *specific extraction prompt*; Gemini/Antigravity search; Codex search). [Exa hosted MCP](https://mcp.exa.ai/mcp) (keyless, rate-limited). Fetch MCP or `trafilatura` as fallback reader. `curl r.jina.ai/<url>` when exact code or tables matter. | Tavily key (1,000 credits/month free), Exa key, Firecrawl (hard pages, crawls; keyless hosted MCP exists), Perplexity Search API. Browsers (Playwright) only as last resort. |
| **Docs** | Try `/llms.txt` first (many sites return a fake HTML 200: check content type). Then fetch only linked `.md` pages. Avoid `llms-full.txt`. | Context7 MCP. Firecrawl crawl for a whole docs site. |
| **Video** | `yt-dlp "ytsearchN:..."` or `site:youtube.com` web search for finding. Read description and chapters first. Transcript: `youtube-transcript-api`, then `yt-dlp`. Clean VTT with the shipped script (cuts 50 to 70%). Subagent returns a card under 300 tokens with `youtu.be/ID?t=` links. | `GEMINI_API_KEY`: Gemini reads the YouTube URL itself. Best fix for cloud IPs where YouTube blocks scraping. `YOUTUBE_API_KEY` for reliable search. `faster-whisper` if no captions. |
| **Community** | Hacker News via Algolia API (curl+jq, no key): story search, Show HN, comments, item fetch. Reddit, X, Product Hunt, Dev.to via `site:` web search snippets. Stack Exchange API (300/day anon). GitHub issues via `gh search issues`. | Reddit OAuth app (`reddit-mcp-buddy`) only if approved and Reddit sentiment is central. `last30days` skill (verify its Reddit claim). X API is pay-per-use: skip. Discord: inaccessible, note as a blind spot. |

Rules baked into the kit's instructions:
- Search wide, fetch narrow (max 5 pages per question per scout).
- Prefer APIs and raw files over rendered pages.
- Cache every fetch in `research/cache/<sha1(url)>.md` with a date.
- Do not retry blocked hosts. Record them once.
- Down-weight vendor-authored content. Prefer maintainers, HN comments, GitHub issues.
- Keep your project details out of third-party search queries where possible.

### Quality-scoring rubric for repos

Inputs come mostly from one search hit (file 02). Mechanical part costs about 40 tokens per repo.

| Signal | Source | Score 0 to 3 |
|---|---|---|
| Recency (`pushed_at`) | search item | 3: under 30d; 2: under 90d; 1: under 365d; 0: older |
| Star velocity (stars / months since created) | search item | relative to cohort; top quartile = 3 |
| Forks/stars ratio | search item | 0.05 to 0.4 normal (2). Under 0.02 with over 1k stars: flag, 0 |
| License | `license.spdx_id` | MIT/Apache/BSD 3; MPL/LGPL 2; GPL/AGPL 1; none 0 |
| Commits in 90 days | `/search/commits` total_count | over 30: 3; 10 to 30: 2; 1 to 9: 1; 0: 0 |
| Merged PRs in 90 days | `/search/issues` | same buckets |
| Releases | latest release date | within 6 months: 3 |
| Bus factor | contributors count | over 10: 3; 3 to 10: 2; 2: 1; 1: 0 |
| **Fit to need** | LLM reads description plus README head | 0 to 3, **weight x2** |

Composite: `fit*2 + recency + velocity + license + activity + bus factor`.

Hard drops: archived; no license when code reuse is intended (label "reference only"); no push in 18 months (unless canonical reference).

Fake-star red flags: vertical star spike, tiny forks/watchers ratio, thousands of stars with near-zero issues, many new zero-repo stargazers, under 60 days old with over 5k stars and no known org, releases that ship binaries, README mostly links or ads.

When GitHub is blocked: score from npm/PyPI data (last publish, version cadence) and mark the result "freshness only, stars UNVERIFIED".

Label each pick: **use as dependency / fork base / reference only**.

### Output report template (`report.md`)

```
# Research report: <X>          AS_OF: <date>     Effort: quick|standard|deep
## 0. Access notes        (which channels worked / blocked; what is UNVERIFIED because of it)
## 1. TL;DR + recommendation   (5-8 bullets: build / reuse / compose, and why)
## 2. Landscape map       (categories; who exists in each; one line each)
## 3. Comparison table    (option | what | maturity/score | license | fit | effort | use-as)
## 4. Recommended stack / starter
## 5. Community signal    (what people say: pain points, gotchas; top HN/issue links)
## 6. Videos & talks      (card each: verdict, key moments with timestamped links)
## 7. Build-plan seeds    (first 5 steps if we proceed)
## 8. Risks & open questions   (licensing, abandonment, security, unverified claims, conflicts left unresolved)
## 9. Sources             (id, url, tier, accessed date)
```

Target length: 1,500 to 3,000 words. Every number, version and star count is cited or marked UNVERIFIED.

### Stop rules

Use several together. "The model feels done" is not a rule.
- **Per-scout cap:** 15 tool calls normal, 20 hard, about 100 sources max.
- **Global token budget:** when hit, go straight to Synthesize ("beast mode").
- **Loop cap:** at most 2 waves (1 depth wave after the first).
- **Reflection test:** Lead writes `is_sufficient` and `knowledge_gaps`. No material gap means stop.
- **Diminishing returns:** last wave added fewer than 3 new entities.
- **Scout count cap:** max 8 in standard or deep; never more than 20 (Anthropic saw 50 subagents on simple queries).
- **No repeated queries.** Dedup with a visited-URL set.
- **Blocked channel:** one probe, then skip.

---

## 5. Exact components to install for the research kit

"Verified?" meaning: **freshness** = date or version seen live in a registry or README in this research; **docs** = read from vendor docs or README; **no** = from search snippets or memory. No star counts are verified.

| Name | What | How to install | Needs key? | Verified? |
|---|---|---|---|---|
| `gh` CLI | GitHub search, API, issues | Pre-installed in many envs; `gh auth login` | Optional token | docs |
| `jq`, `curl` | JSON filtering | OS package | No | yes |
| `gh-scout` (our script) | Search fan-out, batch enrich, rubric score, TSV cache | Ships in `kits/research/scripts/` | No (token better) | Design only. **To build and test.** |
| `probe.sh` (our script) | One call per channel, writes `access.md` | Ships with kit | No | Design only |
| [DeepWiki MCP](https://mcp.deepwiki.com/mcp) | Q&A over public repos, no clone | `claude mcp add -t http deepwiki https://mcp.deepwiki.com/mcp` | No | docs (host blocked in sandbox; behavior UNVERIFIED live) |
| [Exa hosted MCP](https://mcp.exa.ai/mcp) | Semantic web search, keyless | `claude mcp add --transport http exa https://mcp.exa.ai/mcp` | No for basic; key for more | docs; rate limit undocumented |
| Built-in WebSearch/WebFetch | Search, read and summarize | Already in harness | No | docs |
| [Context7 MCP](https://github.com/upstash/context7) | Library docs after a stack is chosen | `https://mcp.context7.com/mcp` (npm `@upstash/context7-mcp` 4.9.9, 2026-12-10) | Optional | freshness |
| `trafilatura` | Main-content extraction, local | `pipx install trafilatura` | No | docs |
| `markitdown` | PDF, slides, YouTube to markdown | `pipx install 'markitdown[all]'` | No | docs |
| Jina Reader | URL to markdown | `curl https://r.jina.ai/<url>` | No (20 RPM) | docs; blocked in sandbox |
| `repomix` | Pack 1 to 2 finalist repos | `npx repomix@latest --remote O/R --compress --include "..."` | No | docs |
| `yt-dlp` | Video search, subs, audio | `pip install -U yt-dlp` plus Deno | No | freshness (2026.12.6) |
| `youtube-transcript-api` | Structured transcripts | `pip install youtube-transcript-api` | No | freshness (1.2.6; CLI checked) |
| `vtt_clean.py` (our script) | Dedupe rolling captions, add `[mm:ss]` | Ships with kit (draft code in file 04) | No | Draft only |
| HN Algolia recipes | Community search | curl+jq in a skill | No | docs; blocked in sandbox |
| `faster-whisper` (optional) | No-caption fallback | `pip install faster-whisper` | No | freshness (1.2.1) |
| Gemini API YouTube path (optional) | Video summary from cloud IPs | curl recipe in skill | `GEMINI_API_KEY` | docs; model name varies, re-check |
| [last30days](https://github.com/mvanhorn/last30days-skill) (optional) | Recent multi-source community research | `npx skills add mvanhorn/last30days-skill -g` | Some sources | freshness (v4.10.0, 2026-12-10); Reddit claim conflicts with file 04 |
| Anthropic cookbook research prompts | Lead, subagent, citation agent prompts (MIT) | Adapt from [anthropic-cookbook](https://github.com/anthropics/anthropic-cookbook/tree/main/patterns/agents/prompts) | No | docs (fetched live) |
| [199-biotechnologies deep-research skill](https://github.com/199-biotechnologies/claude-deep-research-skill) (idea source) | Pipeline plus `sources.json` citation persistence | Read, borrow ideas; do not depend | No | docs |
| `npx skills` | Cross-harness skill install plus lockfile | `npx skills add <owner/repo>` (v1.10.1, Node 22.20+) | No | freshness |
| rulesync (for the repo, not the target) | Generate per-harness files | `npm i -g rulesync` | No | docs; fast-moving (v44) |
| Tavily / Firecrawl / Exa API (upgrades) | Better search, crawl | MCP or plugin; keys via secrets | Yes (free tiers, UNVERIFIED limits) | docs; prices changed in 2026 |
| `session-report` plugin (optional) | Token and cost report to prove "few tokens" | `claude plugin install session-report@claude-plugins-official` | No | docs (listed in file 01) |

Skip by default: OSS Insight (shut down 2026-12-04), star-history images, libraries.io, X API, Discord, local YouTube MCPs (scripts are cheaper), SuperClaude and ECC as dependencies, any skill with a Sci-Hub fallback.

---

## 6. Lessons from the dry run (file 07)

**Worked:**
- **npm registry metadata in one jq loop** gave the highest signal per token. Versions and last-publish dates showed what is alive (Better-T-Stack, Netlify, Context7 very active; create-t3-app slowing; Cloudflare package stale). It is the best fallback when GitHub is blocked.
- **Downloading READMEs to scratch and grepping** (`plugin|mcp|skill|agent|claude|deprecat|archiv|install`) saved most tokens. READMEs ran 4 to 85 KB. The grep found a Claude Code plugin inside Better-T-Stack that no search surfaced.
- **Named-product queries** ("Vercel MCP official mcp.vercel.com") returned official docs and current facts (for example 21st MCP now needs a paid key).
- **Prior art first** changed everything downstream. It showed the hackathon kit should compose existing pieces.
- About 20 calls gave a solid bird's-eye view. Add 3 to 5 calls to verify top picks.

**Noise:**
- **22 blocked GitHub API calls in one loop**, then `gh` also failed. Zero signal. Probe one URL first.
- Broad queries ("hackathon starter 2026") returned user-scoped vercel.com URLs, forks, spam mirrors and vendor marketing.
- Aggregator data (skills.sh, claudepluginhub stars) can be stale or inflated. Label "per aggregator". Verify the top 3 to 5.
- Query bugs from file 02: `OR` between phrases dropped the obvious #1 result (sahat/hackathon-starter, about 35k stars). `in:readme` floods results with awesome-lists. Use several narrow queries and merge locally. Topic searches also returned mis-tagged junk, so add a description sanity filter.

**Category order that worked:** prior-art kits, then scaffolders, then domain MCPs and skills (vendor docs), then design/quality layer, then output layer (pitch), then adjacent scenario kits.

**Findings useful for the hackathon kit (later):**
- Scaffold with [create-better-t-stack](https://github.com/AmanVarshney01/create-better-t-stack) (ships its own Claude Code plugin and MCP, v3.49.4 on 2026-12-09), fallback `create-next-app` plus `shadcn`.
- UI: Anthropic `frontend-design`, or [Taste Skill](https://github.com/Leonxlnx/taste-skill) (needs Node 22 and Chrome). Reviewer: [impeccable](https://github.com/pbakaus/impeccable).
- Backend/deploy MCPs: Supabase or Convex, Vercel (`https://mcp.vercel.com`), shadcn MCP, Playwright MCP, Context7.
- The "ponytail" you heard of is [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail): a "write less code" skill, not design. JetBrains measured about 15% less code (the project claims about 53%).
- Pitch/demo tools are the weakest, most fragmented layer. Marp is the safe default.

---

## 7. Risks and open questions

**Verification gaps**
- **This cloud environment blocked the GitHub API** (and in some runs `gh`), plus shields.io, agentskills.io, YouTube, HN Algolia, Reddit, r.jina.ai, DeepWiki, Context7, grep.app and others. **Nearly all star counts are UNVERIFIED.** They came from search snippets and aggregators. Re-check before ranking publicly.
- Live behavior of DeepWiki, Context7, grep.app, GitMCP and uithub, and the exact flags for the GitHub remote MCP with a PAT, were never tested.
- The HN, Reddit and YouTube recipes were not run. They must be re-run once from a laptop and once from a cloud VM.
- Details for Codex, Cursor and Antigravity come from search snippets, not their docs. Antigravity global config paths conflict across sources.
- OpenAI and Gemini Deep Research details are from snippets.

**Technical risks**
- **Harness churn.** Gemini CLI replaced, Roo Code end of life, Firebender shut down, OSS Insight shut down, all in 2026. Keep churn inside `harness/adapters.yaml` and generated files.
- **Claude AGENTS.md trap:** an existing `CLAUDE.md` makes Claude ignore AGENTS.md. The installer must handle it.
- **Context bloat:** every skill description and MCP schema costs tokens on every turn. Install only what the scenario needs. Decide: modes (exclusive) or additive with a budget check?
- **Skill trigger collisions** (taste-skill, impeccable and frontend-design together). Tune descriptions.
- **Manifest drift** between Claude plugins and Agent Plugins (Anthropic is not a client). Generate and test both.
- **YouTube arms race** (PO tokens, JS challenges, IP blocks). Only the Gemini-URL path is stable from cloud IPs. Reddit's public API may stop in March 2027 (UNVERIFIED).
- **Trust gate:** `extraKnownMarketplaces`, `allow` rules and project agent hooks only work after the user accepts folder trust. Fully autonomous install still needs one human step. `.mcp.json` servers also wait for approval.
- **Pricing churn** (Brave, Perplexity, Exa, Firecrawl changed terms in 2026). Link to pricing pages, do not hard-code numbers.

**Safety and legal**
- Skills run scripts with the agent's permissions. Supply-chain risk is real: impostor repos, binaries in releases. Pin and review.
- Prompt injection through fetched pages and `llms.txt` (Common Crawl found some). Scouts treat content as data. Summarizing in subagents helps but is not a guarantee.
- Privacy: hosted readers and search APIs see every URL and query.
- ToS: scraping YouTube through residential proxies or account cookies can violate its terms. Make that opt-in only. Product Hunt API is non-commercial by default.
- Many hackathon repos have no license. Label them "reference only".

**Open questions**
- Which harness(es) must be tested first beyond Claude Code?
- Is the "dependencies" bundle-plugin trick (meta-kit) worth using, given plugin limits in cloud?
- Does the multi-agent 15x token cost fit the user's budget? (Mitigated by the quick mode and the effort classifier.)
- Built-in `deep-research` skill exists in Anthropic's own skill set but was not found in the public `anthropics/skills` repo (UNVERIFIED).

---

## 8. Proposed build plan

Small steps. Each should be testable.

1. **Research kit MVP (Claude Code only).**
   - Write root `AGENTS.md` and `CLAUDE.md` (`@AGENTS.md`), plus `kits/index.yaml` with one entry.
   - Write `kits/research/` with skills: `tech-landscape-research` (lead workflow, adapted from Anthropic cookbook prompts), `github-scout` (with `gh-scout` and the rubric), `community-research` (HN, `site:` templates), `youtube-research` (scripts), `web-reading` (token rules, cache, llms.txt).
   - Add subagent files (scout, verifier), `probe.sh`, and the report template.
   - Install by hand-copy at first. No generator yet.
2. **Test the MVP on 3 to 5 real prompts** including "I want to build a hackathon kit for AI agents". From a machine with GitHub access. Verify the star counts left UNVERIFIED here. Compare cost with `session-report`.
3. **Small eval set.** About 20 saved "build X" prompts and an LLM-judge rubric (accuracy, citations, completeness, source quality, tool efficiency). Re-run after each change.
4. **Installer v1.** `scripts/kits plan | apply | verify | uninstall`, `kit.yaml`, `kits.lock`, marker-based instruction merge, trust allow-list. Test in a devcontainer.
5. **Harness adapters.** Add `harness/adapters.yaml` and `detect.sh`. Support Claude Code plus Codex first. Then Cursor, Copilot, Antigravity. Add the sequential no-subagent fallback for the research workflow.
6. **Generator and plugin channel.** Wrap rulesync. Generate `.claude-plugin/` and `.codex-plugin/` manifests and marketplaces. Add CI drift check and `claude plugin validate`.
7. **Cloud support.** `scripts/cloud-setup.sh` and a SessionStart check hook (one line: "kits: research v1.x installed").
8. **Hackathon kit.** Run the research kit on the hackathon scenario (the dry run is the seed). Compose: Better-T-Stack or `create-next-app`+shadcn, a UI skill, a backend skill (Supabase or Convex), Vercel and shadcn MCPs, Playwright, ship-it style skills, a time-boxed AGENTS.md block, a pre-commit secrets hook, a Marp pitch step. Copy patterns from Stackathon Starter and vbcd-tooling after checking licenses.
9. **Learning kit** (output styles, hook, skills), then others. Re-check all install paths first (frontend-design has three cited locations).
10. **Release hygiene.** Pin versions, publish tags, document updates. Split a kit into its own repo only if it grows its own audience.

---

## 9. Decisions needed from you

1. **Repo structure: monorepo (kits as folders) plus generated marketplace?**
   Recommended default: **yes.** Revisit per-kit repos only if a kit becomes popular alone.

2. **Which harnesses must work in v1?**
   Recommended default: **Claude Code first, then Codex.** Cursor, Copilot and Antigravity after the adapter layer exists. Gemini CLI skipped (replaced by Antigravity).

3. **Research kit defaults: free and keyless only, or allow one search key?**
   Recommended default: **free and keyless by default** (built-ins, `gh`, HN, DeepWiki, Exa keyless). Offer a Tavily key (1,000 free credits per month) and `GEMINI_API_KEY` (for video on cloud IPs) as optional upgrades in the plan step.

4. **MCP policy: scripts first, at most 2 or 3 MCPs?**
   Recommended default: **yes.** DeepWiki plus optionally Exa or Context7. Reason: every MCP costs tokens each turn.

5. **Default effort and budget for the research kit?**
   Recommended default: **standard (3 to 4 scouts, about 200 to 400k tokens)** with a visible "quick" option. Deep only on request. Plan approval by the user on by default, skip in autonomous mode.

6. **Do you accept installing from third parties (skills, scripts) with pinning and a trust list, and writing your own small scripts instead of depending on frameworks?**
   Recommended default: **yes.** Pin versions, review SKILL.md before enabling, depend on no big framework (SuperClaude, ECC). Use rulesync only as a swappable generator.

I would also like to know: should the kit be allowed to write into the user's `CLAUDE.md`/`AGENTS.md` (marker blocks, reversible)? Recommended default: yes, with the plan shown first.
