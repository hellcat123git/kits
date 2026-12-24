# Brief: why AI-built UIs look bad, and how to get beautiful output (for hackathon-kit)

User problem (in their words): with hackathon-kit, the app worked but "the UI was really, really bad", even with design skills installed.

Current kit setup (what failed): Impeccable plugin (design skill, local scope, UI lanes), `ui-builder` subagent on Sonnet that reads
docs/DESIGN.md (a token template filled at kickoff: mood adjectives, fonts, color tokens, "Never" list such as purple gradients),
builds, screenshots with Playwright MCP, max 4 fix loops. shadcn/ui as base components. No reference images, no component library
beyond shadcn defaults, no visual-quality rubric, no design-first step with mockups.

Goal: find what actually works in late 2026 to make Claude Code / coding agents produce beautiful, non-generic UI fast (hackathon time
budget), and recommend concrete changes to the kit.

Decisions the report must support:
1. Root causes: why is agent UI "AI slop" even with design skills (model defaults, no references, Sonnet vs Opus, vague prompts, skill not triggered, no visual feedback)?
2. Which tools/skills/MCP servers/component libraries reliably raise quality (Anthropic frontend-design skill, Impeccable, taste/other design skills, shadcn blocks/registries, Magic UI/Aceternity, v0/Lovable-style generators, Figma/screenshot-to-code MCP, design-reference sites)? Pinned, safe, free where possible.
3. Workflow: what process gets good results (reference-first, screenshot loops, design tokens, style presets, critique pass, model choice)?
Constraints: hackathon (24-48 h), free/open preferred, pin versions, no unvetted skills from leaderboards (LeaderboardCoup).
Effort: standard, 3 lanes, Sonnet scouts one at a time.
