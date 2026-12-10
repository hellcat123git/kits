# 07 — Dry run: "I want to build a hackathon kit for AI agents"

Researched 2026-12-10. This is a simulated run of the research kit on the user's example prompt. Maturity signals: GitHub API and `gh` were **blocked** in this session (HTTP 403), so star counts could not be checked directly. Freshness comes from **npm registry `time.modified`** (reachable) and from raw README content (raw.githubusercontent.com was reachable). Star counts quoted from aggregators are marked as such.

## TL;DR

- **The niche is already partly occupied.** At least two repos are exactly "hackathon template + prewired Claude Code": **Stackathon Starter** (PaystackHQ: Next.js 16, shadcn, CLAUDE.md, 8 skills including `ship-it`, plus a security pre-commit hook) and **vbcd-tooling** (16 skills for Claude Code *and* Codex, shipped in both `.claude/skills` and `.agents/skills`). The kit should **compose and configure** pieces like these rather than reinvent them.
- **Scaffolding: use a CLI rather than a template repo.** `create-better-t-stack` (v3.49.4, published 2026-12-09) ships an official **Claude Code plugin with a bundled MCP server**, so the agent can pick and generate a valid stack itself. `create-next-app` (16.5.1) and `shadcn` (4.24.1) are very active. `create-t3-app` is slowing down (last npm publish 2025-11-05). `sahat/hackathon-starter` is still maintained but is an Express/Node MVC app, a poor fit for agent workflows.
- **Backends now ship agent-native packs.** Supabase Agent Skills (April 2026; `npx skills add supabase/agent-skills`, also a CC plugin) plus `@supabase/mcp-server-supabase` (v0.21.0, 2026-11-26). Convex has an official plugin (`convex@claude-plugins-official`) with skills and MCP, and its CLI manages AGENTS.md/CLAUDE.md.
- **Deploy MCPs are mature for Vercel and Netlify.** Vercel has a hosted OAuth MCP at `https://mcp.vercel.com` (public beta; the changelog says it "can now deploy code"). `@netlify/mcp` is at v1.23.0 (published 2026-12-08). Cloudflare's npm package is stale (0.2.0); its current remote servers are UNVERIFIED.
- **UI taste is a solved-ish layer.** Options: Anthropic `frontend-design` (official skill/plugin), **Taste Skill** (Leonxlnx, v2.5.1, browser-verified "finish gate", CC plugin marketplace), the **shadcn MCP** (built into the shadcn CLI, works with any registry), and **21st MCP** (formerly Magic; `@21st-dev/cli` 1.18.1). 21st now requires a paid membership and the `API_KEY_21ST` key. There is no official v0 MCP, only `v0-sdk` and third-party wrappers (UNVERIFIED).
- **Cross-agent install path:** `npx skills` (vercel-labs/skills v1.10.1) installs Agent Skills into Claude Code, Codex, Cursor, OpenCode and "75 more" agents. This is the best portability primitive for a multi-harness kit repo.
- **Pitch/demo is the weakest layer.** Options are fragmented: Marp-based skills, open-slide, HTML PPT Studio, pitchkit (codebase to promo video, deck and landing page; MIT), community pitch-deck skills, and Remotion skills for demo video. None is dominant or verified.
- **Other scenario kits exist.** *Learning*: Claude Code built-in Explanatory/Learning output styles (`TODO(human)` markers) and the `explanatory-output-style` plugin. *Research*: many community deep-research skills (199-biotechnologies, feiskyer, samber/cc-skills). *Methodology*: obra/superpowers, which supports roughly 15 harnesses.
- **Plugin distribution is changing.** `anthropics/claude-plugins-official` now hosts only Anthropic's own plugins. Third-party plugins are submitted at claude.ai/directory/manage, and `marketplace.json` is being phased out for third parties. The kit should not depend on getting listed there.

## Detailed findings

### (a) Hackathon starter templates and boilerplates

| Name | Link | What it is | Signals | Fit for an agent hackathon kit |
|---|---|---|---|---|
| **Better-T-Stack** | github.com/AmanVarshney01/create-better-t-stack | Interactive or flag-driven TS fullstack scaffolder (Next/TanStack/Hono/Convex/Postgres/Better Auth…). Addons include MCP and Skills. | npm `create-better-t-stack` 3.49.4, modified 2026-12-09, created 2025-02. Stars UNVERIFIED. | **High.** Ships a Claude Code plugin (MCP server + skills + commands + agent) and `/better-t-stack:new <description>`. The agent picks a valid stack without hand-rolling boilerplate. |
| **create-next-app** | vercel/next.js | Canonical Next.js scaffold | 16.5.1, modified 2026-12-09 | Baseline. Pair with shadcn. |
| **shadcn CLI** | ui.shadcn.com | Component install plus registry, with a built-in MCP server | `shadcn` 4.24.1, 2026-12-04 | **High.** It is the de facto agent UI substrate. |
| **create-t3-app** | t3-oss/create-t3-app | Next + tRPC + Prisma/Drizzle + NextAuth | 7.40.0, last publish **2025-11-05** (about 13 months ago) | Medium-low. Stable but slowing. Better-T-Stack covers the same ground and adds agent hooks. |
| **create-convex templates** | convex.dev/templates | Next.js + Convex AI chat, SaaS starters | `create-convex` 0.0.50, 2026-12-01 | High if the realtime backend is Convex. |
| **sahat/hackathon-starter** | github.com/sahat/hackathon-starter | Node/Express/MongoDB MVC boilerplate with many OAuth providers | README current (Node LTS 26). Stars UNVERIFIED (historically ~35k). | Low. Server-rendered Express is not where agents are fastest. Worth listing as a "classic". |
| **Stackathon Starter** | github.com/PaystackHQ/stackathon-starter-template-public | "Use the template, prompt Claude Code, push to deploy." Next 16, React 19, Tailwind v4, shadcn, CLAUDE.md. Skills: `ship-it`, `new-feature`, `add-component`, `fix-build`, `security-review`, `mock-database`, `start-here`, `grill-with-docs`. Security-review pre-commit **hook**. Vercel auto-deploy. Has GETTING-STARTED and MAINTAINER-SETUP docs. | Stars and license UNVERIFIED | **Closest prior art.** Copy its patterns: the ship-it skill, mock-database-first, beginner `start-here`, and the organizer doc. |
| andrewtang/start, udecode/better-convex | github | Next + Supabase or Convex starters "designed to work well with AI assistants" | UNVERIFIED (start references Next 14, so it may be stale) | Low-medium. |
| Vercel templates | vercel.com/templates (e.g. `/templates/supabase`, `vercel/ai-chatbot`) | One-click deploy templates | Search results were noisy (user-scoped `vercel.com/new/...` URLs) | Use as a "deploy-button" fallback. |
| MLH | mlh.io | Hackathon org. `MLH/mlh-hackathon-starter-kit` raw README **404**. In 2026, MLH partnered with Backboard.io (AI memory credits), not with Claude. | UNVERIFIED that any MLH agent kit exists | Low. Mostly event and credit context. |

### (b) Agent-specific hackathon / vibe-coding setups

**Prewired kits (Claude Code / Codex)**
- **vbcd-tooling** (github.com/Spofas/vbcd-tooling): a "Vibecoding Webapp Starter Pack" with 16 skills plus 2 complements, for solo non-technical builders. Ships `.claude/skills/` and `.agents/skills/` for Claude Code and Codex. Install with `npx degit Spofas/vbcd-tooling my-app`. Its README is 67 KB of operator docs, including implementation phases and verification checkpoints. It credits forrestchang's CLAUDE.md, `mattpocock/skills` and others. This is a good reference for "operator-facing vs agent-facing" documentation.
- **cc-dev** (github.com/ayush-atlan/cc-dev): a Claude Code hackathon setup with a `/start-hackathon` skill and challenge briefs. UNVERIFIED maturity.
- **cniska skills starter** (`npx skills add cniska/skills`): plan, build, review and ship skills. UNVERIFIED.
- **serpro69/claude-starter-kit**: an MIT template with preconfigured MCP servers. UNVERIFIED.
- **obra/superpowers**: a full methodology skill set (brainstorm, plan, TDD, subagent-driven dev). The README lists install paths for Claude Code, Codex app and CLI, Cursor, Gemini CLI, Copilot CLI, OpenCode, Devin, Factory, Kimi, Qwen and more. It is the strongest cross-harness reference. Stars UNVERIFIED (very popular per general knowledge).
- **Agent Skills installer:** `npx skills` (vercel-labs/skills, npm `skills` 1.10.1, 2026-12-04). Commands: `npx skills add <repo> [--skill name] [-a claude-code]`, `find`, `list`, `install` (from lockfile), `sync`. **The lockfile/restore feature is ideal for a kit**, because the agent can run `npx skills install` to reproduce the skill set.

**Frontend design / taste**
- **Anthropic `frontend-design`**: an official skill (blog: claude.com/blog/improving-frontend-design-through-skills), shipped in the `claude-plugins-official` marketplace and in anthropics/skills. Install with `/plugin install frontend-design@claude-plugins-official` or `npx skills add https://github.com/anthropics/skills --skill frontend-design`. Install paths differ across sources, so verify at install time.
- **Taste Skill** (github.com/Leonxlnx/taste-skill, tasteskill.dev): `tasteskill 2.5.1`. Opinionated "professional company site" rules: real photos, one design system, micro-interactions. Verified in a real browser by a checker and a "finish gate". Needs Node 22+ and Chrome/Chromium; ffmpeg is optional. No API keys. Install:
  ```
  npx skills add https://github.com/Leonxlnx/taste-skill --skill "design-taste-frontend"
  # or in Claude Code:
  /plugin marketplace add Leonxlnx/taste-skill
  /plugin install taste-skill@taste-skill
  ```
  The README is heavy with sponsors. The author also has a desktop app (TasteCode).
- **vercel-labs/agent-skills `web-design-guidelines`**: `npx skills add vercel-labs/agent-skills --skill web-design-guidelines -a claude-code`.
- LibreUIUX-Claude-Code ("152 agents, 70 plugins…") is a mega-collection. Treat it as noise or bloat for a hackathon.

**UI generation MCPs**
- **shadcn MCP**: built into the shadcn CLI. It browses, searches and installs from any shadcn-compatible registry, including third-party registries via `components.json` `registries`. Docs: ui.shadcn.com/docs/mcp. Setup is `npx shadcn@latest mcp init --client claude` (exact flag UNVERIFIED; check the docs). There is also a claude.com connector listing for shadcn/ui.
- **21st MCP (formerly Magic MCP)**: `@21st-dev/cli` 1.18.1 (2026-11-24) is the recommended install. `@21st-dev/magic` 0.2.3 is now a thin stdio proxy. **It requires a 21st.dev membership** (the `API_KEY_21ST` key, per their 2026-08-20 blog). That is a cost and friction point for a free kit, so make it optional.
- **v0**: no official v0 MCP was found. `v0-sdk` 0.16.7 (2026-08) exists, and third-party v0 MCPs are on Glama. UNVERIFIED.

**Backend / deploy MCPs and agent packs**
- **Vercel MCP**: hosted at `claude mcp add --transport http vercel https://mcp.vercel.com`, then `/mcp` to complete OAuth. `vercel mcp` CLI auto-configures it. Covers docs search, projects, deployments and logs, and deploying code. Status is "Public Beta" per the changelog.
- **Netlify MCP**: `@netlify/mcp` 1.23.0, very active (2026-12-08). Install with `claude mcp add netlify -- npx -y @netlify/mcp`.
- **Supabase**: `@supabase/mcp-server-supabase` 0.21.0 (2026-11-26) and Supabase Agent Skills (blog April 2026), installed with `npx skills add supabase/agent-skills` or the `supabase-community/supabase-plugin` CC plugin. Hosted MCP URL (`https://mcp.supabase.com/mcp`) is from training data and UNVERIFIED here.
- **Convex**: convex.dev/agent-setup.md recommends `convex@claude-plugins-official` (skills + MCP). The Convex CLI manages AGENTS.md, CLAUDE.md, guidelines and skills. Docs index: docs.convex.dev/llms.txt.
- **Cloudflare**: `@cloudflare/mcp-server-cloudflare` 0.2.0 was last published 2026-09 and is likely superseded by remote servers. UNVERIFIED.
- **Supporting MCPs**: `@playwright/mcp` 0.0.86 (2026-11-18), for visual QA of the demo, and `@upstash/context7-mcp` 4.9.9 (2026-12-10), for fresh library docs. Both are useful in any build kit.

**Pitch / demo tools** (all community; low verification)
- Marp + Claude Code (freeCodeCamp guide, `npm i -g @marp-team/marp-cli`). This is the lowest-friction, text-native deck.
- open-slide, an agent-native slide framework (multi-harness), and HTML PPT Studio skill.
- **pitchkit** (pitchkit-site.vercel.app): codebase to promo video, pitch deck and landing page; local, MIT. UNVERIFIED.
- `yuv-decks` (from a May 2026 pre-hackathon workshop), `ooiyeefei/ccc` pitch-deck skill (deck stitched around a demo film), and `pitch-slim` (paid, $10.99, so avoid).
- Remotion-based demo-video skills (claude-code-video-toolkit, sendaifun create-pitch-deck).

**Guides (blogs, signal for the CLAUDE.md content)**: the reskilll "Hackathon Starter Kit 2026: ship in 24h" recommends Next + shadcn + Supabase + Claude/OpenAI + Vercel. Also lablab.ai "AI to Code", the theluckystrike claude-skills-guide hackathon workflow, and the Anthropic "Built with Opus 4.6 / 4.7" winner posts (good for "what wins" heuristics).

### (c) Other scenario kits for agents
- **Learning/tutor**: Claude Code output styles **Explanatory** and **Learning** (Insights plus `TODO(human)` markers the user implements). Set with `/config` or `"outputStyle"` in settings.json. Per one source, the `/output-style` command was removed in v2.1.91 (UNVERIFIED). The **explanatory-output-style** plugin recreates Explanatory as a SessionStart hook. Plugins can ship `output-styles/`. On Claude.ai there is a Socratic learning mode. Takeaway: a learning kit = output style + hook + skills.
- **Research**: 199-biotechnologies/claude-deep-research-skill (multi-provider, citations persisted to disk), feiskyer/claude-code-settings deep-research (parallel `claude -p` subprocesses; ~1.6k stars per aggregator), samber/cc-skills deep-research (MIT; ~174 stars per aggregator), and nsheaps (lead / sub-researcher / critic team). These are directly relevant to the user's own research kit.
- **Methodology/dev**: obra/superpowers, and Anthropic's anthropics/skills (docx/pdf/pptx/xlsx, Apache-2.0, plus a template-skill).
- **Onboarding**: kumaran-is/claude-code-onboarding ("Team Onboarding Kit"). UNVERIFIED.

## Recommendations for the hackathon kit (output of this dry run)

1. **Scaffold:** Better-T-Stack CC plugin as the primary path; `create-next-app` + `shadcn init` as the fallback. Rationale: it is agent-native, very fresh, and covers Convex/Postgres/auth choices. Tradeoff: more choices for the agent to get wrong, so pin a default preset in the kit.
2. **Skills (via `npx skills` + lockfile, for cross-harness portability):** `frontend-design` (official) **or** Taste Skill. Taste gives higher quality but needs Chrome and Node 22 and is heavier; offer it as a "polish" step. Add Supabase *or* Convex agent skills to match the backend, and Stackathon-style `ship-it`, `mock-database`, `fix-build` skills (copy or adapt them, after checking the license).
3. **MCPs (minimal set):** shadcn MCP, Vercel MCP (hosted, OAuth), the Supabase **or** Convex MCP, Playwright MCP (demo QA and screenshots), and Context7. Optional: 21st MCP (paid), Netlify (alternative deploy).
4. **CLAUDE.md/AGENTS.md:** a time-boxed workflow (mock data first, deploy early, demo path over completeness) and a "ship every hour" rule. Borrow from Stackathon and vbcd's phases.
5. **Pitch:** Marp skill for the deck plus Playwright screenshots or recording for the demo. Treat pitchkit and Remotion as experimental extras.
6. **Safety:** a Stackathon-style pre-commit security hook (secrets in repos are a classic hackathon failure).

## Open questions / risks
- **Stars and licenses unverified for most GitHub repos**, because the GitHub API was blocked. The kit's research step needs a working GitHub path (token or allowlist), or it will fall back to aggregator numbers (skills.sh, claudepluginhub) that may be stale or inflated.
- **Skill supply-chain risk.** Many skills are third-party code with scripts. The kit should pin versions (`npx skills` lockfile) and tell the agent to read SKILL.md before enabling it.
- **Install path drift.** `frontend-design` has three cited install locations, `/output-style` was reportedly removed, the plugin marketplace is moving to claude.ai/directory, and 21st moved to a paid model. Re-verify all of this at kit build time.
- **Paid/credentialed services** (21st, v0 API, Vercel/Supabase OAuth) need a human in the loop at setup. The kit must batch these early.
- Cloudflare MCP current state, the v0 MCP, MLH resources, and pitchkit are UNVERIFIED.

## Process log & lessons

About 20 tool calls in total. Roughly, in order:

| Step | Calls | Signal vs noise |
|---|---|---|
| Read preamble, load WebSearch | 2 | — |
| GitHub API via curl for ~22 repos | 1 | **Zero signal.** api.github.com returned 403 through the proxy. One loop wasted on 22 requests; probe one URL first. |
| `gh api` for the same repos | 1 | **Zero signal.** gh is not authorised for arbitrary repos in this session. |
| Reachability probe (raw, npm registry, npm downloads API) | 1 | raw.githubusercontent and registry.npmjs.org worked; api.npmjs.org (download counts) was blocked. |
| npm registry metadata for 17 packages (one jq loop) | 1 | **Highest signal per token.** Versions, last-publish dates and repo URLs, which give a freshness/maturity proxy without GitHub. It showed t3 slowing, Better-T-Stack, Netlify and Context7 very active, and Cloudflare's package stale. |
| WebSearch x 11 (standard mode) | 11 | **Good:** specific-product queries ("Vercel MCP official mcp.vercel.com", "shadcn MCP … Magic MCP 21st.dev", "Supabase/Convex agent skills") returned official docs and current facts (21st paywall, Supabase skills date). **Mixed:** broad queries ("Claude Code hackathon kit vibe coding") surfaced real prior art (Stackathon, vbcd) but also forks and spam mirrors (everything-claude-code forks, socket.dev, fastly GitHub mirror). **Noisy:** "hackathon starter 2026 …" (user-scoped vercel.com/new URLs), "pitch deck skill" (many tiny paid or unverified skills), and the "MLH" query (only event pages). |
| raw README fetch x 11 into scratch, then grep/head | 2 | **High signal**, cheap when grepped rather than read in full (READMEs ran 4-85 KB). Two misses (MLH 404, t3 README is a 15-byte pointer). The Better-T-Stack README grep found the CC plugin, a key finding no search surfaced. |

**Lessons for the research kit's process:**
1. **Probe access first** (one cheap call per channel: GitHub API, gh, raw, npm, PyPI) and record which channels work before batching. Don't retry blocked hosts.
2. **The package registry is the best fallback maturity signal** (last publish date, version cadence). Make "npm/PyPI metadata via jq" a standard step for any tool that has a package.
3. **Search by named product + "official"/"MCP"/"skills"** for facts. Use broad "X kit for agents" queries only to discover prior art (1-2 of them), then pivot to READMEs.
4. **Download READMEs to scratch and grep** for `plugin|mcp|skill|agent|claude|deprecat|archiv|install`, instead of reading them whole. This saved most of the tokens.
5. **Search summaries mix in hallucination-prone aggregator data** (skills.sh, claudepluginhub stars). Label it "per aggregator" and verify the top 3-5 picks.
6. **Category order that worked:** prior-art kits → scaffolders → domain MCPs/skills (official vendor docs) → quality layer (design) → output layer (pitch) → adjacent scenario kits. Prior art first changes everything downstream: here it showed that the kit should compose existing pieces rather than build from scratch.
7. Budget: about 20 calls was enough for a solid bird's-eye view. A real run should spend 3-5 more calls verifying stars and licenses of the top picks once GitHub access works.
