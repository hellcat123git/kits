# Research: why AI-built UIs look bad, and how to fix it in hackathon-kit
As of 2026-12-24 · Effort: standard · Lanes: prior-art, oss, community · Sonnet scouts, sequential · Tool calls: ~50

## 0. Access notes
Worked: GitHub search/raw, Exa, HN, npm. Blocked: Reddit, several blogs and docs hosts (repo copies used instead). Opus-vs-Sonnet
evidence is anecdotal. Lane files hold every source (PA = prior-art, OS = oss, CM = community).

## 1. TL;DR
- **Main cause in the kit: the design skill never ran.** `ui-builder` had no `Skill` tool and no `skills:` preload; Claude Code
  blocks skills in a subagent that omits `Skill` [PA7][PA10]. Installing Impeccable changed nothing for UI built by that agent.
- **Second cause: no direction and no references.** DESIGN.md was mood adjectives plus bans; bans only move the model to its next
  default [PA9][CM4]. Models default to safe training-data choices (Inter, purple gradients, identical cards) [CM1][CM2].
- **Third cause: self-grading.** The builder judged its own screenshots against a bland doc. Anthropic's own frontend work used a
  separate skeptical evaluator with Playwright, weighting design quality and originality [CM3].
- **What works (converging sources):** ground the design in the product's subject; specific tokens and a wireframe plan, reviewed
  against "is this the default?" before code [CM4][PA1]; labelled reference screenshots [CM5]; a non-default theme installed so
  components inherit it [OS3][OS8]; one memorable element and restrained motion [PA1]; a fresh-context critic [CM3].
- Skills raise the floor but don't replace a specific brief [CM6][CM12]; HN still reports slop with anti-slop skills [CM7].
- **Call: COMPOSE** (done on branch `claude/team-size-setup` of hackathon-kit, commit 177dbf3).

## 2. Landscape
- Design skills: anthropics/skills `frontend-design` [PA1], Impeccable (best on existing UIs) [PA2], taste-skill, hallmark [PA9],
  design-review agent pattern [PA11]. Avoid unslop (<60 days, very high stars) [PA lane].
- Components/themes: shadcn/ui 4.24.1 + MCP + 673 registries [OS2][OS4]; tweakcn themes [OS8][OS9]; Magic UI accents; 21st for
  references; Tailwind Plus closed to new buyers [OS21][OS22].
- Workflow evidence: Anthropic frontend aesthetics + evaluator loop [CM3][CM4]; reference-labelling advice [CM5].

## 4. What was changed in hackathon-kit
1. ui-builder: `Skill` tool + preloaded `frontend-design` (vendored, Apache-2.0, pinned 719bc4d) + shadcn MCP; refuses to build
   without a Direction; reads refs first; 1440/390 screenshots.
2. `design-critic` (Opus, read-only, fresh context): 6 scores, top 3 fixes, SHIP / FIX 3 / REDO DIRECTION.
3. `/design` skill at kickoff: subject words → 3-5 labelled refs → 2 specific directions → theme + fonts → hero screen + critique → lock.
4. DESIGN.md as specific choices; STYLE_DIRECTIONS.md with 8 subject-based starting points.

## 6. Risks and unknowns
Not yet tested on a real build. Opus vs Sonnet for UI unknown (critic on Opus is a judgment call). tweakcn install command and
Magic UI registry names untested here. taste-skill (strongest in one small test) not audited, so not added.

## 7. Next steps
1. Try `/design` + ui-builder + design-critic on one real hero screen and compare with the old output.
2. If still generic: try ui-builder on Opus for the hero screen only; consider auditing taste-skill.
3. Monthly refresh: compare the frontend-design SHA with upstream.

## Sources
Full lists: lanes/prior-art.md (PA1-PA13), lanes/oss.md (OS1-OS22), lanes/community.md (CM1-CM14), sources.jsonl.
Key: PA1 https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design ·
PA7 https://code.claude.com/docs/en/sub-agents · OS4 shadcn MCP docs (repo copy) · CM3/CM4 Anthropic frontend guidance (see lane file).
