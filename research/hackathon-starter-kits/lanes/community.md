# Lane: community    Run: 2026-12-24   Calls used: ~20 network requests (10 tool calls) / ~15 budget

## Questions
- Q1 top recurring problems? - answered (scope, demo clarity, reproducibility/handoff, late deploy; merge conflicts weakly sourced)
- Q2 what tools winners mention? - partly (one winner video, one team blog)
- Q3 AI coding at hackathons: rules, pitfalls? - answered for MLH rules; judge views on agent use thin

## Queries run
- hn: "hackathon demo broke", "hackathon tips winning" -> 0; "vibe coding hackathon" -> 3; "hackathon judging" -> 0
- hn-new: "hackathon AI agents" -> 0; "hackathons" -> 8, useful
- hn-top-comments: 47077312 -> useful
- websearch: "vibe coding hackathon judges problems 2026"; "hackathon team mistakes merge conflicts last-minute deploy demo failed backup video"
- exa: "hackathon lessons learned what went wrong team 2026"; "how I won hackathon Claude Code 2026"; "AI coding hackathon problems judges complaint reddit" (opposition); "hackathon rules AI coding agents allowed pre-written code MLH 2026"; merge/deploy query rate-limited

## Candidates
None (lane is evidence, not inventory). Seen in passing, unassessed: HackWing https://hackwing.domij.info (MCP hackathon prep agent, HN 2026-12-19, 1 point) [S8]

## Findings (each with a source) -> kit feature
- A clear, simple demo beats a stronger confusing one; lead with the problem; working thing shown within ~90 s [S1] -> demo-script skill, problem-first, timed
- Scope creep: five half features means nothing works end to end; if the demo runs long, cut features [S1] -> one-flow scope gate / cut list
- Pre-fill forms, mock slow APIs, remove stall points; rehearse aloud and time it; be direct about what is mocked [S1] -> demo mode with seed data + mock flag, rehearsal checklist, "what is real" note
- Read rules and judging criteria before building; use familiar tools and a starting repo, not a blank one [S1] -> intake that reads the rules; stack picker that asks what the team knows
- Agent handoff failure: "commit everything, make it reproducible" lost untracked env/config; teammate's agent could not reproduce; ~2 h lost, no working demo (one team's account) [S2] -> handoff skill: env vars, deps, assumptions; verify from a fresh clone; checkpoint the working demo
- Parallel agents need shared context; an agent holding all context makes a second one add only merge conflicts; in the last 2 h nothing speeds up a single agent task [S2] -> task split with file ownership, shared context file, early feature freeze
- MLH standard rules: all work during the event; no pre-event project code, even open-sourced for that purpose; libraries/open source allowed; AI tools allowed but must be disclosed in the submission; code and video public [S3] -> AI-disclosure section in Devpost writeup generator; pre-event guard: kit holds no project code; prompt to check this event's rules
- A recent winner's workflow: work backward from the winning demo, parallel agents in git worktrees, an /interview skill that writes a spec doc (self-reported; 5-for-5 claim UNVERIFIED) [S4] -> interview-to-spec step, optional worktrees
- A guard that checked only part of the objective let losing deals through during a live agent competition (tangential) [S5]

## Counter-evidence / problems found
- Judging complaints: a winner alleged to be faked/non-functional at a Bolt vibe-coding hackathon (participant allegation, unverified) [S6]; "best presentation" wins over code [S7]; a 2026-11 essay says vibe coding drained events of value and that pre-existing codebases are reused [S9]
- DeepMind/Kaggle "AI slop" winner complaint, 2026-07 (benchmark contest, not a team hackathon) [S10]
- Backup video and early deploy come from a search summary whose per-claim attribution is unclear [S11]; treat as UNVERIFIED. [S1] supports mocking and rehearsal, not backup video

## Gaps and suggested depth checks
- Reddit blocked and no r/hackathon results surfaced; merge-conflict and deploy failures lack a verified 2025-26 primary source
- No judge statement specifically on coding-agent use; only one video (partial transcript, first ~4k chars)
- No data on team-size/role-split pain

## Sources
- S1 https://blog.jetbrains.com/ai/2026/06/how-to-win-a-hackathon-notes-from-the-judging-table/ - blog - 2026-12-24 - fetch
- S2 https://changyi.fun/posts/hackathon-agent-collab/ - blog - 2026-12-24 - fetch
- S3 https://github.com/MLH/mlh-policies/blob/main/standard-hackathon-rules.md - docs - 2026-12-24 - search-snippet
- S4 https://www.youtube.com/watch?v=AoxK3JpxbRc - video - 2026-12-24 - fetch (partial transcript)
- S5 https://aaangelmartin.com/blog/cerebro-causa-prima-x-claude-hackathon - blog - 2026-12-24 - search-snippet
- S6 https://news.ycombinator.com/item?id=44702465 - forum - 2026-12-24 - search-snippet
- S7 https://news.ycombinator.com/item?id=47077312 - forum - 2026-12-24 - api
- S8 https://hackwing.domij.info - docs - 2026-12-24 - api (HN listing only)
- S9 https://therenegadecoder.com/teach/no-its-not-just-you-hackathons-suck-now/ - blog - 2026-12-24 - fetch
- S10 https://virtualuncle.com/deepmind-agi-hackathon-slop/ - blog - 2026-12-24 - search-snippet
- S11 https://www.mintlify.com/azlan18/Hackathon-Resources/quick-reference - docs - 2026-12-24 - search-snippet (summary)
