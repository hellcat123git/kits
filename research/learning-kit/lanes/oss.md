# Lane: oss        Run: 2026-12-24   Calls used: ~12/12 (tool invocations, several batched several requests)

## Questions
- Q1 FSRS libraries and plain-text card formats — answered
- Q2 Quiz/exercise formats and auto-checkable exercises — partly (exercise structure answered; no multiple-choice library or format surveyed)
- Q3 Codebase onboarding tools usable offline — answered
- Q4 Learning MCP servers — answered ("spaced repetition" returned nothing; "tutor"/"quiz" hits looked like hosted services, not opened)

## Queries run
- npm/pypi: ts-fsrs, @open-spaced-repetition/binding, srs-kit, repomix, fsrs, genanki, gitingest, aider-chat -> useful
- mcp-registry: anki / flashcard / spaced repetition / tutor / quiz -> anki, flashcard useful
- gh search: markdown flashcards format / markdown spaced repetition cli / anki mcp / codebase tour generator / codebase onboarding tool / exercism style exercises generator -> anki mcp useful, rest thin
- gh meta/tree; deepwiki (codetour, rustlings, obsidian-spaced-repetition, repomix; exercism/problem-specifications not indexed); docs fetch (Anki); exa (Mochi)

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| py-fsrs (PyPI `fsrs` 6.3.4, 2026-11-29) | https://github.com/open-spaced-repetition/py-fsrs | FSRS scheduler; Python >=3.10; only runtime dep typing-extensions (optimizer extra is heavy) | 550 | 2026-11-29 | MIT | 3 | dependency (optional) | OS1 |
| ts-fsrs 5.4.2 / 6.0.1 | https://github.com/open-spaced-repetition/ts-fsrs | 5.4.2: no deps, Node >=20. 6.0.1: Node >=24, depends on srs-kit 1.0.1 (BSD-3) | 928 | 2026-12-24 | MIT | 3 | dependency (pin 5.4.2) or vendor | OS2 |
| fsrs-rs | https://github.com/open-spaced-repetition/fsrs-rs | Rust scheduler + optimizer; Node binding @open-spaced-repetition/binding 0.6.3 (MIT) | 481 | 2026-12-21 | BSD-3-Clause | 1 | reference only (needs build/native) | OS3 |
| Obsidian spaced-repetition syntax | https://github.com/st3v3nmw/obsidian-spaced-repetition | `Q::A`, `Q:::A`, `?`/`??`, `==cloze==`, `#flashcards` tags | 2644 | 2026-12-23 | MIT | 3 | reference only (adopt syntax) | OS4 |
| Anki text import | https://docs.ankiweb.net/importing/text-files.html | TSV/CSV with `#separator`, `#deck`, `#tags column`, `#guid column` headers (2.1.54+) | n/a | n/a | docs | 3 | reference only (export target) | OS5 |
| Mochi markdown import | https://www.mochi.cards/docs/import-and-export/importing/ | one file split by chosen delimiter; `---` separates sides | n/a | n/a | docs | 2 | reference only | OS6 |
| genanki 0.13.1 (2023-11-12) | https://github.com/kerrickstaley/genanki | builds .apkg from Python | 2847 | 2024-12-30 | MIT | 1 | reference only (TSV is enough) | OS7 |
| losrs | https://github.com/blin/losrs | terminal SRS over markdown cards | 14 | 2026-05-03 | MIT | 1 | reference only | OS8 |
| rustlings format | https://github.com/rust-lang/rustlings | `info.toml` + exercise files with TODO, hints, tests; third-party sets supported | 65155 | 2026-12-07 | MIT | 3 | reference only (copy the structure) | OS9 |
| exercism/python layout | https://github.com/exercism/python | per exercise: .docs/instructions.md, .meta/(config.json, example.py, tests.toml), stub, test file | 2578 | 2026-12-24 | MIT | 3 | reference only | OS10 |
| CodeTour `.tour` format | https://github.com/microsoft/codetour | JSON: title, steps[] (description, file, line, pattern); hand-editable; playback needs VS Code | 4614 | 2026-05-05 | MIT | 2 | reference only (optional output) | OS11 |
| repomix (npm 1.19.0) | https://github.com/yamadashy/repomix | local repo packing; `--compress` keeps signatures; `--skill-generate` | 30102 | 2026-12-23 | MIT | 2 | dependency (optional) | OS12 |
| gitingest (PyPI 0.3.1) | https://github.com/coderamp-labs/gitingest | repo to prompt digest | 16405 | 2026-12-23 | MIT | 1 | reference only (overlaps repomix) | OS13 |
| @ankimcp/anki-mcp-server 0.28.1 | https://github.com/ankimcp/anki-mcp-server | MCP: review, notes, decks; Node >=22.12 | 625 | 2026-12-18 | MIT | 2 | dependency (opt-in --with-mcp) | OS14 |
| nailuoGG/anki-mcp-server (0.1.8) | https://github.com/nailuoGG/anki-mcp-server | MCP via AnkiConnect | 259 | 2026-12-11 | none detected | 0 | reference only | OS15 |
| flashcards-open-source-app MCP 1.24.0 | https://github.com/kirill-markin/flashcards-open-source-app | remote hosted MCP; repo license/stars not checked | UNVERIFIED | UNVERIFIED | UNVERIFIED | 0 | reference only (hosted, not offline) | OS16 |

## Findings (each with a source)
- ts-fsrs 6.0.x (first 6.0.0 on 2026-10-28) raised the floor to Node >=24 and added a dependency; 5.4.2 is dependency-free on Node >=20 [OS2].
- py-fsrs is the smallest runtime footprint for a Python script, but still needs a pip install [OS1].
- Obsidian plugin stores scheduling inline as `<!--SR:!date,interval,ease-->`, which is ease-based, not FSRS state; adopt the card syntax only and keep FSRS state in a separate file (the second part is inference) [OS4].
- Anki `#guid column` lets a card keep a stable id across re-exports (use for updates is inference) [OS5].
- Rustlings pass = build, tests, clippy, run; hints and TODO markers are validated by `rustlings dev check` [OS9]. A kit can use the same "failing test the learner makes pass" contract with any language's test runner (inference).
- Exercism keeps a reference solution in .meta next to the stub and tests [OS10]; in a kit the agent should verify tests pass on the reference before giving the exercise (inference).
- CodeTour JSON can be written by an agent and read as plain text offline [OS11].
- Repomix runs locally; remote repos and install need network [OS12]. The PyPI package named `repomix` (0.5.0) is a different package from npm repomix 1.19.0 by version line; do not use it without checking [OS12].

## Counter-evidence / problems found
- DeepWiki is a hosted service, so it does not meet the offline constraint (inference).
- Anki MCP servers need Anki running/AnkiConnect or its add-on, so they cannot be a core requirement (inference from descriptions) [OS14][OS15].
- CodeTour last push 2026-05-05 [OS11].
- genanki last PyPI release 2023 [OS7].

## Gaps and suggested depth checks
- No multiple-choice quiz format or library surveyed (GIFT, Moodle XML, QTI seen only in registry descriptions). A plain markdown format in the kit is likely enough (inference).
- No dedicated offline repo-tour generator of note found; aider repo map not examined (PyPI aider-chat 0.86.2, 2026-02-12, license not reported).
- Vendoring ts-fsrs: bundle file size not measured (6.0.1 unpacked 847585 bytes).
- Exercise layouts for languages other than Rust/Python not checked.

## Sources
- OS1 https://github.com/open-spaced-repetition/py-fsrs — repo — 2026-12-24 — api
- OS2 https://github.com/open-spaced-repetition/ts-fsrs — repo — 2026-12-24 — api
- OS3 https://github.com/open-spaced-repetition/fsrs-rs — repo — 2026-12-24 — api
- OS4 https://github.com/st3v3nmw/obsidian-spaced-repetition — repo — 2026-12-24 — fetch (deepwiki)
- OS5 https://docs.ankiweb.net/importing/text-files.html — docs — 2026-12-24 — fetch
- OS6 https://www.mochi.cards/docs/import-and-export/importing/ — docs — 2026-12-24 — search-snippet
- OS7 https://github.com/kerrickstaley/genanki — repo — 2026-12-24 — api
- OS8 https://github.com/blin/losrs — repo — 2026-12-24 — api
- OS9 https://github.com/rust-lang/rustlings — repo — 2026-12-24 — fetch (deepwiki)
- OS10 https://github.com/exercism/python — repo — 2026-12-24 — api
- OS11 https://github.com/microsoft/codetour — repo — 2026-12-24 — fetch (deepwiki)
- OS12 https://github.com/yamadashy/repomix — repo — 2026-12-24 — fetch (deepwiki)
- OS13 https://github.com/coderamp-labs/gitingest — repo — 2026-12-24 — api
- OS14 https://github.com/ankimcp/anki-mcp-server — registry — 2026-12-24 — api
- OS15 https://github.com/nailuoGG/anki-mcp-server — repo — 2026-12-24 — api
- OS16 https://github.com/kirill-markin/flashcards-open-source-app — registry — 2026-12-24 — api
