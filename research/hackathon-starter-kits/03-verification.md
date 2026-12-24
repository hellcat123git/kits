# Verification: hackathon starter kits (2026-12-24)

| claim | report value | checked value | status | how |
|---|---|---|---|---|
| SaudSatopay/bullseye | 6 · 2026-10-20 · MIT, 0 forks | same, not archived | OK | gh meta |
| bullseye contents | 12 skills + 5 agents | 12 SKILL.md, 5 agents | OK | gh tree |
| bullseye demo layer | DEMO flag, live/scripted/recorded | same | OK | demo-reliability.md |
| FilledDown/Hackathon-Accelerator | 1 · 2026-12-20 · MIT | same | OK | gh meta |
| georgeykalangi/calhacks-kit | 6 · 2026-10-16 · MIT | same | OK | gh meta |
| shaibuafeez/hackathon-skill | 9 · 2026-12-23 · MIT | same | OK | gh meta |
| JadElayan/warroom-ai | 3 · 2026-12-23 · MIT; hooks, hosted room | same; hooks/ and hosted app present | OK | meta, tree, README (hook payload not re-read) |
| Elnora starter kit | 21 · 2026-12-22 · Apache-2.0; curl to bash | same; README confirms | OK | meta, README |
| shadcn-ui/ui | 131,438 · 2026-12-23 · MIT | 131,439 | OK | gh meta |
| vercel/next.js | 143,997 · 2026-12-24 · MIT | same | OK | gh meta |
| with-supabase example | exists | README 200 | OK | raw |
| create-better-t-stack | 5,883 · 2026-12-20 · MIT, Claude plugin/MCP | same | OK | meta, README |
| full-stack-fastapi-template | 46,533 · 2026-12-21 · MIT | same | OK | gh meta |
| shadcn chatbot-template | 1,233 · 2026-12-07 · MIT | same | OK | gh meta |
| vercel/chatbot | 21,119 · 2026-11-03 · Apache-2.0 (file) | same (API: NOASSERTION) | OK | meta, LICENSE |
| expo/expo | 54,270 · 2026-12-24 · MIT | 54,271 | OK | gh meta |
| gradio | 44,406 · 2026-12-23 · Apache-2.0 | same | OK | gh meta |
| create-t3-app | 29,269 · 2025-12-13 · MIT | same | OK | gh meta |
| create-llama | archived | archived=true | OK | gh meta |
| butterbase-skills | 537 stars | 537 | OK | gh meta |
| devpost-curriculum, hackathon-flow, dontreadme | no license | license null | OK | gh meta |
| create-better-t-stack npm | 3.49.7 | 3.49.7, latest | OK | web.sh npm |
| create-expo-app npm | 5.0.0, BSD-3 | 5.0.0, BSD-3-Clause | OK | web.sh npm |
| C1 JetBrains link | resolves | URL listed by web search; curl blocked | OK (existence) | WebSearch |
| C1 content (90 s, scope, mocking) | as stated | matches lane; page not re-read | UNVERIFIED | lanes/community.md |
| C2 link and 2 h handoff loss | as stated | matches lane; host blocked by proxy | UNVERIFIED | curl, search found nothing |
| C3 MLH: AI allowed, disclose, no prior code | as stated | confirmed; rules are an optional template | OK (note added) | raw |
| C4 video | winner workflow | title and author confirmed; transcript not re-read | OK link / UNVERIFIED content | YouTube oEmbed |
| C6 HN 44702465 | faked demos complaint | confirmed | OK | HN Algolia API |
| C7 HN 47077312 | complaints on judging | confirmed | OK | HN Algolia API |
| "judges hard to read" [C6][C7][C9] | judges hard to read | source says submissions are harder to judge | FIXED | HN Algolia API |
| C9 essay link | resolves | host blocked; search did not surface it | UNVERIFIED | curl, WebSearch |

## Lane consistency spot-check
- 90 s / scope / mocking [C1] and the 2 h handoff loss [C2] match lanes/community.md.
- "Judges hard to read" had no matching wording in the lane file; fixed against the HN source.

## Adversarial pass
- Search for bullseye problems/alternatives returned nothing about it (absence of results is not evidence of quality).
- Repo search (created in last 3 months, over 10 stars) surfaced upiixia-agentic-kit, not assessed; added to report section 6. Search was narrow.

## Summary
The star counts (within 1), pushed dates, licenses, archived flag and npm versions checked all hold. One wording fix. Still unverified: C2 and C9 pages, content of C1 and C4. The recommendation (COMPOSE) is unchanged.
