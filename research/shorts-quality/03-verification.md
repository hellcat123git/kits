# Verification (2026-12-24)

## Claims checked
| # | claim | result |
|---|---|---|
| 1 | HF look.md: same look every run; outside input breaks it | OK (raw file) |
| 2 | HF spec.md: adjectives to numbers; banned defaults | OK. "black + acid accent" and "card grids" come from ST9 / story.md, not spec.md alone |
| 3 | HF story.md: three storylines (world, device, form), one bold, person picks | OK |
| 4 | motion-doctrine: exit decides entry; idle wobble banned; seam gate | OK; skill is `internal: true` (risk note added) |
| 5 | `check` flags --json, --strict, --samples, --at-transitions, --snapshots, --caption-zone; craft warnings stay warnings under --strict; thresholds 2.6% / 3 s / 0.5+0.3 s per word | OK (docs + craftAudit.ts; not run) |
| 6 | Kit needs its own 9:16 safe-box check | FIXED (own DOM check → built-in `--safe-zone` / `outside_safe_zone`, confirmed in types/vertical.md and the 0.10.68 tarball; not run) |
| 7 | HYPERFRAMES_NO_TELEMETRY | OK (string present in package) |
| 8 | hyperframes 0.10.68, Apache-2.0, latest | OK (npm; Node >=22.19) |
| 9 | Licences: HyperFrames Apache-2.0, motionhub MIT, motion-video-kit MIT, video-shotcraft Apache-2.0, motion-skills MIT, vox-director MIT, anything2explainer noncommercial, OpenMontage AGPL-3.0 | OK (LICENSE files + search API); none archived |
| 10 | Repo stars/pushed dates (lanes) | OK within a few stars (15 repos; HF 113208, MoneyPrinterTurbo 150636). motionhub pushed date, UNVERIFIED in the style lane, is 2026-12-19 (1 star) |
| 11 | Code2Video ablation 79→38, 82→41; no critic 72.5/61; no layout grid 69/55 | OK against a re-fetched search excerpt of the same paper (Exa). No independent second source: the repo README has no tables; proceedings/arxiv blocked |
| 12 | TheoremExplain Spearman 0.16 / 0.17 | OK (excerpt of Table 4 and limitations text). FIXED wording: ("vision models' flow scores" → flow was judged from transcripts by GPT-4o, consistency from video by Gemini) |
| 13 | MPT and ShortGPT both cut into 4-5 s slices, each to a stock search | FIXED: true for ShortGPT's video engine; MPT makes 5 (8 if match-materials) terms per script, then cuts clips to <=5 s, random order by default. ShortGPT's short engine uses a background video plus image searches |
| 14 | ~20 Shorts watched | FIXED (→ 14 Shorts + 6 other videos) |
| 15 | Words/s 2.7-3.1 | OK on 2 recounts from .vtt: WT1 224 words / 82 s = 2.73; WT8 231 / 84 s = 2.75 |
| 16 | Sentences 10-19 words | OK for those two (means 14.9, 10.5) |
| 17 | freezedetect -50/-60 dB calls a small moving dot frozen, -80 dB does not; blackdetect 0.10 flags #050A20, 0.03 does not | OK, reproduced (ffmpeg 6.1.1, lavfi) |
| 18 | Mayer temporal contiguity d≈1.2 | FIXED (→ 1.2-1.3; 2021 edition gives 1.31). Search snippet only |

## Corrections applied to report.md
Items 6, 12, 13, 14, 18, plus risk notes (newer kits, caption height vs safe zone, internal skill, ablation sourcing).

## Still unverified
- Code2Video ablation from a primary or independent source.
- PP12 (vision models miss overlaps): not re-fetched; it studied GPT-4, not Claude.
- -14 LUFS (community value, as the report says); retention sources SY3, SY10, SY11.
- Visual claims in the watch table: only one storyboard sheet (WT1) was re-read; it matches (title poster at frame 0, one colour set per consequence).
- `hyperframes check` behaviour was read, never run.
- Output quality of any listed kit, including the newer ones.

## Adversarial pass
- Two web searches (HyperFrames problems; newer alternatives) and a repo search for kits created since 2026-09-24. No deprecation found; 0.10.68 is current.
- Open HyperFrames issues seen via search include #9211 (long compositions make `check` slow) and #2107 (some registry blocks break determinism).
- Recommendation unchanged.
