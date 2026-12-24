# Lane: oss        Run: 2026-12-24   Calls used: 15/15 (+1 setup read)

## Questions
- Q1 Which 2-4 libraries should the kit standardize on? — answered (judgment, no head-to-head quality evidence)
- Q2 How does the agent get non-default themes? — answered (shadcn presets, tweakcn); neither run live here
- Q3 Licences and agent-friendliness — answered, gaps below

## Queries run
- github meta: 14 candidate repos  → useful
- github raw/tree: shadcn registry directory, CLI/MCP docs, tweakcn registry → useful
- npm view: versions → useful
- exa: "Tailwind Plus license AI agents" → rate limited, not retried
- exa: "Aceternity UI license free Pro registry" → useful (pricing)
- websearch: Tailwind Plus licence; "Shopify acquires Tailwind Labs 2026" → useful
- llms.txt on 8 docs hosts → rejected by session network policy; repo copies used where present

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| shadcn/ui + CLI 4.24.1 + MCP | github.com/shadcn-ui/ui | base, blocks, registries, presets | 131440 | 2026-12-23 | MIT | 3 | adopt | OS1-6 |
| tweakcn | github.com/jnsahaj/tweakcn | theme presets as registry items | 10666 | 2026-09-03 | Apache-2.0 | 3 | adopt (themes) | OS7-9 |
| Magic UI | github.com/magicuidesign/magicui | animated landing components | 24462 | 2026-12-23 | MIT | 3 | adopt (accents) | OS2, OS10 |
| motion 15.0.3 | github.com/motiondivision/motion | animation library | 37296 | 2026-12-24 | MIT | 2 | adopt (dependency) | OS19, OS6 |
| 21st | github.com/serafimcloud/21st | inspiration + components MCP/plugin | 5703 | 2026-12-23 | MIT (repo) | 2 | trial | OS15 |
| Aceternity UI | ui.aceternity.com | showy effects, blocks | UNVERIFIED | UNVERIFIED | free tier terms UNVERIFIED; Pro custom | 2 | optional | OS2, OS11-12 |
| React Bits | github.com/DavidHDev/react-bits | animated backgrounds/text | 54945 | 2026-12-23 | MIT + Commons Clause | 2 | optional | OS13 |
| motion-primitives | github.com/ibelick/motion-primitives | motion components | 7327 | 2026-09-28 | MIT | 1 | optional | OS20 |
| coss ui (ex Origin UI) | github.com/cosscom/ui | app components | 11378 | 2026-12-04 | MIT (API) | 1 | skip for hackathon | OS14 |
| HeroUI 3.2.9 | github.com/heroui-inc/heroui | full alternative library, MCP | 31476 | 2026-12-23 | Apache-2.0 | 1 | alternative, do not mix | OS16 |
| Mantine 9.9.1 | github.com/mantinedev/mantine | full library, MCP | 32144 | 2026-12-23 | MIT | 1 | alternative for data-heavy apps | OS17 |
| Radix Themes 3.3.0 | github.com/radix-ui/themes | themed components | 8942 | 2026-04-11 | MIT | 0 | skip (slower activity) | OS18 |
| Tailwind Plus / Catalyst | tailwindcss.com/plus | paid blocks | - | - | commercial | 0 | drop (not sold to new buyers) | OS21-22 |

## Findings (each with a source)
- The shadcn registry directory lists 673 registries, including @magicui, @aceternity, @coss, @react-bits, @motion-primitives, @animate-ui, @cult-ui, @kibo-ui, @shadcnblocks. One CLI/MCP can reach all of them [OS2] [OS4]
- shadcn has presets: `init --preset`, and `apply <code> --only theme,font` on an existing project. The default is `nova`, so an unconfigured agent gets the default look [OS3]
- tweakcn ships a theme registry (36 items incl. the index-named set: modern-minimal, mocha-mousse, neo-brutalism, claymorphism, vintage-paper, etc.), installed with `shadcn add https://tweakcn.com/r/themes/<id>.json` [OS8] [OS9]
- shadcn publishes its own agent skill (`npx skills add shadcn/ui`) and llms.txt [OS5] [OS3]
- Tailwind Labs was acquired by Shopify on 2026-09-09; Tailwind Plus is closed to new sign-ups; Tailwind CSS stays MIT [OS21] [OS22]
- 21st now positions itself as "show your agent what good looks like": inspiration search, saved Taste, canvas. Search is free, but opening code costs unlocks (Starter 2/day) [OS15]

## Recommendation
Standardize on: (1) shadcn/ui + CLI/MCP pinned `shadcn@4.24.1`; (2) a mandatory theme step (preset code or tweakcn theme, plus a non-default font pairing) before any component is built; (3) Magic UI as the single accent registry, at most 1-2 effects per page; motion comes with it. Optional 4th: 21st for reference search, if the user accepts signing in.
Theme flow (proposed, untested): at kickoff map mood adjectives to 2-3 themes; `npx shadcn@4.24.1 add <theme url>` or `apply <preset> --only theme,font`; screenshot each; user picks; record in docs/DESIGN.md; ui-builder may only use theme tokens.

## Counter-evidence / problems found
- A theme changes colors, fonts and radius, not layout or hierarchy. It will not fix weak composition (inference).
- Animated registries can produce their own recognizable template look if overused (inference).
- Registry components are third-party code pulled at install time and are not version-pinned by the CLI pin; review the diff (inference).
- React Bits' Commons Clause forbids selling or redistributing the components themselves [OS13]
- Official MCP snippets use `@latest` (shadcn, HeroUI); the kit must pin [OS4] [OS16]
- The npm package `tweakcn` (1.0.0, MIT) does not match the Apache-2.0 repo; provenance UNVERIFIED, do not install [OS6] [OS7]

## Gaps and suggested depth checks
- Run live on a machine with access: theme URL install, `apply` preset, MCP init. tweakcn.com returned no response from this sandbox.
- How to get preset codes without the browser builder at ui.shadcn.com/create: UNVERIFIED.
- Aceternity free-component licence; 21st pricing; shadcn blocks count; Magic UI MCP setup: not checked.
- llms.txt availability for Aceternity, coss, React Bits, motion: UNVERIFIED.
- No evidence gathered that any library measurably improves output.
- The Aceternity licence page was read through the Jina reader; direct requests to docs hosts were rejected by the session network policy.

## Sources
- OS1 https://github.com/shadcn-ui/ui — repo — 2026-12-24 — api
- OS2 https://raw.githubusercontent.com/shadcn-ui/ui/main/apps/v4/registry/directory.json — registry — 2026-12-24 — fetch
- OS3 https://raw.githubusercontent.com/shadcn-ui/ui/main/apps/v4/content/docs/(root)/cli.mdx — docs — 2026-12-24 — fetch
- OS4 https://github.com/shadcn-ui/ui/blob/main/apps/v4/content/docs/(root)/mcp.mdx — docs — 2026-12-24 — fetch
- OS5 https://ui.shadcn.com/llms.txt — docs — 2026-12-24 — fetch
- OS6 https://registry.npmjs.org/shadcn — registry — 2026-12-24 — api
- OS7 https://github.com/jnsahaj/tweakcn — repo — 2026-12-24 — api
- OS8 https://raw.githubusercontent.com/jnsahaj/tweakcn/main/public/r/registry.json — registry — 2026-12-24 — fetch
- OS9 https://github.com/jnsahaj/tweakcn/blob/main/components/editor/code-panel.tsx — repo — 2026-12-24 — fetch
- OS10 https://github.com/magicuidesign/magicui — repo — 2026-12-24 — api
- OS11 https://ui.aceternity.com/pricing — docs — 2026-12-24 — search-snippet
- OS12 https://ui.aceternity.com/licence — docs — 2026-12-24 — fetch
- OS13 https://github.com/DavidHDev/react-bits — repo — 2026-12-24 — api
- OS14 https://github.com/cosscom/ui — repo — 2026-12-24 — api
- OS15 https://github.com/serafimcloud/21st — repo — 2026-12-24 — api
- OS16 https://github.com/heroui-inc/heroui — repo — 2026-12-24 — api
- OS17 https://github.com/mantinedev/mantine — repo — 2026-12-24 — api
- OS18 https://github.com/radix-ui/themes — repo — 2026-12-24 — api
- OS19 https://github.com/motiondivision/motion — repo — 2026-12-24 — api
- OS20 https://github.com/ibelick/motion-primitives — repo — 2026-12-24 — api
- OS21 https://www.osler.com/?p=126912 — blog — 2026-12-24 — search-snippet
- OS22 https://gcn.com/shopify-acquires-tailwind-labs-open-source/22147/ — blog — 2026-12-24 — search-snippet
