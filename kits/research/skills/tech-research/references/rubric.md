# Repo scoring rubric

`gh-scout.sh score` computes the mechanical part from one search hit per repo:
- **recency** (pushed): <30d = 3, <90d = 2, <365d = 1, older = 0
- **velocity** (stars per month since creation): >500 = 3, >100 = 2, >10 = 1, else 0
- **license**: MIT/Apache/BSD/ISC = 3, MPL/LGPL = 2, GPL/AGPL/other = 1, none = 0
- `mech_score` = recency + velocity + license (0-9), plus `flags`

You add **fit** (0-3, weight x2) from the description + README head:
3 = does what the brief needs, 2 = most of it, 1 = adjacent/partial, 0 = not relevant.

**Total = 2 x fit + mech_score** (0-15). Rank by total; break ties by recency.

Optional depth checks for finalists only: commits/PRs in last 90 days
(`gh search commits/issues` with a token), contributors (bus factor), latest release/tag date
(`gh-scout.sh tags`), open security advisories, issue response time.

## Hard drops
- `ARCHIVED` (unless it is the canonical reference: then "reference only")
- `STALE_18M` (no push in 18 months) unless it is a finished, stable library
- `NO_LICENSE` when code reuse is intended: label "reference only", never copy code

## Fake / inflated stars: red flags
- `LOW_FORKS`: over 1k stars with forks/stars under 0.02
- `YOUNG_HIGH_STARS`: under 60 days old with over 5k stars and no known org behind it
- thousands of stars, almost no issues or contributors
- README mostly links, ads or "star this repo"; releases that ship opaque binaries
- marketplace/leaderboard rank (skills.sh etc.) is NOT a quality signal: leaderboards were gamed in Dec 2026

## Labels (always give one)
- **use as dependency**: maintained, licensed, fits; pin a version or SHA
- **fork base**: good start, needs changes; check license allows it
- **reference only**: learn from it, copy no code (no license, archived, abandoned, or too big)
