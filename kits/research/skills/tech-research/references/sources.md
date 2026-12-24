# Source recipes (live-tested 2026-12-24)

Run `scripts/probe.sh` first. Each channel below lists: command, cost, fallback. All scripts truncate output.
GH = `../github-scout/scripts/gh-scout.sh`, W = `scripts/web.sh`.

## Discovery order (cheapest signal first)
1. Built-in WebSearch x2 and `W exa-search` x1: names and lists (~6k tokens). Good for names, bad for numbers.
2. `GH search` with 3-5 NARROW queries (1-3 words + qualifiers), merged locally (~100 tokens per repo).
3. `GH code 'filename:SKILL.md <topic>'` (also `AGENTS.md`, `plugin.json`, `.mcp.json`): finds agent setups.
4. `GH score owner/a owner/b ...`: verify stars/pushed/archived/license in one call per 5 repos (~1k).
5. `GH headings` / `GH readme REPO 6000` / `GH tree REPO 'SKILL.md|AGENTS.md|package.json'` for top 5.
6. `W wiki-ask REPO "question"` for top 3 ("how does X work", "what does it depend on") (~450 tokens each).
7. `W hn "topic" 730 20` then `W hn-top-comments ID 5` for the 1-2 best threads (~300 tokens each).
8. `W yt-search "topic" 5`, then `W exa-fetch https://youtu.be/ID 1500` (description + chapters), and only
   for 1-2 shortlisted videos `W exa-fetch URL 12000` (full transcript).
9. `W npm PKG`, `W pypi PKG`, `W mcp-registry "topic"`: freshness and "does an MCP server exist".

## GitHub
- Search API works without auth (about 10-30 requests/min; script sleeps 2s). With `GITHUB_TOKEN` it is higher.
- Qualifiers: `stars:>N pushed:>YYYY-MM-DD in:name,description topic:x language:y archived:false`.
- **Query bug to avoid:** `hackathon starter OR hackathon kit` parses as single-token ORs and drops results.
  Use several narrow queries (the script merges them), quote phrases, or `hackathon (starter OR template)`.
- Default sort is best-match; `GH search` sorts by stars (good for "popular", worse for "newest"). For
  newest add `pushed:>` / `created:>` to the query.
- Per-repo REST endpoints (`/repos/...`, releases, trees) may be blocked in sandboxes. The script uses
  only search + raw files + `git` (tree-only clone, `ls-remote` for tags), which work.
- READMEs can be 80KB+ (20k tokens). Always `headings` first, then `readme REPO 6000`.
- `gh search repos` / `gh search code` also work if the `gh` CLI is logged in.

## DeepWiki (keyless MCP at https://mcp.deepwiki.com/mcp)
Tools: `ask_wiki_question{repoName (string or up to 10), question}`, `read_wiki_structure{repoName}`,
`read_wiki_contents` (huge, avoid). ~9s per question. Public, indexed repos only.

## Exa (keyless MCP at https://mcp.exa.ai/mcp)
Tools: `web_search_exa{query, objective, numResults}` (~700 tokens per result; keep N<=5),
`web_fetch_exa{urls, maxCharacters}`. Fetching a **YouTube URL returns description, chapters and full
transcript**; fetching a **github.com URL returns stars, license, topics and README**. Rate limit unknown:
on error/429 back off and use WebSearch. With `EXA_API_KEY` limits are higher.

## Hacker News (Algolia, keyless)
`search` = relevance, `search_by_date` = newest. Use 1-2 keywords plus filters; long phrases return 0.
Item JSON for a hot thread is ~400KB: only use `hn-top-comments` (trims to ~300 tokens).

## YouTube
`yt-dlp "ytsearchN:query" --flat-playlist -J` works for search. Subtitle download and
youtube-transcript-api are often blocked from cloud IPs (429). Transcript fallback order: Exa fetch of
the watch URL → Gemini API with the URL (`GEMINI_API_KEY`) → skip and note it.

## Packages and registries
- npm: `registry.npmjs.org/<pkg>/latest` (small). Never print the full package doc (MBs).
- PyPI: `pypi.org/pypi/<pkg>/json`, piped straight into jq.
- MCP registry: `registry.modelcontextprotocol.io/v0/servers?search=<term>`.
- Download counts (api.npmjs.org, pypistats) are often blocked: use stars + last publish date instead.

## Web pages and docs
- Docs sites: try `<site>/llms.txt` first (check it is text, not an HTML 200 page), then fetch only the
  linked `.md` pages you need. Avoid `llms-full.txt` (huge).
- Built-in WebFetch with a specific extraction prompt is usually cheapest.
- `W read URL` (r.jina.ai, 20/min) reaches hosts the sandbox blocks but does NOT compress much. Truncate.

## Usually blocked in sandboxes (record once, don't retry)
Reddit, dev.to, StackExchange, lobste.rs, skills.sh, smithery, glama, mcp.so, arXiv, Google, DuckDuckGo,
news.ycombinator.com (direct), npm downloads API. Their content often still appears in WebSearch/Exa
results: cite those results and mark them "via search snippet".

## Optional keys (better limits, never required)
`GITHUB_TOKEN` (search, code search), `EXA_API_KEY`, `TAVILY_API_KEY` (1,000 free credits/month),
`GEMINI_API_KEY` (video understanding from cloud IPs), `FIRECRAWL_API_KEY` (hard pages, crawls).
