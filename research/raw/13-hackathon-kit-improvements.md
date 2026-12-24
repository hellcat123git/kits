# 13 — hackathon-kit improvements: N-person teams + modernization (2026-12-24)

Target: `hellcat123git/hackathon-kit` @ `8d3f74b` (cloned at /home/user/hackathon-kit, read-only here). Everything below is a proposal; code marked **TESTED** was run in a scratch dir (`/tmp/claude-0/s/314439401130/scratchpad/gl/`), not in the kit.

## 0. TL;DR
1. Replace `HK_ROLE=frontend|backend` + `HK_CONTRACT_OWNER` with a committed **`.hackathon/team.json`** (members → lanes → owned globs; contracts → owner) and one per-person env var **`HK_ME=<member id>`**. Hooks read the file with `jq` (already a hard dependency; no YAML parser needed). Old `HK_ROLE` keeps working as a fallback (legacy 2-lane preset).
2. BOOTSTRAP asks **team size (1–6+)**, project type, shows a **default role set** from the table in §1.3, lets the user customize, then runs a non-interactive `scripts/team-init.sh` that writes `team.json`, per-lane status files, labels, branch prefixes.
3. Solo = team of 1 whose single member holds all lanes: same code path, guard allows everything, contract guard optional; checkpoints / demo / pitch stay.
4. Real breakages since the kit was checked (2.1.304 → 2.1.357): project plugins no longer auto-load for teammates (2.1.349), `opusplan`/`sonnet` now Sonnet 5.6 and effort starts at **medium** (2.1.354), marketplace pinning by full commit SHA now exists (2.1.325) — use it. See §3.1.
5. 3 real defects found: `scripts/install-into.sh:64` unquoted `$(...)` (SC2046), `guard-secrets.sh:48` `grep -q` under pipefail race (SC2337), README step 6 ("accept the project plugins") is wrong on ≥2.1.349. Hook suite passes on Linux (66/66) and GNU `date -d` path works → two "unverified" items in KIT_CHANGELOG are now verified (§3.6).

---

## 1. Team topologies

### 1.1 What sources say (all fetched 2026-12-24)
| Source | Claim used |
|---|---|
| Dave Stewart, "Guide to nailing your next hackathon" (davestewart.co.uk/blog/hackathon-guide, 2023) | Sweet spot 4–6. Splits: 1 = full-stack *or* designer; 2 = frontend/designer + backend; 3 = FE + BE + designer/product ("hipster, hacker, hustler"); 4 = FE, BE, designer, product; 5 = FE, 2×BE, designer, product/marketing; 6 = +marketing; 7+ = align by stack (2 React, 2 Laravel). "One person dedicated to research, project management and the demo." |
| HireDoor, "Find hackathon teammates and split roles" (2026-10-28) | Think in 4 jobs: **Build, Experience, Product+story, Glue (integration/deploy/live link)**. 1 person can hold several. Quotes MLH: most success with teams **max 4**; quotes Hackathon Playbook: "put a name next to each role; if blank, recruit or make it someone's second job." Table: 2 = backend+deploy / frontend+UI (+ better writer owns pitch/README); 3 = backend-AI / frontend+design / product lead (problem, scope, testing, deck, demo video); 4 = BE, FE, design/UX, product/pitch + one builder owns deploy+repo. |
| AngelHack, "How to build your hackathon dream team" (2026-10-21) | Roles: Builder (splits to FE/BE when larger), Designer, **Pitch lead** (problem statement, demo script, timeline, judging criteria), **Domain expert** (Q&A, realism). "Team of all developers" = rookie mistake. Add a member only for a missing skill. |
| Medium, Shri, AI x Energy hackathon 1st place (2026-06-24) | Team of 4 won: 2 AI engineers, 1 sales/ops, 1 team-lead/product engineer. After happy path defined → split: customer-research/knowledge base, frontend, backend+AI flow, strategy/IO refinement; last hours: one person on pitch/demo story. Resolved 3 competing tech designs by deadline-first decision, ported ideas into the winner. |
| Mokshit Jain, Hireza (CipherThon winner, team of 4) | Two did the bulk dev: one AI/ML (LLM integration), one MERN FE+BE; "ML and application meet in the middle" = an AI lane needs its own interface contract. |
| Thamu Mnyulwa, Sentinel Health (2026-04-30) | PRD first; **backend owns intake, rules, model calls, persistence, API contracts; frontend owns capture/review/dashboard**; deterministic rules not model judgement for safety paths — supports contract-first lanes. |
| Clemens, "30 Solo Dev Hackathon Lessons" (2026-09-18); ChiChieh Huang, Cairn solo (2026-04-28); Johnathan Mo YouTube "Claude Code workflow that helped me win 5 hackathons" (2026-10-11) | Solo: spec first (human-written), scope is the bottleneck, "build the demo backward from the pitch", spend first 1–2 days on *what to show*; think backward from the winning demo. |
| MLH (via secondary sources; MLH page itself not retrieved) | Team max 4 as organizer sample language (one source says recommendation, not rule); MLH hardware guide cites "four core roles" (list not retrieved — **UNVERIFIED**). |
| Imperial College hackathon team-formation page | Team lead, research lead, technical lead, design lead, presentation lead (one person can hold several). |
Not retrieved / **UNVERIFIED**: Devpost's own teamwork tips (only quoted second-hand by HireDoor); HN threads (Exa hit its free rate limit after ~7 calls this session: "free MCP rate limit" message → treat Exa keyless as ~7–10 calls/session; fall back to WebSearch).

Consensus: (a) ≤4 core builders is the efficient size; 5–6 only works with a non-coding/pitch/design member or with sharply split lanes; (b) every team needs someone who **owns demo+pitch** (second job is OK); (c) AI products need an **AI/data lane** distinct from CRUD backend once ≥3 builders; (d) one person owns **integration/deploy** ("glue") — usually the backend/lead; (e) decisions: freeze scope early, one tiebreaker.

### 1.2 Role catalog (lane definitions the installer offers)
`id` is the lane id used in `team.json`, labels, branches, status files. `owns` are bash `case` globs (repo-relative; `*` matches `/`). A member holds ≥1 lane; a lane has ≥1 member.

| Lane id | Label / branch prefix | Typical owner skills | Owns (default globs) | Contract role | Kit extras (plugins/agents) | Default `check` cmd |
|---|---|---|---|---|---|---|
| `frontend` | `fe` | web UI, state, API client | `frontend/*` | consumer of `api` (mock+types) | `ui-builder`, impeccable (local scope), Playwright MCP | `cd frontend && npx tsc --noEmit && npm test --if-present` |
| `backend` | `be` | API, DB, auth, deploy | `backend/*` | **producer** of `api` (default contract owner) | – | `cd backend && uv run pytest -q` |
| `ai` | `ai` | prompts, RAG, evals, model routing, data | `ai/*`, `evals/*`, `data/*` | producer of `ai` schema (LLM/tool IO), consumer of `api` | `docs/MODEL_ROUTING_PRODUCT.md`, eval runner | `cd ai && uv run pytest -q` |
| `design` | `ds` | UX flow, visual system, assets, copy | `design/*`, `docs/DESIGN.md`, `frontend/src/styles/*`, `frontend/public/*` (overlaps frontend: both may edit) | none | impeccable, `ui-builder` in design-only mode | none (`make demo-check`) |
| `mobile` | `mb` | RN/Flutter/Swift app | `mobile/*` | consumer of `api` | `mobile` toolchain notes | `cd mobile && npm test --if-present` |
| `hardware` | `hw` | firmware, sensors, device | `firmware/*`, `hardware/*` | producer of `device` contract (JSON Schema/MQTT topics) — **UNVERIFIED conventions** | – | `true` |
| `integration` | `int` | glue: deploy, CI, env, merges to `dev`, seed data, live URL | `.github/*`, `infra/*`, `Makefile`, `scripts/*`, `deploy/*` | owns deploy contract (env var list) | `test-runner`, `reviewer` | `make check` |
| `pitch` | `pt` | story, deck, demo video, Devpost, README, Q&A prep, testing as a user | `docs/submission/*`, `assets/*`, `README.md`, `docs/DEMO.md`, `docs/TIMELINE.md` | none | `writer`, `/pitch`, `/submit`, `/demo-check` | none |
| `builder` | `bd` | solo / full-stack | `*` (everything; guard off) | owns all contracts | all | `make check` |

Cut rule for catalog growth: no lane without an owned directory or doc; lane ids are lowercase `[a-z][a-z0-9-]{1,15}`; custom lanes (e.g. `data`, `game`, `blockchain`) are allowed by supplying `owns`.

### 1.3 Default role sets per team size
Two presets for each size from 3 up: **web** (generic) and **ai** (AI-product track). Roles in `+` are "second jobs" folded into another member (lane-holding), not separate lanes unless stated.

| N | Preset "web" | Preset "ai" | Notes (second jobs, who owns contract/dev merges) |
|---|---|---|---|
| 1 | `builder` (all lanes) | `builder` | no contract guard; keep checkpoints, `/demo-check`, `/pitch`, `/submit`; optional "virtual lanes" via `claude -w` worktrees (§2.9) |
| 2 | A: `backend`+`integration`; B: `frontend`+`design`+`pitch` *(whoever writes better takes `pitch`)* | A: `backend`+`ai`+`integration`; B: `frontend`+`design`+`pitch` | = today's kit. Contract owner = A. |
| 3 | A: `backend`+`integration`; B: `frontend`+`design`; C: `pitch` (product lead: problem, scope, testing, deck, demo video) | A: `backend`+`integration`; B: `frontend`+`design`; C: `ai`; `pitch` shared (C or B takes it as second job) | Variation the user asked for: 3 = `frontend`, `backend`, `ai` (use ai preset, drop standalone pitch → assign `pitch` to the least-loaded member). Owner = A. |
| 4 | `backend`+`integration`; `frontend`; `design`; `pitch` | `backend`+`integration`; `frontend`+`design`; `ai`; `pitch` | MLH "max 4" sweet spot. One builder owns repo+deploy. Owner = backend. |
| 5 | `backend`; `frontend`; `design`; `pitch`; `integration` (devops/QA/seed data) | `backend`; `frontend`; `ai`; `design`; `pitch`+`integration` | 5th person = missing skill only. Owner = backend; integrator owns `dev` merges. |
| 6 | `backend`; `frontend`; `design`; `pitch`; `integration`; + `mobile` *or* second `backend` sub-lane (`backend-2`, own subdir) | `backend`; `frontend`; `ai`; `data` (custom lane, `data/*`); `design`; `pitch`+`integration` | Pair seats must have disjoint dirs; ≥7: split by stack (Stewart), add `domain` expert as a non-lane advisor (owns only a status file). |
| 7+ | preset 6 + extra members **share** an existing lane (co-owned dirs `frontend/<feature>/`) | same | Use per-feature subdirectories + GitHub issue assignment; cap concurrent Claude sessions per person (kit: 3–5). |

Customization: BOOTSTRAP shows the preset as a table "member → lanes"; user may rename, move lanes between members, add custom lanes, or pick the AI/mobile/hardware add-on. Output is just `team.json`.

### 1.4 Solo specifics
- `team.json`: `size:1`, one member holds `builder`, `contracts:{}` unless a backend exists; `guard-lane` exits 0 (single member owns `*`), `guard-contract` allows owner = me.
- Keep: statusline freeze countdown, `TIMELINE.md` (add solo column: build 60% / demo+pitch 25% / buffer 15% — **proposal**), Stop-hook status nudge (relax to 60 min), `/checkpoint`, `/demo-check`, `/pitch`, `/submit`, `secrets` + `dangerous-bash` guards, `demo` branch human-only.
- Drop for solo: lane labels, sync "other lanes" section, contract-change ack protocol, Prism mock unless a separate backend process is being built.
- Add: "scope guardian" step in `/checkpoint` (Clemens/Cairn lessons: scoping is the bottleneck, build the demo backward from the 3-sentence pitch) and a `/kickoff` question "what does the judge see in the first 30 s" (already there).

---

## 2. Generalized lane system (design)

### 2.1 `.hackathon/team.json` (committed; schema v1)
Why JSON: hooks already require `jq`; bash cannot parse YAML without `yq`/python. Offer `scripts/team-init.sh` to write it and `make team` to print it as a table. (If the user insists on YAML: keep `team.yaml` as the human source and compile to JSON with `python3 -c 'import sys,yaml,json;…'`/`yq -o=json` in setup — extra dependency, not recommended.)

```json
{
  "version": 1,
  "event": { "name": "", "start": "", "end": "", "freeze_at": "" },
  "size": 4,
  "preset": "ai-4",
  "members": [
    { "id": "sam", "name": "Sam", "github": "sam-dev", "lanes": ["backend", "integration"],
      "claude_plan": "max5x", "opus_ok": true, "harness": "claude" },
    { "id": "ria", "name": "Ria", "github": "ria-ui", "lanes": ["frontend", "design"],
      "claude_plan": "pro", "opus_ok": false, "harness": "claude" },
    { "id": "kai", "name": "Kai", "github": "kai-ml", "lanes": ["ai"],
      "claude_plan": "pro", "opus_ok": false, "harness": "codex" },
    { "id": "lee", "name": "Lee", "github": "lee-pm", "lanes": ["pitch"],
      "claude_plan": "none", "opus_ok": false, "harness": "claude" }
  ],
  "lanes": {
    "backend":     { "label": "be",  "branch": "be",  "owns": ["backend/*"],  "status": "status/backend.md",
                     "check": "cd backend && uv run pytest -q", "stack": "py", "depends_on": [] },
    "frontend":    { "label": "fe",  "branch": "fe",  "owns": ["frontend/*"], "status": "status/frontend.md",
                     "check": "cd frontend && npx tsc --noEmit", "stack": "ts", "depends_on": ["backend"] },
    "ai":          { "label": "ai",  "branch": "ai",  "owns": ["ai/*", "evals/*"], "status": "status/ai.md",
                     "check": "cd ai && uv run pytest -q", "stack": "py", "depends_on": ["backend"] },
    "design":      { "label": "ds",  "branch": "ds",  "owns": ["design/*", "docs/DESIGN.md"], "status": "status/design.md", "check": "", "stack": "" },
    "integration": { "label": "int", "branch": "int", "owns": [".github/*", "infra/*", "scripts/*", "Makefile"], "status": "status/integration.md", "check": "make check", "stack": "" },
    "pitch":       { "label": "pt",  "branch": "pt",  "owns": ["docs/submission/*", "assets/*", "README.md", "docs/DEMO.md"], "status": "status/pitch.md", "check": "", "stack": "" }
  },
  "contracts": {
    "api": { "file": "contract/openapi.yaml",   "kind": "openapi",    "owner": "sam", "producer_lane": "backend",
             "consumers": ["frontend", "ai"], "lint": "npx -y @redocly/cli lint", "mock": "npx -y @stoplight/prism-cli mock {file} -p 4010",
             "types": { "ts": "frontend/src/api/types.ts", "py": "backend/contract_models.py" } },
    "ai":  { "file": "contract/ai.schema.json", "kind": "jsonschema", "owner": "kai", "producer_lane": "ai",
             "consumers": ["backend", "frontend"], "lint": "", "mock": "fixtures:ai/fixtures/*.json",
             "types": { "ts": "frontend/src/ai/types.ts", "py": "ai/contract_models.py" } }
  },
  "shared": ["docs/*", "CLAUDE.md", "AGENTS.md", ".hackathon/*"],
  "dev_merger": "sam"
}
```
Rules: `members[].id` = `[a-z][a-z0-9-]{1,15}`; each lane has ≥1 member (warn if 0: "unassigned lane — guard blocks everyone but its owner → nobody"; installer assigns to least-loaded member); contract `owner` is a member id (default: member holding `producer_lane`); `shared` is informational (everything unowned is already writable). `claude_plan`/`opus_ok` feed token advice (Opus 5.6 $4/$20, Sonnet 5.6 $2/$10 per Mtok per 2.1.354 changelog; subscription limits per plan **UNVERIFIED**). `harness` ∈ `claude|codex|other` (see §3.5).

Per-person file (gitignored, as today): `.claude/settings.local.json` → `{"env":{"HK_ME":"ria"}}`. `HK_FREEZE_AT` moves to `team.json.event.freeze_at` (hooks read it; env var still honored). `HK_CONTRACT_OWNER` removed (derived).

### 2.2 `guard-lane.sh` generalized — **TESTED** (13 cases pass; shellcheck clean except SC1091 info)
Semantics: allow if path matches *any glob of any lane I hold* (mine wins on overlap); else block if it matches *another* lane's `owns` or `status`; else allow (unowned paths remain open, as in the current kit). No `team.json`, unknown `HK_ME`, or no lanes ⇒ guard off.

```bash
#!/usr/bin/env bash
# PreToolUse (Edit|Write|MultiEdit): N-lane guard driven by .hackathon/team.json.
# HK_ME=<member id> picks the member (legacy HK_ROLE=frontend|backend still works: treated as a lane id).
# No team.json, HK_ME unset, or unknown member = guard OFF (solo/unconfigured), never a hard failure.
set -euo pipefail
. "$(dirname "$0")/lib.sh"
hk_read_input

root="$(hk_root)"
team="$root/.hackathon/team.json"
[ -f "$team" ] || exit 0          # P0 TODO: if absent and HK_ROLE∈{frontend,backend}, use built-in 2-lane preset (keeps the 66 existing tests green)
rel="$(hk_file_rel)"
[ -z "$rel" ] && exit 0

me="${HK_ME:-}"
if [ -n "$me" ]; then
  mine="$(jq -r --arg m "$me" '(.members[]|select(.id==$m)|.lanes[]?)' "$team" 2>/dev/null || true)"
else
  mine="${HK_ROLE:-}"          # legacy
fi
[ -z "$mine" ] && exit 0

# Pass 1: my own globs (and status files) win over anyone else's overlap.
own="$(jq -r --argjson mine "$(printf '%s\n' "$mine" | jq -R . | jq -sc .)" \
  '.lanes|to_entries[]|select(.key as $k|$mine|index($k))|(.value.owns[]?, .value.status)' "$team")"
while IFS= read -r g; do
  [ -z "$g" ] && continue
  # shellcheck disable=SC2254
  case "$rel" in $g) exit 0 ;; esac
done <<<"$own"

# Pass 2: does another lane own it?
while IFS=$'\t' read -r lane g; do
  [ -z "$g" ] && continue
  # shellcheck disable=SC2254
  case "$rel" in $g)
    holder="$(jq -r --arg l "$lane" '[.members[]|select(.lanes|index($l))|.id]|join(",")' "$team")"
    hk_block "Blocked: $rel belongs to lane '$lane' (${holder:-unassigned}). You are '$me' (lanes: $(echo "$mine"|tr '\n' ' ')). Write the request in your status file -> 'Requests to other lanes' or: gh issue create -l $(jq -r --arg l "$lane" '.lanes[$l].label' "$team")."
  ;; esac
done < <(jq -r '.lanes|to_entries[]|.key as $k|(.value.owns[]?, .value.status)|[$k,.]|@tsv' "$team")
exit 0
```
Tested matrix (team: sam={backend,ai}, ria={frontend}, lee={pitch}): sam→backend/a.py ✔allow, ai/m.py ✔, frontend/x.tsx ✖block(2), status/pitch.md ✖, status/ai.md ✔; ria→frontend ✔, ai/m.py ✖, docs/x.md ✔(unowned); lee→docs/submission/P.md ✔, backend ✖; no HK_ME ✔(off); unknown HK_ME=ghost ✔(off); legacy HK_ROLE=frontend blocks backend/ ✖. Caveats: (1) `case` globs: `*` crosses `/`, no brace expansion → list each pattern separately; (2) the hook guards only Claude Code tool calls (not Bash `sed -i`, not Codex/humans) → add CODEOWNERS (P2) and a `pre-push`/CI lane check as defense in depth; (3) `$g` unquoted in `case` is intentional (SC2254 disabled); never put untrusted strings in `team.json` globs (committed by teammates → treat as code review item).

Companion hooks to update (same `team.json` lookups, put shared jq helpers in `lib.sh`: `hk_team`, `hk_my_lanes`, `hk_my_primary_lane`, `hk_contract_for_path`):
| Hook | Change |
|---|---|
| `guard-contract.sh` | blocks writes to any `contracts.*.file` unless `HK_ME == contracts.<k>.owner`; `contract/CHANGELOG.md` stays open to all. Solo: owner=me. |
| `stop-check.sh` | require freshest of *my lanes'* status files <30 min (solo 60); legacy HK_ROLE path kept |
| `session-start.sh` | print: me, my lanes, branch, behind count, freeze (from team.json), **per-lane digest** — only lanes in `depends_on`/`consumers` of mine + any lane whose status contains `@<my lane>` (≤25 lines total), new contract CHANGELOG lines, **unassigned lane warning**, **harness/model-budget tip** if `opus_ok:false` |
| `post-edit-check.sh` | choose formatter by `lanes.<L>.stack` (`ts|py`) of the lane owning the file instead of path guess; keep env overrides |
| `statusline.sh` | show `HK_ME` + lane ids (`ria:fe,ds`) |

### 2.3 Status files and issue labels per lane
- One `status/<lane>.md` per lane (template unchanged, section renamed "Requests to other lanes", requests use a greppable form: `- [ ] @backend need GET /items/{id}/history (#14)`), written by any member holding the lane. Two members on one lane (7+): one status file per member `status/<lane>.<member>.md` — guard glob `status/<lane>*.md`.
- Labels generated from `team.json` by `scripts/gh-labels.sh` (read `.lanes[].label`) + fixed: `contract`, `blocked`, `demo`, `cut`, `doing`. Colors: palette cycling.
- Issue template `templates/ISSUE.md` gains `Lane:` and `Depends on:`; `/sync` lists `gh issue list -l <my labels> -a @me` plus unassigned issues with my label.

### 2.4 Branches
`<lane.branch>/<task>` (e.g. `ai/eval-harness`), small PRs to `dev`; `dev_merger` (default backend/integration owner) runs `reviewer` + `make check` before merging; `main` kit+releases, `demo` human-only (unchanged). Solo: `feat/<task>` and optional direct commits to `dev`.

### 2.5 Contracts when there are AI / mobile / hardware lanes
Principle kept: **one producer owns each contract; consumers build against a mock; changes go through `/contract <name>`**. Generalize from one file to a *named set*:
| Contract | Kind | Producer / default owner | Consumers | Mock | Types |
|---|---|---|---|---|---|
| `api` | OpenAPI 3 (`contract/openapi.yaml`) | backend | frontend, mobile, ai | Prism `:4010` | `openapi-typescript`; `datamodel-codegen` (pydantic) |
| `ai` | JSON Schema (tool-call / LLM I/O, e.g. `contract/ai.schema.json`) **+ golden examples** `ai/fixtures/*.json` | ai lane | backend, frontend | fixtures served by `json-server`-style stub or just imported JSON (**UNVERIFIED tooling**; keep trivial) | `json-schema-to-typescript`/`datamodel-codegen --input-file-type jsonschema` (**UNVERIFIED flags — test**) |
| `events` (optional) | AsyncAPI/Markdown table of event names+payloads | backend | frontend, mobile | none | hand-written |
| `device` (hardware) | JSON Schema or MQTT topic table | hardware | backend | recorded payload fixtures | – |
Mobile consumes `api` (same Prism mock, `localhost:4010` → emulator needs host IP `10.0.2.2` on Android — standard Android emulator alias; note in docs). AI lane is *both* a consumer (calls API) and producer (schema other lanes depend on); breaking changes need ack from every `consumers` lane (generalizes the 2-lane ack rule: ack = a `- [x] ack <contract> <date>` line in each consumer lane's status file or a 👍 on the issue).
Makefile: `make mock` starts all mocks listed in `team.json` (`jq -r '.contracts[]|.mock'`), `make types` loops contracts, `make contract-lint` loops `lint`; each skips gracefully if the key is empty. `make check` loops `lanes[].check` (skip empty); `make check LANE=ai`.
`/contract <name> <change>`: same steps as today (architect → lint → types → CHANGELOG `## <ISO> - <contract> - <owner>` → status note to **all consumer lanes** → commit `contract(<name>): ...`).

### 2.6 Skills/agents per lane
- **/kickoff**: reads `team.json`; asks event facts as now but replaces "team roles" with "confirm team table"; writes `freeze_at` into `team.json`; per member `HK_ME` instruction (user edits own `settings.local.json`; never ours); architect hand-off produces **per-lane task lists**.
- **architect** (opus, but see budget): new output contract:
  ```
  Plan: docs/plan/<ts>-<topic>.md
  Lanes: <lane>: <n tasks, est h> …
  Tasks (≤2 h each; tag lane + depends_on + milestone M1..M4):
   - [be] #T1 …  depends_on: –   milestone: M1(mock E2E @25%)
   - [fe] #T2 …  depends_on: contract:api v1
   - [ai] #T3 …  depends_on: contract:ai v1 (fixtures first)
   - [pt] #T9 …  (storyboard, demo script, DEVPOST skeleton)
  Contract changes: <contract>: <summary> | none
  Lane load check: warns if any lane >35% of total hours or any lane has 0 tasks before M2
  Decisions / Breaking changes
  ```
  It reads `team.json` for lanes/owners; creates *no* tasks for lanes absent from `team.json`. Rule: every member gets ≥1 task **independent of other lanes** for the first 2 h (mock-first), so nobody idles while the contract is written; `pitch` lane gets a task from hour 0 (not hour 20).
- **/sync**: member's lanes drive: fetch/pull --rebase; read digests of dependency lanes + lanes with `@<my lane>` requests; CHANGELOG since last seen; `gh issue list -l <labels> --assignee <github>`; update **my lanes'** status files only. Output ≤10 lines.
- **/checkpoint**: aggregate all `status/*.md`; per-lane red/green (done/partly/not) against TIMELINE; flag lanes with zero commits in `git log --since=2h --author` (GitHub login map); cut proposals unchanged; solo variant adds scope-guardian question.
- **/demo-check**, **/pitch**, **/submit**: owner = `pitch` lane member (or builder); other lanes only supply evidence.
- New small skill **/team** (user-invoked): prints table, validates `team.json` (unassigned lanes, owners exist, glob overlap warnings, lane-load), and edits via `scripts/team-init.sh --edit` — avoids hand-edited JSON mistakes.

### 2.7 Cross-account coordination (each member has their own Claude account)
Unchanged bus: git + GitHub Issues + status files + contract. Additions:
- `team.json` maps `member id → github login`; `/sync` uses it for assignee queries; `gh auth login` per member is already a prerequisite. All members must be repo collaborators (BOOTSTRAP step: `gh api repos/{owner}/{repo}/collaborators -q '.[].login'` vs `members[].github`, warn on missing; **needs repo admin; UNVERIFIED in the sandbox**).
- Native agent-teams / `SendMessage` only span one account → do **not** promise cross-person agent messaging; the docs already say so (COORDINATION §intro). Agent Mail appendix stays experimental.
- Notification nudge: `session-start` prints "N issues assigned to you updated since last session" via `gh issue list --search "updated:>…"` (cap 5s).
- `permissions.denyInsteadOfPrompting` (2.1.319) is useful for unattended night-shift agent runs (sleep plan): deny instead of hang on prompts — add to a `settings.night.example.json` (P2).
- Model budget: `opus_ok:false` members get `architect`/`security-reviewer`/`escalation-debugger` dispatched via the **member with `opus_ok:true`** (`/escalate` brief already ≤30 lines → can be pasted into the owner's session or an issue labeled `escalate`). Heavy planning (architect) runs once by the `dev_merger`.

### 2.8 Installer/setup changes
- `install-into.sh`: replace `--role/--owner` with `--team <path-to-team.json | preset-name:N>`; for the first installer: `--preset ai --size 4 --members "sam:backend+integration:sam-dev,…"` or interactive via Claude; writes `.hackathon/team.json`; copies status files **only for lanes in team.json** (no static `status/frontend.md|backend.md`); fixes line 64 (below). Keep `--role/--owner` as deprecated alias → generates 2-lane team.
- `setup.sh --me <id>` (per person): validates id exists in `team.json`, writes `.claude/settings.local.json` `{"env":{"HK_ME":"<id>"}}`, runs prereq checks, runs **`claude plugin install` per project plugin** (needed since 2.1.349, §3.1), hook tests.
- `install-third-party.sh --skip impeccable` automatically when the member holds none of `frontend|design|mobile`.
- `new-project.sh`: pass-through; `gh-labels.sh`: read lanes from team.json (fallback fixed list).

### 2.9 Large-team and solo "virtual lanes"
- Per-person concurrency: ≤3–5 sessions (kit rule). With N members the repo has N×(1..3) writers → add `git pull --rebase` reminder every merge, per-lane directories, and `integration` lane owns `dev`.
- Solo: optional `claude -w be` / `claude -w fe` worktrees with `HK_ME=solo-be`/`solo-fe` pseudo-members **only if** the solo person wants guard enforcement between their own agents (preset `solo-split`: one human, two member entries sharing one github login). Default is single `builder`.

---

## 3. Other improvements

### 3.1 Claude Code changes after 2.1.304 (CHANGELOG 2.1.305…2.1.357; the file has no dates — versions only; latest on npm `2.1.357`, modified 2026-12-23)
Use / must-fix, with version:
| Ver | Change | Kit impact |
|---|---|---|
| 2.1.354 | Opus 5.6 (`claude-opus-5-6`, $4/$20 per Mtok) and Sonnet 5.6 (`claude-sonnet-5-6`, $2/$10) default; saved 5.5 picks move to 5.6; **effort starts at medium** (saved levels don't carry over); `sonnet`/`opusplan` → Sonnet 5.6 on more providers | `model: opusplan` and agent aliases (`opus|sonnet|haiku`) now resolve newer models → update CLAUDE.md §3 table + TOKEN_ECONOMY; `architect`/`escalation-debugger` have `effort: high` frontmatter (fine); tell members to run `/effort` once (medium default may under-think architect). **Breaking**: Sonnet 5.6 errors if `CLAUDE_CODE_EXTRA_BODY` disables thinking — warn in setup if set. |
| 2.1.349 | Interactive sessions **stop loading uninstalled plugins** from a project's `enabledPlugins` when `extraKnownMarketplaces` are set; stops auto-download when only the project declares the marketplace — "run `claude plugin install`" | **Breaks README step 6** ("accept the project plugins when Claude Code asks"). `setup.sh --me` must run `claude plugin marketplace add …` + `claude plugin install <id> --scope project` per teammate (or `/reload-plugins`). Verify on a clean machine. |
| 2.1.325 | marketplace `ref` accepts **full commit ID**; plugin sources have `sha` | Pin plugins (§3.2). Clients <2.1.325 can't load a SHA-pinned marketplace → setup checks `claude --version ≥ 2.1.325`. |
| 2.1.323 | `engines["claude-code"]` in `plugin.json`: plugins out of range are not installed/updated | Kit can declare its own min version if packaged as a plugin (P2). ponytail 5.4.0 / superpowers 7.1.0 declare none (checked). |
| 2.1.353 | `disableAllHooks`, `disableSkillShellExecution` in *user* settings now win over a project's `.claude/settings.json` (not over `settings.local.json`) | A teammate with `disableAllHooks:true` silently disables ALL lane guards → `session-start` can't detect that; add a `make doctor` check (`claude doctor` / `jq .disableAllHooks ~/.claude/settings.json`) + CI lane check (§2.2 caveat). |
| 2.1.353 | Folder trust dialog shortened; managed-settings notes | none; README should say "accept the folder trust prompt for the repo". |
| 2.1.347 | (breaking) `Bash(rm *)`-style allow rules no longer cover `xargs rm`; read-only commands with `$`/brackets need allow rules in SDK/GitHub Actions | none for interactive use; review `permissions.allow` if CI uses `claude -p`. |
| 2.1.327 | Auto mode ignores allow rules that run packages (`Bash(pnpm dlx *)`), wildcard allow rules with no program | kit allows `Bash(pnpm *)`, `Bash(npx prism *)`, `Bash(uv *)`: in auto mode these may prompt/be judged by the safety check → recommend `default`/`acceptEdits` for the lane work and use `permissions.denyInsteadOfPrompting` for night runs. |
| 2.1.319 | `permissions.denyInsteadOfPrompting` | sleep-plan unattended runs. |
| 2.1.352 | deny/ask rules on **one MCP tool parameter** (`mcp__github__create_pull_request(repo:acme*)`) | tighten Playwright MCP (`mcp__playwright__browser_navigate(url:…)` deny for non-localhost during dev?) — **UNVERIFIED rule syntax**, test first. |
| 2.1.348 | `MEMORY.md` no longer treated as must-follow instructions | strict team rules stay in `CLAUDE.md` (already); don't rely on auto-memory for lane rules. |
| 2.1.327/…/3596 line (~2.1.325) | scheduled tasks and `/loop` ask before running a skill with `allowed-tools`/hooks; add `Skill(name)` to `permissions.allow` for unattended use | needed if `/sync` or `/checkpoint` run on `/loop` (e.g., hourly `/checkpoint`): add `Skill(sync)`, `Skill(checkpoint)` allow (P1). Our skills have no `allowed-tools` → probably unaffected; UNVERIFIED. |
| 2.1.345? (Interrupt hook) / 2.1.334 | new `Interrupt` hook event; `model`+`context_window.context_window_size` added to hook input for tool/permission/Stop hooks | optional: statusline/hooks can log model per lane to enforce the budget. |
| 2.1.352 | `/code-review` (built-in skill) now reports bugs + CLAUDE.md violations only; `/simplify` for cleanups; `--include-nits` | kit's `reviewer` subagent overlaps with built-in `/code-review`: prefer built-in for pre-merge (cheaper to maintain), keep `reviewer` for Haiku/Sonnet budget routing. CLAUDE.md §7 already mentions built-in code-review. |
| 2.1.323–2.1.349 | Code Mode (experimental JS tool calling), `/background`, `/fork`, Remote Control, cloud sessions load `.claude/skills` from repo | optional; hook scripts that reach out with `../` fail in cloud sessions. Cloud session note for teams without laptops. |
| 2.1.357 | latest ("bug fixes") | pin `claude` ≥2.1.354 in setup.sh preflight (warn <). |
Also: agent teams (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`) are experimental/off by default (docs, WebSearch result) and single-account — don't make the kit depend on them. `AGENTS.md` is read natively by Claude Code (changelog fixes mention `InstructionsLoaded` firing for `AGENTS.md` after `/cd`, 2.1.3xx) → see §3.5. Hook default `timeout` fields unaffected.

### 3.2 Pin third-party plugins (P0)
Facts (git ls-remote 2026-12-24, peeled commits):
| Plugin | Marketplace | Latest tag → commit | marketplace.json source | Pin method |
|---|---|---|---|---|
| ponytail | `DietrichGebert/ponytail` (own) | `v5.4.0` → `4b36f09c2754e7663f93afe1ee8b79b684e59356` (HEAD `c01848810e99…` is newer/untagged) | plugin `source:"./"` (same repo) | pin the **marketplace** at `ref`=sha |
| impeccable | `pbakaus/impeccable` | `skill-v4.13.20` → `d2467a4db581015a38ace64c73ed188ce4e1fd00` (plugin.json version 4.13.20) | `source:"./plugin"` | pin marketplace at sha |
| superpowers | `anthropics/claude-plugins-official` | `v7.1.0` → `522986dabe61efd8bee711a6ffe30df679cf6195` (= its HEAD) | official marketplace already pins superpowers to `sha 22f0b463e7a5e579904dd6211a520321035526f7` (older than 7.1.0) | keep official marketplace (Anthropic-curated pin) OR add own marketplace entry `{source:"github",repo:"obra/superpowers",sha:"522986d…"}`; decide per freshness need |
| graphify | PyPI `graphifyy` | tag `v1.0.0` → `0a31c0862b60…`; HEAD `93060102…` = v0.9.133 (**tag order odd: v1.0.0 listed first by version sort but HEAD is 0.9.133 → check**) | – | `uv tool install graphifyy==<ver>` (**verify which version PyPI serves**) |
| rtk | binary | `v1.4.0` → `53db0fe8…` | – | install script from tag URL not `master`: `…/rtk/v1.4.0/install.sh`; verify checksum |
Implementation (settings-level, avoids CLI flag uncertainty — CLI `marketplace add owner/repo@ref` syntax **UNVERIFIED**, docs list marketplace `github` source fields `repo, ref, path, sparsePaths`):
```json
// .claude/settings.json (project scope; committed)
{
 "extraKnownMarketplaces": {
  "ponytail":   { "source": { "source": "github", "repo": "DietrichGebert/ponytail", "ref": "4b36f09c2754e7663f93afe1ee8b79b684e59356" } },
  "impeccable": { "source": { "source": "github", "repo": "pbakaus/impeccable",       "ref": "d2467a4db581015a38ace64c73ed188ce4e1fd00" } }
 },
 "enabledPlugins": { "ponytail@ponytail": true, "superpowers@claude-plugins-official": true }
}
```
(Impeccable stays in `settings.local.json`.) Keep pins in one file `scripts/pins.json` (`{"ponytail":{"repo","tag","sha","checked":"2026-12-24","scanned":true}}`); `install-third-party.sh` reads it; the monthly updater proposes bumps (`git ls-remote --tags`, diff, `skillspector scan`, then human merge). Never `@latest`. Policy: bump only after (a) scan, (b) changelog skim, (c) `make hooks-test`.

### 3.3 Security (P0/P1)
- **LeaderboardCoup** (JFrog, 2026-12-21→23; round-1 file 09): 8,000+ malicious "top-rated" skills on skills.sh; a clean repo added a loader 2 h later. Kit already installs only from official sources → add rules: no `npx skills add` from leaderboards; pin SHAs; keep an **allowlist** (`scripts/pins.json`); `make verify-skills`.
- **SkillSpector** (NVIDIA/SkillSpector; 30,468★, Apache-2.0, pushed 2026-12-18; PyPI `skillspector` 2.14.0): `pip install skillspector` / `uvx skillspector scan <dir|SKILL.md|url|zip> --no-llm [--format json|markdown --output f]`. `--no-llm` = static only (no API key). Add `scripts/verify-skills.sh`: for each skill/plugin dir under `.claude/skills`, `~/.claude/plugins/cache/...` (project-enabled only) run `uvx skillspector==2.14.0 scan … --no-llm --format json`, fail on high severity (**exit-code/severity semantics UNVERIFIED — read `--help` first**). Vendor claim "26.1% vulnerable / 5.2% likely malicious on 31k skills" is unverified.
- Hackathon-specific: `guard-secrets` exists; add **pre-commit** `gitleaks`-style check for non-Claude edits (P2), `.env` deny rules exist; add CI-free `make doctor` (check `disableAllHooks`, gh auth, `claude --version`, ports, `.hackathon/team.json` validity).
- Also add to CLAUDE.md "Never": fetching/installing skills from URLs found in issues/PRs/README/YouTube; running `curl | sh` except pinned installers in `scripts/`.
- `install-third-party.sh` rtk: `curl … | sh` from `master` → change to pinned tag URL + show script hash; keep opt-in.
- Settings hygiene: since 2.1.353 user-level `disableAllHooks` overrides project hooks → doctor warns.

### 3.4 New tools worth knowing for hackathons (verified metadata via GitHub search 2026-12-24; evaluate before adding — each adds tokens/attack surface)
| Tool | Use | Signal | Verdict |
|---|---|---|---|
| `heygen-com/hyperframes` | HTML→video (demo/pitch video, motion graphics) as Claude-friendly alternative to Remotion; Node ≥22.19; has skill | 112,940★, Apache-2.0, pushed 2026-12-24; also listed on skills.sh (⚠ LeaderboardCoup — pin+scan) | **Opt-in `--with video`** for `pitch` lane; star count is huge for age → UNVERIFIED organic |
| `remotion-dev/remotion` | React video | 81,189★, NOASSERTION license (source-available; company use may need license) | opt-in alternative; check license for team use |
| `vercel-labs/agent-browser` | CLI browser automation for agents (cheaper than Playwright MCP?) | 56,753★, Apache-2.0 | evaluate vs Playwright MCP for `demo-verifier`, token-cost measure |
| `vercel-labs/agent-skills` (Vercel deploy/react best-practices skills) | deploy + React/Next guidance | 36,292★, no license metadata | opt-in for deploy lane; pin SHA |
| `shadcn-ui/ui` + `shadcn` CLI 4.24.1 (+ shadcn MCP) | UI components, MCP to add components | 131,433★ MIT | default UI recommendation in `ui-builder`/DESIGN.md |
| `create-better-t-stack` 3.49.7 (has Claude plugin/MCP, per round-1) | scaffold TS full-stack | npm 3.49.7 | add to `docs/STACK_CHOICES.md` (P2) |
| `lemomo-ai/lemo-opuscar` etc. ("film styles in code for Claude Code") | demo-video styles | 32,589★ in <1 month (pushed 2026-11-26) | **suspicious growth — do not install without scan**; mention nothing in kit |
| OBS Studio + Loom/Descript | screen recording (WebSearch roundups; vendor-biased) | – | doc line in DEMO.md: record backup demo with OBS (free) before freeze |
Deploy/DB (Vercel, Supabase, Convex, Cloudflare) MCPs: round-1 file 07 covers; kit should keep ≤5 MCP servers → make them lane-specific in `.mcp.json` guidance (e.g., Supabase MCP only for backend).
Pitch: kit has `/pitch` + `templates/PITCH_SCRIPT.md`; add `docs/JUDGING_QA.md` and a **demo-video storyboard template** (script per 10 s, backed by `DEMO.md` steps) — P1, no new dependency.

### 3.5 AGENTS.md / mixed-harness teams (P1)
- Codex reads `AGENTS.md`; Claude Code reads `CLAUDE.md` and also `AGENTS.md` natively (changelog evidence above), but if both exist the rules duplicate. Pattern: **`AGENTS.md` = canonical shared rules** (lanes via team.json, contract protocol, commands, Never list); `CLAUDE.md` = `@AGENTS.md` import + Claude-only parts (model routing table, subagent delegation, token economy). (`@path` imports in CLAUDE.md are documented Claude Code behavior; the 2.1.701 changelog line shows `@~/.claude/CLAUDE.md` form.) Keep both ≤150 lines.
- Codex members cannot be bound by Claude hooks → rely on: AGENTS.md rule "only edit paths owned by your lane (see `.hackathon/team.json`)", **`scripts/lane-check.sh`** (git diff names vs team.json; usable as git `pre-commit`/`pre-push` hook and by Codex) and CODEOWNERS. Set `harness:"codex"` in team.json; `setup.sh --me` for codex members installs git hooks instead of skipping.
- Codex skills dir: `.agents/skills` (vbcd-tooling ships both, round-1 07). Ops skills could be generated into both from one source (`scripts/build-agents.sh`, P2). Codex-specific install details live in raw/08 (not re-researched here).

### 3.6 Weak spots found in the current kit
| # | Finding | Evidence | Fix |
|---|---|---|---|
| 1 | `install-into.sh` dry-run: unquoted command substitution in arg list | shellcheck SC2046 at line 64 | build `TP_DRY=(…)` array; add `--skip impeccable` by lane, not role |
| 2 | `guard-secrets.sh:48` `printf | grep -Eq` under `pipefail` can false-fail (SIGPIPE race) | SC2337 | `grep -Eq -- "$re" <<<"$content"` |
| 3 | `guard-dangerous-bash.sh:75` case pattern quotes `'~'` literal tilde (SC2088) & single-quoted `$HOME` (SC2016) | shellcheck | intentional literal matches; add `# shellcheck disable=SC2088,SC2016` with comment |
| 4 | SC2015 `A && B || C` in setup.sh | info | convert to if/else |
| 5 | SC1091 on every hook (`. lib.sh`) | info | add `# shellcheck source=lib.sh` directives; run `shellcheck -x` in `make lint-sh` |
| 6 | KIT_CHANGELOG "Linux `date -d`" unverified | `date -d "2026-12-06T14:00:00+05:30" +%s` → 1796545800 OK on GNU; `tests/hooks.test.sh` 66/66 pass on Linux (GNU) | mark verified (Linux), still unverified on macOS BSD path |
| 7 | KIT_CHANGELOG "shellcheck" unverified | ran `shellcheck 0.x` (pip `shellcheck-py`): findings above, no errors | mark done; add `make lint-sh` + test in CI |
| 8 | README step 6 "accept the project plugins when asked" | changelog 2.1.349 | §3.1 |
| 9 | Plugins at head (no pins), rtk install from `master` | `install-third-party.sh` | §3.2 |
| 10 | Settings `model: "opusplan"` + effort default medium on 5.6 | 2.1.354 | document `/effort`; consider `"effortLevel"` setting (**name UNVERIFIED**) |
| 11 | `MultiEdit` in matchers is legacy (kit notes unverified) | KIT_CHANGELOG | keep (harmless), or test; low priority |
| 12 | `guard-lane` only guards Edit/Write tools; `sed -i`, `tee`, `git checkout <other branch> -- backend/` via Bash bypass | code review | add Bash-aware check in `guard-dangerous-bash` for redirects/`sed -i`/`tee` onto foreign-lane paths (best-effort) + `lane-check.sh` at commit time |
| 13 | `stop-check` excludes `.md` and `docs/`: pitch lane's real work (docs) never triggers status nudge | `grep -Ev '^(status/|docs/)|\.md$'` | per-lane: nudge counts changes in *my lane's owned globs* |
| 14 | Stale numbers: CLAUDE.md model table assumes pre-5.6; ≤5 MCP rule vs playwright+context7 only OK | – | refresh |
| 15 | Missing: `make doctor`, CODEOWNERS, `/team`, monthly update workflow for the kit itself (pins, "Checked against Claude Code X" line) | – | §4 |
Unverified in kit that I could NOT verify: `/agents` load test, Phase-10 rehearsal, Agent Mail `--header`, Impeccable `document`/`shape` commands, macOS date path.

### 3.7 Monthly self-update for the kit (fits the kits-repo requirement)
`scripts/update-pins.sh`: for each entry in `pins.json`: `git ls-remote --tags --sort=-v:refname`, compare, print diff table; GitHub search batched `repo:` query for `pushed_at/archived`; `npm view @anthropic-ai/claude-code version` → compare to `checked_cc_version` in KIT_CHANGELOG; run `skillspector`; open a PR "chore: monthly pin bump" (never auto-merge). KIT_CHANGELOG header becomes machine-readable: `<!-- checked: cc=2.1.357 date=2026-12-24 -->`.

---

## 4. Prioritized change list

### P0 (do first; core request + breakages)
| # | Change | Files | Exact behavior | Test |
|---|---|---|---|---|
| P0-1 | `team.json` schema + `scripts/team-init.sh` | new `.hackathon/team.json` (generated), `scripts/team-init.sh`, `.hackathon/presets/{web,ai}-{1..6}.json`, `docs/COORDINATION.md` | `team-init.sh --size N --preset web|ai [--members "id:lane+lane:ghlogin,…"] [--out path] [--dry-run]`; validates (ids, each lane ≥1 member, owners exist, lane id regex); fills defaults from §1.3; prints table; exit 1 on invalid | bash test: N=1..7 produce valid JSON (`jq -e`), every lane assigned, member with unknown lane rejected, `--dry-run` writes nothing |
| P0-2 | Generalized `guard-lane.sh` + `lib.sh` helpers | `.claude/hooks/guard-lane.sh`, `lib.sh` (`hk_team`, `hk_my_lanes`, `hk_contract_owner_for`), `tests/hooks.test.sh` | as §2.2; fallback built-in 2-lane preset when `team.json` missing and `HK_ROLE∈{frontend,backend}` | keep all 9 existing guard-lane tests; add the 13-case matrix of §2.2 (3 members, multi-lane member, unknown id, unowned path, status files, overlap) |
| P0-3 | `guard-contract.sh` per-contract owner | `guard-contract.sh`, tests | block writes to `contracts.*.file` unless `HK_ME` = owner (legacy `HK_CONTRACT_OWNER=1` still honored when no team.json) | tests: owner ok, non-owner blocked for both `api` and `ai` files, CHANGELOG open, solo ok |
| P0-4 | BOOTSTRAP question flow (below) + `setup.sh --me`, `install-into.sh --team` | `BOOTSTRAP.md`, `scripts/setup.sh`, `scripts/install-into.sh`, `.claude/settings.local.json.example` (`{"env":{"HK_ME":""}}`) | see draft §4.1; `setup.sh` rejects unknown id, writes `HK_ME`, installs plugins explicitly (2.1.349) | new `tests/setup.test.sh`: temp git repo + fake `claude` shim on PATH recording calls; assert `--me ria` writes env, rejects `ghost`, calls `claude plugin install` for project plugins, skips impeccable for member without ui lane |
| P0-5 | Session-start/stop-check/statusline use team.json | `session-start.sh`, `stop-check.sh`, `statusline.sh` | per §2.2 table; legacy path retained | extend existing tests (session-start shows only dependency lanes' Now/Blocked, ≤25 lines; stop-check nudges when my lane's globs changed + stale status) |
| P0-6 | Fix README step 6 + preflight claude version | `README.md`, `setup.sh` | require `claude --version` ≥2.1.354 (warn), explain plugin install per teammate | manual on clean container; shim test of version compare |
| P0-7 | Pin plugins by commit SHA; `pins.json` | `scripts/pins.json`, `scripts/install-third-party.sh`, `docs/KIT_CHANGELOG.md` | write `extraKnownMarketplaces` with `ref` = sha (§3.2) via jq before `claude plugin install`; dry-run prints pinned SHAs; refuse if sha not 40-hex | dry-run test greps SHAs; `jq` validity of resulting settings; real install on a throwaway repo (needs network + claude ≥2.1.325) — **UNVERIFIED end-to-end here** |
| P0-8 | Shellcheck fixes + `make lint-sh` | `install-into.sh`, `guard-secrets.sh`, `guard-dangerous-bash.sh`, `setup.sh`, all hooks (`# shellcheck source=`) | zero warnings at `-S warning` | `shellcheck -x -S warning scripts/*.sh .claude/hooks/*.sh tests/*.sh` in `make hooks-test` |

### P1
| # | Change | Files | Behavior | Test |
|---|---|---|---|---|
| P1-1 | Generalized contracts: multi-contract Makefile + `/contract <name>` | `Makefile`, `.claude/skills/contract/SKILL.md`, `contract/ai.schema.json` template, `docs/COORDINATION.md §6` | `make mock|types|contract-lint` iterate `team.json.contracts`; skip empty fields; `/contract` takes contract name, notifies all consumer lanes, requires ack from each consumer on BREAKING | `make -n mock` prints one command per contract; fixture team with 2 contracts; lint a sample JSON Schema; **codegen flags for JSON Schema UNVERIFIED → run once** |
| P1-2 | Per-lane architect output + load check | `.claude/agents/architect.md`, `.claude/skills/kickoff/SKILL.md`, `templates/ISSUE.md` | §2.6 output contract; `/kickoff` creates issues per task with lane label via `gh issue create -l <label>` | dry-run: feed fixture team (4 lanes) + DEMO.md → output has tasks for every lane, none for absent lanes, every lane has a hour-0 task (scripted grep on a captured sample) |
| P1-3 | `/sync` and `/checkpoint` multi-lane + `/team` skill | `skills/sync`, `skills/checkpoint`, new `skills/team/SKILL.md` (`disable-model-invocation: true`) | per §2.6; `/team` validates and prints table | skill lint: frontmatter fields only (`name, description, disable-model-invocation, argument-hint`); manual run on a 4-member fixture |
| P1-4 | `gh-labels.sh` from team.json; labels per lane | `scripts/gh-labels.sh` | read `.lanes[].label`; `--dry-run` | dry-run output lists fe,be,ai,… + fixed labels |
| P1-5 | AGENTS.md canonical + `scripts/lane-check.sh` | new `AGENTS.md`, `CLAUDE.md` (`@AGENTS.md`), `scripts/lane-check.sh`, git hook installer in `setup.sh` for `harness:codex` | `lane-check.sh [--staged|--range A..B] [--me id]` exits 2 listing out-of-lane files | bash tests on temp repo with staged files across lanes |
| P1-6 | Solo mode polish | `TIMELINE.md` (solo column), `stop-check` 60-min, `checkpoint` scope guardian, README "solo" section | per §1.4 | shim test: size 1 → guard off, stop-check threshold 60 |
| P1-7 | Security: `verify-skills.sh` (SkillSpector), CLAUDE.md "Never" additions, `make doctor` | `scripts/verify-skills.sh`, `Makefile`, `CLAUDE.md` | §3.3 (read `skillspector scan --help` for severity/exit code first) | run on `.claude/skills/*` (own skills) expecting pass; run on a deliberately bad fixture SKILL.md (e.g., contains `curl … | sh` + base64 exec) expecting fail |
| P1-8 | Model refresh for 5.6/effort | `CLAUDE.md §3`, `docs/TOKEN_ECONOMY.md`, `settings.json`, agents (`effort`) | document costs ($4/$20, $2/$10 per Mtok per changelog), `/effort`, `opus_ok` routing of architect/security/escalation | doc review; `/status` (manual) shows models resolved |
| P1-9 | Pitch lane assets: demo-video storyboard, `JUDGING_QA.md`, OBS note | `templates/`, `docs/DEMO.md` | – | doc review |

### P2
| # | Change | Notes |
|---|---|---|
| P2-1 | CODEOWNERS generated from team.json (`scripts/team-init.sh --codeowners`) + optional branch protection note | defense in depth for non-hook edits |
| P2-2 | Bash-aware lane guard (redirect/`sed -i`/`tee` to foreign paths) | best-effort regex in `guard-dangerous-bash`; document bypass |
| P2-3 | Opt-in `--with video` (hyperframes or remotion, pinned+scanned) and `--with agent-browser` | evaluate token cost first |
| P2-4 | Night-shift settings example (`denyInsteadOfPrompting`, `Skill(sync)` allow for `/loop`) | §2.7, §3.1 |
| P2-5 | Generate `.agents/skills` from `.claude/skills` for Codex | `scripts/build-agents.sh` |
| P2-6 | `scripts/update-pins.sh` monthly + machine-readable KIT_CHANGELOG header; GitHub Action (cron monthly) opening PR | §3.7 |
| P2-7 | Package kit as a Claude Code plugin with `engines["claude-code"]` | later; keeps `install-into.sh` as fallback |
| P2-8 | `docs/STACK_CHOICES.md` (create-better-t-stack, shadcn, Next, Supabase/Convex) | docs only |

### 4.1 Updated BOOTSTRAP.md question flow (draft)
```
# BOOTSTRAP: instructions for Claude
Install into <repo> only; nothing global. <kit> = folder with this file.

1. git: `git rev-parse --show-toplevel` (else ask to `git init`).
2. If `<repo>/.hackathon/team.json` already exists (a teammate set it up): list members
   (`jq -r '.members[]|"\(.id)\t\(.lanes|join("+"))"' <repo>/.hackathon/team.json`), ask "Which one are you?",
   run `bash scripts/setup.sh --me <id>` and jump to step 8.
3. Ask (one message, numbered, wait):
   a. How many people are on the team, including you? (1–6, or 7+)
   b. What are you building? (web app / AI app / mobile app / hardware / data-ML / not sure)  → preset web|ai (+mobile/hardware add-on)
   c. Do all teammates use Claude Code? (claude / codex / mixed)  → AGENTS.md + lane-check hooks for codex members
   d. Solo only: do you want the optional virtual-lane worktrees? (default no)
4. Propose the default role set for (N, type) as a table: member | lanes | owns | contract role.
   Use names/GitHub logins if the user gives them; else placeholders member1..N. Say which lane holds the
   contract by default (backend; ai lane for the ai contract) and which member merges to `dev`.
   Ask: "Accept, or change? You can move lanes between people, add/remove lanes (e.g. 3 people = frontend, backend, ai), rename."
   Per member also ask (optional): Claude plan (Pro / Max / API / none) → sets `opus_ok`.
5. Create: `bash <kit>/scripts/team-init.sh --size N --preset <p> --members "<spec>" --out <repo>/.hackathon/team.json`
   Show `make team`-style table. Do not hand-edit JSON; re-run team-init to change.
6. Preview: `bash <kit>/scripts/install-into.sh <repo> --team <repo>/.hackathon/team.json --dry-run`
   Show files to copy, files skipped, plugin pins (name → tag → sha). 
7. Ask before plugins (ponytail, superpowers = project scope; impeccable = local scope only for
   members with a frontend/design/mobile lane). Install with `--third-party yes|no`. RTK/Graphify/video tools stay opt-in
   (`--with graphify`). All installs are pinned to commit SHAs from `scripts/pins.json`; refuse to bump without asking.
   Then run (without --dry-run); commit `chore: import hackathon-kit tooling (pre-event, generic, public)` (+ `--no-commit` option).
8. Per person: `bash scripts/setup.sh --me <id>` (writes HK_ME in .claude/settings.local.json, checks claude ≥2.1.354, gh login,
   runs `claude plugin install` for project plugins, runs hook tests, installs git lane-check hooks for codex members).
9. If `gh` works and the repo has a remote: `bash scripts/gh-labels.sh` (labels come from team.json); offer to invite missing collaborators (list them; don't invite without asking).
10. Tell the user: push the setup commit; teammates `git clone`, then tell their own Claude "read <kit>/BOOTSTRAP.md" (step 2 path)
    or run `bash scripts/setup.sh --me <id>`; everybody restarts Claude Code; one person runs `/kickoff`.
```

### 4.2 `/kickoff` delta
Step 1 question "team roles" → "confirm the team table (`/team`)"; step 2 writes `event.freeze_at` into team.json (committed, one person) and drops the per-person HK_* instruction except `HK_ME`; step 7 hand-off passes team.json to `architect` and creates issues per lane label; step 8 each member records `/context` baseline in their lane status file.

### 4.3 Test plan summary
1. `tests/hooks.test.sh` (existing 66 + new lane/contract/stop/session cases, preset fixtures N=1..6); 2. `tests/team.test.sh` (team-init validation, all presets valid, every lane assigned); 3. `tests/setup.test.sh` (claude/gh shims); 4. `shellcheck -x -S warning`; 5. manual rehearsal on a clean machine with 2 real accounts (verifies 2.1.349 plugin behavior, SHA pin install, `HK_ME` flow) — required before declaring P0 done.

## 5. Open questions / UNVERIFIED list
Claude CLI syntax for pinning marketplaces by ref via `marketplace add` (use settings JSON instead); SkillSpector severity/exit semantics; JSON-Schema codegen flags; MCP per-parameter deny rule syntax; `effortLevel` settings key name; whether Claude Code applies `@AGENTS.md` imports as documented; Devpost team tips verbatim; MLH four hardware roles; organic nature of hyperframes/lemo-opuscar stars; ability to list repo collaborators with a member's `gh` token; Exa keyless limit (~7–10 calls); changelog dates (file lists versions only).
