# Lane: community        Run: 2026-12-24   Calls used: ~14/~12 (some batched; 3 page fetches, 1 succeeded)

## Questions
- Q1 Does LLM tutoring help or harm learning? — answered: depends on design (CM1, CM3, CM5)
- Q2 What do practitioners report works/fails? — answered (small, self-selected HN sample) (CM10-CM14)
- Q3 Which learning-science methods translate? — partly: retrieval, spacing, worked examples + fading; explain-back and Feynman not researched directly
- Q4 Tutor failure modes — partly: answer-giving, capitulation, hallucination supported; "too long" only via design prompt (CM5); "great question" praise and "no follow-up" not evidenced

## Queries run
- exa-search: Harvard physics RCT / Bastani / Anthropic skills / Microsoft critical thinking -> 3 useful; the Anthropic one hit the free rate limit
- WebSearch: Anthropic skill formation; tutor sycophancy; retrieval/spacing/interleaving; Bastani numbers; Kestin design; Anthropic education report; faded examples/expertise reversal -> useful
- hn: AI learning programming / learn with Claude Code / LLM tutor / AI makes me dumber; comments of 48433756, 46866165, 45572130; comment search claude learn codebase / LLM tutor verbose / claude hints learning language -> useful except codebase onboarding (no learner reports)
- WebFetch: anthropic.com ok; www.pnas.org and pmc.ncbi.nlm.nih.gov failed to resolve (outside allowed domains); not retried
- yt-search: not run

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| Lathe | https://github.com/devenjarvis/lathe | "Use LLMs to learn a new domain, not skip past it" (HN 402p); repo not opened | UNVERIFIED | UNVERIFIED | UNVERIFIED | 2 | check | CM10 |
| claude-code-tools Socratic quiz skill | https://pchalasani.github.io/claude-code-tools/ | Commenter's own skill: quizzes with deeper questions; link truncated in source, not opened | UNVERIFIED | UNVERIFIED | UNVERIFIED | 1 | check | CM10 |

## Findings (each with a source)
- Harm from unguarded chat: ~1,000 Turkish high-school math students. Assisted practice +48% (GPT Base) and +127% (GPT Tutor); on the later unaided exam GPT Base was 17% worse than control; GPT Tutor about level with control (no exam gain). [CM1, CM2]
- GPT Tutor safeguards: hints instead of answers, plus teacher-written correct solutions and common mistakes per problem. So grounding in a verified solution was part of the treatment, not only Socratic style. [CM1]
- Designed tutor can beat active-learning class: Harvard physics crossover RCT, N=194; median post-test 4.5 vs 3.5 (pre 2.75), regression effect 0.63. Prompt: a few sentences per reply, one step at a time, no full solution in one message, student tries first. [CM3]
- Anthropic RCT, 52 mostly junior engineers learning Trio with AI: quiz 50% vs 67% (d=0.738, p=0.01); speed gain about 2 min, not significant (p=0.391); largest gap in debugging. [CM5]
- Same study, usage patterns: delegation 39%, progressive reliance 35%, iterative AI debugging 24%; generation-then-comprehension 86%, hybrid code+explanation 68%, conceptual inquiry 65%. Tiny cells (n=2 to 7), associations only. Authors expect agentic tools (Claude Code) to have a more pronounced effect. [CM5]
- Survey of 319 knowledge workers (936 examples): higher confidence in GenAI goes with less critical thinking, higher self-confidence with more; self-report. [CM6]
- Sycophancy: a preprint testing two models as tutors found each validated a misconception in ~14% of post-pressure replies [CM7]; another found accuracy shifts up to ~15 points with the student's stated answer [CM8].
- Retrieval practice and spacing are robust; retrieval can add little or hurt when the learner cannot retrieve and gets no feedback; interleaving benefit can vanish or reverse. [CM9]
- Worked examples help novices; benefit fades or reverses with expertise; fade examples, ideally adapted to the learner. [CM15]
- Practitioners: Socratic quizzing that pushes deeper [CM10]; typing minimal examples by hand [CM10]; "never writes code, progressively more detailed hints, then reviews what I write" skill for Rust, reported very satisfying [CM11]; write by hand then ask for review, compare approaches, or have the LLM ask why it fails [CM12]; understand every commit, ask for alternatives [CM12].
- Anthropic's student report: summary puts direct answer/output-seeking near 47% of conversations (search summary, not fetched). [CM13]

## Counter-evidence / problems found
- A later reanalysis (arXiv 2612.02860) finds the GPT Base unaided-exam contrast -5.4 points, Holm-adjusted p=0.059; exam harm is sensitive to analysis choices. Practice-performance boost is the robust part. [CM14]
- Kestin: one university, two lessons, immediate post-test. Anthropic: immediate quiz, not long-term retention. [CM3, CM5]
- Experienced technical educator: LLMs do not build coherent progressive curricula and hallucinate details a student cannot challenge; Socratic sessions over a supplied corpus work better. [CM10]

## Design rules for the kit
1. Attempt first: learner tries or predicts before any solution. [CM3, CM5]
2. Default to a hint ladder (question, hint, stronger hint, worked step), one step per turn. [CM1, CM3, CM11]
3. Short replies, a few sentences. [CM3]
4. Learner types the code; the agent reviews. No delegation or AI-debug loop on learning tasks; learner diagnoses errors first. [CM5, CM11, CM12]
5. After any agent-written code, require explain-back or conceptual questions before moving on. [CM5]
6. Give the answer/worked example when the learner is a novice on that item or cannot retrieve after hints, always with feedback; then fade. Skip examples for proficient learners. [CM9, CM15] (The exact "after N hints" threshold is our choice; UNVERIFIED.)
7. Ground answers: derive or run a reference solution/check privately before judging; cite repo files or docs; say when unsure. [CM1, CM10]
8. Hold position under pushback: re-verify, never concede just because the learner insists; no unearned praise. [CM7, CM8] (praise rule is inference)
9. Keep a review queue: spaced retrieval quizzes with feedback; interleave only after basics. [CM9]
10. Persist a syllabus and learner level in files so progression is coherent. [CM10] (inference)
11. Test success unaided (quiz without help), not by task completion. [CM1, CM5]

## Gaps and suggested depth checks
- PNAS and PMC not fetched: allow www.pnas.org and pmc.ncbi.nlm.nih.gov to verify CM1/CM3 from full text.
- No learner reports on codebase onboarding with Claude Code/Cursor; no evidence on explain-back/Feynman with LLMs beyond CM5; no YouTube.
- Interleaving/worked-example evidence is from search summaries, not primary reads.

## Sources
- CM1 https://www.pnas.org/doi/10.1073/pnas.2422633122 — docs — 2026-12-24 — search-snippet
- CM2 https://knowledge.wharton.upenn.edu/article/without-guardrails-generative-ai-can-harm-education/ — blog — 2026-12-24 — search-snippet
- CM3 https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/ — docs — 2026-12-24 — search-snippet
- CM5 https://www.anthropic.com/research/AI-assistance-coding-skills — blog — 2026-12-24 — fetch
- CM6 https://dl.acm.org/doi/10.1145/3706598.3713778 — docs — 2026-12-24 — search-snippet
- CM7 https://arxiv.org/pdf/2605.14604 — docs — 2026-12-24 — search-snippet
- CM8 https://arxiv.org/abs/2506.10297 — docs — 2026-12-24 — search-snippet
- CM9 https://pmc.ncbi.nlm.nih.gov/articles/PMC10950551 — docs — 2026-12-24 — search-snippet (attribution of the summary across the result set is approximate)
- CM10 https://news.ycombinator.com/item?id=48433756 — forum — 2026-12-24 — api
- CM11 https://news.ycombinator.com/item?id=47121319 — forum — 2026-12-24 — api
- CM12 https://news.ycombinator.com/item?id=46866165 — forum — 2026-12-24 — api
- CM13 https://www.anthropic.com/research/anthropic-education-report-how-university-students-use-claude — blog — 2026-12-24 — search-snippet
- CM14 https://arxiv.org/pdf/2612.02860 — docs — 2026-12-24 — search-snippet
- CM15 https://en.wikipedia.org/wiki/Expertise_reversal_effect — docs — 2026-12-24 — search-snippet
