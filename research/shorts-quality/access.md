# access.md (probed 2026-12-24)
| channel | status | detail |
|---|---|---|
| github-search | OK | stars=35262 (limit 30/min) |
| github-code-search | OK | total=11232 |
| github-raw | OK | http=200 |
| git-ls-remote/clone | OK | latest ref=refs/tags/v2.1.358 |
| github-repo-api | BLOCKED | http=403 (expected 403) |
| github-html | BLOCKED | http=403 (use r.jina.ai or exa fetch) |
| hn-algolia | OK | nbHits=22397 |
| deepwiki-mcp | OK | tools=ask_wiki_question,read_wiki_contents,read_wiki_structure |
| exa-mcp | OK | tools=web_search_exa,web_fetch_exa |
| jina-reader | OK | http=200 (20 rpm keyless) |
| jina-search | BLOCKED | http=000 |
| youtube-web | OK | http=200 (yt-dlp search ok; subs 429; use exa fetch for transcripts) |
| npm-registry | OK | http=200 |
| npm-downloads | BLOCKED | http=000 |
| pypi-json | OK | http=200 |
| mcp-registry | OK | http=200 |
| huggingface | OK | http=200 |
| reddit | BLOCKED | http=000 |
| devto | BLOCKED | http=000 |

## Added 2026-12-24 (shorts-quality)
- Video files: BLOCKED (googlevideo.com). Watching = `tools/storyboard.sh <id> <dir>`: storyboard sheets (5x5 frames per
  sheet; interval = duration / (sheets*25), ~1 s for Shorts; Shorts frames 50x90, long-form 160x90) + metadata +
  English auto-captions (.vtt). Read the sheets as images. Works today.
- Exa free tier rate-limited: space calls; WebSearch tool is an alternative.
- Blocked: support.google.com, developers.google.com, kurzgesagt.org, www.43frames.com, arxiv.org (try export.arxiv.org /
  alphaxiv / semantic scholar API once; if blocked, use abstracts from search).
