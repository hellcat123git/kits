# Lane: oss        Run: 2026-12-24   Calls used: 12/15
## Questions
- Q1 Which maintained starters/scaffolders are fastest to demo? — answered for maintenance and license; speed itself not measured
- Q2 Deploy story and license? — answered for most; t3, Expo, Convex deploy UNVERIFIED
- Q3 Which are used at hackathons (MLH, Devpost)? — unknown (only vendor-blog opinion, O20)

## Queries run
- gh score: 4 batches of named repos → useful (batches containing get-convex repos failed with "Validation Failed")
- gh search: hackathon starter template; nextjs supabase starter; ai sdk template; expo starter; ai chatbot template; convex template; hackathon boilerplate; agent starter template; convex starter → mixed
- npm: create-t3-app, create-better-t-stack, create-next-app, create-expo-app, create-expo-stack, create-convex, create-llama, shadcn, ai → useful
- exa: best hackathon starter template 2026 → vendor blog + one small personal template
- WebSearch: hackathon winners tech stack 2026 Devpost starter template → no winner data

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| create-next-app + with-supabase | https://github.com/vercel/next.js/tree/canary/examples/with-supabase | web app with auth and DB | 143997 (parent repo) | 2026-12-24 (parent) | MIT | 3 | fork base | O1 O2 |
| shadcn/ui | https://github.com/shadcn-ui/ui | UI components | 131438 | 2026-12-23 | MIT | 3 | dependency | O3; score 9 |
| create-better-t-stack | https://github.com/AmanVarshney01/create-better-t-stack | TS scaffolder, web/native/AI | 5883 | 2026-12-20 | MIT | 3 | dependency | O4; score 8 |
| full-stack-fastapi-template | https://github.com/fastapi/full-stack-fastapi-template | FastAPI + React + Postgres | 46533 | 2026-12-21 | MIT | 2 | fork base | O6; score 8 |
| vercel/chatbot | https://github.com/vercel/chatbot | full AI chat app | 21119 | 2026-11-03 | Apache-2.0 (file) | 2 | fork base | O7; score 4 (license misread) |
| shadcn chatbot-template | https://github.com/shadcn-ui/chatbot-template | minimal AI SDK chat | 1233 | 2026-12-07 | MIT | 3 | fork base | O8; score 8 |
| create-expo-app | https://github.com/expo/expo | official mobile scaffolder | 54270 | 2026-12-24 | MIT (repo) | 3 | dependency | O9; score 8; npm package BSD-3-Clause |
| create-expo-stack | https://github.com/roninoss/create-expo-stack | Expo scaffolder with styling/auth options | 2575 | 2026-12-23 | MIT | 2 | dependency | O10; score 7 |
| Gradio | https://github.com/gradio-app/gradio | Python ML demo UI | 44406 | 2026-12-23 | Apache-2.0 | 3 | dependency | O13 |
| Streamlit | https://github.com/streamlit/streamlit | Python data app UI | 46943 | 2026-12-24 | Apache-2.0 | 2 | dependency | O14 |
| create-convex | https://github.com/get-convex/templates | realtime backend templates | UNVERIFIED | UNVERIFIED | Apache-2.0 (npm) | 2 | dependency | O18 |
| next-forge | https://github.com/vercel/next-forge | production SaaS monorepo | 7823 | 2026-12-08 | MIT | 1 | reference only | O12 |
| obytes template | https://github.com/obytes/react-native-template-obytes | opinionated Expo app | 4394 | 2026-12-19 | MIT | 1 | reference only | O11 |
| create-t3-app | https://github.com/t3-oss/create-t3-app | typesafe Next.js scaffolder | 29269 | 2025-12-13 | MIT | 1 | reference only | O5; score 6 |
| react-agent | https://github.com/langchain-ai/react-agent | LangGraph agent template | 867 | 2026-12-17 | MIT | 1 | reference only | O17 |
| hackathon-starter | https://github.com/sahat/hackathon-starter | classic Node.js boilerplate | 35262 | 2026-12-23 | MIT | 1 | reference only | O19; score 8 |

## Findings (each with a source)
- Recommended by stack. Web: create-next-app + shadcn + Supabase example [O1][O2][O3]; alternative create-better-t-stack for a custom TS stack [O4]. AI: shadcn chatbot-template (small) or vercel/chatbot (full) [O8][O7]; Gradio for Python ML demos [O13]. Mobile: create-expo-app, or create-expo-stack for preconfigured options [O9][O10].
- create-better-t-stack ships a Claude Code plugin (`/plugin marketplace add AmanVarshney01/create-better-t-stack`) with an MCP scaffolding server, so an agent kit can point to it directly [O4].
- npm latest: create-next-app 16.5.3, create-better-t-stack 3.49.7, create-expo-app 5.0.0, create-expo-stack 2.23.4, create-convex 0.0.50, shadcn 4.24.1, ai 7.1.20 [O1][O4][O9][O10][O18][O3]. Versions for `ai` come from registry.npmjs.org.
- vercel/chatbot is Apache-2.0 per its LICENSE file although the API reports NOASSERTION [O7].
- Python full-stack template deploys via FastAPI Cloud or Docker Compose [O6].

## Counter-evidence / problems found
- create-t3-app has had no push since 2025-12-13 and its npm package was last modified 2025-11-05 [O5]. Not a default recommendation.
- Archived: create-llama [O16], Chainlit (API flag, not double-checked) [O15], langchain agent-chat-ui [O17].
- vercel/chatbot depends on AI Gateway, Neon, Vercel Blob and Auth.js, which adds account setup time [O7].
- create-better-t-stack README lists only Cloudflare Workers as web deploy [O4].
- Stack advice online is largely one vendor blog; its snippet uses the `@supabase/auth-helpers-nextjs` package and `@latest` commands, so do not copy it [O20]. A kit should pin the versions above.

## Gaps and suggested depth checks
- No data on what Devpost/MLH winners used; sample recent winners' project pages.
- Convex template stars/dates/licenses unverified (repos exist per git ls-remote).
- Time-to-first-deploy not tested (no code was run). Free-tier limits of Vercel/Supabase/Neon not checked.
- Expo deploy (Expo Go / EAS) not verified.

## Sources
- O1 https://github.com/vercel/next.js — repo — 2026-12-24 — api
- O2 https://github.com/vercel/next.js/tree/canary/examples/with-supabase — repo — 2026-12-24 — fetch
- O3 https://github.com/shadcn-ui/ui — repo — 2026-12-24 — api
- O4 https://github.com/AmanVarshney01/create-better-t-stack — repo — 2026-12-24 — api
- O5 https://github.com/t3-oss/create-t3-app — repo — 2026-12-24 — api
- O6 https://github.com/fastapi/full-stack-fastapi-template — repo — 2026-12-24 — api
- O7 https://github.com/vercel/chatbot — repo — 2026-12-24 — api
- O8 https://github.com/shadcn-ui/chatbot-template — repo — 2026-12-24 — api
- O9 https://github.com/expo/expo — repo — 2026-12-24 — api
- O10 https://github.com/roninoss/create-expo-stack — repo — 2026-12-24 — api
- O11 https://github.com/obytes/react-native-template-obytes — repo — 2026-12-24 — api
- O12 https://github.com/vercel/next-forge — repo — 2026-12-24 — api
- O13 https://github.com/gradio-app/gradio — repo — 2026-12-24 — api
- O14 https://github.com/streamlit/streamlit — repo — 2026-12-24 — api
- O15 https://github.com/Chainlit/chainlit — repo — 2026-12-24 — api
- O16 https://github.com/run-llama/create-llama — repo — 2026-12-24 — api
- O17 https://github.com/langchain-ai/react-agent — repo — 2026-12-24 — api
- O18 https://registry.npmjs.org/create-convex — registry — 2026-12-24 — api
- O19 https://github.com/sahat/hackathon-starter — repo — 2026-12-24 — api
- O20 https://blogs.reskilll.com/hackathon-starter-kit-2026-copy-tech-stack-ship-24-hours/ — blog — 2026-12-24 — search-snippet
