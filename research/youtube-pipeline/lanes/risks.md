# Lane: risks        Run: 2026-12-24   Calls used: 18/14 (over budget)

## Questions
- Q1 licences, pins, install/telemetry risks — answered (static grep only, not a full audit; no scanner run)
- Q2 policy risks — answered from search summaries (support.google.com blocked; not verbatim)
- Q3 compute terms — Kaggle, Claude answered; AIKosh unknown
- Q4 automation risks and scams — partly (scam evidence weak)

## Queries run
- gh-scout meta + git ls-remote (15 repos); npm, PyPI, HF model APIs -> useful
- shallow no-checkout clones + git grep of 6 repos -> useful
- web search: inauthentic content; synthetic disclosure; Audio Library; Claude terms; AIKosh; Kaggle; course scams; spam/kids/medical; Agent SDK pause
- curl: code.claude.com legal page, anthropic.com consumer terms + AUP, Remotion LICENSE/telemetry docs, HyperFrames FAQ

## Candidates (pins live 2026-12-24)
| name | pin | licence | stars / created | install risk |
|---|---|---|---|---|
| heygen-com/hyperframes | npm 0.10.68; d0c96cb60d8c83783ff49b0837c5fd13f59e276f | Apache-2.0 | 113195 / 2026-03-10; 9649 commits, 211 authors | medium: official vendor, PostHog telemetry, very fast star growth |
| remotion | npm 4.0.551; repo 8e0d3211f20625d08f43b97f7e6931c95ccbe1a0 (main HEAD, not the 4.0.551 tag) | Remotion licence | 81264 / 2020-06-23 | low |
| remotion-dev/skills | 2d814248b8204fd4ee081ec67a8d334f020a3b88 | NO licence found | 10155 / 2026-01-19; 1 git author | low: official org |
| iart-ai/motion-skills | eaa73411fc299ef205c89ada88f0d74f018378d1 | MIT | 3630 / 2026-06-22; 21 commits | medium: pushes vendor hosted MCP + paid keys |
| Vincentwei1021/video-shotcraft | 91678a4e27c034be1143b043f92bb5b7b56951ed | Apache-2.0 | 28748 / 2026-07-19; 189 commits, 22 authors | medium: stars high for age |
| doorlessai/explainer-video | 2bb84a407dbe7786ad60a839d05f4fae7e08519c | MIT | 6005 / 2026-12-06 (first commit 12-04); 50 commits | HIGH: under 60 days, 6k stars, referral-linked third-party TTS adapter |
| anwerj/youtube-uploader-mcp | v0.3.2; de9a956386d56efc8bfd78b360203914107598c1 | MIT | 86 / 2025-06-18; 30 commits, 6 authors | medium-high: holds YouTube tokens; curl-pipe installer |
| Kokoro-82M weights | HF f3ff3571791e39611d31c381e3a41a3af07b4987 | apache-2.0 | - | low |
| whisper.cpp | v1.9.6; c331e9ca30b539cb5104150cabd654b6d6cd011c; HF weights 5359861c739e955e79d9a303bcbc70fb988958b1 | MIT / MIT | 56418 | low |
| Depth Anything V2 Small | HF 03876f8651c73a60fe4c2c48294e09fcb6838fcf; code a561b849ebae10a6f5ef49e26c83cbbcd36c71bf | apache-2.0 (Small only) | - | low |
| mflux + Z-Image-Turbo | PyPI mflux 0.25.0; repo HEAD cc34ca0df25a96d0f60555832251e79e76928ede; HF f332072aa78be7aecdf3ee76d5c247082da564a6 | MIT / apache-2.0 | - | low |
| rembg + BiRefNet | PyPI 2.0.97; a3ca81c096c110db568eda70e812ec5ebdbc2313; HF ee8863f3d5a45cee9a24359528309b5b8b8ced06 | MIT / MIT | 26359 / 4565 | low IF model set explicitly |
| ACE-Step 1.5 | v0.1.8 tag; HEAD 2e59c9d00d62c86ddb3d3b779203a20663f001f7; HF ACE-Music/Ace-Step1.5 19671f406d603126926c1b7e2adc169acbcade22 | MIT / mit | - | low (PyPI "ace-step" is 0.1.0, do not assume it is 1.5) |

## Findings
- Remotion free for individuals, for-profits with up to 3 employees, non-profits, evaluation; commercial videos allowed; larger for-profits need a company licence; selling derivatives of Remotion barred; licence says 5.0 will change terms slightly. [RK1]
- Remotion telemetry: server-side render sends only when a licence key is set; renderMediaOnWeb() sends even without one. [RK2]
- HyperFrames CLI sends command names and render performance (PostHog), pseudonymous until sign-in, no project names/video content; off by default in EU/EEA/UK/CH, otherwise on. Disable: HYPERFRAMES_NO_TELEMETRY=1 or DO_NOT_TRACK. Signing in links heygen_username. [RK3, RK4]
- rembg README: DEFAULT model is now bria-rmbg (RMBG-2.0), which needs a paid agreement for commercial use. Always pass a birefnet model. ben3 also carries DINOv3 terms. [RK5]
- uploader MCP: install.sh defaults to "latest" release binary, no checksum seen, edits Claude config; README offers curl|bash. Tokens in a local plaintext file, mode 0600. Scopes upload + force-ssl + readonly (force-ssl is broad). Privacy defaults to private but caller can override. hook.go only logs locally (tool arguments are logged). Build from the pinned SHA. [RK6]
- explainer-video ships an OpenSpeaker adapter (api.openspeaker.ai, referral signup URL); using it sends scripts to a third party. [RK7]
- motion-skills README/iart-local point to app.iart.ai MCP and ElevenLabs/Gemini keys in ~/.iart/.env; code-only films need no keys. [RK8]
- No plugin hook directories matched in the file listings of remotion skills, motion-skills, shotcraft, explainer-video (not exhaustive). [RK6-RK8]
- YouTube July 2026: clarification naming generic/repetitive, off-putting/distressing, and AI personas posing as experts on sensitive topics as non-monetizable; judged at channel level (press, dates inconsistent). [RK9]
- Spam policy covers AI mass production of near-identical videos (strike/removal risk, beyond monetization). [RK10]
- Disclosure required for realistic altered/synthetic content; search summary lists AI-generated music among examples; unrealistic/animated content and minor edits exempt. YouTube may label on its own. [RK11]
- Audio Library: standard licence tracks are for YouTube use, no credit; CC-BY tracks need credit in description (third-party summaries). [RK12]
- Kids: COPPA applies to channel owners; set madeForKids honestly; mature themes in kid-styled cartoons violate child safety. Medical claims contradicting health authorities are removable. Financial-claims policy not checked. [RK10, RK13]
- Consumer terms: no access "through automated or non-human means, whether through a bot, script, or otherwise" except via API key "or where we otherwise explicitly permit it". [RK14]
- Claude Code legal page: subscription OAuth is for ordinary use of Claude Code; Pro limits "assume ordinary, individual usage of Claude Code and the Agent SDK"; no routing others' requests through plan credentials. [RK15]
- claude -p / Agent SDK still draw from subscription limits; a separate-credit change was paused 2026-06-15, may return (press). [RK16]
- AUP bars spam generation/distribution, automation for spammy behaviour, coordinated inauthentic behaviour. [RK17]
- Kaggle terms: "only ... for your own internal, personal, non-commercial use" wording confirmed by a second search snippet (partial; SD21). Page not read verbatim. [RK18]
- AIKosh terms: not found; treat commercial use as UNKNOWN. [RK19]
- Scams: no FTC action specific to faceless-YouTube courses found; FTC has acted against AI-flavoured money schemes (Air AI, Growth Cave, IYOVIA/IM Mastery); fake "AI passive income" $67 offers reported. [RK20]

## Counter-evidence / problems found
- Unattended cron with Claude Pro sits in a grey area: headless Claude Code is a documented feature, yet terms restrict automated access unless explicitly permitted and limits assume ordinary individual use. Human-triggered runs are the safer design. (Interpretation.)
- Upload mistakes: always upload private, verify, then a human sets public/publishAt. API strike/upload-frequency numbers: no official figure found (UNVERIFIED). (Recommendation.)

## Gaps and suggested depth checks
- Read verbatim: YouTube monetization, disclosure, Audio Library pages; kaggle.com/terms; AIKosh terms.
- Content ID risk of AI-generated music (ACE-Step) not sourced; financial-claims policy not checked.
- No SkillSpector scan; npm/PyPI transitive dependencies not audited; stars not sampled for fakes.

## Sources
- RK1 https://raw.githubusercontent.com/remotion-dev/remotion/main/LICENSE.md — docs — 2026-12-24 — fetch
- RK2 https://raw.githubusercontent.com/remotion-dev/remotion/main/packages/docs/docs/telemetry.mdx — docs — 2026-12-24 — fetch
- RK3 https://raw.githubusercontent.com/heygen-com/hyperframes/main/docs/faq.mdx — docs — 2026-12-24 — fetch
- RK4 https://github.com/heygen-com/hyperframes — repo — 2026-12-24 — api
- RK5 https://github.com/danielgatis/rembg — repo — 2026-12-24 — fetch
- RK6 https://github.com/anwerj/youtube-uploader-mcp — repo — 2026-12-24 — api
- RK7 https://github.com/doorlessai/explainer-video — repo — 2026-12-24 — api
- RK8 https://github.com/iart-ai/motion-skills — repo — 2026-12-24 — api
- RK9 https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/ — blog — 2026-12-24 — search-snippet
- RK10 https://support.google.com/youtube/answer/2801973 — docs — 2026-12-24 — search-snippet
- RK11 https://support.google.com/youtube/answer/14328491 — docs — 2026-12-24 — search-snippet
- RK12 https://mubert.com/blog/youtube-audio-library-download-licence-credit — blog — 2026-12-24 — search-snippet
- RK13 https://support.google.com/youtube/answer/2801999 — docs — 2026-12-24 — search-snippet
- RK14 https://www.anthropic.com/legal/consumer-terms — docs — 2026-12-24 — fetch
- RK15 https://code.claude.com/docs/en/legal-and-compliance.md — docs — 2026-12-24 — fetch
- RK16 https://thenewstack.io/anthropic-pauses-claude-agent-sdk-subscription-change/ — blog — 2026-12-24 — search-snippet
- RK17 https://www.anthropic.com/legal/aup — docs — 2026-12-24 — fetch
- RK18 https://kaggle.com/terms — docs — 2026-12-24 — search-snippet
- RK19 (no source) web search "AIKosh terms of use commercial individuals" returned no AIKosh pages; aikosh.indiaai.gov.in terms not retrieved
- RK20 https://www.ftc.gov/industry/artificial-intelligence — docs — 2026-12-24 — search-snippet
