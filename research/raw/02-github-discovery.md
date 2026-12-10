# 02 — Finding and evaluating GitHub repos efficiently with an agent

Researched 2026-12-10. Live tests ran from a sandbox where only `api.github.com` (REST search endpoints) and `raw.githubusercontent.com` were reachable. gitingest, uithub, DeepWiki, Context7, grep.app, OSS Insight, libraries.io, star-history and Sourcegraph were all **blocked by the sandbox proxy**, so their behavior below comes from docs and web search: treat it as UNVERIFIED-live. Star counts come from the GitHub search API on 2026-12-10.

## 1. TL;DR

- **The GitHub REST search API is the backbone, and its search hits already carry every first-pass quality signal.** Each item in `/search/repositories` includes stars, forks, open_issues, created_at, pushed_at, license, archived and topics. One call returning `per_page=30` ranks 30 candidates for about 1-2k tokens once it is filtered with `jq`. Never fetch per-repo pages to triage.
- **Batch metadata trick (tested):** `q=repo:a/b+repo:c/d+...` returns full metadata for up to about 15-20 named repos in one search call. Use it to check repos taken from awesome-lists or web search.
- **Query hygiene matters (tested):** `OR` between multi-word phrases parses badly. `hackathon starter OR hackathon boilerplate` dropped the obvious #1 result, sahat/hackathon-starter (35k stars). `in:readme` floods results with awesome-lists. Run 3-5 narrow queries (`in:name,description`, `topic:`, `stars:>N`, `pushed:>DATE`) and merge them locally.
- **Activity signals without GraphQL (tested):** `/search/commits?q=repo:X+committer-date:>D` and `/search/issues?q=repo:X+is:pr+is:merged+merged:>D` return a cheap `total_count`. For example, hackathon-starter had 107 commits and 73 merged PRs in the last 90 days and 1 open issue, so it is very healthy.
- **Token-efficient understanding ladder, cheapest first:** search JSON, then the first 2-4 KB of the README (HTTP Range request), then the git tree endpoint (paths only), then DeepWiki `ask_question` or Context7 `query-docs`, then repomix `--compress` on a subset, then a full pack (gitingest or repomix). Full READMEs are expensive: hackathon-starter's is 85 KB, about 21k tokens.
- **Best MCP picks for the kit:** the official `github/github-mcp-server` (35.1k stars, MIT, remote at `https://api.githubcopilot.com/mcp/`; set read-only and limit toolsets), DeepWiki MCP (free, no auth, `https://mcp.deepwiki.com/mcp`), Context7 (66.2k stars, `https://mcp.context7.com/mcp`) and grep.app MCP (`https://mcp.grep.app`, cross-repo code grep). GitMCP (`gitmcp.io/{owner}/{repo}`) is a no-auth fallback.
- **Fake stars are real.** The StarScout study (CMU, ICSE'26) found about 6M suspected fake stars across 18.6k repos, peaking at roughly 16% of repos with 50 or more stars in July 2024. Never rank on stars alone. Cross-check stars against forks, watchers, contributors and real issue activity.
- **OSS Insight is shutting down.** Its docs say the API stops on 2026-12-04 and the site becomes a read-only archive. Do not build the kit on it. Use GitHub search (`created:>` plus `sort=stars`) as a trending proxy.
- **The GitHub GraphQL API was rejected in this cloud sandbox.** Per-repo REST endpoints (`/repos/{o}/{r}`, `/git/trees`) were also blocked here, though search worked. The kit must degrade gracefully: search API first, then raw.githubusercontent, then MCP servers.

## 2. Detailed findings

### 2a. Discovery

**GitHub REST search API** (`https://api.github.com/search/{repositories,code,commits,issues,topics}`)
- **Rate limits:** unauthenticated search is 10 req/min. Authenticated search is 30/min, and code search is 10/min. Code search **requires auth**. The `/rate_limit` endpoint is free and does not count against the limit.
- **Useful qualifiers:** `stars:>200`, `stars:100..5000`, `pushed:>2026-06-01`, `created:>2026-09-01` (new and rising), `topic:hackathon`, `language:TypeScript`, `in:name,description,readme`, `license:mit`, `archived:false`, `is:template` (template repos), `fork:false`, `good-first-issues:>3`, `followers:>`, `user:` and `org:`.
- **Sort options:** `sort=stars|forks|updated`. A max of 1000 results is reachable per query.
- **Live test 1:** `q=hackathon starter stars:>100 pushed:>2025-06-01&sort=stars` returned 5 hits:
  - sahat/hackathon-starter: 35,255 stars, pushed today, MIT
  - ai-builders-foundation/ai-builders-curriculum: 1,426 stars ("hackathon starter kits for learning to build")
  - google-gemini/nano-banana-hackathon-kit: 1,036 stars, last push 2025-09, so stale
  - tudorconstantin/knests: 354 stars
  - udaysharmadev/Hackathon-Starter-Pack-Complete-Guide-Roadmap: 133 stars
- **Live test 2:** `topic:starter-kit topic:ai pushed:>2026-06-01` returned 93 hits, led by n8n-io/self-hosted-ai-starter-kit (15.4k stars).
- **Live test 3:** `topic:hackathon stars:>200` returned 49 hits, but they included unrelated "Wifi-Hacking" repos that had mis-tagged their topics. Topic searches need a description sanity filter.
- **Live test 4:** code search `filename:SKILL.md hackathon` returned 10,736 hits, including convex/convex-hackathon-skill and Kaggle/kaggle-skills. This is a great way to find existing agent skills and kits by file convention: `filename:SKILL.md`, `filename:AGENTS.md`, `filename:CLAUDE.md`, `path:.claude/commands`, `filename:.mcp.json`.
- **Recommended jq filter** (about 40 tokens per repo):
  ```bash
  curl -s "https://api.github.com/search/repositories?q=$Q&sort=stars&per_page=30" | jq -r '.items[] | [.full_name,.stargazers_count,.forks_count,.open_issues_count,.created_at[:10],.pushed_at[:10],(.license.spdx_id//"none"),.archived,(.description//""|.[:90])] | @tsv'
  ```

**gh CLI** (`gh search repos`, `gh search code`, `gh api`)
- It wraps the same API with auth and supports `--json` and `--jq`:
  ```bash
  gh search repos "hackathon starter" --stars=">100" --updated=">2026-01-01" --sort stars --limit 30 --json fullName,stargazersCount,pushedAt,license,isArchived,description
  ```
- `gh api repos/O/R/git/trees/HEAD?recursive=1 --jq '.tree[].path'` fetches the file tree.
- `gh repo view O/R --json ...` also works.
- In this sandbox, `GH_TOKEN` was invalid, so I fell back to curl. The kit should check `gh auth status` and fall back the same way.

**GitHub Topics and Trending**
- Topic pages (github.com/topics/X) are good for seeding qualifiers but carry noise.
- `github.com/trending` has no official API. It returned 403 here. Unofficial scrapers exist (vitalets/github-trending-repos, 3.1k stars, which tracks trending via issues), and EvanLi/Github-Ranking (13.3k stars) publishes daily rankings as markdown.
- Proxy for trending: `created:>{30 days ago} stars:>100 sort=stars`.

**Awesome-lists**
- sindresorhus/awesome has 550k stars. Domain lists include punkpeye/awesome-mcp-servers (99k), hesreallyhim/awesome-claude-code (59.8k) and Olanetsoft/awesome-hackathon-projects (1.9k, last push 2025-05, so stale).
- Strategy: find the list with `q=awesome+{topic}+in:name sort=stars`, then pull only its README via raw.githubusercontent. Extract `github.com/owner/repo` links with a regex. Batch-check them with the `repo:` OR-search trick to get live stars and pushed_at, which drops dead entries cheaply.
- Caveat: newer "awesome" repos with huge star counts (e.g. "3,000+ skills" lists at 50k stars) deserve fake-star scrutiny.

**OSS Insight** (pingcap/ossinsight, 2.5k stars)
- It had a free API (`api.ossinsight.io/v1/trends/repos?period=past_week&language=...`, 600 req/hr per IP) plus a community MCP.
- **Its docs state shutdown on 2026-12-04**, with the API stopping and a downloadable dataset. Its live status is UNVERIFIED (the host was blocked here). Exclude it from the kit.

**star-history** (star-history/star-history, 9.8k stars, MIT)
- It charts stars over time, which is useful for spotting fake-star spikes (a vertical jump) and for measuring velocity.
- It has an API and an embed image (`api.star-history.com/svg?repos=a/b`). These are images, so they are expensive and unreadable for agents.
- For an agent, compute velocity as `stars / months_since_created`, or sample the stargazers API with the `Accept: application/vnd.github.star+json` header to get `starred_at` timestamps. Pages near the end of the list show recent starring rate.

**libraries.io**
- It covers package-level dependents and SourceRank across 30+ registries and needs a free API key.
- Package registry counts are a stronger "real usage" signal than stars: npm weekly downloads (`api.npmjs.org/downloads/point/last-week/PKG`) and PyPI stats.
- Blocked here, so UNVERIFIED.

**Sourcegraph and grep.app**
- Sourcegraph's public code search (sourcegraph.com/search) still works. Its open-source snapshot repo is archived (2024-09).
- grep.app is owned by Vercel and has an official MCP at `https://mcp.grep.app` with a single `searchGitHub` tool over 500k-1M public repos. It does regex search across repos and is the best way to answer "who already implemented X pattern".
  ```bash
  claude mcp add --transport http grep https://mcp.grep.app
  ```

**GitHub MCP servers**
- **github/github-mcp-server** (35.1k stars, MIT, active today) is the official server.
  - Remote endpoint: `https://api.githubcopilot.com/mcp/`, GA since 2025-09.
  - Toolsets are selectable via URL path (`/mcp/x/repos`) or the `X-MCP-Toolsets` header, and there is a read-only mode. Default toolsets are repos, issues and pull_requests.
  - Its tool schemas are large, so restrict toolsets to save context.
  - Install:
    ```bash
    claude mcp add --transport http --scope user github https://api.githubcopilot.com/mcp/ -H "Authorization: Bearer $GITHUB_PAT"
    ```
    The exact flag spelling is UNVERIFIED against Anthropic docs. Use `/mcp/readonly` or the header for read-only.
- **idosal/git-mcp** (GitMCP, 8.5k stars, last push 2026-05) is a free remote server.
  - `https://gitmcp.io/{owner}/{repo}` gives one repo as a docs MCP: `fetch_<repo>_documentation` (prefers llms.txt, then README) and `search_<repo>_code`.
  - `https://gitmcp.io/docs` is a generic endpoint.
  - It needs no auth.
- **modelcontextprotocol/servers** (92.7k stars) is the reference servers repo. The old reference GitHub server was superseded by the official one.

### 2b. Quality and maturity scoring rubric

All inputs come from one search hit, plus up to 3 cheap `total_count` calls for finalists.

| Signal | Source | Score (0-3) |
|---|---|---|
| Recency: `pushed_at` | search item | 3: <30d, 2: <90d, 1: <365d, 0: older |
| Archived / disabled | search item | archived=true means disqualify (or tag "reference only") |
| Star velocity: stars / months since created | search item | relative to the cohort: top quartile 3, down to 0 |
| Adoption realism: forks/stars ratio | search item | 0.05-0.4 is normal (2). Below 0.02 with more than 1k stars is suspicious (0, flag it) |
| License | `license.spdx_id` | MIT/Apache/BSD 3, MPL/LGPL 2, GPL/AGPL 1 (copyleft caveat), none/NOASSERTION 0 (cannot legally reuse) |
| Commit activity, 90d | `/search/commits?q=repo:R+committer-date:>D` total_count | >30: 3, 10-30: 2, 1-9: 1, 0: 0 |
| PR throughput, 90d | `/search/issues?q=repo:R+is:pr+is:merged+merged:>D` | same buckets |
| Issue hygiene | `open_issues_count` (includes PRs) vs. stars, or `is:issue is:open` count | low open count relative to stars plus recent closes is good |
| Releases | `/repos/R/releases?per_page=1` (published_at) | tagged in the last 6 months: 3 |
| Bus factor | `/repos/R/contributors?per_page=1&anon=1` (read the `Link` header last page = count) | >10: 3, 3-10: 2, 2: 1, 1: 0 |
| Fit to need | the LLM reads the description plus the README head | 0-3, weighted x2 |

Composite score: `fit*2 + recency + velocity + license + activity + bus factor`. Hard-drop any repo that is archived, has no license (when code reuse is intended), or has had no push in 18 months, unless it is "canonical reference" material.

**Fake-repo and fake-star heuristics** (based on StarScout)
- Stars spike vertically in days on star-history.
- Forks/stars and watchers/stars ratios are tiny.
- Near-zero issues and PRs despite thousands of stars.
- Sample `/stargazers?per_page=100` from a mid page: many accounts created the same week, with 0 repos and 0 followers (lockstep and low-activity signatures).
- The README is mostly links or ads, or the repo's releases ship binaries or zip files (a common malware vector).
- The repo is very young (<60 days) with more than 5k stars and no recognizable org.
- StarScout found fake-starred repos often get deleted. Check whether the repo still resolves before recommending it.

**Abandonment heuristics**
- `pushed_at` older than 12 months.
- Last release more than 12 months old.
- Open issues growing with no maintainer replies (sample `/issues?state=open&sort=updated&per_page=5` and check whether `author_association` of the latest comments is OWNER or MEMBER).
- A README "no longer maintained" notice, or archived=true.
- Example: google-gemini/nano-banana-hackathon-kit (1k stars, last push 2025-09) is a one-off event kit. It is fine as reference material but not as a living dependency.

**Optional heavier tool:** ossf/scorecard (5.9k stars) produces security health checks (maintained, branch protection, signed releases). Use it via `scorecard --repo=github.com/O/R` or the public API at `api.securityscorecards.dev/projects/github.com/O/R` (UNVERIFIED-live). Run it only on the final 1-3 picks.

### 2c. Token-efficient repo understanding: comparison

| Tool | Access | What you get | Token cost | Best for | Maturity |
|---|---|---|---|---|---|
| Search API JSON + jq | curl/gh | metadata only | about 40 tok/repo | triage of 30-100 repos | GitHub core |
| README head via Range | `curl -r 0-4000 raw.githubusercontent.com/O/R/HEAD/README.md` | pitch, features, install | about 1k | first-pass fit | tested here |
| Git tree endpoint | `GET /repos/O/R/git/trees/HEAD?recursive=1` + jq paths | file layout, stack detection (package.json, Dockerfile, .claude/) | 0.5-5k (filter out tests and assets) | architecture guess, finding key files | GitHub core. `truncated:true` on huge repos |
| DeepWiki | `deepwiki.com/O/R` page, or MCP `https://mcp.deepwiki.com/mcp` with tools `read_wiki_structure`, `read_wiki_contents`, `ask_question` (repoName may be a list of up to 10) | pre-generated wiki plus Q&A over the repo | `ask_question` answers are about 0.5-2k. Full wiki contents can be 10-50k | "How does X work in repo R?" without reading code | Cognition/Devin. Free, no auth, public repos only. Many READMEs now carry the badge (hackathon-starter does) |
| deepwiki-open (AsyncFuncAI, 18.6k stars) | self-host | own DeepWiki on private repos | LLM cost on your side | private repos | active |
| Context7 (upstash/context7, 66.2k stars, MIT) | MCP `https://mcp.context7.com/mcp`, tools `resolve-library-id` then `query-docs` (formerly `get-library-docs`). Optional `CONTEXT7_API_KEY` header | curated, version-specific library docs and snippets | a few k per query (token-capped) | using a library you have chosen, not discovering repos | very active |
| GitMCP (idosal, 8.5k stars) | `gitmcp.io/O/R` | llms.txt/README plus code search as MCP | low to medium | ad-hoc docs for any repo, no auth | last push 2026-05 |
| repomix (yamadashy, 29.8k stars, MIT) | `npx repomix@latest --remote O/R --compress --include "src/**,README.md"`. `--token-count-tree 100` for a sized tree. Also has an MCP mode | one packed file (XML/MD). `--compress` uses tree-sitter to keep signatures only | full: whole repo. Compress cuts it roughly 50-70% (UNVERIFIED figure) | deep-dive on 1-2 finalists | very active. Remote configs are ignored unless `--remote-trust-config` |
| gitingest (coderamp-labs, 16.3k stars, MIT) | swap `github.com` for `gitingest.com` in a URL, or `pip install gitingest`, then `gitingest URL -i "*.py" -e "tests/*" -s 50000` | summary, tree and contents digest with a token estimate | whole repo unless filtered | quick full dump, Python API | active |
| uithub (janwilmake/uithub, 22 stars on the repo, but a popular hosted service) | swap `github.com` for `uithub.com`. Supports `?accept=text/plain&maxTokens=...` and ext filters (UNVERIFIED) | tree plus files as text | controllable via maxTokens | quick bounded dumps by URL | single maintainer. Treat as best-effort |
| code2prompt (mufeedvh, 7.8k stars, MIT) | Rust CLI. `code2prompt path --include "*.ts" --tokens --template t.hbs` | local packing with Handlebars templates and token counts | as filtered | local clones, templated prompts | active |
| files-to-prompt (simonw, 2.8k stars) | `pip install files-to-prompt` | simple concat | as filtered | minimal local option | last push 2025-02 |

**Verdict:** for this kit, a full repo pack is almost never the right first move.
- Use metadata, then the README head, then the tree to decide.
- Use DeepWiki `ask_question` for "how does it do X" across up to 10 repos at once.
- Use Context7 once a library is chosen.
- Reserve repomix `--compress --include` for the 1-2 finalists the user will build on.

## 3. Recommended recipe: from "I want to build X" to a ranked shortlist

Budget target: about 15-25k tokens total for a 5-repo shortlist.

1. **Expand the intent (0 API calls, ~300 tokens).** Have the LLM produce 4-6 search phrasings (synonyms: starter, boilerplate, template, kit, example), 2-4 likely topics, the target language(s), and the date floor (`pushed:>` 12 months ago).
2. **Fan-out search (4-6 calls, about 4k tokens).** Run each phrasing as a separate narrow query:
   ```
   {phrase} in:name,description stars:>50 pushed:>{D} archived:false
   topic:{t1} topic:{t2} pushed:>{D}
   {phrase} is:template stars:>20
   created:>{90d ago} {phrase} sort=stars   ← "rising"
   ```
   Output TSV via the jq filter, `per_page=30`. Do not use multi-phrase `OR` or `in:readme`.
3. **Mine curated sources (2-3 calls).** Find 1-2 relevant awesome-lists by searching `awesome {topic} in:name`. Fetch only their README raw and regex out repo links. In parallel, run code search for convention files (`filename:SKILL.md {X}`, `filename:AGENTS.md {X}`) when the target is agent tooling. If a web-search agent produced repo names, add them too.
4. **Batch-enrich and dedupe (1-3 calls).** Chunk all candidates into `repo:a/b+repo:c/d...` search queries (about 15 per call) to get uniform metadata. Merge and dedupe on full_name.
5. **Mechanical score (0 calls).** Apply the rubric's metadata-only parts (recency, archived, velocity, forks ratio, license). Drop junk and keep the top 10-12.
6. **Fit check (10-12 calls, about 10k tokens).** For each survivor, fetch the README's first 3-4 KB with a Range request and have the LLM score fit 0-3 in one batched prompt. Drop to the top 5-6.
7. **Health check on finalists (3 calls each, minimal tokens).** Get the 90-day commit count, 90-day merged PR count and latest release. Sample stargazers if fake-star flags fired.
8. **Structure peek (1 call each).** Fetch the tree endpoint, filtered with jq to top-level paths plus manifests. This identifies the stack, tests, Docker, CI and agent files.
9. **Targeted questions (optional, 1 MCP call).** Ask DeepWiki once across all finalists, e.g. "How is auth implemented and what would it take to add X?" with `repoName: [up to 10]`.
10. **Emit the shortlist table:** rank, repo, one-line what, stars, velocity, last push, license, 90d commits/PRs, fit, red flags, and "use as: dependency / fork base / reference". Cache the raw TSV so re-runs and deeper dives cost no tokens.

Expected calls: about 25-40 search API calls. That fits the authenticated 30/min search budget if you pace with a 2s sleep. When unauthenticated (10/min), pace at 6s or use `gh`.

## 4. Recommendations for the research kit, ranked

1. **Ship a small `gh-scout` script (bash + jq) as the core, not an MCP.** It should implement steps 2-8 above: search fan-out, batch `repo:` enrichment, scoring, README-head and tree fetches, with a TSV cache. It works with `gh` (preferred) or curl plus `GITHUB_TOKEN`, so it is deterministic, cheap and harness-agnostic (Claude Code, Codex, Gemini CLI, Cursor all run shell).
2. **Install the DeepWiki MCP** (free, no auth) for comprehension questions across repos. This is the highest value-per-token tool for "how does this repo work".
3. **Install the Context7 MCP** for library docs once a stack is chosen. An API key is optional, but recommended for rate limits.
4. **Install the grep.app MCP** for cross-repo "has anyone implemented X" code search. It needs no auth.
5. **Make the GitHub official MCP optional and read-only**, with restricted toolsets (repos, issues). Use it only if `gh` is unavailable or the user wants issue and PR deep-dives. Tradeoff: needs a PAT or OAuth and has a large tool-schema context cost.
6. **Include repomix via `npx`** (no install) for finalist deep-dives with `--compress --include`. Use gitingest or uithub URL swaps as zero-install fallbacks in web-fetch-only harnesses.
7. **Skip** OSS Insight (shut down), star-history images (not agent-readable), and libraries.io (needs a key, low marginal value). Put npm and PyPI download counts in as an optional usage signal instead.

## 5. Open questions and risks

- **Sandbox network policies vary.** Here, GraphQL and per-repo REST endpoints were refused while search worked, and every third-party ingestion host was blocked. The kit must probe its capabilities first (`/rate_limit`, one raw fetch, MCP ping) and choose a path. Document the hosts to allowlist: api.github.com, raw.githubusercontent.com, mcp.deepwiki.com, mcp.context7.com, mcp.grep.app, gitmcp.io, uithub.com, gitingest.com, registry.npmjs.org.
- **Unverified live:** DeepWiki, Context7, grep.app, GitMCP and uithub response sizes and parameters (`uithub maxTokens` especially). The exact `claude mcp add` flags for the GitHub remote server with a PAT header are also unverified.
- **Search API ranking quirks:** the 1000-result cap, `OR` precedence, topic mis-tagging and `in:readme` noise. Mitigate with many narrow queries plus LLM fit-scoring.
- **Star inflation is accelerating** (the StarScout trend). The forks/stars ratio and contributor-count checks catch most of it. A stargazer sample costs extra calls, so run it only when flags fire.
- **DeepWiki/Context7 hallucination risk:** their answers are AI-generated summaries. Verify critical claims against the tree or source with 1 raw fetch.
- **Licensing:** "no license" repos are common among hackathon kits. The kit should label them reference-only, not fork bases.

Sources: GitHub REST search docs, plus live calls to api.github.com on 2026-12-10; [DeepWiki MCP docs](https://docs.devin.ai/work-with-devin/deepwiki-mcp); [Cognition DeepWiki MCP post](https://cognition.ai/blog/deepwiki-mcp-server); [GitHub MCP server setup](https://docs.github.com/en/copilot/how-tos/provide-context/use-mcp-in-your-ide/set-up-the-github-mcp-server); [Remote GitHub MCP GA](https://github.blog/changelog/2025-09-04-remote-github-mcp-server-is-now-generally-available/); [GitHub MCP Jan 2026 changelog](https://github.blog/changelog/2026-01-28-github-mcp-server-new-projects-tools-oauth-scope-filtering-and-new-features/); [StarScout paper](https://arxiv.org/abs/2412.13459); [CMU fake stars news](https://www.cs.cmu.edu/news/2025/fake-github-stars); [Context7 repo](https://github.com/upstash/context7); [Vercel grep MCP](https://vercel.com/blog/grep-a-million-github-repositories-via-mcp); [GitMCP](https://github.com/idosal/git-mcp); [repomix](https://github.com/yamadashy/repomix); [gitingest](https://github.com/coderamp-labs/gitingest); [uithub](https://github.com/janwilmake/uithub); [code2prompt](https://github.com/mufeedvh/code2prompt); [OSS Insight API docs](https://ossinsight.io/docs/api/).
