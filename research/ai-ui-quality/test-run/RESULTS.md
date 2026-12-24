# Design-flow test run (2026-12-24)

Sample product: **Shoreline** (beach-cleanup crews log trash; live hotspot map). Next.js 16.5.3 + shadcn 4.24.1, kit installed solo.
Same model for building (Sonnet), same brief, same seed data.

| | Old kit setup | New kit setup |
|---|---|---|
| UI agent | ui-builder without skills, DESIGN.md mood template | ui-builder + frontend-design skill, locked direction from /design |
| Result | 1-old-kit-desktop.png: tidy but the #1 generated default (cream + terracotta, big number + small label, bar-per-row list), weak map | 2-new-kit-first-pass.png: "Tide chart" direction, map is the hero, italic soundings, no stat tiles |
| Review | none (builder grades itself) | design-critic (Opus, fresh context): Direction 3, Hierarchy 2, Type 2, Color 2, Layout 2, Craft 1 → FIX 3 |
| After fixes | – | 3-new-kit-after-critic.png / -cta / -mobile: land lettering + LAX, working "Start a cleanup" flow with map highlight, list↔map linking, all mobile labels, dates |

Findings for the kit (fixed on hackathon-kit branch claude/team-size-setup):
1. create-next-app 16.5 writes its own AGENTS.md → install-into skipped the kit's rules. Now merged as a `<!-- BEGIN:hackathon-kit -->` block.
2. A dev server started via `npx` survived `kill $PID` (the next-server child) → ui-builder now starts `node_modules/.bin/next` and stops by port.
3. The critic caught things the builder's self-check missed: dead-end primary action, contrast-breaking hover, empty map area, unlabeled mobile points.

Not tested here: real Claude Code subagent loading of `skills:` (headless nested sessions were blocked by the safety classifier;
the agents ran as this session's subagents following the same files); reference screenshots (design sites blocked by the network);
tweakcn theme install. One sample only: suggestive, not a benchmark.

## Round 2: motion ("still looks AI generated, I want fluid motion")
4-motion-*.gif: the "living tide chart" — contours/coast draw in, numbers count up, rings spring in with a sonar ripple;
WebGL water shimmer + light sweep + surf; pointer ripples; a Mon–Sun scrubber replays the week as trash washes up;
the cleanup panel zooms the map to the beach. Reduced motion → static final state (verified).
Not verified: 60 fps (this container has no GPU: ~30 fps in software rendering). Check on a real laptop/phone.

## Round 3: motion review fixes (critic: FIX 3, Motion 2)
5-motion-*.gif: thin faint sonar ripples (max 3, never over labels), shimmer halved, 2 ambient loops only;
cleanup zoom animates the SVG viewBox (labels keep size, top 3 in frame, smooth coastline, counts tween on interrupt);
mobile headline 32px in 2 lines, debris hidden, row highlight inside column. Remaining: ping can pass over the
"North Pier" label; LAX cut at the zoom frame edge. Not re-scored by the critic.
