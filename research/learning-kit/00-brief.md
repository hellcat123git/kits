# Brief: learning kit

**Goal:** a scenario kit that turns an AI coding agent (Claude Code first, Codex experimental) into a good tutor for
learning a new topic, language, framework or codebase, and keeps progress between sessions.

**Constraints:** same repo rules as other kits (portable skills, ≤500-line SKILL.md, pinned third-party, nothing global,
install into the user's project only). Must work offline from the agent's own knowledge; MCP/web optional.
Agents on Sonnet, sequential.

**Decisions the report must support**
1. Build, reuse or compose? Which existing learning skills/plugins/output styles/repos to borrow from (license OK)?
2. What teaching methods work with LLM tutors (Socratic, retrieval practice, spaced repetition, worked examples,
   "learn by building", explain-back) and which fail (agent just does the work → no learning)?
3. How to keep state across sessions (learner profile, progress log, review queue) in plain files.
4. Which modes: learn a topic / learn a language or framework / onboard to a codebase / exam or interview drill?
5. Built-in features to reuse (Claude Code learning/explanatory output styles, Codex equivalents).

**Assumptions:** solo learner, any level; files over databases; no paid services required.
