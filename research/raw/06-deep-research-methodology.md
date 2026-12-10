# 06 - Deep research methodology and architecture (best practice for the research kit)

Researched 2026-12-10. Primary sources were fetched live: Anthropic's multi-agent research post, Anthropic's published research prompts in anthropic-cookbook, Anthropic's context-engineering post, and the READMEs of dzhng/deep-research, open_deep_research, node-DeepResearch, STORM, GPT Researcher, Local Deep Research and daymade's skill. OpenAI and Gemini docs were blocked by the proxy, so those details come from search snippets of the official docs. The GitHub API and github.com HTML were also blocked, so **all star counts below are UNVERIFIED estimates**. Check them before you publish.

## TL;DR

- **Use orchestrator-worker with a file-based handoff.** A lead agent (strong model) plans the work and saves the plan to a file. It then fans out 3-5 parallel subagents (cheaper model), each with an objective, output format, tool/source guidance and boundaries. Each subagent writes its findings to a file and returns only a short summary plus the file path. Anthropic, LangChain open_deep_research, daymade's skill and most Claude Code research plugins converged on this shape.
- **Tokens are the main driver, so spend them where they count.** On BrowseComp, token usage alone explained 80% of performance variance. Together with tool-call count and model choice it explained 95%. Multi-agent runs use about 15x the tokens of a chat (a single agent uses about 4x). Multi-agent Opus 4 lead with Sonnet 4 workers beat single-agent Opus 4 by 90.2% on Anthropic's internal eval. Token efficiency therefore means "don't waste tokens", not "use fewer tokens".
- **Scale effort to the query explicitly, in the prompt.**
  - Simple facts: 1 agent, 3-10 tool calls.
  - Comparisons: 2-4 subagents with 10-15 calls each.
  - Complex research: 10 or more subagents, hard cap 20.
  - Subagent budget: under 5 calls (easy), about 5 (medium), about 10 (hard), up to 15 (very hard), with an absolute limit of 20 calls and about 100 sources.
- **Search wide, then narrow.** Use short queries (under 5 words), check what comes back, then go narrower. Never repeat the same query. Use search snippets for triage and fetch full pages only for the most promising URLs.
- **Compress at every boundary.** Each subagent should return about 1,000-2,000 tokens even when it used tens of thousands internally. Clear raw tool results once they have been used. A NOTES/plan file survives context resets.
- **Stop rules matter as much as search rules.** Stop when the budget is spent (Jina's "beast mode" forces an answer at that point), when depth reaches 0 (dzhng), when a reflection step finds no knowledge gap (Gemini quickstart, open_deep_research), or when "diminishing returns" is judged (Anthropic lead prompt). Without these rules, agents "scour the web endlessly for nonexistent sources" and spawn too many subagents (Anthropic saw 50 subagents on simple queries).
- **Make citation and verification separate passes.** Anthropic runs a CitationAgent after synthesis that only inserts citations and must not change the text. Rigorous Claude Code skills add an adversarial or fact-check pass and an audit gate before the report ships.
- **Give agents source-quality heuristics.** Without them, agents prefer SEO content farms over primary sources such as docs, academic PDFs and personal engineering blogs. Flag speculative or future-tense claims. Resolve conflicting facts by recency, consistency and source quality. Report contradictions that cannot be resolved instead of hiding them.
- **Clarify the brief before searching.** OpenAI's ChatGPT pipeline is clarify, then rewrite, then research. Gemini Deep Research uses collaborative planning: it returns a plan, the user edits and approves it, and only then does research start. A good brief is the cheapest quality gain available.
- **Start evaluating with about 20 queries.** Use an LLM-as-judge rubric: factual accuracy, citation accuracy, completeness, source quality and tool efficiency, scored 0.0-1.0 with pass/fail. For external comparison, DeepResearch Bench uses RACE for report quality and FACT for citation trustworthiness.

## 1. Anthropic: "How we built our multi-agent research system"

Link: https://www.anthropic.com/engineering/multi-agent-research-system (redirects to /research/...). Prompts: https://github.com/anthropics/anthropic-cookbook/tree/main/patterns/agents/prompts (`research_lead_agent.md` about 23 KB, `research_subagent.md` about 9 KB, `citations_agent.md` about 3 KB). All three were fetched and are MIT-licensed as part of the cookbook. **These prompts are the best single template for the kit's agent prompts.**

### Architecture

**Lead agent (LeadResearcher)**
- Thinks through the approach and saves the plan to Memory, because context is truncated beyond 200k tokens.
- Spawns subagents in parallel and synthesizes their results.
- Decides whether to loop, either with more subagents or a refined strategy.
- Hands off to the CitationAgent at the end.

**Subagents**
- Work as "intelligent filters". They loop search, evaluate with interleaved thinking, refine the query, and return condensed findings.
- In the cookbook prompt they run an explicit **OODA loop** (observe, orient, decide, act).

**Query typing in the lead prompt.** The lead first classifies the query:
- **Depth-first:** many perspectives on one issue. Subagents explore different methodologies or viewpoints.
- **Breadth-first:** independent sub-questions. Subagents get one sub-question each, ordered by importance, with foundational facts first.
- **Straightforward:** one focused investigation. A single subagent does about half the work and the lead does the rest.
- The lead prompt also says: "Never create more than 20 subagents... prefer fewer, more capable subagents over many overly narrow ones."

**Delegation contract.** Every subagent task must include:
- an objective
- an output format
- guidance on tools and sources
- clear task boundaries

Vague tasks ("research the semiconductor shortage") produced duplicated work. In one run, two subagents both investigated 2025 supply chains while a third covered 2021.

**Parallelism**
- The lead spins up 3-5 subagents at once.
- Each subagent runs 3 or more tools in parallel.
- Together these cut research time by up to 90% on complex queries.
- Execution is synchronous per wave: the lead waits for all subagents in a wave. Anthropic lists async execution as future work.

**Artifacts over telephone.** Subagents store output in external systems and pass lightweight references back to the lead. This "prevents information loss during multi-stage processing and reduces token overhead from copying large outputs through conversation history."

**Long-horizon memory.** Agents summarize completed phases into external memory. Near the context limit they spawn fresh subagents with clean contexts and a careful handoff.

### Search and quality heuristics from the prompts

**Queries**
- Use moderately broad queries of under 5 words. Broaden if results are thin and narrow if they are abundant.
- "NEVER repeatedly use the exact same queries."

**Fetching**
- The core loop is: web_search for snippets, then web_fetch for full pages from the most promising URLs only.

**Recording facts.** For important facts (numbers, dates), record the source. Keep facts that are significant, important, precise and high-quality.

**Conflicts.** Prioritize by recency, consistency and source quality. If a conflict cannot be resolved, pass it up to the lead.

**Source quality.** Flag the following:
- speculation ("could", "may", future tense, quoted superlatives, financial projections)
- aggregators
- marketing language
- unconfirmed reports

Human testers found the early agents favoured SEO content farms. Source-quality heuristics in the prompt fixed this.

**Tool limit and stopping**
- Subagents have a hard limit of 20 tool calls and about 100 sources, and should "make sure to stop gathering" at about 15.
- The lead must "STOP FURTHER RESEARCH" once more research has diminishing returns.

**Reporting style.** "Be detailed in your internal process, but more concise and information-dense in reporting the results."

### Citations, tools and evaluation

**CitationAgent rules**
- Keep the synthesized text 100% identical, including whitespace. Only add citations.
- Cite claims a reader would want to verify. Do not cite common knowledge.
- Cite whole semantic units, usually at the end of a sentence.
- Avoid repeating the same source within a sentence.

**Tool design**
- A tool-testing agent rewrote MCP tool descriptions after dozens of trial calls. This cut task completion time by 40% for later agents.
- Picking the right tool is often strictly necessary. Example: searching the web for something that only exists in Slack.

**Evaluation**
- Start with about 20 real queries. Early prompt tweaks moved success rates from 30% to 80%, so small evals catch them.
- An LLM judge scores the rubric above in a single call.
- Human testers still catch edge cases the evals miss, such as source-selection bias.

**Usage data.** "Developing software systems" is the top use of Research (10%). That is the same as this kit's use case.

## 2. Anthropic: context engineering and agent patterns

**"Effective context engineering for AI agents"** (https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents, fetched)
- **Context rot:** recall degrades as the context grows. Treat context as a finite "attention budget".
- **Just-in-time retrieval:** keep lightweight identifiers (paths, URLs, stored queries) and load content only when needed. This allows progressive disclosure.
- **Compaction:** summarize near the limit. Tune the prompt for recall first, then precision. **Tool-result clearing** is described as "one of the safest, lightest touch forms of compaction".
- **Structured note-taking:** a NOTES.md or to-do file persisted outside the context.
- **Sub-agent architectures:** each subagent "might explore extensively, using tens of thousands of tokens or more, but returns only a condensed, distilled summary of its work (**often 1,000-2,000 tokens**)".
- Which technique fits:
  - Compaction for long back-and-forth.
  - Notes for iterative work with milestones.
  - Multi-agent for complex research where parallel exploration pays off.

**"Building effective agents"** (Dec 2024, from memory, not re-fetched)
- Workflow patterns: prompt chaining, routing, parallelization (sectioning and voting), orchestrator-workers, evaluator-optimizer.
- Advice: use the simplest pattern that works. A deep research run is orchestrator-workers plus an evaluator-optimizer for the report.

**"Writing effective tools for agents"** (from memory, UNVERIFIED details)
- Return token-efficient, high-signal tool responses, with pagination, filtering and truncation.
- Claude Code reportedly caps tool responses at about 25k tokens by default.
- Offer a "concise" vs "detailed" response-format option.

## 3. Commercial systems

**OpenAI Deep Research** (https://developers.openai.com/api/docs/guides/deep-research, via search snippets)
- ChatGPT pipeline: **clarify** (a smaller model asks the user questions), then **rewrite** (a smaller model expands the request into a detailed brief), then **research** with o3-deep-research.
- The API skips the first two steps. The guide says the model "expects fully-formed prompts up front", so developers add those steps themselves.
- The Agents SDK cookbook uses a Clarifying agent that asks 2-3 questions, then an Instruction-builder that writes the research brief, then the Research agent.
- Runs in background mode with webhooks. `max_tool_calls` is a cost lever (UNVERIFIED in the current docs).
- Model status conflicts across locales of the docs: o4-mini-deep-research may have been shut down around 2026-07-23 (UNVERIFIED).
- **Takeaway: clarify and rewrite the brief before any search.**

**Google Gemini Deep Research** (https://ai.google.dev/gemini-api/docs/deep-research, via snippets)
- Preview agent, available only through the Interactions API.
- Two variants: `deep-research-preview-04-2026` (speed) and `deep-research-max-preview-04-2026` (comprehensiveness).
- **Collaborative planning:** a flag makes the agent return a plan instead of a report. The user refines it over turns, then approves it to start.
- Runs in the background and is polled by interaction ID.
- **Takeaway: the plan is a cheap, human-reviewable checkpoint.**

**Google gemini-fullstack-langgraph-quickstart** (Apache-2.0, stars UNVERIFIED, about 15k+)
- Loop: generate queries, run web research in parallel, reflect to find knowledge gaps, then either generate follow-up queries or finish.
- `max_research_loops` caps the loop.
- **This is the cleanest "reflect, then stop when no gap" reference.**

## 4. Open-source implementations

Stars are UNVERIFIED estimates because the GitHub API was blocked.

| Project | Pattern worth stealing | Signals |
|---|---|---|
| **LangChain open_deep_research** https://github.com/langchain-ai/open_deep_research | Scope (clarify and brief), then a supervisor with parallel researcher subgraphs, then compression of each researcher's findings, then a one-shot final report. Separate model roles: summarization of search results (cheap model), research, compression, final report. | MIT. Ranked #6 on DeepResearch Bench (RACE 0.4344, Aug 2025). Ran 100 tasks for **$87.83 and 207M tokens**, about **$0.88 and 2.07M tokens per report** with gpt-4.1 plus 4.1-nano summarization. About 10k stars. |
| **dzhng/deep-research** https://github.com/dzhng/deep-research | Recursive tree. Parameters `breadth` (3-10, default 4) and `depth` (1-5, default 2). Each level generates breadth SERP queries, extracts learnings and follow-up directions, then recurses at depth-1 with a reduced breadth (halved per level in the code, from memory). Only accumulated "learnings" and visited URLs are carried forward. | MIT. Under 500 LoC, described as the "simplest implementation". About 18k stars. |
| **Jina node-DeepResearch** https://github.com/jina-ai/node-DeepResearch | Gap-question queue with actions search, visit, reflect and answer. A **token budget** is the stop condition. When it is exceeded, **"Beast Mode"** forces a final answer from what is known. Jina Reader turns pages into clean markdown, which is a large token saver compared with raw HTML. | Apache-2.0. About 5k stars. |
| **Stanford STORM / Co-STORM** https://github.com/stanford-oval/storm | Pre-writing: **perspective-guided question asking**, which surveys related articles to find perspectives, plus **simulated writer-expert conversations** grounded in search. Then outline, then a cited article. Co-STORM adds a dynamic **mind map** and lets a human steer. Assigns different LMs per stage (cheap model for the conversation simulator). | MIT. Academic (NAACL 2024). About 27k stars. |
| **GPT Researcher** https://github.com/assafelovic/gpt-researcher | Planner, then parallel execution agents, then a publisher. Its multi-agent mode (LangGraph/AG2) adds reviewer and reviser roles. Ships an **MCP server for Claude**. Reports take about 5 minutes and cost about $0.40 (o3-mini high). | Apache-2.0. About 25k stars. Mature. |
| **HF open Deep Research (smolagents)** https://huggingface.co/blog/open-deep-research | A **CodeAgent** writes actions as Python, which compresses multi-step tool use. Uses a text browser. Scored 55% on GAIA (o1) vs OpenAI DR's 67%; GPT-4o without an agent framework scored 29%. smolagents claims code actions take about 30% fewer steps than JSON tool calls (UNVERIFIED). | Apache-2.0. smolagents has about 25k stars. |
| **Local Deep Research** https://github.com/LearningCircuit/local-deep-research | Multiple strategies, from a quick summary in 30s-3min to a LangGraph agent that picks engines (arXiv, PubMed, Semantic Scholar). Reports about 95% SimpleQA (n=500) and 77% xbench-DeepSearch on a single RTX 3090. Ships an MCP config for Claude Code. | MIT. Has a cost/analytics dashboard. Self-reported benchmarks with a contamination caveat. |
| **ByteDance DeerFlow** https://github.com/bytedance/deer-flow | Coordinator, planner, research team (researcher and coder), reporter, with **human-in-the-loop plan editing**. | MIT. About 20k+ stars (UNVERIFIED). |

### Claude Code deep-research skills and plugins

These were found via search on 2026-12. None were checked for activity or stars.
- **daymade/claude-code-skills `deep-research`**: a lead agent dispatches parallel subagents that write `task-x.md` **evidence packets** (locator plus short excerpt). The lead reopens decisive originals before writing and keeps raw search noise in task workspaces. Limits each parallel group to 3 tasks. Records an AS_OF date. Has a source-access policy table (public, semi-public, and so on). The **closest match to the kit's needs.**
- **tomkd555/research-skill**: 5 stages. Gatherers, then challengers, then deterministic scripts and an auditor gate. Covers academic APIs (OpenAlex, arXiv, PubMed, Semantic Scholar).
- **zdenekmach/deep-research**: multi-pass, 25+ sources, **SIFT** credibility evaluation, fact-check and critique passes. Opus lead with Sonnet workers.
- **kimsb2429/claude-skills (deep-dive)**: builds a DAG of sub-questions, runs 3-6 parallel subagents, iterates on gaps. Pure markdown with no dependencies.
- **alirezarezvani/claude-skills deep-research**: triangulation plus a mandatory adversarial pass.
- **phyr97/deep-research**: Opus orchestrates, 2-4 Sonnet subagents scaled by complexity. Notes known subagent-permission issues.
- **jordan-gibbs/hyperresearch**: works in Claude Code and Codex. Builds a persistent searchable research wiki. A commit is dated 2026-11-16.
- The built-in **`anthropic-skills:deep-research`** skill exists in Claude's own skill set. It coordinates research subagents and needs a Task/Agent tool.

## 5. Cross-cutting patterns

1. **Query planning and decomposition.** Classify the query (straightforward, breadth or depth). Write sub-questions with non-overlapping boundaries. STORM's perspectives and kimsb's DAG are good ways to make sure angles aren't missed. For "before building X", the natural perspectives are:
   - existing products and starter kits
   - OSS repos and libraries
   - APIs and SDKs
   - tutorials and videos
   - community pain points
   - pitfalls and licensing
2. **Breadth vs depth.** Default to breadth first, as Anthropic does (dzhng defaults to breadth 4, depth 2). Go deep only on the top candidates.
3. **When to stop.** Combine several rules. Do **not** stop on "the model feels done" alone.
   - per-agent tool-call cap (about 15-20)
   - global token budget, with beast-mode forced synthesis when it runs out
   - a maximum number of loops (1-3)
   - a reflection step that returns `is_sufficient` and `knowledge_gaps`
   - a diminishing-returns check: the last wave added fewer than N new entities
4. **Source credibility.** Rank sources in tiers:
   - primary: official docs, repos, release notes, papers
   - expert secondary: engineering blogs, conference talks
   - community: Reddit, HN, forums, used for sentiment and pain points
   - SEO, aggregators and marketing: demoted
   SIFT (Stop, Investigate the source, Find better coverage, Trace claims) is the lightweight framework one plugin uses. For repos, use hard signals: stars, `pushed_at`, archived flag, license, open issues, release cadence.
5. **Dedup.** Keep a visited-URL set (dzhng, Jina). Normalize URLs. Give subagents non-overlapping scopes. Have the lead merge entity lists by canonical name or repo slug.
6. **Write to files, not context.** Store the plan, per-subagent evidence files and a sources ledger on disk, and pass paths. The final writer reads the evidence files rather than chat history.
7. **Subagent summaries with citations.** Each subagent returns at most about 1-2k tokens: key findings, each with a [n] source ID, confidence and contradictions. The full detail lives in its file.
8. **Verification.** Run the CitationAgent pass, plus a fact-check pass that re-opens the top claims (numbers, dates, "latest version", star counts) against the original. Add an adversarial "what's missing or wrong" critic. daymade insists the lead opens the decisive originals itself.
9. **Report templates.** Summary first, then the landscape, a comparison table, recommendations, risks and open questions, and sources. Writing an outline before drafting improves coverage, as STORM shows.

## 6. Token-efficiency tactics, with numbers

| Tactic | Evidence / number |
|---|---|
| Compressed subagent returns | 1,000-2,000 tokens returned vs tens of thousands used (Anthropic context post) |
| Cheap model for summarizing and compressing raw pages; strong model only to plan and write | open_deep_research: nano/mini summarizer, about $0.88/report. Anthropic: Sonnet workers + Opus lead gave +90.2% vs solo Opus. STORM: cheap conversation model |
| Snippets first, fetch selectively | Anthropic subagent prompt: search for snippets, fetch only the most promising URLs |
| Clean-markdown readers instead of HTML | Jina Reader / r.jina.ai. Typically several-fold fewer tokens than raw HTML (UNVERIFIED magnitude) |
| API JSON + jq for repos instead of web pages | GitHub repo JSON filtered to about 6 fields is about 50 tokens vs a page of more than 50k (estimate) |
| Explicit effort budgets | 3-10 / 10-15 / 20-cap tool calls. Early failure mode was 50 subagents on simple queries |
| Tool-result clearing and compaction | "safest, lightest touch" compaction (Anthropic) |
| Better tool descriptions | 40% less task time (Anthropic tool-testing agent) |
| Parallel waves | Up to 90% less wall-clock time (latency, not tokens) |
| Clarify the brief up front | Avoids whole wasted runs (OpenAI and Gemini planning) |
| Code actions | smolagents: about 30% fewer steps (UNVERIFIED) |
| Budget awareness | Multi-agent runs use about 15x chat tokens, so use multi-agent only when the value justifies it. Use a single agent for straightforward lookups |

## 7. Recommendations for the research kit (ranked)

1. **Build the kit's own skill on Anthropic's cookbook prompts.** Adapt `research_lead_agent.md`, `research_subagent.md` and `citations_agent.md`, which are proven and MIT-licensed, with the file-based evidence-packet pattern from daymade. Pure markdown, no runtime dependencies, and it ports to Codex and Gemini CLI as AGENTS.md plus prompts. Tradeoff: needs a harness with subagents. Fall back to running the same phases sequentially in one context with aggressive notes files.
2. **Add a clarify-and-plan gate**, in the style of OpenAI and Gemini: 2-3 questions at most, then a written `plan.md` the user can approve or skip in autonomous mode.
3. **Use domain-specific source lanes instead of generic web search.** For "before building X":
   - GitHub (API/gh plus READMEs)
   - package registries
   - official docs
   - YouTube (transcripts)
   - HN/Reddit
   - blogs
   One subagent per lane is a natural breadth-first split.
4. **Optional external engines behind MCP:** GPT Researcher MCP or Local Deep Research MCP for users who want a turnkey engine. Tradeoff: extra API keys and cost, and less control over tokens.
5. **Evals:** about 20 saved "build X" prompts with a rubric-graded judge (Anthropic's 5 criteria), re-run after kit changes.

## 8. Proposed workflow: "technical research before building X"

Files live under `research/<slug>/`. Roles: **Lead** (strongest model), **Scouts** (cheap or mid model), **Verifier** and **Writer** (strong model).

**Phase 0: Brief (Lead, about 2k tokens).** Restate goal X, constraints (stack, deadline, budget, license) and the decisions the report must enable. Ask at most 3 clarifying questions, or assume and log the assumptions. Output: `00-brief.md`.

**Phase 1: Plan (Lead).**
- Classify effort: quick (1 scout), standard (3-4 scouts) or deep (5-8 scouts, 2 waves).
- Write one task per lane, each with an objective, sub-questions, the sources to use and avoid, an output schema, a tool-call budget (8-15), and the boundary with other lanes.
- Output: `01-plan.md`.

**Phase 2: Scout wave (in parallel).** Each scout:
- uses short-to-narrow queries and snippets first
- fetches at most about 5 pages
- prefers API/JSON (GitHub `stars, pushed_at, archived, license`)
- dedups against `sources.jsonl`

Each scout writes `lanes/<lane>.md`: entities found (name, link, one-line what, why relevant, signals, credibility tier, confidence), contradictions and gaps. It appends to `sources.jsonl` (`id, url, title, tier, accessed`). It returns at most 300 words to the Lead: the top 5 findings with source IDs plus the file path.

Suggested lanes:
- existing starter kits and templates
- OSS repos and libraries
- hosted tools and APIs
- tutorials, videos and courses
- community pain points (HN, Reddit, Discord, issues)
- prior art and examples

**Phase 3: Reflect (Lead).**
- Read only the scout summaries.
- Write `02-gaps.md`: gaps, conflicts, and the top candidates to go deep on.
- Stop if there are no material gaps, the budget is spent, or the loop count is reached (2 or more).
- Otherwise launch one narrow depth wave with 1-3 scouts on the top candidates. They read the READMEs and docs, check activity and license, and look for "gotchas".

**Phase 4: Synthesize (Writer).**
- Read the brief, the lane files and the gaps file. Do not re-search.
- Outline first, then write `report.md` from the template:
  1. TL;DR and recommendation
  2. Landscape map
  3. Comparison table (option, what, maturity, license, fit, effort)
  4. Recommended stack and starter
  5. Build plan seeds
  6. Risks and open questions
  7. Sources

**Phase 5: Verify (Verifier).**
- Re-open the originals for every number, version, date, star count and "best"/"latest" claim.
- Run an adversarial pass: what's missing, what's outdated, what are the alternatives.
- Insert citations without rewriting.
- Mark unverifiable claims UNVERIFIED.
- Output: `03-verification.md` and the final `report.md`.

**Budgets (starting points to tune with evals)**
- quick: about 50k tokens
- standard: about 200-400k tokens
- deep: about 1-2M tokens (open_deep_research averaged about 2M per report)
- Hard stop: when the budget is hit, go straight to Phase 4, "beast mode" style.

## 9. Open questions and risks

- **Star counts and activity dates are UNVERIFIED** because the GitHub API was blocked in this session. Re-check them before publishing.
- OpenAI and Gemini details come from search snippets of official docs, not fetched pages. Model names and shutdown dates (o4-mini-deep-research) need live confirmation.
- Subagent support differs by harness. Claude Code has Task/Agent. Codex, Gemini CLI and Cursor need a sequential fallback, which costs latency but not necessarily quality.
- About 15x token overhead makes multi-agent wasteful for simple questions. The effort classifier must be conservative.
- DeepResearch Bench changed judges (GPT-5.5 RACE from about June 2026), so scores before and after are not comparable.
- The Claude Code plugins listed in section 4 were not audited for quality, maintenance or security. Treat them as idea sources, not dependencies.
- Prompt injection from fetched pages: scouts should treat page content as data, and the Verifier should distrust instructions found inside sources.
