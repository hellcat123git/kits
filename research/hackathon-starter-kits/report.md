# Research: hackathon starter kits (test run)
As of 2026-12-24 · Effort: standard (test run) · Lanes: prior-art, oss, community+video · Tool calls: ~45 (3 Sonnet scouts, sequential + lead depth wave)

## 0. Access notes
Worked: GitHub search + code search, raw files, git ls-remote, HN Algolia, Exa (search, fetch, YouTube transcript), DeepWiki, npm/PyPI JSON.
Blocked: GitHub per-repo API and github.com HTML (worked around via search `repo:` batch + raw), Reddit, dev.to, npm download counts, Jina search.
Because of this: no Reddit opinions, no npm download numbers; Convex template metadata UNVERIFIED.

## 1. TL;DR and recommendation
- **No established hackathon tooling kit for coding agents exists.** The hackathon-specific kits found have 0–40 stars; the only larger one (537) is a vendor BaaS plugin [P10]. The space is young (most repos created Oct–Dec 2026).
- **Closest overlap: SaudSatopay/bullseye** (MIT, 12 skills + 5 agents) [P3]. It already does lanes + contract-first + claim-by-push, and adds things hackathon-kit lacks: a demo-reliability layer (one `DEMO` flag, live/scripted/recorded modes), a brief/rubric decoder, a claims auditor and a judge agent.
- **Nobody else ships team-size presets (1–12) or hook-enforced lanes** in what we read; that stays hackathon-kit's differentiator (absence from partial reading, not proof).
- **Call: COMPOSE.** Keep hackathon-kit; borrow 4 ideas from bullseye/calhacks-kit (MIT, credit them); recommend app starters instead of shipping product code.
- **Starters to recommend by stack:** Next.js `with-supabase` + shadcn/ui (web), create-better-t-stack (custom TS, has a Claude Code plugin), full-stack-fastapi-template (Python), shadcn chatbot-template / Gradio (AI), create-expo-app (mobile) [O1–O13].
- **Avoid as defaults:** create-t3-app (no push since 2025-12-13) [O5], create-llama (archived) [O16].
- **Community says the demo and scope matter more than code**: one clear flow in ~90 s, cut scope early, mock slow calls and say what's mocked [C1]. MLH rules allow AI but require disclosure and forbid pre-event project code [C3].

## 2. Landscape
- **Agent tooling kits (hackathon-specific):** bullseye [P3], calhacks-kit [P4], Mveradc/hackathon-kit [P1], shaibuafeez/hackathon-skill [P5], LaithAskar/hackathon-agents [P6], FilledDown/Hackathon-Accelerator [P15], warroom-ai [P7], ethglobal-judge [P13], Devpost curriculum plugin [P2].
- **Full-stack TS scaffolders/templates:** create-better-t-stack [O4], Next.js with-supabase [O2], next-forge [O12], create-t3-app [O5], sahat/hackathon-starter (classic Node) [O19].
- **AI app templates:** vercel/chatbot [O7], shadcn chatbot-template [O8], LangGraph react-agent [O17]; Python demo UIs Gradio [O13], Streamlit [O14].
- **Python full-stack:** full-stack-fastapi-template [O6].
- **Mobile:** create-expo-app [O9], create-expo-stack [O10], obytes template [O11].
- **UI:** shadcn/ui [O3].

## 3. Comparison
Stars/pushed from GitHub search on 2026-12-24 (see 03-verification.md).
| option | what | stars · pushed | license | fit | label | install risk |
|---|---|---|---|---|---|---|
| SaudSatopay/bullseye | 12 skills + 5 agents, full event flow | 6 · 2026-10-20 | MIT | 3 | borrow ideas / fork base | low-med: young, 0 forks; read scripts before reuse |
| FilledDown/Hackathon-Accelerator | whole-team plugin, 30+ role agents | 1 · 2026-12-20 | MIT | 1 | reference (not read) | unknown |
| georgeykalangi/calhacks-kit | scope/ship/pitch, shared HACK.md, secret scan | 6 · 2026-10-16 | MIT | 2 | borrow ideas | low |
| shaibuafeez/hackathon-skill | playbook, new-code-rule git check | 9 · 2026-12-23 | MIT | 2 | borrow idea | low |
| JadElayan/warroom-ai | live teammate feed via hosted room | 3 · 2026-12-23 | MIT | 1 | reference only | **high**: hooks send activity off-machine |
| Elnora AI starter kit | beginner machine setup | 21 · 2026-12-22 | Apache-2.0 | 1 | reference | **high**: `curl … main | bash` unpinned |
| shadcn/ui | UI components | 131,438 · 2026-12-23 | MIT | 3 | dependency | low (pin CLI version) |
| Next.js with-supabase | auth + DB web starter | (next.js 143,997) · 2026-12-24 | MIT | 3 | fork base | low |
| create-better-t-stack | TS scaffolder + Claude plugin/MCP | 5,883 · 2026-12-20 · npm 3.49.7 | MIT | 3 | dependency | low-med (plugin: pin + scan) |
| full-stack-fastapi-template | FastAPI + React + Postgres | 46,533 · 2026-12-21 | MIT | 2 | fork base | low |
| shadcn chatbot-template | minimal AI SDK chat | 1,233 · 2026-12-07 | MIT | 3 | fork base | low |
| vercel/chatbot | full AI chat app | 21,119 · 2026-11-03 | Apache-2.0 (file) | 2 | fork base | needs AI Gateway, Neon, Blob, Auth.js |
| create-expo-app | mobile scaffolder | (expo 54,270) · 2026-12-24 · npm 5.0.0 | MIT / BSD-3 (npm) | 3 | dependency | low |
| Gradio | Python ML demo UI | 44,406 · 2026-12-23 | Apache-2.0 | 3 | dependency | low |
| create-t3-app | typesafe Next scaffolder | 29,269 · 2025-12-13 | MIT | 1 | reference only | stale |

## 4. Recommended stack / starting point (for hackathon-kit's docs/STACK_CHOICES.md)
- Web: `npx create-next-app@<pinned> -e with-supabase` + `npx shadcn@<pinned> init`. Deploy: Vercel + Supabase free tier (limits UNVERIFIED).
- Custom TS (web + native + AI in one monorepo): `create-better-t-stack@3.49.7`. Its Claude plugin is optional: pin by SHA and scan first.
- AI chat demo: fork shadcn-ui/chatbot-template (small) rather than vercel/chatbot (many hosted deps). Python ML demo: Gradio.
- Python API: fastapi/full-stack-fastapi-template (fork at a tag).
- Mobile: `create-expo-app@5.0.0`.
- Generate the scaffold **at the event** (MLH: no pre-event project code [C3]); the kit ships only tooling and docs.

## 5. What the community says
- Clear beats impressive: lead with the problem, one flow, working thing within ~90 s [C1] (article exists; this detail and the next two bullets' [C1] claims not re-read, UNVERIFIED).
- Scope creep is the top killer; nothing works end to end [C1].
- Mock slow/flaky calls, pre-fill data, rehearse, disclose what's mocked [C1]; bullseye's live/scripted/recorded modes formalize this [P3].
- (UNVERIFIED: [C2] not re-checked) A team lost ~2 h when an agent handoff missed env/config; parallel agents without shared context mostly add merge conflicts [C2].
- One winner (self-reported): work backward from the demo, interview-to-spec, git worktrees [C4] (video title confirmed; transcript not re-checked, UNVERIFIED).
- Opposition: complaints that polished or faked "vibe-coded" demos beat working code; submissions harder to judge [C6][C7]; [C9] (UNVERIFIED: not re-checked).
Best links: [C1] JetBrains judging notes, [C2] agent collaboration post-mortem, [C3] MLH rules, [P3] bullseye team-mode.md.

## 6. Risks and unknowns
- All agent kits are young and tiny: no adoption signal; feature claims are from READMEs; nothing was installed or run.
- "Field-tested"/"winning" claims (bullseye 3-person 131-commit build, shaibuafeez) are self-reported, UNVERIFIED.
- warroom-ai sends session activity to a hosted room; Elnora uses unpinned `curl | bash`; build-system vendors third-party skills.
- No-license repos (devpost-curriculum, hackathon-flow, dontreadme) are reference only.
- UNVERIFIED: Convex templates metadata; free-tier limits; what Devpost/MLH winners actually used; judges' views on coding agents; Reddit opinion.
- MLH's rules are a standard template: organizers may use their own or edit them, so check each event's rules [C3].
- Not assessed: JoahanMorales/upiixia-agentic-kit (MIT, 24 stars, created 2026-10-06, pushed 2026-12-24), a multi-agent team harness that surfaced in a verification search.

## 7. Next steps (for hackathon-kit)
1. Add a **demo-reliability layer**: `DEMO=1` flag, every external call with a fixture fallback, live/scripted/recorded label; `/demo-check` verifies it offline. (Idea from bullseye, MIT, credit.)
2. Add a **claims check** to `/pitch`/`/submit`: each pitch claim must map to a working DEMO.md step and the challenge statement (bullseye claims-auditor, Mveradc /hack-check).
3. Add a **rules intake** to `/kickoff`: new-code-only check of git history, AI disclosure text, attribution setting (shaibuafeez, MLH).
4. Add a **fresh-clone handoff check** (env, seed data, run-demo script) to `/checkpoint` [C2].
5. Write `docs/STACK_CHOICES.md` with section 4's picks, all versions pinned.
6. Optional: a brief/rubric decoder step and a judge-panel subagent for rehearsal.

## Sources
Lane files hold full source lists: lanes/prior-art.md (S1–S16 → P1–P16 here), lanes/oss.md (O1–O20), lanes/community.md (S1–S11 → C1–C11 here). All in sources.jsonl.
[P1] Mveradc/hackathon-kit — https://github.com/Mveradc/hackathon-kit — repo — 2026-12-24
[P2] challengepost/devpost-curriculum — https://github.com/challengepost/devpost-curriculum — repo — 2026-12-24
[P3] SaudSatopay/bullseye — https://github.com/SaudSatopay/bullseye — repo (team-mode.md, demo-reliability.md read) — 2026-12-24
[P4] georgeykalangi/calhacks-kit — https://github.com/georgeykalangi/calhacks-kit — repo — 2026-12-24
[P5] shaibuafeez/hackathon-skill — https://github.com/shaibuafeez/hackathon-skill — repo — 2026-12-24
[P6] LaithAskar/hackathon-agents — https://github.com/LaithAskar/hackathon-agents — repo — 2026-12-24
[P7] JadElayan/warroom-ai — https://github.com/JadElayan/warroom-ai — repo — 2026-12-24
[P10] butterbase-ai/butterbase-skills — https://github.com/butterbase-ai/butterbase-skills — repo — 2026-12-24
[P13] austintgriffith/ethglobal-judge — https://github.com/austintgriffith/ethglobal-judge — repo — 2026-12-24
[P15] FilledDown/Hackathon-Accelerator — https://github.com/FilledDown/Hackathon-Accelerator — repo (tree only) — 2026-12-24
[O1–O20] see lanes/oss.md (next.js, shadcn-ui/ui, create-better-t-stack, create-t3-app, full-stack-fastapi-template, vercel/chatbot, shadcn chatbot-template, expo, create-expo-stack, obytes, next-forge, gradio, streamlit, chainlit, create-llama, react-agent, get-convex/templates, sahat/hackathon-starter, vendor blog)
[C1] JetBrains: How to win a hackathon — https://blog.jetbrains.com/ai/2026/06/how-to-win-a-hackathon-notes-from-the-judging-table/ — blog — 2026-12-24
[C2] Hackathon agent collaboration — https://changyi.fun/posts/hackathon-agent-collab/ — blog — 2026-12-24
[C3] MLH standard hackathon rules — https://github.com/MLH/mlh-policies/blob/main/standard-hackathon-rules.md — docs (snippet) — 2026-12-24
[C4] Winner video — https://www.youtube.com/watch?v=AoxK3JpxbRc — video (partial transcript) — 2026-12-24
[C6] HN thread — https://news.ycombinator.com/item?id=44702465 — forum — 2026-12-24
[C7] HN thread — https://news.ycombinator.com/item?id=47077312 — forum — 2026-12-24
[C9] "Hackathons suck now" — https://therenegadecoder.com/teach/no-its-not-just-you-hackathons-suck-now/ — blog — 2026-12-24
