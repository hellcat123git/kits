# Verification (2026-12-24)

Method: fresh npm/PyPI, gh-scout meta and tags, raw.githubusercontent files, Hugging Face model API, web search.
"snippet" = search summary only; the official page was not read.

## Versions
| claim | result |
|---|---|
| hyperframes 0.10.68 | OK (npm, tag v0.10.68) |
| Remotion 4.0.551 | OK (npm, tag; 4.1.0-alpha2 tag also exists) |
| whisper.cpp 1.9.6 | OK (tag v1.9.6) |
| mflux 0.25.0 | OK (PyPI) |
| rembg 2.0.97 | OK (PyPI) |
| youtube-uploader-mcp v0.3.2 | OK (tag) |

Repos (meta): hyperframes, remotion, whisper.cpp, rembg, video-shotcraft, motion-skills, explainer-video, uploader MCP all
exist, none archived. The report states no star counts or push dates.

## Licenses
| claim | result |
|---|---|
| HyperFrames Apache-2.0 | OK. GSAP (npm 3.15.1) has its own "standard no charge" license: note added (text not read) |
| Remotion free for individuals / up to 3 employees | OK (LICENSE.md; also non-profits and evaluation; 5.0 will change terms) |
| whisper.cpp, mflux, rembg, uploader MCP MIT | OK (LICENSE files) |
| Kokoro-82M Apache-2.0 | OK (HF) |
| Chatterbox MIT | OK (HF + LICENSE) |
| F5-TTS non-commercial | OK (HF cc-by-nc-4.0) |
| Z-Image-Turbo Apache-2.0 | OK (HF) |
| FLUX.1 dev non-commercial | OK (HF license name flux-1-dev-non-commercial-license) |
| BiRefNet MIT | OK (HF) |
| Depth Anything V2 Small Apache-2.0; Base/Large NC | OK (HF + README) |
| MusicGen non-commercial | OK (HF small and large, cc-by-nc-4.0) |
| ACE-Step 1.5 MIT | OK (LICENSE + HF; weights repo resolves to ACE-Music/Ace-Step1.5) |
| Wan2.2-TI2V-5B (lane files; not named in report) | OK (HF apache-2.0) |

## Behaviour claims
| claim | result |
|---|---|
| rembg default model is paid for commercial use | OK (CLI default bria-rmbg; README: paid agreement) |
| HYPERFRAMES_NO_TELEMETRY=1 | OK (docs/privacy.mdx and source at v0.10.68; off by default in EU/EEA/UK/CH) |
| Uploader installer pulls "latest" | OK (install.sh) |
| Claude consumer terms on automated access | FIXED ("restrict unattended automated access" -> exact scope; scheduled Pro runs unclear). Text read at anthropic.com |
| Claude Code limits assume ordinary individual use | OK (legal page) |

## Policy and market numbers
| claim | result |
|---|---|
| YPP 2027: 1,000 subs + 8,000 h or 20M Shorts views | OK (snippet: blog.youtube plus several news sites) |
| 10M Shorts views to earn from Shorts pool from 2027 | OK (snippet; was missing, added to Risks) |
| Shorts over 1 min with a Content ID claim blocked | OK (snippet, YouTube help) |
| Unverified API projects not forced private since 2026-11-02 | OK (snippet; second sources are blogs; older docs disagree). Test one upload |
| videos.insert 1 unit, 100/day bucket | OK (snippet; third parties agree) |
| OAuth "testing" tokens expire in 7 days | OK (snippet, Google docs + forums) |
| Disclosure: realistic synthetic only; script help exempt | OK (snippet) |
| Inauthentic content not monetizable; July 2026 clarification | OK (snippet: TechCrunch, Tubefilter); nothing newer found |
| Slop channels removed Jan 2026 | OK (snippet: Tubefilter and others; Kapwing list) |
| Kaggle terms non-commercial | OK (snippet of kaggle.com/terms only; no independent second source) |
| Shorts RPM $0.07-0.20; education long-form $15-18 | UNVERIFIED independently (AIR only; labelled). AIR's separate 300-channel study shows $10.22 median for Education & Science |
| T4 ~23 min for 5 s | FIXED (added ~3 min at 864x480, 3 steps). Single user report, UNVERIFIED |
| 89% vs 32% retention | FIXED (different topics, one channel). UNVERIFIED |
| "No existing generator produces non-slop output" | FIXED (-> "was found", UNVERIFIED: none watched) |
| "Implausible stars" | FIXED (-> unusually fast growth, no proof) |
| "Most faceless-income content is bias/funnels" | UNVERIFIED (judgment; labelled) |
| Music license cell "MIT / per-track" | FIXED (clarified) |
| Craft numbers (Ken Burns, layer factors, safe box, caption words, LUFS, clip length) | Match lane files; practitioner defaults, UNVERIFIED |

## Links (cited sources)
- Resolve: GitHub repos (git ls-remote), cited raw/blob files CR4, CR5, CR22, HyperFrames FAQ, anthropic consumer terms,
  Claude Code legal page, kaggle.com/terms (200), Kaggle discussion OS16 (200; content not readable this way).
- Not fetched, blocked: support.google.com, developers.google.com, 43frames.
- Not reachable under this session's network policy (not routed around): blog.youtube, theverge, tubefilter, hollywoodreporter,
  air.io, note.com, andreyfadeev, rend.ai, kaggle.com (no www), thenewstack, techcrunch, imgmov, ftcreative, capsubs,
  metavert, spokesx, opus.pro, aifilmchallenge, youtube.com. Several appear in search results; reachability UNVERIFIED.
- Report citations "[OS*, RK]" and "[CM, RK]" are not specific source IDs.

## Adversarial pass
- HyperFrames: no sign of deprecation; silent-wrong-render reports; younger than Remotion. Added.
- New local Mac apps (Phosphene, Turbo MLX) surfaced: days old, unaudited, generative video rather than code motion; not added.
- No newer (Nov-Dec 2026) inauthentic-content change found.

## Still unverified
M5 speeds, AIKosh terms, TTS retention effects, AI-music Content ID, RPM from a second dataset, official YouTube page wording,
reachability of the hosts above.

The recommendation is unchanged.
