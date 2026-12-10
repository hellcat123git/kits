# 04 — Researching from video and community sources

Researched 2026-12-10. **Test environment caveat:** this sandbox's egress proxy blocks `www.youtube.com`, `hn.algolia.com`, `www.reddit.com`, `api.npmjs.org` and the third-party GitHub API. So the live fetch tests (HN search for "hackathon starter kit", a yt-dlp transcript fetch) **could not run**. All of them failed with a proxy 403, not an upstream error. PyPI and npm registry metadata *was* reachable, and the version and date facts below come from there (live, 2026-12-10). Everything else comes from web search snippets and official docs. Items I could not confirm are marked UNVERIFIED. Lesson for the kit: **the kit must assume some sources are unreachable and degrade gracefully**, both in sandboxes like this one and on cloud IPs.

## TL;DR

- **YouTube transcripts:** primary is `yt-dlp --skip-download --write-subs --write-auto-subs` (v2026.12.6, released 4 days ago) or `youtube-transcript-api` (v1.2.6, released 2026-12-03, MIT). Both are free and need no key, and both work well **from a residential IP**. From AWS/GCP/Azure IPs, YouTube blocks most requests (`RequestBlocked`/`IpBlocked`, or "Sign in to confirm you're not a bot").
- **Cloud-IP workarounds, in order of reliability:** (1) Gemini API with the YouTube URL as input. Google fetches the video, the free tier allows 8 h of video/day, and it works for public videos only. (2) A hosted transcript API or MCP (TranscriptAPI, TranscriptFetch, Supadata-style vendors), which is paid but reliable. (3) Rotating residential proxy (`WebshareProxyConfig` is built into youtube-transcript-api). (4) yt-dlp plus a PO-token provider (`bgutil-ytdlp-pot-provider` 2.0.2) plus a JS runtime (Deno). Cookies sometimes help, sometimes hurt.
- **No captions:** download audio only (`yt-dlp -x`) and run `faster-whisper` (1.2.1, MIT) with `small`/`distil-large-v3` on CPU, or `whisperX` for word-level timestamps. This still needs a YouTube download, so the IP problem remains.
- **Finding videos:** `yt-dlp "ytsearch20:query" --flat-playlist --print ...` costs nothing in quota. YouTube Data API `search.list` costs about 100 units out of a 10,000/day default quota, so roughly 100 searches/day. Web search with `site:youtube.com` is the cheapest of all for an agent.
- **Token efficiency:** a 1-hour talk is about 10k words, roughly 13–15k tokens. Strip VTT timing and dedupe rolling auto-caption lines, which cuts 50–70% of raw VTT. Keep a `[mm:ss]` marker every ~30–60 s, chunk at about 3–4k tokens, map-reduce summarize with a cheap model, and emit key moments as `https://youtu.be/ID?t=SECONDS` links. Read chapters (`yt-dlp --print chapters`) and the description first: they often make the full transcript unnecessary.
- **Hacker News:** the best signal-to-cost source. The Algolia HN API is free with no key: `search`, `search_by_date`, `tags=story|comment|show_hn|ask_hn`, `numericFilters=points>50,created_at_i>T`. Use it for "what do engineers actually think / use" and gotchas in comment threads.
- **Reddit:** unauthenticated `.json` endpoints **return 403 since late May 2026**. Self-service API access has needed approval since Nov 2025. Reports say public Data API access will halt in March 2027 (UNVERIFIED). Practical paths are OAuth with an approved app (reddit-mcp-buddy, reddit-mcp-server), RSS fallback, or `site:reddit.com` via web search.
- **X/Twitter:** pay-per-use only. Post reads cost $0.005 each, and the $200 Basic tier is retired. Not worth it for a research kit, so use web search snippets instead. Bluesky search exists, but unauthenticated search is flaky (403 on `public.api.bsky.app`).
- **Others:** Stack Exchange API gives 300 req/day anonymous and 10k with a free key. Dev.to/Forem API is open for reads. Product Hunt GraphQL needs a developer token and forbids commercial use by default. Discord is effectively inaccessible, so skip it. For newsletters, use web search, RSS and Substack archives.

---

## Part A — YouTube and video

### A1. yt-dlp (subtitles, search, metadata, audio)
- **Link:** https://github.com/yt-dlp/yt-dlp. PyPI `yt-dlp` latest is **2026.12.6** (uploaded 2026-12-06). It releases constantly, and staying current is mandatory because YouTube breaks old versions within weeks. License: Unlicense.
- **What it does:** downloads manual and auto-generated subtitles without the video, extracts metadata (title, description, chapters, duration, view count, upload date), runs search through `ytsearchN:`, and downloads audio only.
- **Why it matters:** one binary covers search, triage metadata, transcript and the Whisper fallback input. No API key.
- **2026 gotchas:** YouTube now requires PO tokens for many clients and a JS runtime to solve challenges. Install **Deno** (or pass `--js-runtimes`), otherwise you get "No supported JavaScript runtime" warnings and 403s. A 2026.08.19 release fixed a default-client 403 (per a third-party page, UNVERIFIED). From datacenter IPs you get "Sign in to confirm you're not a bot". The fix ladder: update, add a JS runtime, add a PO-token provider plugin (`pip install bgutil-ytdlp-pot-provider`, v2.0.2 from 2026-10-07, which needs its Node/Docker server running), then try cookies (`--cookies-from-browser firefox`). One developer reports that cookies plus a PO token together *fail*, so try them separately. Clients `web_embedded`/`android_vr` reportedly need no PO token (UNVERIFIED). Using account cookies risks the account being flagged, so use a throwaway account.

```bash
pip install -U yt-dlp            # plus: deno (curl -fsSL https://deno.land/install.sh | sh)
# search, zero quota: id, title, channel, duration, views
yt-dlp "ytsearch15:hackathon starter kit 2026" --flat-playlist \
  --print "%(id)s\t%(title)s\t%(channel)s\t%(duration_string)s\t%(view_count)s"
# metadata + chapters only (cheap triage before pulling a transcript)
yt-dlp --skip-download --print "%(title)s|%(upload_date)s|%(duration)s" --print "%(chapters)j" URL
yt-dlp --skip-download --print description URL
# transcript (manual first, auto fallback), English only
yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*,en" \
  --sub-format "vtt/srv3/best" --convert-subs srt -o "yt/%(id)s.%(ext)s" URL
# audio for Whisper fallback
yt-dlp -x --audio-format m4a -f "ba[abr<=64]/ba" -o "yt/%(id)s.%(ext)s" URL
```

### A2. youtube-transcript-api (Python)
- **Link:** https://github.com/jdepoix/youtube-transcript-api. PyPI **1.2.6** (2026-12-03), MIT. It is the most popular dedicated library, and it calls YouTube's internal timedtext endpoint with no headless browser.
- **1.x API (breaking change from 0.6):** instance-based.
```python
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import WebshareProxyConfig  # or GenericProxyConfig(http_url=..., https_url=...)
api = YouTubeTranscriptApi()  # api = YouTubeTranscriptApi(proxy_config=WebshareProxyConfig(proxy_username=..., proxy_password=...))
t = api.fetch("VIDEO_ID", languages=["en", "en-US"])
for s in t: print(f"[{int(s.start)//60:02d}:{int(s.start)%60:02d}] {s.text}")
```
- **CLI (verified via `--help` on 1.2.6):** `youtube_transcript_api VIDEO_ID --languages en --format text`, plus `--list-transcripts`, `--exclude-generated`, `--translate de`, `--webshare-proxy-username/--password` and `--http-proxy/--https-proxy`. Formats: json, pretty, text, webvtt, srt.
- **Cloud-IP behaviour:** the README itself warns that most AWS/GCP/Azure IPs are blocked. Residential rotating proxies (Webshare integration, `retries_when_blocked`, `filter_ip_locations`) are the official fix. Pros: lighter than yt-dlp and returns structured `{text,start,duration}`, which is ideal for timestamps.

### A3. MCP servers for YouTube transcripts
Status from the npm registry on 2026-12-10. Download counts could not be fetched.

| Server | Type | Latest | Notes |
|---|---|---|---|
| `@anaisbetts/mcp-youtube` | local, wraps yt-dlp | 0.8.0 (2026-08) | Long-standing, simple; inherits yt-dlp's IP issues |
| `@sinco-lab/mcp-youtube-transcript` | local | 0.0.12 (2026-05) | Active-ish |
| `@fabriqa.ai/youtube-transcript-mcp` (hancengiz) | local, npx | 1.0.3 (2025-11) | Has a one-line `claude mcp add --scope user` install |
| `@kimtaeyoon83/mcp-server-youtube-transcript` | local | 0.1.1 (2024-11) | Popular historically, **stale**: avoid |
| TranscriptAPI MCP (ZeroPointRepo/youtube-mcp) | hosted HTTP | n/a | `claude mcp add --transport http transcript-api https://transcriptapi.com/mcp`, Bearer key, paid |
| TranscriptFetch | hosted | n/a | Claims to work from cloud IPs where yt-dlp fails; 50 free credits (vendor claim, UNVERIFIED) |
| TubeTranscript | hosted | n/a | Captions plus Whisper-style transcription when no captions; ~$9/mo Pro (UNVERIFIED) |

**Assessment:** a local MCP adds little over a one-line bash call to yt-dlp or youtube-transcript-api, and it costs tool-schema tokens in every session. For a token-efficient kit, **prefer a skill and script** (bash or Python) over an MCP. A hosted MCP is only worth it when the agent runs on cloud IPs and the user accepts paying.

### A4. Gemini API with a YouTube URL (the strongest cloud-IP workaround)
- **Docs:** https://ai.google.dev/gemini-api/docs/video-understanding. You pass `file_data: {file_uri: "https://www.youtube.com/watch?v=..."}` plus a prompt. **Public videos only.** The free tier is capped at **8 hours of YouTube video per day**, and the paid tier has no length cap. Google fetches the video, so **your IP doesn't matter**.
- It can answer "summarize with timestamps of key moments" directly. Gemini supports timestamp references (MM:SS) in prompts and output, but I did not reconfirm this in the 2026 docs (UNVERIFIED). The current model name varies across doc versions (gemini-3-flash-preview vs 3.x-flash), so check at run time. There is also a newer "Interactions" endpoint with an `Api-Revision: 2026-05-20` header.
- **Tradeoff:** it needs a `GEMINI_API_KEY`, and the transcript is model-generated, so it isn't verbatim. It is ideal as the summarizer itself (offloads tokens from Claude), and it covers no-caption videos too.
```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/models/$GEMINI_MODEL:generateContent?key=$GEMINI_API_KEY" \
 -H 'Content-Type: application/json' -d '{"contents":[{"parts":[
  {"file_data":{"file_uri":"https://www.youtube.com/watch?v=VIDEO_ID"}},
  {"text":"List the 5-10 key moments as [MM:SS] one-line claims, then tools/repos mentioned, then a 5-bullet verdict."}]}]}' \
 | jq -r '.candidates[0].content.parts[0].text'
```

### A5. Whisper fallback (no captions)
- **faster-whisper** (SYSTRAN, PyPI 1.2.1, 2025-10-31, MIT). It uses CTranslate2, is about 4x faster than openai-whisper, and runs int8 on CPU. Use `small.en` or `distil-large-v3` for CPU, and `vad_filter=True` to skip silence. Segments carry `start` times, which give you timestamps for free.
- **whisperX** (3.8.6, 2026-05, BSD-2) adds word-level alignment and diarization, which is useful for interviews and podcasts but heavier (torch).
- **whisper.cpp** is the no-Python option and fast on Apple Silicon. `openai-whisper` (last release 2025-06) is the slow reference.
- Rough CPU cost: `small` int8 runs at about 0.1–0.3x real time on a modern laptop, so a 1-hour talk takes ~10–20 min. Use this only for must-have videos.
```python
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe("yt/ID.m4a", vad_filter=True)
for s in segs: print(f"[{int(s.start)//60:02d}:{int(s.start)%60:02d}] {s.text.strip()}")
```

### A6. YouTube Data API v3 (search)
- 10,000 units/day by default, reset at midnight PT. `search.list` is officially listed at **100 units** per call, and every extra page costs the same again. That makes about 100 searches/day. Some cached doc snippets suggest a separate search bucket priced per call, but this is UNVERIFIED and the official quota page is the authority. `videos.list` (stats, duration, `contentDetails`) costs 1 unit. **Transcripts are not available** through the Data API for videos you don't own (`captions.download` requires ownership).
- Use it when you need reliable filters (`publishedAfter`, `relevanceLanguage`, `videoDuration=long`, `order=viewCount`) from a cloud IP. Google's API is not IP-blocked like the scraping endpoints. It needs a `YOUTUBE_API_KEY`.
```bash
curl -s "https://www.googleapis.com/youtube/v3/search?part=snippet&type=video&maxResults=25&order=relevance&publishedAfter=2026-01-01T00:00:00Z&q=hackathon+starter+kit&key=$YOUTUBE_API_KEY" \
 | jq -r '.items[]|[.id.videoId,.snippet.publishedAt[:10],.snippet.channelTitle,.snippet.title]|@tsv'
```

### A7. Token-efficient transcript pipeline (recommended recipe)
1. **Find candidates:** web search (`site:youtube.com <topic> 2026`) or `ytsearch`, or the Data API. Get title, channel, duration, views and date. **Drop** shorts under 3 min, videos over 18 months old for fast-moving topics, and low-view reuploads.
2. **Triage cheaply:** read the description and chapters (about 200–500 tokens). Often enough on its own. Pull transcripts only for the top 3–5 videos.
3. **Fetch the transcript:** youtube-transcript-api, then yt-dlp, then Gemini URL, then Whisper.
4. **Clean:** auto-caption VTT repeats each line 2–3 times (rolling captions) and carries inline `<c>` and timing tags. Strip the tags, dedupe consecutive identical lines, and merge into ~30–60 s paragraphs prefixed `[mm:ss]`. This typically cuts raw VTT by 50–70%. For the cleanest input, use json3/`srv3` or youtube-transcript-api's structured snippets.
5. **Chunk:** about 3–4k tokens each, with the timestamps preserved. **Map** step: a subagent or cheap model (Haiku/Gemini Flash) extracts *claims, tools/repos/URLs mentioned, gotchas, and [mm:ss] of each*. **Reduce:** merge into a ≤300-token card per video.
6. **Output per video:** title, channel, date, duration, a 3–5 bullet verdict, tools mentioned, key moments as `https://youtu.be/ID?t=754`. Never paste full transcripts into the main context. Write them to disk and reference the path.

A minimal VTT cleaner the kit should ship as a script:
```python
import re,sys
seen,last,out=None,"",[]
for blk in open(sys.argv[1],encoding="utf8").read().split("\n\n"):
    m=re.search(r"(\d+):(\d+):(\d+)\.\d+ -->",blk)
    if not m: continue
    txt=" ".join(re.sub(r"<[^>]+>","",l) for l in blk.splitlines()[1:] if "-->" not in l).strip()
    if not txt or txt==last: continue
    secs=int(m[1])*3600+int(m[2])*60+int(m[3])
    if seen is None or secs-seen>=45: out.append(f"\n[{secs//60:02d}:{secs%60:02d}] "); seen=secs
    new=txt[len(last):].strip() if txt.startswith(last) else txt   # rolling-caption de-dup
    out.append(new+" "); last=txt
print("".join(out).strip())
```

---

## Part B — Community signals

### B1. Hacker News (Algolia HN Search API) — top pick
- **Docs:** https://hn.algolia.com/api. Free, no key, JSON. Endpoints are `/api/v1/search` (relevance) and `/search_by_date`, plus `/items/:id` (full nested comment tree) and `/users/:name`. Rate limit is commonly cited as 10,000 req/hour per IP (UNVERIFIED in 2026 sources). Official Firebase API (`hacker-news.firebaseio.com/v0`) for live front page and item fetches.
- **Good for:** practitioner sentiment, "what do people actually use", "Show HN" launches of starter kits and tools, and gotchas in top comments. Low noise, highly technical.
- **Cheap query pattern** (a `jq` projection keeps output to a few hundred tokens):
```bash
Q="hackathon starter kit"
curl -s "https://hn.algolia.com/api/v1/search?query=$(jq -rn --arg q "$Q" '$q|@uri')&tags=story&numericFilters=points>20,created_at_i>$(date -d '2 years ago' +%s)&hitsPerPage=15" \
 | jq -r '.hits[]|[.points,.num_comments,.created_at[:10],.title,(.url//""),"https://news.ycombinator.com/item?id="+.objectID]|@tsv'
# comments mentioning a tool (sentiment/gotchas)
curl -s "https://hn.algolia.com/api/v1/search?query=yt-dlp%20blocked&tags=comment&hitsPerPage=20" | jq -r '.hits[]|.comment_text[:300]'
# Show HN only:  tags=show_hn   Ask HN: tags=ask_hn   by author: tags=author_pg
```
- For deep reads, fetch `/items/ID` and keep only top-level comments with `children` counts. Don't dump the whole tree.
- **MCP options** (all wrap Algolia): `@cyanheads/hn-mcp-server` (Firebase + Algolia, stdio/HTTP), `@devabdultech/hn-mcp-server`, `wei/hn-mcp-server`, `@microagents/server-hackernews`, `mcp-hacker-news` (npm 1.0.3, 2025-06). **Recommendation: skip the MCP.** The curl and jq above is about 100 tokens of instructions in a skill.

### B2. Reddit
- **Status (Dec 2026):** unauthenticated `.json` URLs return **403 since ~late May 2026**. Self-service Data API registration closed Nov 2025, so new apps need approval. Free OAuth limit is about 60–100 QPM per client (sources differ). Reddit reportedly plans to halt public Data API access in **March 2027** (headline only, UNVERIFIED). The old trick (`/r/sub/search.json?q=...&restrict_sr=1`) is dead.
- **Good for:** "what do people actually use" (r/LocalLLaMA, r/ClaudeAI, r/ChatGPTCoding, r/webdev, r/hackathon), candid complaints and alternatives. It is noisy and needs upvote filtering.
- **Access paths, cheapest first:**
  1. Web search `site:reddit.com <topic>`, using only the snippets, or fetch via a reader service if allowed.
  2. RSS: `https://www.reddit.com/r/SUB/search.rss?q=...&restrict_sr=1`. Some MCPs fall back to RSS, but it may also be rate-limited or blocked from cloud IPs (UNVERIFIED).
  3. OAuth with an approved app via PRAW (8.0.3, 2026-08) or an MCP. **reddit-mcp-buddy** (npm 1.4.1, updated 2026-12-06) and **reddit-mcp-server** by jordanburke (2.0.3, 2026-11-27) are both active. Both need `REDDIT_CLIENT_ID`/`SECRET`.
  4. Paid scrapers (Apify actors).
- Reddit also aggressively blocks datacenter IPs even with OAuth for some routes (community reports, UNVERIFIED).

### B3. X / Twitter
- Official X API is **pay-per-use** (docs.x.com pricing): Posts read **$0.005/post**, User read $0.010, prepaid credits. The Basic $200/mo tier is retired (migration by June 2026). Monthly read caps are 2M or 3M per sources, conflicting. Recent and full-archive search count against usage.
- Scraping without login is mostly blocked, and Nitter instances are largely dead.
- **Verdict:** not worth wiring into the kit. Use web search (`site:x.com <topic>`) for occasional high-signal threads from maintainers. Optional: pay-per-use with a hard budget cap if the user supplies a key. 100 posts costs about $0.50.
- **Bluesky** (dev/AI crowd partly moved there): `app.bsky.feed.searchPosts` is documented as public, but `public.api.bsky.app` search returns 403 in reports. `api.bsky.app` reportedly works, but unauthenticated pagination is restricted (~100 results). An app password plus authenticated `bsky.social` session works. Low priority.

### B4. Stack Overflow / Stack Exchange API
- `https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=votes&q=...&site=stackoverflow&filter=withbody`. Quota is **300 req/day per IP anonymous, 10,000/day with a free app key** (stackapps.com). Responses are gzip-compressed (`curl --compressed`). A 2026 auth-header change (key in `X-API-Key` / `Authorization` header) is mentioned but UNVERIFIED.
- **Good for:** concrete error messages and gotchas for a library ("does X work with Y"). It is weaker for 2025–2026 trends because SO traffic collapsed after LLMs, so absence of questions isn't a negative signal. Also note the official SO MCP server (UNVERIFIED current status).

### B5. Dev.to (Forem API)
- Public read API with no key (from prior knowledge; I could not verify it live in 2026, UNVERIFIED): `https://dev.to/api/articles?tag=hackathon&top=365&per_page=30` returns title, url, positive_reactions_count, comments_count and published_at. `/api/articles/{id}` returns `body_markdown`. Search by arbitrary text is not supported, only tag, username and top. Use web search `site:dev.to` for text queries.
- **Good for:** tutorials and "how I built X with Y" posts, and current tool comparisons. Quality varies and there is a lot of SEO and vendor content (many 2026 Reddit/YouTube "guides" in my search results were vendor marketing on dev.to). Weigh `positive_reactions_count`.

### B6. Product Hunt
- GraphQL API v2 (`https://api.producthunt.com/v2/api/graphql`) with a developer token from the PH OAuth apps page. Limit is **6,250 complexity points / 15 min** for GraphQL (450–900 req/15 min for other endpoints). **Non-commercial use only by default**.
- **Good for:** "what launched recently in category X" (dev tools, AI agents) with votes as a popularity proxy. It is weak on technical depth, and votes are marketing-driven. Web search `site:producthunt.com` is usually enough. Use the API only if the user supplies a token.

### B7. Discord
- Effectively **inaccessible** to agents. Content is login-walled, and bot tokens only work in servers that invite the bot. Self-bots and scraping user accounts violate the ToS. Some projects mirror Discord Q&A publicly (Answer Overflow, Linen), and those are findable via web search. **Verdict:** skip it, and note in reports that "much of tool X's support lives in Discord" as a known blind spot.

### B8. Newsletters, blogs, aggregators
- **Newsletters** (TLDR AI/Dev, Latent Space, Simon Willison's weblog, The Pragmatic Engineer, Ben's Bites, swyx/AI News): most have public web archives or RSS (Substack: `https://NAME.substack.com/feed`, archive at `/archive`). Simon Willison's blog (simonwillison.net) is especially high-signal on agent tooling and has tag pages and an Atom feed. Query cheaply via web search `site:<domain> <topic>`, or pull RSS and filter titles with `grep`/`jq`/`xq` before fetching any body.
- **Lobsters:** `https://lobste.rs/t/<tag>.json` and `/search?q=` (HTML). A small but high-quality HN alternative (JSON endpoint from prior knowledge, UNVERIFIED).
- **GitHub Discussions/Issues** are often the best "gotchas" source for a specific tool, via `gh search issues "<error>" --repo owner/repo` (covered by the GitHub research topic).

### Signal map (what each source is good for)

| Source | Sentiment | "What people actually use" | Gotchas | Freshness | Cost/access (Dec 2026) |
|---|---|---|---|---|---|
| HN Algolia | ★★★ | ★★★ | ★★★ | ★★★ | Free, no key |
| Reddit | ★★★ | ★★★ | ★★ | ★★★ | OAuth + approval; .json dead |
| YouTube | ★★ | ★★ (demos) | ★★ | ★★★ | Free locally; blocked on cloud IPs |
| Stack Overflow | ★ | ★ | ★★★ (errors) | ★ | Free, 300/day anon |
| Dev.to | ★★ | ★★ | ★★ | ★★★ | Free |
| Product Hunt | ★ | ★★ (launches) | – | ★★★ | Token; non-commercial |
| X | ★★★ | ★★ | ★★ | ★★★ | $0.005/post |
| Discord | ★★★ | ★★★ | ★★★ | ★★★ | Inaccessible |
| Newsletters | ★★ (curated) | ★★ | ★ | ★★ | Free (RSS/web) |

---

## Recommendations for the research kit

1. **Ship a `community-research` skill built on curl and jq, not MCPs.** It should hold the HN Algolia recipes (story search, Show HN, comment search, item fetch with a top-N projection), Stack Exchange and Dev.to URLs, and `site:` web-search templates for Reddit, X, Product Hunt and Substack. Cost: about 1–2k tokens of instructions, zero standing tool-schema overhead, no keys. **Rank HN first** for every research run.
2. **Ship a `youtube-research` skill with two scripts.** `yt_find.sh` runs ytsearch or Data API search and prints metadata TSV. `yt_transcript.py` uses youtube-transcript-api, then yt-dlp, then the Gemini URL, then faster-whisper, and outputs a cleaned `[mm:ss]` transcript to disk. Enforce the triage rule in the skill: description and chapters first, top 3–5 transcripts max, summarize with a subagent or cheap model, return a ≤300-token card per video with `youtu.be/ID?t=` links.
3. **The kit should detect the environment at install time.** Run a one-shot probe (`youtube_transcript_api <known-id> --format text | head -1`, `curl -sI hn.algolia.com`). If YouTube is blocked (cloud/sandbox), switch the default to the **Gemini YouTube-URL path** when `GEMINI_API_KEY` exists. Otherwise mark video research as "unavailable here" in the report rather than burning retries. Detect HN and Reddit the same way.
4. **Optional keys, in order of value:** `GEMINI_API_KEY` (unblocks video on cloud IPs and is a cheap summarizer), `YOUTUBE_API_KEY` (reliable search), Reddit OAuth app (if approved), Stack Exchange key, Product Hunt token. Never require any of them.
5. **Reddit:** default to web-search snippets. Install `reddit-mcp-buddy` (most recently updated) only when the user provides credentials and Reddit sentiment is central, as with consumer or devtool adoption questions.
6. **Skip by default:** the X API (cost), Discord (inaccessible), local YouTube MCPs (add nothing over scripts), and hosted transcript MCPs (paid; offer only as an opt-in for cloud users without Gemini).
7. **Pin nothing for yt-dlp.** Always `pip install -U yt-dlp` before use, and install Deno alongside it.

## Open questions / risks

- **Live verification gap:** none of the HN, Reddit or YouTube calls could be executed from this sandbox (proxy policy). Someone should re-run the recipes above from a laptop and a cloud VM to confirm the exact 2026 behaviour.
- **YouTube arms race:** PO tokens, JS challenges and IP reputation change monthly. Any non-Gemini path can break without notice. The yt-dlp cadence (weekly releases) is the mitigation.
- **Reddit's March 2027 shutdown** of public Data API access (UNVERIFIED) could kill even the OAuth MCPs. Design Reddit as optional.
- **ToS:** scraping YouTube via residential proxies, or using account cookies, violates YouTube's ToS and risks account bans. Keep it user-opt-in. Product Hunt prohibits commercial use without permission.
- **Gemini YouTube input:** the model name, quotas (8 h/day free) and timestamp accuracy should be re-checked at kit build time. Its output is a model summary, not a verbatim transcript.
- **Signal quality:** much 2026 "how to" content on dev.to/Medium about these very APIs is vendor marketing (proxy and scraper sellers). The kit's report should down-weight vendor-authored sources and favour HN comments, GitHub issues and maintainers.
- The HN Algolia rate limit (10k/hr) and the Dev.to/Lobsters JSON endpoints are from prior knowledge, not confirmed in 2026.

### Sources
- youtube-transcript-api: https://github.com/jdepoix/youtube-transcript-api, https://pypi.org/project/youtube_transcript_api, issue https://github.com/jdepoix/youtube-transcript-api/issues/593
- yt-dlp PO Token Guide: https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide. Cookies plus PO token experience: https://www.nicolas-riquier.com.amigaland.com/notes/ExpSoft_SaveVideos/2026-05-17-bgutil-po-token-integration.html. JS runtime / 403 fix: https://www.videoproc.com/resource/yt-dlp-not-working.htm
- YouTube MCPs: https://github.com/hancengiz/youtube-transcript-mcp, https://github.com/ZeroPointRepo/youtube-mcp, https://mcpservers.org/id/servers/transcriptfetch-mcp, https://mcpservers.org/id/servers/tubetranscript-io-youtube-transcript-mcp
- Gemini video understanding: https://ai.google.dev/gemini-api/docs/video-understanding
- YouTube quota: https://developers.google.com/youtube/v3/determine_quota_cost
- HN API: https://hn.algolia.com/api, MCPs: https://mcpservers.org/servers/cyanheads/hn-mcp-server, https://github.com/wei/hn-mcp-server, https://mcpservers.org/servers/devabdultech/hn-mcp
- Reddit 2026: https://dev.to/tonywangca/why-reddit-blocked-unauthenticated-json-in-2026-and-how-to-still-get-reddit-data-58b9, https://www.redditapis.com/blogs/reddit-json-endpoint-dead-2026, https://ppc.land/reddit-to-halt-public-data-api-access-in-march-2027-as-14-000-apps-register/, https://github.com/jordanburke/reddit-mcp-server
- X pricing: https://docs.x.com/x-api/getting-started/pricing, https://opentermsarchive.org/en/memos/x-replaces-its-dollar200-entry-level-api-plan-with-a-pay-per-use-model/
- Bluesky: https://docs.bsky.app/docs/api/app-bsky-feed-search-posts, https://github.com/bluesky-social/bsky-docs/issues/332
- Product Hunt: https://www.producthunt.com/v2/docs, https://www.producthunt.com/v2/docs/rate_limits/headers
- Stack Exchange quotas: https://apis.io/rate-limits/stackexchange/stackexchange-rate-limits/
- Registry metadata: pypi.org/pypi/<pkg>/json and registry.npmjs.org/<pkg>, fetched 2026-12-10.
