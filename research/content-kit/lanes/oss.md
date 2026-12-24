# Lane: oss        Run: 2026-12-24   Calls used: 10 shell tool calls / ~16 (each batched many requests; 3 jina page reads; Exa not used)

## Questions
- Q1 Prose linters (Vale + packages, textlint, write-good, alex, proselint, Harper, LanguageTool): answered
- Q2 Markdown, link, spelling tools: answered
- Q3 Readability + vendorable offline AI-tells detector: answered (several, MIT)
- Q4 pandoc: answered (version and license only)

## Queries run
- gh meta / tags / tree / readme / file on the repos below (errata-ai/* tags resolve to the same commits as vale-cli/*)
- gh search: "vale ai tells", "vale ai slop style" -> useful
- npm, PyPI, crates.io registry JSON -> useful; formulae.brew.sh rejected by proxy (brew versions UNVERIFIED)
- vale-cli/packages library.json -> very useful (catalog of style packages)
- jina read: vale.sh/docs/install, vale.sh/docs/keys/packages, dev.languagetool.org/http-server

## Candidates
Versions are live 2026-12-24. Stars/pushed from GitHub search. "Offline" means at run time after install.

| name | link | what | stars | pushed | license | version | offline | footprint | fit | label | evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Vale | https://github.com/vale-cli/vale | markup-aware style linter | 6571 | 2026-12-22 | MIT | 3.33.1 (npm @vale-cli/vale 3.33.1) | yes | single binary | 3 | dependency | OS1, OS2 |
| Vale Google | https://github.com/vale-cli/Google | Google dev docs style | 98 | 2026-12-12 | MIT | v0.8.0 | yes | YAML | 2 | optional | OS4 |
| Vale Microsoft | https://github.com/vale-cli/Microsoft | Microsoft style | 114 | 2026-12-12 | MIT | v0.16.0 | yes | YAML | 2 | optional | OS4 |
| Vale write-good | https://github.com/vale-cli/write-good | weasel words, passive | 50 | 2026-12-11 | MIT | v0.5.2 | yes | YAML | 3 | dependency | OS4 |
| Vale proselint | https://github.com/vale-cli/proselint | usage advice | 45 | 2026-12-11 | BSD-3 | v0.4.2 | yes | YAML | 2 | optional | OS4 |
| Vale Readability | https://github.com/vale-cli/readability | ARI, Coleman-Liau, Flesch etc. | 35 | 2026-11-23 | MIT | v0.2.0 | yes | YAML | 3 | dependency | OS4 |
| Vale alex | https://github.com/vale-cli/alex | inclusive language | 25 | 2026-12-11 | MIT | v0.3.1 | yes | YAML | 1 | optional | OS4 |
| Vale Joblint | https://github.com/vale-cli/Joblint | job posts | 14 | 2026-11-23 | MIT | v0.4.1 | yes | YAML | 0 | skip | OS4 |
| tbhb/vale-ai-tells | https://github.com/tbhb/vale-ai-tells | AI-tell Vale styles, aimed at technical docs | 161 | 2026-11-03 | MIT | v1.37.0 | yes | YAML | 3 | dependency | OS5 |
| krishnasunkam/vale-ai-tells (AiTells) | https://github.com/krishnasunkam/vale-ai-tells | 17-rule AI-tell style | 2 | 2026-08-25 | MIT | v1.0.0 | yes | YAML | 1 | reference only | OS6 |
| avoid-ai-writing-detector | https://github.com/conorbronsdon/avoid-ai-writing | zero-dep JS regex/stylometry detector, CLI + gate; also an AvoidAIWriting Vale zip | 6961 | 2026-12-24 | MIT | 3.43.0 | yes | Node >=18, 0 deps | 3 | dependency or vendor patterns.js | OS7, OS8 |
| slopless | https://github.com/berelevant-ai/slopless | textlint slop rules + CLI | 343 | 2026-11-04 | MIT | 0.2.42 | yes (optional Jev checks send text to TypeSafe) | Node >=22.13, 9 deps | 2 | optional | OS9 |
| textlint | https://www.npmjs.com/package/textlint | pluggable linter | - | 2026-12-24 (npm) | MIT | 16.2.1 | yes | Node >=22.12, 18 deps | 1 | optional | OS10 |
| textlint-rule-no-dead-link | https://www.npmjs.com/package/textlint-rule-no-dead-link | dead links | - | 2026-06-01 (npm) | MIT | 6.2.3 | no (network) | npm | 0 | skip (use lychee) | OS10 |
| write-good (npm) | https://www.npmjs.com/package/write-good | naive style | - | 2022-06-29 (npm) | MIT | 1.0.8 | yes | npm | 0 | skip (use Vale style) | OS10 |
| alex (npm) | https://www.npmjs.com/package/alex | inclusive language | - | 2023-08-18 (npm) | MIT | 11.0.1 | yes | npm | 0 | skip (use Vale style) | OS10 |
| proselint (PyPI) | https://pypi.org/project/proselint/ | usage linter | 4613 | 2026-09-04 | BSD-3 | 0.16.0 | yes | Python >=3.10, google-re2 | 1 | skip (use Vale style) | OS11 |
| Harper | https://github.com/Automattic/harper | grammar checker, Rust; harper-ls, harper.js, harper-cli in repo | 18594 | 2026-12-24 | Apache-2.0 | tag v3.4.0; harper-ls crate and harper.js 3.2.0 | yes | harper.js unpacked about 96 MB | 2 | optional | OS12 |
| LanguageTool | https://github.com/languagetool-org/languagetool | Java grammar server, 25+ languages | 15399 | 2026-12-24 | LGPL-2.1 | v6.8 tag | yes (self-hosted) | Java + server zip; optional large n-grams | 1 | skip by default | OS13, OS12 |
| markdownlint-cli2 | https://www.npmjs.com/package/markdownlint-cli2 | Markdown lint | - | 2026-12-18 (npm) | MIT | 0.25.0 | yes | Node >=22, 9 deps | 3 | dependency | OS10 |
| lychee | https://github.com/lycheeverse/lychee | link checker, Rust | 4238 | 2026-12-21 | Apache-2.0 (PyPI: Apache-2.0 OR MIT) | 0.24.2 (tag, crate, PyPI lychee-bin) | external links need network | wheel up to 78 MB | 2 | dependency (on demand) | OS14 |
| markdown-link-check | https://www.npmjs.com/package/markdown-link-check | link checker, Node | - | 2026-07-28 (npm) | ISC | 3.15.0 | no | npm | 1 | fallback | OS10 |
| cspell | https://www.npmjs.com/package/cspell | spelling | - | 2026-12-02 (npm) | MIT | 10.7.0 | yes | Node >=22.18, 21 deps | 2 | optional | OS10 |
| textstat | https://github.com/textstat/textstat | readability formulas, Python | 1397 | 2026-12-22 | MIT | 0.7.13 | likely; see gaps | pyphen, nltk, setuptools | 1 | skip (Vale Readability covers it) | OS15 |
| pandoc | https://github.com/jgm/pandoc | format conversion | 47365 | 2026-12-24 | GPL-2.0 | tag 3.15 (PyPI pypandoc_binary 1.17 bundles a pandoc) | yes | wheel about 41 MB | 1 | optional | OS16 |

## Findings
- Vale installs without curl|sh: brew, MacPorts, choco, winget, snap, apt (third-party pkg.haus archive), `pip install vale`, npm `@vale-cli/vale`. Vale's docs recommend a package manager and, for teams, declaring Vale in the project to pin one version [OS2].
- `@vale-cli/vale` 3.33.1 matches release v3.33.1, has no postinstall and ships per-platform binaries as 6 optional dependencies: the best project-local pin [OS1, OS3]. PyPI `vale` 3.31.0.0 is a third-party wrapper (daniperez/vale-python-package, ~6 KB wheel, so the binary is presumably fetched later; UNVERIFIED) and lags [OS3]. `@vvago/vale` 3.25.1 also lags and has an install script [OS3].
- `.vale.ini` `Packages =` takes a catalog name or a zip URL; `vale sync` installs into StylesPath; later packages override earlier ones and local config overrides both [OS17]. Catalog names point at `releases/latest`, so pin with versioned URLs: `https://github.com/<repo>/releases/download/<tag>/<Name>.zip` [OS18]. HTTP 200 confirmed for Google v0.8.0, AvoidAIWriting v3.43.0, ai-tells v1.37.0 [OS4, OS8, OS5].
- The catalog now has AI-tell packages (ai-tells, AiTells, AvoidAIWriting, FictionSlopLint), so AI-tell detection needs no extra runtime beyond Vale [OS18].
- tbhb/vale-ai-tells says it targets technical documentation and is less suited to creative or marketing copy [OS5]. Use it for docs/blog, not by default for social posts or scripts.
- avoid-ai-writing's gate defaults to 6 findings per file and exits 2 for documents over 10,000 words [OS7].
- slopless default CLI is local textlint; `--jev`-style semantic checks need JEV_API_KEY and send writing to a third party [OS9]. Never enable them in the kit.

## Recommended sets
Minimal default (Vale + two Node tools):
1. `@vale-cli/vale@3.33.1` with pinned zips: write-good v0.5.2, Readability v0.2.0, ai-tells v1.37.0 (or AvoidAIWriting v3.43.0; pick one after a false-positive test to avoid duplicate alerts), plus a local `Voice` style (banned phrases from the user's profile).
2. `markdownlint-cli2@0.25.0`.
3. lychee 0.24.2 (PyPI `lychee-bin` or brew), run before publishing.
Optional: Google v0.8.0 or Microsoft v0.16.0 (one, for docs); proselint v0.4.2 and alex v0.3.1 styles; cspell 10.7.0; Harper (grammar); avoid-ai-writing-detector 3.43.0 (score/gate); slopless 0.2.42; pandoc.
Skip: npm write-good/alex, PyPI proselint, textstat, LanguageTool, Joblint, textlint unless slopless is chosen.

## Counter-evidence / problems found
- Node floors differ: cspell >=22.18, slopless >=22.13, textlint >=22.12, markdownlint-cli2 >=22 [OS10, OS9]. A user on Node 20 gets only Vale (>=18) and the detector (>=18).
- Stacking several AI-tell and style packages is likely to produce noisy, overlapping alerts (inference, not tested).
- Harper README calls LanguageTool slow and memory-heavy with a ~16 GB optional n-gram set; this is a competitor's claim [OS12].

## Gaps and suggested depth checks
- False-positive comparison of tbhb ai-tells vs AvoidAIWriting vs slopless on the user's own human-written samples (needs running code; not done).
- Homebrew versions UNVERIFIED (host blocked). LanguageTool download size and pandoc latest release assets UNVERIFIED.
- textstat/nltk may need a corpus download on first use (UNVERIFIED).
- harper-cli distribution (not on crates.io under that name); vale-cli/Harper package not inspected.
- lychee offline flag behaviour not checked.
- License of the AvoidAIWriting zip contents assumed to follow the repo's MIT.

## Sources
- OS1 https://github.com/vale-cli/vale — repo — 2026-12-24 — api
- OS2 https://vale.sh/docs/install — docs — 2026-12-24 — fetch
- OS3 https://registry.npmjs.org/@vale-cli/vale/latest — registry — 2026-12-24 — api
- OS4 https://github.com/vale-cli/Google — repo — 2026-12-24 — api
- OS5 https://github.com/tbhb/vale-ai-tells — repo — 2026-12-24 — api
- OS6 https://github.com/krishnasunkam/vale-ai-tells — repo — 2026-12-24 — api
- OS7 https://github.com/conorbronsdon/avoid-ai-writing — repo — 2026-12-24 — api
- OS8 https://registry.npmjs.org/avoid-ai-writing-detector/latest — registry — 2026-12-24 — api
- OS9 https://github.com/berelevant-ai/slopless — repo — 2026-12-24 — api
- OS10 https://registry.npmjs.org/markdownlint-cli2/latest — registry — 2026-12-24 — api
- OS11 https://pypi.org/project/proselint/ — registry — 2026-12-24 — api
- OS12 https://github.com/Automattic/harper — repo — 2026-12-24 — api
- OS13 https://github.com/languagetool-org/languagetool — repo — 2026-12-24 — api
- OS14 https://pypi.org/project/lychee-bin/ — registry — 2026-12-24 — api
- OS15 https://pypi.org/project/textstat/ — registry — 2026-12-24 — api
- OS16 https://github.com/jgm/pandoc — repo — 2026-12-24 — api
- OS17 https://vale.sh/docs/keys/packages — docs — 2026-12-24 — fetch
- OS18 https://github.com/vale-cli/packages — repo — 2026-12-24 — api
Note: OS4 stands for the vale-cli style repos (Google, Microsoft, write-good, proselint, readability, alex, Joblint) checked the same way; OS10 for the npm registry entries of the other Node tools.
