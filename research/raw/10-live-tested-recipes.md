# 10 — Live-tested channel recipes (2026-12-24)

All commands below were actually run in the sandbox (agent proxy, no GitHub token). Helper scripts: `/tmp/claude-0/s/314439401130/scratchpad/recipes/` (`probe.sh`, `ghmerge.sh`, `access.md`). Token estimates: ~4 chars/token.

## Summary table
| Channel | Status | Limit seen | Best use |
|---|---|---|---|
| GitHub repo search API | OK | **30 req/min** (`X-Ratelimit-Limit: 30`, resource=search) — NOT 15000/hr | discovery + metadata |
| GitHub **code** search API | OK (unauth works!) | same 30/min bucket | find `SKILL.md`, `.claude/skills`, AGENTS.md in the wild |
| raw.githubusercontent.com | OK | none seen | README/any file |
| `git clone --filter=blob:none` / `git ls-remote` | OK | none | file tree, tags/releases |
| github.com HTML, `/repos/*` API, `/git/trees`, `/releases` | **403 BLOCKED** | – | use alternatives |
| `gh search repos` | OK (uses proxy/search API) | 30/min | convenient JSON |
| HN Algolia | OK | none seen | community signal |
| DeepWiki MCP `/mcp` | OK keyless, stateless | none seen (8.7s for a Q&A) | repo understanding |
| DeepWiki `/sse` | dead ("deprecated") | – | – |
| Exa MCP `/mcp` | OK keyless | 11 calls in a row, no 429 | web search + **YouTube transcripts** + page fetch |
| r.jina.ai | OK | 20 req/min (`x-ratelimit-limit: 20, 20;w=60`) | fetch github.com HTML, HN pages (but BIG) |
| s.jina.ai | BLOCKED (proxy 403) | – | – |
| yt-dlp search / metadata | OK for search; **subtitles 429** | – | |
| youtube-transcript-api | BLOCKED (google.com/sorry redirect, proxy) | – | |
| npm registry / PyPI JSON | OK | – | freshness |
| api.npmjs.org downloads, pypistats, deps.dev, bundlephobia | BLOCKED | – | no download counts available |
| Reddit, dev.to, lobste.rs, StackExchange, glama, smithery, mcp.so, skills.sh, arxiv, DDG, Google | BLOCKED | – | use WebSearch/Exa instead |
| registry.modelcontextprotocol.io, huggingface.co | OK | – | MCP server discovery / models |
| WebSearch (built-in) | OK | – | broad listicle discovery |

## 1. GitHub search API
**Rate limit correction:** headers show `X-Ratelimit-Limit: 30` for `resource: search`. Round-1 note of 15000/hr is wrong here. Sleep ≥2s between queries; budget ≤25 queries/min. Check: `curl -sD- -o /dev/null 'https://api.github.com/search/repositories?q=x' | grep -i ratelimit`.

**Basic (≈0.4KB/result trimmed):**
```
curl -s -G https://api.github.com/search/repositories --data-urlencode 'q=hackathon starter in:name,description stars:>500 pushed:>2025-06-01' -d sort=stars -d per_page=30 \
 | jq -c '.total_count, (.items[]|{r:.full_name,s:.stargazers_count,p:.pushed_at[0:10],a:.archived,l:.license.spdx_id,d:.description[0:90]})'
```
Output (tested): total=3 → sahat/hackathon-starter 35262 (pushed 2026-12-23), google-gemini/nano-banana-hackathon-kit 1037, ai-builders-foundation/ai-builders-curriculum 1428. Use `--data-urlencode` (so `>` and spaces are safe). Default sort = best-match; `sort=stars` ranks the popular first but for broad OR queries it lowers precision (broad `hackathon OR starter OR boilerplate OR template` → total 3755; sahat rank 0 best-match, rank 10 by stars).

**Qualifiers verified:** `stars:>N`, `pushed:>DATE`, `in:name,description[,readme]`, `topic:x topic:y` (AND), `language:javascript`, `repo:O/N`, `archived:false`. Topic search `topic:hackathon topic:starter-kit` → 26 results.

**Batched metadata (1 call, many repos), verified:**
`curl -s 'https://api.github.com/search/repositories?q=repo:sahat/hackathon-starter+repo:anthropics/claude-code' | jq -r '.items[]|"\(.full_name) \(.stargazers_count) \(.pushed_at) \(.license.spdx_id)"'`
→ `anthropics/claude-code 160265 2026-12-24 null`, `sahat/hackathon-starter 35262 2026-12-23 MIT`. (Many `repo:` terms join as OR; keep ≤~25 per call to stay under query length 256 chars/ operator limits — UNVERIFIED exact limit; GitHub docs cap 5 AND/OR/NOT operators total in a query → **UNVERIFIED whether >5 repo: terms work; test before relying**.)

**Bug reproduced — "OR between phrases dropped sahat/hackathon-starter":**
| query (stars:>100) | total | sahat? |
|---|---|---|
| `hackathon starter OR hackathon boilerplate OR hackathon kit` (unquoted multiword) | 6 | **MISSING** |
| `hackathon starter kit template` (implicit AND, 4 words) | 2 | **MISSING** |
| `"hackathon starter" OR "hackathon boilerplate" in:name,description` | 9 | present (rank 0) |
| `hackathon (starter OR boilerplate OR template)` | 76 | present |
| `hackathon starter in:name,description` | 3 | present |
Cause: OR only binds the adjacent single tokens, so `hackathon starter OR hackathon boilerplate OR hackathon kit` parses as `hackathon AND (starter OR hackathon) AND (boilerplate OR hackathon) AND kit` — repos must contain *all* extra words (e.g. "kit"). Adding words, even OR'd, narrows results.
**Fix:** (a) quote every phrase, or factor: `hackathon (starter OR boilerplate OR template)`; (b) best: run several NARROW queries (≤2–3 words each) and merge locally. Script `recipes/ghmerge.sh`:
```
for q in "$@"; do curl -s -G https://api.github.com/search/repositories --data-urlencode "q=$q" -d per_page=30 -d sort=stars; sleep 2; done \
 | jq -s '[.[].items[]?]|group_by(.full_name)|map(.[0])|sort_by(-.stargazers_count)|.[]|{r:.full_name,s:.stargazers_count,p:.pushed_at[0:10],a:.archived,l:.license.spdx_id,d:(.description//""|.[0:90])}' -c
```
Run: `./ghmerge.sh 'hackathon starter in:name,description stars:>300' 'hackathon boilerplate in:name,description stars:>300' 'topic:hackathon topic:starter stars:>300' 'hackathon template in:name stars:>300'` → deduped list led by sahat (35262), laravel-hackathon-starter 1677, django-hackathon-starter 1608, ai-builders-curriculum 1428, nano-banana-hackathon-kit 1037, MLH flask/nodejs starters (archived:true). ~100 tokens per repo line.

**Code search (unauthenticated works):** `curl -s -G https://api.github.com/search/code --data-urlencode 'q=filename:SKILL.md hackathon' -d per_page=3 | jq -c '.total_count,(.items[]|[.repository.full_name,.path])'` → total 3080: convex/convex-hackathon-skill, Kaggle/kaggle-skills `hackathon-judging/SKILL.md`, timothy-agent/timothy `skills/hackathon/SKILL.md`. Very valuable to find skills/AGENTS.md. (My two code-search calls ran fine; the curl exit-56 in my batch came from a later pipe, not the search.)

**`gh search repos`:** works. `gh search repos "hackathon starter" --limit 3 --json fullName,stargazersCount` → `[{"fullName":"sahat/hackathon-starter","stargazersCount":35262},...]`. Also `gh search code`. Flags are not GitHub-qualifier-aware beyond `--stars ">500" --updated ">2025-06-01" --topic x --language y`.

**README:** `curl -s https://raw.githubusercontent.com/sahat/hackathon-starter/HEAD/README.md` → 200, 85,166 bytes (~21k tokens!). Always `| head -c 6000` or grep headings (`grep -n '^#'`). Any file works: `…/HEAD/AGENTS.md`, `CLAUDE.md`, `package.json`, `.claude-plugin/plugin.json`.

**File tree:** github.com HTML = 403 (843-byte block page); `/repos/*/git/trees` = 403; `/releases` = 403. Working:
```
git clone -q --depth=1 --filter=blob:none --no-checkout https://github.com/sahat/hackathon-starter d && git -C d ls-tree -r --name-only HEAD   # 0.7s, 166 files
git -C d ls-tree --name-only HEAD | tr '\n' ' '     # top level: AGENTS.md CLAUDE.md README.md app.js config controllers models ...
git -C d ls-tree -r --name-only HEAD | grep -E '(^|/)(SKILL\.md|AGENTS\.md|CLAUDE\.md|\.mcp\.json|plugin\.json)$'
```
Cost: tree-only clone is ~0.1MB, <1 s. Blobs fetched lazily by `git -C d show HEAD:path`.
**Releases/versions:** `git ls-remote --tags --sort=-v:refname https://github.com/anthropics/claude-code | head -3` → `v2.1.357`, `v2.1.356`, `v2.1.355` (no clone needed; no date though; date via `git log` after a `--filter=blob:none --depth=1` clone, or `pushed_at`). Alt: Exa/jina fetch of github.com/O/R/releases.

## 2. HN Algolia (no key, no rate limit hit)
**Gotcha:** a raw `>` in `numericFilters` returns **400 HTML**; encode it as `%3E` (comma may stay raw or `%2C`) or use `curl -G --data-urlencode`.
```
curl -s -G https://hn.algolia.com/api/v1/search --data-urlencode 'query=hackathon' -d tags=story --data-urlencode 'numericFilters=points>50,created_at_i>1704067200' -d hitsPerPage=10 -d attributesToHighlight=none -d attributesToRetrieve=title,points,url,created_at,objectID,num_comments \
 | jq -c '.nbHits,(.hits[]|[.objectID,.points,.created_at[0:10],.title[0:70],.url])'
```
→ 27 hits; e.g. 48468766 (284 pts, 2026-06-09) "RIP software hackathons. Long live the hardware hackathon". ~40 tokens/hit.
- `search` = relevance (with points tiebreak); `search_by_date` = newest first (use for monthly "what's new": `query=claude code skills&tags=story`).
- `tags=(story,show_hn)` = OR; `tags=story,author_x` = AND; `tags=comment` searches comments (`attributesToRetrieve=comment_text,story_title`).
- Multi-word query is AND-ish: "hackathon starter kit" + `points>50` + `created_at_i>2025-01-01` returned 0; `points>20` only → 3. Prefer 1–2 keywords + filters.
- **Top comments:** `curl -s https://hn.algolia.com/api/v1/items/48734373 -o item.json` (384KB, ~115 children for a hot thread; never print it) then
`jq -r '[.children[]|select(.text!=null)]|sort_by(-(.children|length))[0:5][]|"- \(.author) (\(.children|length) replies): \(.text|gsub("<[^>]*>";" ")|.[0:220])"' item.json` → ~1.2KB (~300 tokens). Decode `&#x27;` with `sed "s/&#x27;/'/g;s/&amp;/\&/g"`.
- news.ycombinator.com itself is BLOCKED by the proxy via curl but r.jina.ai/news.ycombinator.com/item?id=… returned 292KB (don't).

## 3. DeepWiki MCP — `https://mcp.deepwiki.com/mcp` (works, keyless, stateless — no session id needed)
Headers: `Content-Type: application/json`, `Accept: application/json, text/event-stream`. Responses are SSE: `sed -n 's/^data: //p' | jq`.
```
H=(-H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream')
curl -s https://mcp.deepwiki.com/mcp "${H[@]}" -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}'   # serverInfo DeepWiki 4.0.2
curl -s … -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```
**Tools (actual names):** `read_wiki_structure{repoName}`, `read_wiki_contents{repoName}`, `ask_wiki_question{repoName: string|string[] (max 10), question}`. NOT `ask_question`. (initialize result also lists devin_* tools "with user OAuth token" — not available keyless.)
- structure: `…"params":{"name":"read_wiki_structure","arguments":{"repoName":"sahat/hackathon-starter"}}` → 0.4 s, page tree (Overview, Auth System, API Integrations, AI & LLM Integrations incl. RAG/LangGraph…). ~600 tokens.
- ask: `"name":"ask_wiki_question","arguments":{"repoName":"sahat/hackathon-starter","question":"List the auth providers and main API integrations in 5 bullets"}` → 8.7 s, 1.7KB answer (~450 tokens) + deepwiki.com/search/… link. Multi-repo array also worked (answers one line each, comparative Qs OK).
- Extract: `| sed -n 's/^data: //p' | jq -r '.result.content[0].text'`. Errors come back as `.error` or `isError`.
- Never call `read_wiki_contents` blindly (whole wiki, likely tens of k tokens). Private/unindexed repos → error text (UNVERIFIED wording). `/sse` returns JSON `{"error":"SSE transport is deprecated"}` → use `/mcp` only. No rate-limit headers observed.

## 4. Exa MCP — `https://mcp.exa.ai/mcp` (keyless works)
`initialize` → serverInfo `exa-search-server` v3.7.0 and returns `mcp-session-id` header, but tools/call works **without** sending it (tested). Tools: `web_search_exa{query, objective (both required), numResults}`, `web_fetch_exa{urls[], maxCharacters, offset}` (note: only these two; no advanced search).
```
curl -s https://mcp.exa.ai/mcp "${H[@]}" -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"web_search_exa","arguments":{"query":"claude code hackathon starter template github","objective":"find repos","numResults":5}}}' | sed -n 's/^data: //p' | jq -r '.result.content[0].text'
```
→ 13.7KB for 5 results (~3.4k tokens: each has Title/URL/Published/Author/"Highlights" with full README excerpt). Cut with `| head -c 3000` or `grep -E '^(Title|URL):'`. Top hit: juanlizarazo/hackathon-starter-kit (11★ Claude Code agent rules). Good at finding *new, tiny* repos GitHub best-match buries.
- **Rate limit:** 3+8 consecutive calls, all HTTP 200, no rate-limit headers; limits kick in at some unknown threshold (UNVERIFIED; free tier is documented as rate-limited — if you get JSON-RPC error/429, back off and fall back to WebSearch).
- **`web_fetch_exa` on a github.com URL** returns clean metadata: stars, forks, license, default branch, created, languages, topics, top contributors + README — a working substitute for the blocked repo API/HTML (`maxCharacters:1500` → ~500 tokens header).
- **`web_fetch_exa` on a YouTube URL returns title, channel, publish date, duration, full description (with chapter timestamps) AND the full transcript** (maxCharacters 20000 → 9.9KB for a 10-min video). This is the working transcript path since yt-dlp/transcript-api are blocked.

## 5. Jina Reader
`curl -s https://r.jina.ai/<url>` keyless: HTTP 200, limit header `x-ratelimit-limit: 20, 20;w=60` (20/min). Size results (bytes raw → jina markdown):
| URL | raw HTML | jina |
|---|---|---|
| github.com/sahat/hackathon-starter | 843 (403 block page) | 98,270 |
| news.ycombinator.com/item?id=48734373 | 0 (blocked) | 292,771 |
| code.claude.com/docs/en/skills | 823,097 | 488,143 (−41%) |
| youtube.com/watch?v=zQOXFxGfkhE | n/a | 27,902 (nav/chrome only, mostly junk; no transcript) |
Verdict: jina does NOT compress much — it returns the whole page as markdown with nav cruft. Value = reaching blocked hosts (github.com HTML), not saving tokens. Always `| head -c N`. Header `X-Return-Format`/`X-Target-Selector` (CSS) options exist (UNVERIFIED). Prefer raw.githubusercontent for READMEs, Exa fetch for github metadata/YouTube. `s.jina.ai` BLOCKED (403 from proxy).

## 6. YouTube
- **Search works**: `yt-dlp "ytsearch5:claude code hackathon" --flat-playlist -J | jq -r '.entries[]|[.id,.duration,.view_count,.title[0:60]]|@tsv'` (install: `uv tool install yt-dlp`, or already `/usr/local/bin/yt-dlp`). ~15 tokens/result. Results: AoxK3JpxbRc 718s 248k views "The Claude Code workflow that helped me win 5 Hackathons"; zQOXFxGfkhE 604s "Claude Code Hackathon Winner Setup (286 Skills)"; …
- **Subtitles BLOCKED:** `yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format vtt` → `HTTP Error 429: Too Many Requests` (timedtext redirects to www.google.com/sorry, which the proxy blocks). player_client tv/android/ios/mweb/web_safari all fail (bot-check / DRM / no formats; m.youtube.com blocked). Full metadata (`--dump-json`, description, chapters) also failed after repeated attempts (googlevideo/m.youtube blocked); flat search is the only reliable yt-dlp mode.
- **youtube-transcript-api** (pip ok): `ProxyError … www.google.com/sorry` → BLOCKED.
- **Working transcript recipe:** Exa `web_fetch_exa` with the watch URL (see §4). Cheap triage: description + chapters first (`maxCharacters:1500`), transcript only for shortlisted videos. 10-min video ≈ 2.5k tokens transcript.

## 7. npm / PyPI
- `curl -s https://registry.npmjs.org/@anthropic-ai/claude-code/latest | jq -c '{version,license}'` → `2.1.357`. **Use `/latest`** (full doc is 1.7MB, 591 versions). Freshness of full doc: `jq -r '.["dist-tags"].latest,.time.modified'` → `2.1.357`, `2026-12-23T03:45:56Z`. Abbreviated doc: `-H 'Accept: application/vnd.npm.install-v1+json'` (express 343KB — still big). Last publish of a given version: `jq .time['"'2.1.357'"']` on full doc.
- npm search: `curl -s 'https://registry.npmjs.org/-/v1/search?text=mcp+hackathon&size=3' | jq -c '.objects[]|[.package.name,.package.version,.package.date[0:10]]'` works (returns date = last publish). Fast discovery by keyword/`keywords:`.
- **Download counts BLOCKED** (api.npmjs.org 403). No alternative found (pypistats, deps.dev, bundlephobia all blocked). Use GitHub stars + last-publish date as proxy.
- PyPI: `curl -s https://pypi.org/pypi/yt-dlp/json | jq -r '.info.version, .urls[0].upload_time'` → `2026.12.12`, `2026-12-13T00:16:42` (1.3MB doc! prefer `https://pypi.org/pypi/<pkg>/<version>/json` unknown-version not possible; use `jq` immediately, never print).
- MCP registry works: `curl -s 'https://registry.modelcontextprotocol.io/v0/servers?search=github&limit=2' | jq -c '.servers[]|[.server.name,.server.version,.server.description[0:60]]'` — useful for "does an MCP server exist for X". huggingface.co/api/models?search= also 200.

## 8. Community sources
BLOCKED via proxy (403, host not allowed): reddit.com (www/old), dev.to, lobste.rs, stackexchange API, glama.ai, smithery.ai, mcp.so, skills.sh, arxiv.org, duckduckgo, google.com, api.npmjs.org, pypistats, deps.dev, bundlephobia, s.jina.ai, news.ycombinator.com (direct), m.youtube.com. OK: HN Algolia, huggingface.co, registry.modelcontextprotocol.io. Reddit/Medium/etc. content can still reach us indirectly through WebSearch / Exa results (Exa returned the snippet text). **The kit's probe should treat blocked as normal and fall back; allowlisting is user-environment dependent.**

## 9. Built-in WebSearch (`mode:"standard"`)
Query 1 "best Claude Code hackathon starter kit repo skills 2026": 17 links + a synthesized summary: everything-claude-code (affaan-m, "41K+" stars — stale; YouTube description says ~250k), gstack (94k, Garry Tan), claude-code-templates, CaptainCodeAU/claude-code-starter-kit, anthropics/skills; the model itself warned "no single authoritative ranking … blog listicles, spring/summer 2026 snapshots". Query 2 "github awesome claude code skills subagents list": clean list — hesreallyhim/awesome-claude-code, jqueryscript/…, ComposioHQ/awesome-claude-skills, travisvn/…, VoltAgent/awesome-claude-code-subagents, anthropics/claude-plugins-official, plus awesome.ecosyste.ms mirror. Quality: good for *discovery of names*, poor on numbers (stale stars, forks/clones mixed in) → always verify with batched `repo:` search. Returns ~1.2k tokens summary + link list. US-only; `mode:"extended"` costs several× more.

## 10. Recommended pipeline (token budget ≈ 15–25k per research)
1. WebSearch ×2 + Exa search ×1 (names; ~6k tokens) → 2. `ghmerge.sh` narrow queries + code search for `SKILL.md|AGENTS.md` (≤10 calls, ~3k) → 3. one batched `repo:` call to verify stars/pushed/archived/license (~1k) → 4. README head via raw (6KB cap each) or tree-only clone for top 5 → 5. DeepWiki `ask_wiki_question` for top 3 (~500 tokens each) → 6. HN search + top-5-comment jq (~1k) → 7. YouTube `ytsearch` + Exa fetch transcript for ≤2 videos (~5k) → 8. npm/PyPI/MCP-registry freshness.
Monthly refresh: `git ls-remote --tags` + batched repo search `pushed_at` diff vs stored `last_checked`; HN `search_by_date` with `created_at_i>` last month.

## 11. probe.sh (36 lines; tested output: 12 OK / 7 BLOCKED as in the summary)
See `/tmp/claude-0/s/314439401130/scratchpad/recipes/probe.sh` (code also pasted in the agent report). Writes `access.md` as `| channel | status | detail |`.
