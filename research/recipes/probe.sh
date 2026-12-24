#!/usr/bin/env bash
# probe.sh - one cheap call per research channel; prints OK/BLOCKED table, writes access.md. Needs bash, curl, jq.
OUT="${1:-access.md}"; T=15; MCPH=(-H "Content-Type: application/json" -H "Accept: application/json, text/event-stream")
rows=()
chk() { # name, ok(0/1), detail
  local s=BLOCKED; [ "$2" = 1 ] && s=OK; rows+=("$1|$s|$3"); printf '%-22s %-8s %s\n' "$1" "$s" "$3"; }
code() { curl -s -m $T -o /dev/null -w '%{http_code}' -A 'Mozilla/5.0' "$@"; }
jqs() { curl -s -m $T "$1" | jq -r "$2" 2>/dev/null; }
mcp() { curl -s -m 30 "$1" "${MCPH[@]}" -d "$2" | sed -n 's/^data: //p' | head -1; }

n=$(jqs "https://api.github.com/search/repositories?q=repo:sahat/hackathon-starter" '.items[0].stargazers_count')
chk github-search "$([ -n "$n" ] && [ "$n" != null ] && echo 1)" "stars=$n (limit 30/min)"
n=$(jqs "https://api.github.com/search/code?q=filename:SKILL.md+hackathon&per_page=1" '.total_count')
chk github-code-search "$([ -n "$n" ] && [ "$n" != null ] && echo 1)" "total=$n"
c=$(code https://raw.githubusercontent.com/sahat/hackathon-starter/HEAD/README.md); chk github-raw "$([ $c = 200 ] && echo 1)" "http=$c"
t=$(git ls-remote --tags --sort=-v:refname https://github.com/anthropics/claude-code 2>/dev/null | head -1 | awk '{print $2}')
chk git-ls-remote/clone "$([ -n "$t" ] && echo 1)" "latest ref=$t"
c=$(code https://api.github.com/repos/sahat/hackathon-starter); chk github-repo-api "$([ $c = 200 ] && echo 1)" "http=$c (expected 403)"
c=$(code https://github.com/sahat/hackathon-starter); chk github-html "$([ $c = 200 ] && echo 1)" "http=$c (use r.jina.ai or exa fetch)"
n=$(jqs "https://hn.algolia.com/api/v1/search?query=claude&tags=story&hitsPerPage=1" '.nbHits')
chk hn-algolia "$([ -n "$n" ] && [ "$n" != null ] && echo 1)" "nbHits=$n"
r=$(mcp https://mcp.deepwiki.com/mcp '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | jq -r '[.result.tools[].name]|join(",")' 2>/dev/null)
chk deepwiki-mcp "$([ -n "$r" ] && echo 1)" "tools=$r"
r=$(mcp https://mcp.exa.ai/mcp '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | jq -r '[.result.tools[].name]|join(",")' 2>/dev/null)
chk exa-mcp "$([ -n "$r" ] && echo 1)" "tools=$r"
c=$(code https://r.jina.ai/https://example.com); chk jina-reader "$([ $c = 200 ] && echo 1)" "http=$c (20 rpm keyless)"
c=$(code https://s.jina.ai/test); chk jina-search "$([ $c = 200 ] && echo 1)" "http=$c"
c=$(code "https://www.youtube.com/results?search_query=claude+code"); chk youtube-web "$([ $c = 200 ] && echo 1)" "http=$c (yt-dlp search ok; subs 429; use exa fetch for transcripts)"
c=$(code https://registry.npmjs.org/express/latest); chk npm-registry "$([ $c = 200 ] && echo 1)" "http=$c"
c=$(code https://api.npmjs.org/downloads/point/last-month/express); chk npm-downloads "$([ $c = 200 ] && echo 1)" "http=$c"
c=$(code https://pypi.org/pypi/yt-dlp/json); chk pypi-json "$([ $c = 200 ] && echo 1)" "http=$c"
c=$(code "https://registry.modelcontextprotocol.io/v0/servers?limit=1"); chk mcp-registry "$([ $c = 200 ] && echo 1)" "http=$c"
c=$(code "https://huggingface.co/api/models?limit=1"); chk huggingface "$([ $c = 200 ] && echo 1)" "http=$c"
c=$(code "https://www.reddit.com/r/ClaudeAI/top.json?t=month"); chk reddit "$([ $c = 200 ] && echo 1)" "http=$c"
c=$(code "https://dev.to/api/articles?per_page=1"); chk devto "$([ $c = 200 ] && echo 1)" "http=$c"
{ echo "# access.md (probed $(date -u +%F))"; echo "| channel | status | detail |"; echo "|---|---|---|"; for r in "${rows[@]}"; do echo "| ${r//|/ | } |"; done; } > "$OUT"
