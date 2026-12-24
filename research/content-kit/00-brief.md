# Brief: content / writing kit

**Goal:** a scenario kit that makes an AI coding agent (Claude Code first, Codex experimental) a strong writing partner for
blog posts, technical docs, social posts and video scripts, with the user's own voice, and without generic "AI slop" prose.

**Constraints:** same repo rules (portable skills, ≤500-line SKILL.md, pinned third-party, nothing global, project-only installs).
Works from files in the repo (drafts as Markdown). No paid services required; publishing APIs optional and never automatic.

**Decisions the report must support**
1. Build, reuse or compose? Which existing writing skills/plugins/style guides/linters to borrow (license OK)?
2. How to capture and keep the user's voice (voice profile from samples, banned-phrase list, examples) so drafts don't sound AI.
3. Which workflow works: brief → outline → draft → edit passes → fact check → format per channel (blog, docs, X/LinkedIn, YouTube script).
4. Tools: prose linters (Vale and style packages, write-good, alex), readability checks, link checkers, Markdown lint; docs frameworks style guides (Google, Microsoft developer style guides).
5. What reviewers/agents are worth having (editor, fact-checker, "AI-tells" detector, SEO/headline checker) and what fails.

**Assumptions:** solo creator or small team; English first; drafts in `content/`.
