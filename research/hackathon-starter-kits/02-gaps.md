# Reflect (after wave 1)

Stop rules hit: budget (test run, 3 lanes), opposition search done (lane 3), decisions 1 and 3 answered by 2+ sources.
One narrow depth wave run by the lead: bullseye tree + team-mode.md + demo-reliability.md; FilledDown tree + meta.

## Conflicts
- vercel/chatbot license: API says NOASSERTION, LICENSE file is Apache-2.0 (lane oss O7). Report uses the file.
- create-better-t-stack: scaffolder lists many targets, but README web-deploy list shows only Cloudflare Workers (O4).
- bullseye team mode uses ONE branch (main) + claim-by-push in TASKS.md; hackathon-kit uses lane branches into dev.
  Different trade-off, not a contradiction: bullseye ran 3 people / 131 commits overnight (self-reported, UNVERIFIED).

## Top candidates
1. SaudSatopay/bullseye (MIT, 6 stars, pushed 2026-10-20): borrow demo-reliability layer (DEMO flag, live/scripted/recorded modes), brief decoder, claims auditor, judge agent.
2. FilledDown/Hackathon-Accelerator (MIT, 1 star, pushed 2026-12-20): role-per-agent plugin (30+ agents incl. demo-video-producer, devpost writer); reference only, not read.
3. georgeykalangi/calhacks-kit (MIT): secret scan in pre-submit, HTML slides -> PDF.
4. App starters: next.js with-supabase + shadcn/ui, create-better-t-stack, full-stack-fastapi-template, shadcn chatbot-template, create-expo-app, Gradio.

## Gaps left (reported, not chased)
- What Devpost/MLH winners actually used (no data; one vendor blog).
- Convex template metadata UNVERIFIED (search rejected).
- Judges' views on coding agents; Reddit blocked.
- Codex/Cursor-only kits thin; FilledDown agents not read.
