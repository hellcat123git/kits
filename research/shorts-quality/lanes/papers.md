# Lane: papers        Run: 2026-12-24   Calls used: ~15/14 (batched Bash calls; counted per query/request group)
## Questions
- Q1 code-based explainer generation: ablations/metrics — answered (Code2Video, PPTAgent, TheoremExplainAgent)
- Q2 storyboard/director agents, consistency — partly (mechanisms from abstracts/snippets; little ablation evidence relevant to code-drawn video)
- Q3 VLM-as-judge reliability — answered in part; pairwise vs absolute and contact-sheet studies: unknown
- Q4 self-refinement iterations — answered (mostly UI/frontend proxies, not video)
- Q5 multimedia principles — partly (signaling, segmenting numbers only; nothing Shorts-specific)

## Access limits
- api.semanticscholar.org, export.arxiv.org: refused by proxy (403). proceedings.mlr.press: host not allowed (WebFetch). Not routed around.
- Paper content = Hugging Face papers API abstracts, search-index excerpts (Exa), and WebSearch summaries (marked "summary"; lower confidence). No full paper read end to end.

## Queries run
- semanticscholar: Code2Video; TheoremExplainAgent; arxiv API: ti:Code2Video -> blocked
- websearch: Code2Video ablation; TheoremExplainAgent ACL; MovieAgent/VideoDirectorGPT/...; VLM judge reliability; visual self-refinement; Mayer meta-analysis; short video educational experiment -> useful
- webfetch: proceedings.mlr.press Code2Video -> blocked
- HF papers API: 6 ids (5 abstracts; 2503.05977 null); GitHub raw: Code2Video README -> nothing new
- exa: Code2Video ablation (very useful); PPTAgent ablation; VLM layout detection; TheoremExplainBench table; VideoDirectorGPT/StoryAgent

## Candidates
Papers only; repos are in repos-deep.md. No new adoption candidates.

## Findings (claim -> kit rule)
### Code-based explainers
- Code2Video ablation (Aesthetics/TeachQuiz): full 79.0/82.0; no Planner 38.1/40.5; no External Database 68.1/52.0; no Visual Anchor 69.2/55.2; no Critic 72.5/60.7. [PP1] -> the plan/storyboard stage is mandatory and matters most; the critic is a smaller, final gain.
- Code2Video anchor grid (element layout / attractiveness): none 45.2/54.7; centre point 49.0/56.4; 4x4 76.1/63.0; 6x6 82.8/65.6; 8x8 77.2/60.6; self-directed 48.8/57.3. [PP1] -> give the builder a fixed discrete anchor grid (6x6 was best on 16:9 Manim; for 9:16 with safe areas the cell count is UNVERIFIED, test it). Free-form placement is barely better than none.
- Same paper: TeachQuiz is more sensitive than the aesthetics score; videos can look acceptable and still fail to teach. Full pipeline claims +40% over direct code generation. [PP1][PP2] -> add a "cold viewer" comprehension check: fresh agent sees only frames+captions and states what it learned; compare with the intended takeaway.
- PPTAgent ablation (coherence): full 4.48; without outline 3.36; without structural slides 3.45; success rate 95.0 -> 74.6% without code-render representation, 78.8% without content schemas. Human avg 4.08 vs agent 3.67. [PP3] -> global outline before per-scene work; a typed scene schema; render from HTML-like code.
- TheoremExplainAgent: planning needed for long videos; o3-mini success 93.8%, overall 0.77; most videos still have minor layout problems. Element layout: agents 0.57-0.65 vs human-made Manim 0.73. [PP4] -> layout is the weakest dimension; gate it separately.
- TheoremExplainBench metric vs human Spearman: visual relevance 0.72, element layout 0.42, visual consistency 0.17, logical flow 0.16, accuracy/depth 0.14. [PP5] -> LLM judge scores for flow/continuity are close to uninformative in that setup (judges differ per dimension: GPT-4o on text/key frames, Gemini on video chunks). Do not gate on a single LLM "flow" or "consistency" score; ask the human.

### Director / storyboard agents
- MovieAgent: hierarchical CoT plan (scenes, camera settings, cinematography) from script + character bank; roles director, screenwriter, storyboard artist, location manager. [PP6] -> plan hierarchy film -> scene -> shot, with camera as an explicit field.
- VideoMemory: separate reference banks for characters, props, backgrounds; same entity reuses the stored reference. Reported on DINOv2 similarity (numbers not read). [PP7] -> asset registry: each recurring entity is one component/image with an id, reused, never regenerated. In code-drawn video this is free.
- DreamFactory: role agents, keyframe consistency, image vector database, monitor role (summary). [PP8] VideoDirectorGPT: LLM plan with entities shared across scenes (snippet only). [PP9] StoryAgent's ablation is about a fine-tuned I2V model, not transferable. [PP10]

### VLM as judge
- ICLR 2025 "Is Your Video Language Model a Reliable Judge?": most VLMs score generously (clustering near 4/5); only GPT-4o showed significant reliability; ensembles of unreliable judges help little (summary). [PP11] -> no bare 1-5 scores; require a located defect (time, element) or PASS with evidence. Claude was not reported in what was read.
- UI defect detection with GPT-4: zero-shot recall low for occlusion and text overlap; misalignment over-reported (recall 0.94, precision 0.33 with CoT+4-shot); few-shot examples help most categories. [PP12] -> do overlap/overflow/occlusion with DOM bounding-box code, not eyes; give the critic defect examples; treat "misaligned" claims as needing verification.
- GUI-Primitives: 19 VLMs, containment/occlusion choice not different from chance (0.50) conditional on candidates; marking candidates raises accuracy 35-57 points. [PP13] -> annotate frames (boxes/ids/grid) before asking the critic.
- Sampled-frame judges miss failures: an eight-frame judge accepts 12 of 32 failed videos (CodingVBench, summary, unchecked preprint). [PP14] -> frame-diff motion checks and dense sampling at transitions, not only a contact sheet.
- VibeVideoBench (summary via secondary page, UNVERIFIED): judge panels rank systems like humans (rho 0.98) but agree on 73% of individual video pairs. [PP15] -> a judge is a filter, not final sign-off on one video.

### Self-refinement
- Frontend code with VLM critic: up to +17.8% over three refinement cycles. [PP16]
- Naive visual self-refinement is unstable: a local edit fixes one mismatch and breaks others (on Design2Code it ends below the initial, summary); one prioritised repair target per round plus history of past targets stabilises it. [PP17]
- Self-Refine: most gain comes early (summary) [PP18]; RECODE gains shrink after about two rounds (summary) [PP19].
-> Rule: max 3 rounds; 1 prioritised fix (or <=3 independent) per round; keep a fix log; re-render and compare with previous, keep the best version, revert regressions.

### Learning design
- Signaling meta-analysis: d = .38, 29 studies, 2726 participants (Alpizar et al. 2020, summary). [PP20] -> highlight/point at the thing being said, one signal at a time.
- Segmenting: small to medium effect on retention and transfer across 56 investigations (summary) [PP21]; original principle is learner-paced, so for autoplay Shorts it is only an analogy -> one idea per shot with a short settle.
- Coherence and temporal contiguity: no numbers read. -> (inference) cut decorative elements that do not serve the line; show the visual on the spoken word.

## Counter-evidence / problems found
- Code2Video's aesthetic and layout numbers are themselves VLM-judge scores, and TeachQuiz uses a VLM as the learner; TheoremExplain shows such judges can correlate poorly with humans. Treat ablation magnitudes as directional.
- All results are 16:9 long-form, slides or web UI; none test vertical Shorts, retention or style choice.
- An eye-tracking study of kids' videos (seen only in a search summary, source link not identified) says eyes follow moving backgrounds over foreground content; UNVERIFIED, but supports keeping background motion slow.

## Gaps and suggested depth checks
- Pairwise vs absolute judging for video, contact-sheet design: nothing read. Suggested: test in-kit on 5 human-ranked renders.
- No evidence on style selection or Short retention.
- Allow proceedings.mlr.press / arxiv.org in network settings to verify PP1 tables from the source.

## Sources
- PP1 https://proceedings.mlr.press/v306/chen26bx.html — paper — 2026-12-24 — search-excerpt (Exa)
- PP2 https://huggingface.co/papers/2510.01174 — paper abstract — 2026-12-24 — api
- PP3 https://aclanthology.org/2025.emnlp-main.728.pdf — paper — 2026-12-24 — search-excerpt
- PP4 https://huggingface.co/papers/2502.19400 (table: https://arxiv.org/html/2502.19400) — paper — 2026-12-24 — api + search-excerpt
- PP5 https://aclanthology.org/2025.acl-long.332.pdf — paper — 2026-12-24 — search-excerpt
- PP6 https://huggingface.co/papers/2503.07314 — paper abstract — 2026-12-24 — api
- PP7 https://arxiv.org/html/2601.03655 — paper — 2026-12-24 — search-excerpt
- PP8 https://ar5iv.labs.arxiv.org/html/2408.11788 — paper — 2026-12-24 — search-summary
- PP9 https://arxiv.org/html/2309.15091 — paper — 2026-12-24 — search-excerpt
- PP10 https://arxiv.org/html/2411.04925v2 — paper — 2026-12-24 — search-excerpt
- PP11 https://arxiv.org/pdf/2503.05977 — paper — 2026-12-24 — search-summary
- PP12 https://doi.org/10.1145/3746058.3758415 — paper — 2026-12-24 — search-excerpt
- PP13 https://aclanthology.org/2026.emnlp-main.2620/ — paper — 2026-12-24 — search-excerpt
- PP14 https://arxiv.org/html/2611.36927 — preprint — 2026-12-24 — search-summary
- PP15 https://picx.dev/p/v3DPeh — blog summary — 2026-12-24 — search-summary
- PP16 https://huggingface.co/papers/2604.05839 — paper abstract — 2026-12-24 — api
- PP17 https://huggingface.co/papers/2608.24138 — paper abstract — 2026-12-24 — api
- PP18 https://arxiv.org/pdf/2303.17651 — paper — 2026-12-24 — search-summary
- PP19 https://arxiv.org/pdf/2510.13756 — paper — 2026-12-24 — search-summary
- PP20 https://rex.libraries.wsu.edu/esploro/outputs/journalArticle/A-meta-analysis-of-signaling-principle-in/99900601052901842 — paper record — 2026-12-24 — search-summary
- PP21 https://www.doi.org/10.1007/S10648-018-9456-4 — paper — 2026-12-24 — search-summary
