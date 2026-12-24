# Lane: risks        Run: 2026-12-24   Calls used: about 17/~12 (over budget; includes 8 web searches and 1 denied call)

Grades: [api/git] = live call in this lane; [snippet] = WebSearch summary, page NOT opened (weak; numbers from it are unconfirmed).

## Questions
- Q1 Licenses, pins, star red flags, code that runs or sends data — answered (static read, partial grep; not a scanner run)
- Q2 Content risks — answered at snippet grade
- Q3 Platform policies, FTC — partly (no policy page was opened)
- Q4 Operational risks — answered from repo reads and design reasoning

## Queries run
- git blobless clone of 8 finalist repos (log, tags, tree, selected files; nothing executed) -> useful
- gh-scout meta / search API repo:OWNER/NAME -> created_at, stars, forks
- npm registry @vale-cli/vale; git ls-remote + release zip HEAD for 4 Vale styles
- websearch: Medium, Substack, LinkedIn, X, Google spam + FTC, fabricated citations, memorization/defamation, Google attribution
- web.sh read (r.jina.ai) of Medium, LinkedIn, Google spam, Google site-policies, X pages -> DENIED by auto mode classifier ("Undermining Oversight"); not retried by any other route

## Candidates (license and pin)
| name | license | pin (40-char commit) | created / commits / authors | Install risk |
|---|---|---|---|---|
| blader/humanizer | MIT | v5.0.2 = 772ddef05eaca885ea74a24eb3ff56c96a200a3b | 2026-01-18 / 163 / 35 | low: prompt + manifests; one repo validation script |
| conorbronsdon/avoid-ai-writing | MIT (NOTICE.md) | v3.43.0 = 4bb8904c437c0cdaa54c40e40f37c4860a93b674 | 2026-03-06 / 794 / 98 | medium: ships JS detector, pre-commit hook, GitHub Action; gate spawns `git ls-files` |
| conorbronsdon/write-like-me | MIT | v0.2.0 = 132a27f5dbcd728a729ffd1f871fa4fb2c1b3c23 | 2026-11-05 / 23 / 4 | low-medium: local Python; under 60 days old, 7 stars |
| hardikpandya/stop-slop | MIT | 8da1f030185bdfe8471220585162991eaeb970e9 (no tags) | 2026-01-11 / 12 / 2 | low: Markdown only; last commit 2026-03-18 |
| coreyhaines31/marketingskills | MIT | v2.14.65 = 52e78c716af775e50b80f72025413872aa0b09b5 | 2026-01-15 / 1894 / 147 | medium: remote update check, API CLIs; copy selected skill folders only |
| anthropics/skills internal-comms | Apache-2.0 (folder LICENSE.txt) | 719bc4d770751e89b8937629f83a2f87bcdef070 | 2025-10-15 (first commit) / 67 / 18 | low: Markdown |
| anthropics/skills doc-coauthoring | NONE in folder or frontmatter | same | same | reference only |
| github/awesome-copilot make-blog-post | MIT (GitHub, Inc.) | 72b50b3a8e3730d0d4f715cb8202740894414f74 | 2025-06-19 (first commit) / 4085 / 705 | low: Markdown in this folder |
| tbhb/vale-ai-tells | MIT | v1.37.0 = dd60c5dc0d5432f71b0113fe2003fb06d069a71f | 2025-12-02 (first commit) / 290 / 4 (282 by one) | low via release zip; repo itself has dev hooks and shell scripts |
| @vale-cli/vale 3.33.1 | MIT | npm integrity sha512-opQoW63DBxg0X4pPwUr5GP86IceoTGlDcOJUloingLUvI2yJqB421jjnu6r9VaTSPJXRJZfaxGqwxDZAuOwolg== | no scripts field; 6 optional binary deps | low-medium: native binary |
| vale-cli/Google v0.8.0 | MIT (OS4) | tag ref ec1d265d724fc54803b90b88a7b62cfc08a2163e | zip 200 | low |
| vale-cli/Microsoft v0.16.0 | MIT (OS4) | tag ref 85090e8e628b4a9a4f74bab07303837af52cd155 | zip 200 | low |
| vale-cli/write-good v0.5.2 | MIT (OS4) | a3c1d6bed09b051960073bccb0c822270a8393ed (errata-ai HEAD is the same) | zip 200 | low |
| vale-cli/readability v0.2.0 | MIT (OS4) | tag ref 20b367bc5febf7ec9b83e176b8e611d230855838 | Readability.zip 200 | low |

Stars / forks today: humanizer 84019 / 6700; marketingskills 68198 / 10221; stop-slop 19805 / 1467; avoid-ai-writing 6962 / 595; write-like-me 7 / 0 [RK1].

## Findings
- No clear fake-star signal: the big repos are 11 months old with visible forks and issues; humanizer and marketingskills have many authors. Stargazer accounts were not inspected, so this does not rule it out. stop-slop has the thinnest substance per star (12 commits, idle 9 months) [RK1, RK2].
- marketingskills AGENTS.md tells the agent to fetch VERSIONS.md from main once per session and offers "update skills" via `git pull`. This breaks pinning; do not copy that section [RK3].
- marketingskills tools/clis include publishing clients; buffer.js can create posts with `--now`. social, video and emails SKILL.md reference the tools; leave tools/ out and check those references [RK3].
- A pattern grep for network calls found no network imports in write-like-me scripts or the avoid-ai-writing bin/detector `require` lines; humanizer has no runtime scripts. Not a full audit [RK2].
- make-blog-post delivery.md states: do not upload, post, commit or push without a separate user request. Good wording to borrow [RK4].
- anthropics README says "Many skills" are Apache 2.0, so it gives no blanket license; doc-coauthoring stays reference only [RK5].

## Content risks
- Fabricated citations: GhostCite preprint reports 14.23% to 94.93% across 13 models; other work finds far lower rates in published papers. Definitions differ widely [RK6, snippet]. Kit rule: no statistic, quote or link without a source the agent opened; mark the rest UNVERIFIED.
- Verbatim reproduction: Munich Regional Court (Nov 2025, GEMA v. OpenAI) treated memorized lyrics as reproduction, placing responsibility on the provider; reported as not final; a UK decision differed [RK7, snippet]. A writer publishing copied text can still be liable (general reasoning, UNVERIFIED). Rule: do not reproduce long passages or lyrics; quote briefly with attribution.
- Defamation: a fabricated statement needs publication, falsity and fault for a claim [RK8, snippet]; the user is the publisher of a post (reasoning). Rule: flag every factual claim about a named person or company for human check.

## Platform policy (all snippet grade; verify on the official page)
- Medium: AI-assisted text without disclosure is limited to the author's network; AI-generated writing is excluded from the Partner Program even if disclosed; AI images need a caption [RK9].
- LinkedIn: no ban; reduces reach of generic AI posts, added a "seems like AI slop" report button (2026) [RK10].
- Substack: no ban found; Pangram-powered reader "Scan for AI text" for posts over 100 words from 2026-07-21 [RK11].
- X: "Made with AI" self-label; mandatory labels on AI armed-conflict videos for paid creators, with 90-day revenue suspension; scope for text UNVERIFIED [RK12].
- YouTube: disclosure for realistic altered/synthetic media; not for AI help with script or title (services-docs lane) [SD].
- Google Search: "scaled content abuse" spam policy, about many pages made mainly to manipulate rankings [RK13].
- FTC Endorsement Guides (revised 2023): disclose material connections; a platform's built-in "paid" label may not be enough [RK14].

## Attribution text
- Google: site policies ask for a "modifications based on work" paragraph plus a link to the original [RK15, snippet]. Commonly worded "Portions of this page are modifications based on work created and shared by Google and used according to terms described in the Creative Commons 4.0 Attribution License." (exact wording UNVERIFIED).
- Microsoft: CC BY 4.0 per repo LICENSE [SD2]. Suggested: "Adapted from the Microsoft Writing Style Guide, (c) Microsoft, CC BY 4.0, <link>; changes made." (our wording).

## Operational rules for the kit (design recommendations, not sourced)
- Never publish, schedule or send. Output files or draft state only; no publishing CLI or MCP installed by default.
- Publishing credentials from environment variables only; never write them to repo files; never echo them.
- Voice samples and unpublished drafts are private: offer to gitignore content/samples/ and the voice profile, and ask before committing drafts. Do not send drafts to third-party checkers (hosted prose MCPs, slopless optional Jev checks [OS9]).
- CI cost: Vale and styles run locally with no service fee; run on changed .md only. CI minutes UNVERIFIED.

## Counter-evidence / problems found
- AI-writing detectors give false positives (Substack criticism [RK11]); the linter must not be presented as proof of human or AI authorship.

## Gaps and suggested depth checks
- No platform policy page, FTC page or Google license page was opened. The fetch through r.jina.ai was denied; a human (or a user-approved rule) should verify: help.medium.com article 22576852947223, linkedin.com/help answer a1481496, developers.google.com spam-policies and site-policies, help.x.com authenticity rules.
- Vale style zip contents and the Vale repo tag SHA not checked; Google/Microsoft/readability SHAs may be tag objects.
- SkillSpector scan not run (no install allowed).

## Sources
- RK1 https://api.github.com/search/repositories — registry — 2026-12-24 — api
- RK2 https://github.com/blader/humanizer (and the other finalist repos, git history and files) — repo — 2026-12-24 — git
- RK3 https://github.com/coreyhaines31/marketingskills/blob/52e78c716af775e50b80f72025413872aa0b09b5/AGENTS.md — repo — 2026-12-24 — git
- RK4 https://github.com/github/awesome-copilot/blob/72b50b3a8e3730d0d4f715cb8202740894414f74/skills/make-blog-post/references/delivery.md — repo — 2026-12-24 — git
- RK5 https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/README.md — repo — 2026-12-24 — git
- RK6 https://arxiv.org/abs/2602.06718 — docs — 2026-12-24 — search-snippet (attribution of the figure to this URL UNVERIFIED)
- RK7 https://www.osborneclarke.com/insights/gema-vs-openai-ai-memorisation-reproduction-relevant-copyright-law-and-tdm-exception-does — blog — 2026-12-24 — search-snippet
- RK8 https://www.quinnemanuel.com/the-firm/publications/client-alert-defamation-in-the-ai-era/ — blog — 2026-12-24 — search-snippet
- RK9 https://help.medium.com/hc/en-us/articles/22576852947223 — docs — 2026-12-24 — search-snippet
- RK10 https://fortune.com/2026/07/31/linkedin-seems-like-ai-slop-button-billions-automated-comments-attempts/ — blog — 2026-12-24 — search-snippet
- RK11 https://www.npr.org/2026/08/12/nx-s1-5919251/substacks-new-ai-detection-feature-has-divided-its-community — blog — 2026-12-24 — search-snippet
- RK12 https://www.engadget.com/social-media/x-to-require-ai-labels-on-armed-conflict-videos-from-paid-creators-citing-times-of-war-183631400.html — blog — 2026-12-24 — search-snippet
- RK13 https://ppc.land/scaled-content-abuse/ — blog — 2026-12-24 — search-snippet
- RK14 https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking — docs — 2026-12-24 — search-snippet
- RK15 https://developers.google.com/site-policies — docs — 2026-12-24 — search-snippet
