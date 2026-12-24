# Plan (standard, 3 lanes, sequential, Sonnet scouts)

## Lane 1: prior-art (agent/team tooling kits for hackathons)
- Objective: find existing hackathon kits for AI coding agents (Claude Code / Codex / Cursor): skills, plugins,
  CLAUDE.md/AGENTS.md templates, team coordination, pitch/Devpost helpers.
- Sub-questions: which exist and are maintained? what features do they have that hackathon-kit lacks?
  any that handle team size / role split? licenses?
- Channels: gh-scout search + code search (SKILL.md, CLAUDE.md mentioning hackathon), exa-search, HN.
- Budget: ~15 calls. Boundary: not app templates (lane 2).

## Lane 2: oss (app starters and scaffolders for hackathon speed)
- Objective: the fastest-to-demo full-stack/AI starters and scaffolders in 2026.
- Sub-questions: top maintained templates (Next.js+Supabase/Convex, FastAPI, T3, create-better-t-stack,
  AI chatbot templates)? deploy story? license? which are used at hackathons (MLH, Devpost)?
- Channels: gh-scout search/meta/score, npm versions, exa-search.
- Budget: ~15 calls. Boundary: not agent tooling (lane 1).

## Lane 3: community + video (what teams use and complain about)
- Objective: hackathon practitioner advice: tooling choices, failure modes, demo/pitch tips, AI-agent use at hackathons.
- Sub-questions: top recurring problems? what tools winners mention? AI coding at hackathons: rules, pitfalls?
- Channels: HN Algolia (+top comments), exa-search (blogs, Reddit via Exa), yt-search + exa-fetch of max 2 transcripts.
- Budget: ~15 calls. Boundary: opinions/evidence, not repo inventories.
