# learning/codebase-journal.md format
```md
# Codebase journal: <repo>
## Goal
- Need to: <fix bugs in billing / add API endpoints / review PRs>
- Background: <languages, frameworks they know>
## Map (their words)
- <module>: <one line>
## Paths traced
- <request/command>: entry `src/server.ts:40` → `routes/orders.ts:12` → `services/orders.ts:88` → DB
## Confident (can explain and apply; date + evidence)
- Request routing (2026-12-24, traced and explained back)
## Learning (partial; what's unclear)
- Auth middleware: unsure where the session is refreshed
## To explore
- Background jobs
## Open questions
- [ ] Why are prices stored in cents in one table and decimals in another?
- [x] Where are migrations? **Answer**: `db/migrations`, run by `make migrate`
## Sessions
### 2026-12-24
- Traced: POST /orders. Struggled: middleware order (rung 3). Next: trace the refund job.
```
