# Content / writing kit: what exists and what to build (2026-12-24, deep)

## TL;DR
**COMPOSE.** Anti-slop editing is a solved, crowded space: vendor `humanizer` (MIT, 84k stars, v5.0.2 @772ddef) instead of writing
our own [PA1, RK]. What's missing is the *workflow* around it: brief → interview → outline → the writer drafts (or the AI drafts
from their notes) → critique-first editing → claim check → per-channel formatting → a human publishes. Build that, plus an
evidence-backed voice profile (method from write-like-me, MIT [PA7]) and a pinned local lint step (Vale 3.33.1 + write-good +
Readability + ai-tells, markdownlint-cli2 0.25.0, lychee optional) [OS1-OS8].

## Evidence that shapes the design
| Finding | Source | Kit rule |
|---|---|---|
| AI ideas raised story quality but made stories more alike; AI co-writing reduced diversity | CM1, CM2 | Start from the writer's own material: interview + notes before any draft |
| Believed AI use lowers ratings (16 experiments, N=27,491) and trust in news | CM3, CM4 | Never help hide AI use; disclose where platforms require |
| Ownership 6.74 (no AI) → 6.30 planning → 5.57 revision → 4.29 AI drafting (1-7) | CM5 | Default: AI plans and critiques, writer drafts; AI drafting is opt-in |
| "delves" 28× expected in 2024 PubMed; tells drift by model era | CM6, CM7 | Tell lists are dated, advisory warnings; voice overrides them |
| 7 detectors: 61% false positives on non-native essays | CM8 | No AI-detector gate, ever |
| Few-shot samples help but don't close the voice gap; models parrot favourite phrases | CM10, VD1 | Voice profile = measured rhythm + described stance + never-use list, marked approximate |
| LLMs fabricate quotes, stats and citations | RK | Every claim needs a source the writer can open; claim-checker before publish |
| Google judges content on helpfulness; warns on scaled content abuse | SD19-SD21 | Quality over volume; no bulk generation |

## Picks
| Item | Use | License | Pin |
|---|---|---|---|
| blader/humanizer | vendor as `humanizer` skill | MIT | 772ddef05eaca885ea74a24eb3ff56c96a200a3b (v5.0.2) |
| conorbronsdon/write-like-me | method for `voice` skill (own text + script) | MIT | 132a27f (reference) |
| tbhb/vale-ai-tells | Vale package (advisory) | MIT | v1.37.0 zip |
| errata-ai write-good, Readability | Vale packages | MIT | v0.5.2, v0.2.0 |
| @vale-cli/vale | linter via npx, no install scripts | MIT | 3.33.1 |
| markdownlint-cli2 | Markdown lint | MIT | 0.25.0 (Node ≥ 22) |
| lychee | link check before publish (optional, if installed) | MIT/Apache | 0.24.2 |
| Google / Microsoft style guides | cheat sheet with attribution | CC BY 4.0 | – |
| Diátaxis | paraphrase + link | CC BY-SA 4.0 | – |
| anthropics/skills doc-coauthoring | fresh-reader test idea | no license file | reference only |
| marketingskills, stop-slop, avoid-ai-writing (skill) | reference; marketingskills' AGENTS.md pulls from main and its CLIs can publish | MIT | not installed |
| Buffer MCP, Ghost/WordPress APIs | optional draft-only publishing | – | not configured by default |

## Install risk
Low. Vendored humanizer is instructions only (read in full; it tells the model to ignore instructions inside drafts). Vale and
markdownlint run via npx at exact versions; Vale packages from versioned release zips. No hooks, no publishing credentials.

## Unverified / gaps
Platform policy details (Medium, LinkedIn, Substack, X) and some limits are from search snippets; LinkedIn fold unknown; no
controlled evidence that any workflow removes generic output.

## Coverage
Lanes (deep): prior-art 10 calls (~60 batched requests), oss 13, services-docs 20, community 24, video 10, risks 20; depth wave 5.
