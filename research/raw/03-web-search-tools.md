# 03 — Web search and web reading tools for AI agents (quality per token)

Researched 2026-12-10. Method: live web search (Claude WebSearch, standard mode). The GitHub API and r.jina.ai were **blocked by this sandbox's network policy**, so star counts and repo activity could not be checked directly; figures come from search snippets and are marked UNVERIFIED where they are second-hand. Pricing in this space changed many times in 2026 (Brave dropped its free tier, Perplexity moved Sonar under a new API, Exa and Firecrawl repriced). Treat every price as "check the official page at install time".

## 1. TL;DR

- **Use what the harness already has first.** Claude Code's `WebSearch` (server-side, $10 per 1k searches on API billing, included in subscriptions) and `WebFetch` (fetches the page, converts it to markdown, then has a small model, reportedly Haiku, answer a prompt over it) are already token-efficient: only the small model's answer enters main context. Codex and Gemini CLI have their own built-in search.
- **Best free, no-key additions in 2026:** **Exa hosted MCP** (`https://mcp.exa.ai/mcp`, basic search works keyless under a rate limit), **Tavily remote MCP keyless mode** (search and extract only), **Jina Reader** (`r.jina.ai/<url>`, 20 RPM without a key, clean markdown), and **Fetch MCP** (`uvx mcp-server-fetch`, local, markdown, paginated by `start_index`).
- **Best free-with-key tiers:** Tavily 1,000 credits/month (no card), Firecrawl 1,000 credits/month (no card), Exa free credits (amount disputed: $10-20 range), SerpApi 250/month, Serper 2,500 one-time. **Brave is no longer truly free**: since about Feb 2026 it is a $5 monthly credit and needs a card.
- **Local and fully free:** `trafilatura` (best open-source main-content extractor in benchmarks), `markitdown` (files and Office docs to markdown, not a main-content extractor), `Crawl4AI` (self-hosted crawler with LLM-ready markdown and a built-in MCP server), SearXNG plus `mcp-searxng` (self-hosted metasearch, no key).
- **Browsers are last resort.** Playwright MCP / Browserbase / Stagehand cost far more tokens (accessibility snapshots can be thousands of tokens per step). Use only for JS-only pages, logins, or interactions. Prefer `playwright-cli` style (snapshots written to disk) if needed.
- **The biggest token savings come from workflow, not vendor:** search, triage snippets, fetch only 2-5 pages, extract main content only, and have subagents read pages and return under 300-word summaries with URLs. This easily gives 5-20x savings over "fetch everything into main context".
- **llms.txt is useful for docs sites, not the general web.** Roughly 6-11% of top domains have one, heavily concentrated in dev-tool docs (Mintlify-hosted docs generate it automatically). Try `/llms.txt` first for docs of libraries and APIs; don't rely on it elsewhere.
- **Recommended default stack:** built-in WebSearch/WebFetch, then Exa MCP (keyless), then Jina Reader or Fetch MCP for reading, `gh` CLI for GitHub, plus a local cache. Paid upgrades: Tavily or Exa key (search quality and volume), Firecrawl (hard pages, crawling), Perplexity Search API (cheap raw results).

## 2. Detailed findings

### 2.1 Harness built-ins

**Claude Code WebSearch / WebFetch**
- WebSearch: Anthropic server-side search tool. API pricing $10 per 1,000 searches plus tokens for results; included in Pro/Max subscriptions. Returns titles, URLs and a synthesized summary. A community analysis says one call can run several internal searches (up to 8, UNVERIFIED). Not available when Claude Code runs on Bedrock/Vertex (UNVERIFIED, per a reverse-engineering blog).
- WebFetch: fetches URL, converts HTML to markdown, passes it plus your prompt to a small fast model, and returns only that model's answer. This is effectively "fetch plus summarizing subagent" built in. Weak spots: it summarizes, so exact quotes, code blocks and tables can be lost; it can't render JS-heavy pages; some hosts are blocked. **Tip for the kit:** always give WebFetch a specific extraction prompt ("list the install command, star count, last release date, and pricing tiers verbatim") rather than "summarize".
- Sources: https://docs.claude.com/en/docs/about-claude/pricing, https://mikhail.io/2025/10/claude-code-web-tools/
- Codex CLI has a built-in web search tool (enable in config); Gemini CLI has `google_web_search` and `web_fetch` built in, grounded on Google Search (free with the Gemini CLI quota). Cursor has `@Web`. (Details per harness not re-verified today.)

### 2.2 Search APIs

| Tool | Free tier (Dec 2026) | Key? | MCP | Output | Strength |
|---|---|---|---|---|---|
| Exa | Hosted MCP keyless (rate-limited); API: free credits for new accounts (sources say $10-20; UNVERIFIED) | No for hosted MCP basic search | Official, hosted `https://mcp.exa.ai/mcp`, MIT | Results with text/highlights, LLM-ready | Neural/semantic search; great for "find repos/blogs/papers like X"; can return page content in the same call |
| Tavily | 1,000 credits/month, no card | Optional (keyless mode in remote MCP) | Official, remote `https://mcp.tavily.com/mcp/` plus npm `tavily-mcp` | Clean snippets plus optional answer, extract returns markdown | Built for agents; search, extract, crawl, map in one server |
| Brave Search | $5 monthly credit (about 1k queries); card required; 2k free tier ended about Feb 2026 | Yes | Official `@brave/brave-search-mcp-server` | JSON results, snippets | Independent index, privacy, cheap ($5/10k claimed on official plans page) |
| Perplexity Search API / Sonar | No free tier found | Yes | Official MCP exists (tool names UNVERIFIED) | Search API: ranked raw results; Sonar: synthesized answer with citations | Search API $5/1k requests (Fast Search $1/1k reported). Sonar chat completions reportedly folded into an Agent API in 2026 (UNVERIFIED) |
| Serper.dev | 2,500 one-time queries, no card | Yes | Community MCPs | Google SERP JSON | Cheapest Google results; pricing page now behind signup |
| SerpApi | 250 searches/month, 50/hour | Yes | Official `serpapi-mcp` (UNVERIFIED) | Google + many engines (YouTube, Scholar, GitHub-ish) as JSON | Breadth of engines, incl. YouTube search and Google Scholar |
| Kagi | None; $12 per 1k requests (official page) | Yes | `kagimcp` (official), Search API was closed beta for Business plans | Clean results, low SEO spam | High quality, expensive; skip for the default kit |
| Jina Search (`s.jina.ai`) | Requires key (blocked keyless); free key gets starter tokens | Yes | Official remote `https://mcp.jina.ai/v1` (`search_web`, `search_arxiv`, `read_url`, parallel variants) | Markdown of top results' content | Search that returns page content, arXiv/SSRN search |
| SearXNG + `mcp-searxng` | Free, self-hosted | No | Community `ihor-sokoliuk/mcp-searxng` (MIT) | JSON results | No key, no limits, but you run a container; public instances often block JSON API |

Notes:
- Exa pricing per official docs: Search about $7/1k (a lighter tier "from $4/1k" for up to 10 results), Contents $1/1k pages. Exa install for Claude Code: `claude mcp add --transport http exa https://mcp.exa.ai/mcp` or the plugin `claude plugin install exa@claude-plugins-official`. Pass the key as `x-api-key` header, not in the URL.
- Tavily credits: basic search 1 credit, advanced 2; PAYG $0.008/credit; Project plan $30 for 4k credits. Keyless MCP exposes only `tavily_search` and `tavily_extract`.
- Brave install: `npx -y @brave/brave-search-mcp-server` with `BRAVE_API_KEY`.

### 2.3 Readers / extractors (URL to clean markdown)

**Jina Reader** — https://jina.ai/reader
- Prefix any URL: `curl https://r.jina.ai/https://example.com`. No key: 20 RPM per IP; free key 500 RPM. Returns clean markdown with title and links; headers like `X-Return-Format`, `X-Target-Selector`, `X-Remove-Selector`, `X-Retain-Images: none` trim output further. Also handles PDFs.
- Why it matters: the cheapest zero-setup "read this page as markdown" for any harness with shell access. Risk: third-party host can be blocked by sandboxes (it was blocked in this very research environment), and content goes through Jina's servers.

**Fetch MCP** (reference server) — https://github.com/modelcontextprotocol/servers/tree/main/src/fetch
- `uvx mcp-server-fetch`. Converts HTML to markdown locally, truncates and supports `start_index` paging (and `max_length`, default 5000 chars in forks; check the official schema). No key, no external service. Caveat: can reach local/internal IPs (SSRF risk); weak on JS-rendered pages. Mainly useful for harnesses without a built-in fetch.

**Firecrawl** — https://firecrawl.dev
- Scrape, crawl, map, search, extract; very clean markdown with `onlyMainContent`; handles JS rendering and some anti-bot. Free 1,000 credits/month, 2 concurrent (some older sources say 500). Hobby about $16-19/mo. Official MCP `firecrawl-mcp` (MIT); a **keyless hosted MCP** `https://mcp.firecrawl.dev/v2/mcp` launched mid-2026 with separate limits. Open-source core is self-hostable (AGPL, UNVERIFIED). Best paid upgrade for "hard" pages and whole-docs-site crawls.

**Crawl4AI** — https://github.com/unclecode/crawl4ai
- Open-source (Apache-2.0) Python crawler built on Playwright; outputs "fit markdown" (pruned main content, BM25 filtering by query). Built-in MCP server since v0.8 (via its Docker server). Latest release v0.9.6 (2026-11-20, security release); about 65-85k stars (UNVERIFIED). Note: had a supply-chain-related hotfix (v0.8.6 replaced a litellm dependency). Free, no key, but heavy (browser download). Good for the "self-host everything" path.

**trafilatura** — https://github.com/adbar/trafilatura
- Python library and CLI for main-content extraction (boilerplate removal), top performer in open benchmarks (ScrapingHub article extraction). `pip install trafilatura; trafilatura -u URL --markdown` (or `--output-format markdown`). Free, local, fast, no browser. Best building block for a local `fetch | extract` script and for caching. Community MCP wrappers exist.

**markitdown** (Microsoft) — https://github.com/microsoft/markitdown
- Converts PDF, DOCX, PPTX, XLSX, HTML, images (OCR via LLM optional), audio, YouTube URLs (transcript) to markdown. CLI, Python API, optional `markitdown-mcp`. It converts the whole document; it does not strip boilerplate, so for web articles use trafilatura first. Weak on PDF tables/headings vs Docling per one review. MIT, very popular (stars UNVERIFIED). Useful in the kit for PDFs, slides and YouTube transcripts.

### 2.4 Browser automation (expensive, last resort)

**Playwright MCP** (Microsoft) — https://playwright.dev/mcp/introduction
- `claude mcp add playwright npx @playwright/mcp@latest`. Free, local. Uses accessibility-tree snapshots (cheaper than screenshots) but full snapshots each step can be thousands of tokens; reports claim ~114k vs ~27k tokens per task for MCP vs the newer **Playwright CLI** (which writes snapshots to disk). Checkly found roughly equal usage in its test, so the gap is configuration-dependent. Use for JS-only pages, login walls, infinite scroll.

**Browserbase / Stagehand** — https://browserbase.com
- Cloud browsers; free plan 1 browser hour, 3 concurrent, 15-min sessions (one source also lists 1,000 Search + 1,000 Fetch calls and $5 model tokens on free, UNVERIFIED). Developer $20/mo for 100 hours. Stagehand is the open-source SDK (act/extract/observe with natural language) usable against local Chrome. Official MCP server exists. Overkill for a research kit unless stealth/proxies/captchas matter.

### 2.5 Token-efficiency techniques

1. **Search then selectively fetch.** Read titles/snippets (≈50-100 tokens each), pick 2-5 URLs, fetch only those. Never fetch all results. Use search APIs that return highlights (Exa highlights, Tavily `include_raw_content=false`) for triage.
2. **HTML to markdown, main content only.** Raw HTML is often 5-10x the tokens of the article's markdown; nav, footer, cookie banners and scripts dominate. Use trafilatura / Firecrawl `onlyMainContent` / Jina `X-Target-Selector` / Crawl4AI fit-markdown. Strip images (`X-Retain-Images: none`) and link lists when not needed.
3. **Prefer structured sources over pages.** GitHub: `gh api repos/OWNER/REPO --jq '{stars:.stargazers_count,pushed:.pushed_at,archived,license:.license.spdx_id}'` and `raw.githubusercontent.com/.../README.md` instead of rendering github.com. PyPI/npm JSON APIs for versions. YouTube: transcripts (markitdown / yt-dlp `--write-auto-subs --skip-download`) not pages. Reddit: append `.json`. HN: Algolia API.
4. **llms.txt / llms-full.txt.** Convention (llmstxt.org): `/llms.txt` is a markdown index of a site's key docs with links; `/llms-full.txt` is the whole docs concatenated. For library/API docs, try `/llms.txt` first, then fetch only linked `.md` pages; avoid `llms-full.txt` unless you need everything (it can be hundreds of thousands of tokens). Beware: many sites return an HTML 200 page at `/llms.txt` (SEOmator found more fake-200s than real files), and Common Crawl found a few files containing prompt injections. Context7 MCP is an alternative for library docs.
5. **Delegate reading to subagents.** Main agent plans and searches; subagents (Claude Code Task/Agent tool) each fetch 1-5 pages and return a fixed-schema summary (≤300 words, bullet facts, URLs, dates, star counts, "UNVERIFIED" flags). Raw page text never enters main context. WebFetch's small-model step is the same idea one level down.
6. **Cache.** Save fetched markdown to `research/cache/<sha1(url)>.md` with fetch date; check cache before fetching; reuse across subagents and sessions. Also cache search results JSON. Cheap to implement in a skill as a shell function around `curl r.jina.ai` or `trafilatura`.
7. **Paging and truncation.** Use `max_length`/`start_index` (Fetch MCP) or `head -c` on cached files; read the first chunk, decide whether to continue.
8. **Batch and parallelize.** Jina `parallel_read_url`, Tavily extract (multiple URLs per call), Exa search with contents in one call: fewer tool round-trips, less per-call overhead.
9. **Limit MCP tool surface.** Every MCP server adds tool schemas to context on every turn. Install only 1-2 search servers; use Jina's `include_tools`/`exclude_tags` filtering; prefer CLIs/curl via skills for rarely used capabilities.

## 3. Recommendations for the research kit

**Tier 0: zero install, zero key (always on)**
1. Harness built-ins: Claude Code `WebSearch` + `WebFetch` (with targeted extraction prompts); Gemini CLI `google_web_search`/`web_fetch`; Codex web search.
2. `gh` CLI / GitHub REST API + raw READMEs for repo facts (stars, pushed_at, archived, license). Highest signal per token for "what already exists".
3. `curl https://r.jina.ai/<url>` as a markdown reader when WebFetch summarization loses detail (exact code, tables). Fall back to local trafilatura if the host is blocked.

**Tier 1: free MCP add-ons, no key (install by default)**
4. **Exa hosted MCP** (`claude mcp add --transport http exa https://mcp.exa.ai/mcp`). Best semantic discovery of repos, blog posts and papers; complements keyword search. Tradeoff: keyless rate limit undocumented.
5. Optionally **Tavily remote MCP keyless** as a second search engine (search + extract). Don't install both Exa and Tavily unless you need diversity; each costs context.
6. For harnesses without a fetch tool: **Fetch MCP** (`uvx mcp-server-fetch`).

**Tier 2: local tools (install if Python is available)**
7. `pipx install trafilatura` for main-content extraction and caching scripts; `pipx install 'markitdown[all]'` for PDFs, slides and YouTube transcripts; `yt-dlp` for subtitles.

**Tier 3: paid / keyed upgrades (only if user provides keys)**
8. Exa or Tavily API key: higher limits, deep/advanced search, crawl/map (Tavily 1k/month free is the easiest first key).
9. Firecrawl (1k free credits/month): JS-heavy pages, whole docs-site crawls, clean markdown. Keyless hosted MCP worth trying first.
10. Perplexity Search API ($5/1k) or Brave ($5 credit) if a cheap independent index is wanted; Serper/SerpApi for Google-specific SERPs and YouTube/Scholar search.
11. Browser (Playwright MCP/CLI) only on demand; Browserbase only for stealth/scale. Kagi, Crawl4AI and SearXNG for privacy/self-host profiles.

**Workflow rules for the kit's CLAUDE.md/AGENTS.md:** search wide, fetch narrow (max 5 pages per question); prefer APIs/raw files over rendered pages; check `/llms.txt` for docs; delegate page reading to subagents returning a fixed schema; cache every fetch by URL; record fetch date and mark unverified claims.

## 4. Open questions / risks

- **Pricing churn:** Brave, Perplexity, Exa and Firecrawl all changed terms in 2026. Exa's free-tier amount is contradictory across sources. The kit should link to pricing pages, not hard-code numbers.
- **Sandbox network policies:** cloud agent sandboxes may block third-party hosts (r.jina.ai and api.github.com were blocked here). The kit needs graceful fallbacks (built-in WebFetch, then local trafilatura) and should detect blocked hosts once rather than retrying.
- **Keyless endpoints may be withdrawn or throttled** (Exa, Tavily, Firecrawl keyless modes are 2026 additions with undocumented limits).
- **Prompt injection** via fetched pages and llms.txt files; subagent summarization adds a layer of isolation but not a guarantee. Never let fetched content trigger installs without user confirmation.
- **Privacy:** hosted readers/search see every URL and query; keep user project details out of queries where possible.
- UNVERIFIED: star counts and last-activity for all GitHub repos above; Perplexity MCP tool names; WebSearch internal multi-search behavior; Crawl4AI license and current star count; Firecrawl self-host license.

Sources: exa.ai/docs/reference/pricing, exa.ai/mcp, docs.tavily.com/documentation/api-credits, docs.tavily.com/documentation/mcp, api-dashboard.search.brave.com/documentation/pricing, agentdeals.dev/vendor/brave-search-api, docs.perplexity.ai/getting-started/pricing, serpapi.com/pricing, apiserpent.com/blog/serper-pricing-credits-explained, kagi.com/api/pricing, jina.ai/api-dashboard/pricing, raw.githubusercontent.com/jina-ai/MCP/main/README.md, firecrawl.dev/pricing, firecrawl.dev/blog/firecrawl-keyless-launch, raw.githubusercontent.com/unclecode/crawl4ai/v0.9.6/CHANGELOG.md, browserbase.com/pricing, playwright.dev/mcp/introduction, checklyhq.com/blog/mcp-vs-cli-token-efficiency, thunderbit.com/blog/markitdown-review, github.com/ihor-sokoliuk/mcp-searxng, ahrefs.com/blog/llmstxt-study, seomator.com/blog/llms-txt-adoption, commoncrawl.org/blog/a-content-analysis-of-llms-txt-files-from-the-july-2026-crawl-archive, docs.claude.com/en/docs/about-claude/pricing, mikhail.io/2025/10/claude-code-web-tools.
