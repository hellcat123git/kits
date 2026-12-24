# Lane: prior-art        Run: 2026-12-24   Calls used: 13/15
## Questions
- Q1 Which agent/team hackathon kits exist and are maintained? -- answered (many, mostly young and tiny; search not exhaustive)
- Q2 What do they have that hackathon-kit lacks? -- answered from READMEs/trees/grep, not from running them
- Q3 Do any handle team size / role split? -- answered partly: role/lane split yes; no 1-12 size presets seen
- Q4 Licenses -- answered (table)
## Queries run
- gh-search: 'hackathon claude', 'hackathon kit agent skills', 'hackathon codex' (in:name,description); 'topic:hackathon topic:claude-code'; 'hackathon starter AGENTS.md'; 'hackathon pitch skill claude' -> useful
- gh-search: 'hackathon skill claude-code stars:>2', 'hackathon plugin teammates', 'hackathon devpost skill', 'hackathon cursor rules starter', 'hackathon team agents template' -> useful
- gh-code: 'filename:SKILL.md hackathon' (11168 total), 'filename:plugin.json hackathon' (262) -> partly useful
- exa: 'Claude Code hackathon kit plugin for teams' -> found S1; 'hackathon team Claude Code skills lanes teammates git coordination template' -> S6, S12; 'hackathon-winning Claude Code plugin team size roles Devpost submission skill' -> S15
- hn: 'hackathon claude code' (4 hits), 'hackathon agent skill' (7 hits) -> no hackathon kits found
- score/tree/headings/readme/raw on shortlist
## Candidates
(stars/push/license from gh-scout score or search, 2026-12-24)
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| SaudSatopay/bullseye | GH/SaudSatopay/bullseye | 12 skills + 5 agents, full event flow | 6 | 2026-10-20 | MIT | 3 | fork base / borrow | S3 |
| georgeykalangi/calhacks-kit | GH/georgeykalangi/calhacks-kit | scope/stack/check/ship/pitch/slides, shared HACK.md | 6 | 2026-10-16 | MIT | 2 | borrow | S4 |
| Mveradc/hackathon-kit | GH/Mveradc/hackathon-kit | challenge-to-scaffold plugin, Spanish | 0 | 2026-10-25 | MIT | 2 | borrow (claim check) | S1 |
| shaibuafeez/hackathon-skill | GH/shaibuafeez/hackathon-skill | winning playbook, one skill | 9 | 2026-12-23 | MIT | 2 | borrow (rules check) | S5 |
| challengepost/devpost-curriculum | GH/challengepost/devpost-curriculum | Devpost learning curriculum | 40 | 2026-04-01 | none | 1 | reference only | S2 |
| LaithAskar/hackathon-agents | GH/LaithAskar/hackathon-agents | job board, agent desks, worktrees | 0 | 2026-11-02 | MIT | 2 | reference | S6 |
| JadElayan/warroom-ai | GH/JadElayan/warroom-ai | live cross-teammate awareness | 3 | 2026-12-23 | MIT | 1 | reference only (data leaves machine) | S7 |
| bitnormie01/build-system | GH/bitnormie01/build-system | autopilot build + demo video | 5 | 2026-12-21 | MIT | 1 | reference | S8 |
| Elnora-AI/...starter-kit | GH/Elnora-AI/elnora-ai-agent-hackathon-starter-kit | machine setup for beginners | 21 | 2026-12-22 | Apache-2.0 | 1 | reference | S9 |
| butterbase-ai/butterbase-skills | GH/butterbase-ai/butterbase-skills | vendor BaaS journey skills | 537 | 2026-10-31 | MIT | 1 | reference (vendor-tied) | S10 |
| fqyy360t/hackathon-flow | GH/fqyy360t/hackathon-flow | process docs/templates, Chinese | 17 | 2026-10-31 | none | 1 | reference only | S11 |
| loayyoussef/lanes-kit | GH/loayyoussef/lanes-kit | generic multi-session lanes | 1 | 2026-12-02 | MIT | 1 | reference | S12 |
| austintgriffith/ethglobal-judge | GH/austintgriffith/ethglobal-judge | judge skill | 21 | 2026-11-10 | MIT | 1 | borrow idea | S13 |
| Jazztinn/dontreadme | GH/Jazztinn/dontreadme | judge-ready README | 28 | 2026-06-28 | none | 1 | reference only | S14 |
| FilledDown/Hackathon-Accelerator | GH/FilledDown/Hackathon-Accelerator | whole-team plugin | 1 | 2026-12-20 | MIT | 1 | not inspected | S15 |
| juanlizarazo/hackathon-starter-kit | GH/juanlizarazo/hackathon-starter-kit | Angular+Firebase rules | 11 | 2026-10-26 | MIT | 1 | reference | S16 |

GH = https://github.com. mech_score: 5-6 for the MIT/Apache rows scored (3 for lanes without license), 1-2 for no-license; no YOUNG_HIGH_STARS/LOW_FORKS flags returned on scored rows.
## Findings (each with a source)
- No established leader: the hackathon-specific kits inspected have 0-40 stars; the larger one found (537) is a vendor BaaS plugin. [S2][S3][S4][S10]
- bullseye is the closest and broadest overlap: team mode splits humans by lanes with contract-first APIs and claim-by-push task locks; records commit-attribution/AI-disclosure policy before first commit. [S3]
- Features bullseye lists that the given hackathon-kit feature list lacks: brief/rubric decoding, demo layer with live/scripted/recorded modes and smoke test, judge panel, claims audit, demo video and deck. [S3]
- calhacks-kit: deadline clock and scope cut to one journey, shared HACK.md plan, secret scan in pre-submit, HTML slides exported to PDF. [S4]
- Mveradc: /hack-check ties each pitch claim to the challenge statement and checks disqualification conditions; /hack-note logs judge/mentor remarks. [S1]
- shaibuafeez: checks git history against the event's new-code rules; writes the 90 s demo script before code. [S5]
- Role split exists (bullseye lanes; LaithAskar fixed 3 humans/4 desks; calhacks pitch roles). No kit inspected showed team-size presets; absence is from partial reading, not proof. [S3][S4][S6]
- Devpost ships its own plugin marketplace for participants, but it is a 3-4 h learning curriculum and has no license (no reuse). [S2]
## Counter-evidence / problems found
- warroom-ai hooks run `node dist/hook.js` on SessionStart, UserPromptSubmit and PostToolUse (incl. Bash/Edit) and share a distilled feed with teammates via a hosted room: privacy/security review needed. [S7]
- Elnora installs via `curl ... main/install.sh | bash` (unpinned); violates this repo's rule. [S9]
- build-system vendors third-party skills and runs autonomous builds; check provenance before borrowing. [S8]
- Several repos have no license: reference only. [S2][S11][S14]
- "Winning playbook" claims (shaibuafeez, bullseye field-tested) are self-reported, UNVERIFIED. [S3][S5]
- Feature claims are from READMEs; nothing was installed or run.
## Gaps and suggested depth checks
- Read bullseye build-sprint team mode and hooks/scripts in full (run-demo.sh) before borrowing.
- Not inspected: FilledDown, tony-workbench/hackathon-skills, IdkwhatImD0ing (no license), timothy/solo-factory/neko-core hackathon skills.
- Codex- and Cursor-only kits thinly covered; no AGENTS.md code search; non-English beyond Spanish/Chinese unsearched.
- The user's kit was compared from the brief's feature list; its README headings only were read.
## Sources
- S1 https://github.com/Mveradc/hackathon-kit -- repo -- 2026-12-24 -- api/raw
- S2 https://github.com/challengepost/devpost-curriculum -- repo -- 2026-12-24 -- api/raw
- S3 https://github.com/SaudSatopay/bullseye -- repo -- 2026-12-24 -- api/raw
- S4 https://github.com/georgeykalangi/calhacks-kit -- repo -- 2026-12-24 -- api/raw
- S5 https://github.com/shaibuafeez/hackathon-skill -- repo -- 2026-12-24 -- api/raw
- S6 https://github.com/LaithAskar/hackathon-agents -- repo -- 2026-12-24 -- api/raw
- S7 https://github.com/JadElayan/warroom-ai -- repo -- 2026-12-24 -- api/raw
- S8 https://github.com/bitnormie01/build-system -- repo -- 2026-12-24 -- api/raw
- S9 https://github.com/Elnora-AI/elnora-ai-agent-hackathon-starter-kit -- repo -- 2026-12-24 -- api/raw
- S10 https://github.com/butterbase-ai/butterbase-skills -- repo -- 2026-12-24 -- api/raw
- S11 https://github.com/fqyy360t/hackathon-flow -- repo -- 2026-12-24 -- api/raw
- S12 https://github.com/loayyoussef/lanes-kit -- repo -- 2026-12-24 -- api/raw
- S13 https://github.com/austintgriffith/ethglobal-judge -- repo -- 2026-12-24 -- api/raw
- S14 https://github.com/Jazztinn/dontreadme -- repo -- 2026-12-24 -- api/raw
- S15 https://github.com/FilledDown/Hackathon-Accelerator -- repo -- 2026-12-24 -- api/raw
- S16 https://github.com/juanlizarazo/hackathon-starter-kit -- repo -- 2026-12-24 -- api/raw
