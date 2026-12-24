@AGENTS.md

## Claude Code notes
- The research skills are linked into `.claude/skills/` so you can research while maintaining this repo.
- Subagents: prefer `model: sonnet` for scouts and run them one at a time unless the user asks for parallel.
- Shorts renders in cloud/GPU-less sessions: `SHORTS_RENDER_WORKERS=1 SHORTS_RENDER_QUALITY=draft` (≈8 min for 42 s);
  use `snap.sh` frames for iteration and render only to run the post gates. Claude can't hear audio: check sound with
  spectrograms + `audio/mix.json`, and ask the user to listen.
