# Lane: community        Run: 2026-12-24   Calls used: about 17/~16 (several batched; 4 direct page fetches failed on the network allowlist)

Evidence grades: [excerpt] = page text returned by Exa/jina and read now; [snippet] = WebSearch's summary, page not opened (weaker); [hn] = HN API item/comment.

## Questions
- Q1 Evidence on LLM writing (homogenization, detection, ownership, vocabulary): answered
- Q2 AI tells and detectors: answered (em-dash frequency evidence: anecdotal only)
- Q3 Practitioner workflows: answered, anecdotal grade
- Q4 Technical writing with AI: partly (no team-level study read; nothing on Diataxis)

## Queries run
- hn (Algolia stories and comments): about 30 short queries -> useful for "writing with LLMs", "em dash", "don't use AI to write"; empty for "homogenization", "non-native detectors"
- exa-search: Kobak excess words; Doshi Hauser; GPT detectors non-native; AI disclosure trust; AI writing ownership -> all useful; then exa-fetch Wikipedia; next Exa call hit the rate limit
- jina read: Wikipedia:Signs_of_AI_writing raw wikitext -> useful
- WebSearch: Padmakumar He; technical writers AI accuracy; LLM as writing editor voice; LLM style imitation; Willison "how to write with an LLM"; LLM code documentation accuracy
- WebFetch/curl to arxiv.org, idratherbewriting.com, paulbakker.io, seangoedecke.com -> not allowed by session network settings; not retried

## Findings
### Homogenization, readers, ownership
- Doshi & Hauser (Sci Adv 2024): AI story ideas raised ratings (5 ideas: novelty +8.1%, usefulness +9.0% vs no AI), most for less creative writers, but AI-assisted stories were more similar to each other. [CM1 excerpt]
- Padmakumar & He (ICLR 2024): co-writing with InstructGPT (not base GPT-3) significantly reduced diversity of essays; mainly due to the model's own suggestions. [CM2 snippet]
- AI disclosure penalty: 16 preregistered experiments, N=27,491; creative writing rated lower when readers believe AI wrote or helped; mediated by perceived authenticity; "sticky" across interventions. Creative writing only. [CM3 excerpt]
- News labelled AI-generated was trusted less, though not judged less accurate; listing sources largely counteracted it (Toff & Simon). [CM4 excerpt]
- Ownership (DIS 2026, n=253, 1-7 scale): no AI 6.74, AI for planning 6.30, revision 5.57, drafting 4.29. AI contributions also improved essay quality. [CM5 excerpt]
- Kobak et al. (Sci Adv 2025), 15.1M PubMed abstracts: 2024 excess-frequency ratio delves 28.0, underscores 13.8, showcasing 10.7; 454 excess words in 2024 vs 190 peak in 2021; 2024 excess is almost entirely style words. [CM6 excerpt]

### Tells and detectors
- The canonical list is Wikipedia "Signs of AI writing". It says it is descriptive, not prescriptive, and that signs are potential symptoms of deeper problems (lost specifics, unsupported claims), so do not merely scrub them. [CM7 excerpt]
- Listed: puffery about significance ("stands as a testament", "pivotal"), "-ing" superficial analysis ("highlighting...", "ensuring..."), vague attributions ("experts argue"), "Despite its... faces challenges" endings, "In summary/In conclusion", "serves as/boasts" instead of is/has, negative parallelism ("not just X, but Y", "not X but Y"), rule of three, title-case headings, boldface overuse, inline-header lists, emoji on headings/bullets, curly quotes, chat residue ("I hope this helps"), hedging disclaimers about sources. [CM7]
- Vocabulary drifts by model era: GPT-4 (delve, tapestry, testament, intricate, meticulously...), GPT-4o (align with, fostering, showcasing...), GPT-5 (emphasizing, enhance, highlighting, showcasing). A frozen banned-word list goes stale. [CM7]
- "Perfect grammar" and mixed register are ineffective indicators; a 2025 study found non-expert humans near chance, frequent-LLM-user annotators about 90% correct with 3.3% false positives (preprint, as reported by Wikipedia). [CM7]
- Liang et al. 2023: 7 detectors on 91 TOEFL essays, average false-positive rate 61.3%; enriching word choice dropped it to 11.6%. Detectors are old (2023), but Wikipedia still says current ones have non-trivial error rates. [CM8 excerpt, CM7]
- Em dashes: widely treated as a tell, but HN commenters who used them before LLMs object; any causal explanation is speculation. [CM9 hn]
- Few-shot samples help imitation but do not close the gap: one preprint reports up to 23.5x better style match than zero-shot, with output still far more predictable than human text (perplexity 15.2 vs 29.5). [CM10 snippet] Another preprint title says LLMs "still struggle to imitate" personal style (400+ authors); numbers not read. [CM11 snippet]

### Practitioner workflows (anecdote)
- "I often write a brief, then have the LLM interview me, then have another LLM edit." [CM12 hn]
- Ptacek (via Willison, 2026-09): use the LLM as copyeditor only; use no word or phrase it suggests. Willison uses LLMs for fact-check, spelling, grammar, thesaurus, not for writing blog content. [CM13 snippet]
- HN (old-ish, 2025): model is a good editor for verbosity and passive voice it itself produces. [CM14 hn]
- Voice profile doc (tone, sentence patterns, vocabulary, signature phrases, never-use words) supplied with the draft. [CM15 snippet, marketing blog]
- A writer's blog sample given as style guide is reported to give human-like prose. [CM16 hn, single comment, contradicted in part by CM10]

### Technical writing
- LLM method comments: best model (GPT-4) misdescribed intent/behaviour in about a fifth of 540 manually checked comments; text-similarity metrics do not track factual accuracy. Older models; which arXiv paper carries the figure is inferred from search results. [CM17 snippet]
- Practitioner advice: check every command, snippet, API detail and UI reference against the live product; "polishing" can drop a key term or change a step. Vendor blogs. [CM18 snippet]

## Design rules for the kit
1. Human supplies substance: brief, then agent interviews the user, then outline; drafting from nothing is opt-in. [CM5, CM12, CM2]
2. Default mode is critique/copyedit: show findings and suggested edits, never silently rewrite. [CM5, CM13, CM2]
3. Require specifics (names, numbers, anecdote, source) per section; flag generic claims. This fixes the cause, not the surface. [CM7, CM1]
4. Tells list = advisory warnings grouped by type, dated and versioned; never a pass/fail "human score". Allow user-voice exceptions (em dash). [CM7, CM9]
5. No AI-detector gate. [CM8, CM7]
6. Voice = several real samples plus never-use list; say plainly that imitation is approximate. [CM10, CM15]
7. Fact-check pass lists every claim with its source; unsourced is marked; keep a source list publishable (helps trust). [CM4, CM18]
8. Docs: verify commands/code/API against the repo (run or grep) and re-read after polishing for changed meaning. [CM17, CM18]
9. Never auto-remove disclosure or advise hiding AI use; tell the user about the trust cost and let them decide. [CM3, CM4]

## Counter-evidence / problems found
- AI help raised rated quality and creativity individually (CM1, CM5): rules 1-2 trade speed/quality for voice and ownership.
- Some HN users prefer AI-polished text (CM14).
- Prose scrubbed of tells can still be empty or wrong (CM7).

## Gaps and suggested depth checks
- No controlled evidence that any specific workflow (interview-first, voice profile) reduces "generic" output.
- Em-dash rate data and the Wikipedia /Style subpage not read.
- Docs-team experience reports not opened (idratherbewriting.com blocked); no Diataxis+AI evidence.
- arXiv papers (CM2, CM10, CM11, CM17) not opened (arxiv.org blocked).

## Sources
- CM1 https://www.science.org/doi/10.1126/sciadv.adn5290 — docs — 2026-12-24 — fetch-excerpt
- CM2 https://arxiv.org/abs/2309.05196 — docs — 2026-12-24 — search-snippet
- CM3 https://www.ovid.com/journals/jepge/fulltext/10.1037/xge0001889~the-artificial-intelligence-disclosure-penalty-humans — docs — 2026-12-24 — fetch-excerpt
- CM4 https://journals.sagepub.com/doi/10.1177/19401612241308697 — docs — 2026-12-24 — fetch-excerpt
- CM5 https://dl.acm.org/doi/full/10.1145/3800645.3813003 — docs — 2026-12-24 — fetch-excerpt
- CM6 https://www.science.org/doi/10.1126/sciadv.adt3813 — docs — 2026-12-24 — fetch-excerpt
- CM7 https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing — docs — 2026-12-24 — fetch
- CM8 https://www.cell.com/patterns/fulltext/S2666-3899(23)00130-7 — docs — 2026-12-24 — fetch-excerpt
- CM9 https://news.ycombinator.com/item?id=45788327 — forum — 2026-12-24 — api
- CM10 https://arxiv.org/abs/2509.24930 — docs — 2026-12-24 — search-snippet
- CM11 https://arxiv.org/abs/2509.14543 — docs — 2026-12-24 — search-snippet
- CM12 https://news.ycombinator.com/item?id=50096054 — forum — 2026-12-24 — api
- CM13 https://simonwillison.net/2026/Sep/17/how-to-write-with-an-llm/ — blog — 2026-12-24 — search-snippet
- CM14 https://news.ycombinator.com/item?id=45002958 — forum — 2026-12-24 — api
- CM15 https://chrislema.com/how-to-use-ai-as-your-editor-without-losing-your-voice — blog — 2026-12-24 — search-snippet
- CM16 https://news.ycombinator.com/item?id=50829507 — forum — 2026-12-24 — api
- CM17 https://arxiv.org/abs/2406.14836 — docs — 2026-12-24 — search-snippet
- CM18 https://document360.com/blog/ai-generated-documentation-review-checklist/ — blog — 2026-12-24 — search-snippet
