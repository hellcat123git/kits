# Lane file template (`research/<slug>/lanes/<lane>.md`)

```
# Lane: <name>        Run: <date>   Calls used: <n>/<budget>
## Questions
- Q1 <text> — answered | contradicted | unknown
## Queries run
- <channel>: <exact query>  → <n results, useful?>
## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
## Findings (each with a source)
- <claim> [S3]
## Counter-evidence / problems found
## Gaps and suggested depth checks
## Sources
- S1 <url> — <type: repo|docs|blog|video|forum|registry> — <date seen> — <how obtained: api|search-snippet|fetch>
```
Also append one JSON line per source to `research/<slug>/sources.jsonl`:
`{"id":"S1","url":"...","type":"repo","lane":"oss","seen":"2026-12-24","via":"api"}`

**Return to the lead (max 300 words):** top 3-5 findings with source ids, the candidate shortlist, gaps.
