# Brief: AI-assisted YouTube (Shorts + long-form) pipeline

**Goal:** a pipeline driven by an AI coding agent (Claude Code on a Claude Pro plan) that goes idea → research → script →
voice → visuals (with real camera motion, depth/foreground/background, good composition) → edit → captions → thumbnail/title →
upload, first with human review, later optionally automatic upload. Purpose: earn money on YouTube.

**User's problem:** earlier attempts looked like "AI slop": flat visuals, no camera motion, no care for foreground/background.

**Constraints:** FREE tools only for now. Hardware: MacBook Air M5 (Apple Silicon, no NVIDIA), free GPU on Kaggle (notebooks,
weekly GPU quota), IndiaAI AIKosh (compute/models portal, access UNKNOWN). Claude Pro: subscription usage (no API credits).
Niche open (facts/explainers, stories, tech/AI candidates). Everything must respect YouTube policies (monetization, AI
disclosure, inauthentic/mass-produced content, copyright).

**Decisions the report must support**
1. Is this viable and monetizable under current YouTube rules for AI-assisted channels? What gets demonetized or flagged?
2. Which free stack per step (idea/research, script, TTS, visuals: code-made motion graphics vs stock vs local/Kaggle gen,
   editing/compositing, captions, music/SFX, thumbnails, upload) runs on an M5 Mac + Kaggle?
3. How to get cinematic quality cheaply: camera moves, 2.5D parallax from depth maps, layered compositions, motion design
   principles, pacing/retention, sound design.
4. Prior art to reuse (open-source pipelines, Claude skills/MCP for video) vs build.
5. Automation: YouTube Data API upload limits (quota, unverified-app restrictions), scheduling, what should stay human.
6. Which niches/formats suit this stack, and realistic earnings/timelines.
7. Claude Pro limits/terms for running such a pipeline.
