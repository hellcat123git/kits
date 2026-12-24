#!/usr/bin/env bash
# usage: ghmerge.sh "q1" "q2" ... ; each q is a narrow GitHub repo-search query (spaces ok). Merges+dedupes, ranks by stars.
for q in "$@"; do
  curl -s -G "https://api.github.com/search/repositories" --data-urlencode "q=$q" -d per_page=30 -d sort=stars
  sleep 2   # search limit = 30 req/min
done | jq -s '[.[].items[]?]|group_by(.full_name)|map(.[0])|sort_by(-.stargazers_count)|.[]
  |{r:.full_name,s:.stargazers_count,p:.pushed_at[0:10],a:.archived,l:.license.spdx_id,d:(.description//""|.[0:90])}' -c
