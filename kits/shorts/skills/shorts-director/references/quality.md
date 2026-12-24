# Quality: gates, critic, review

Principle: measure in code what code can measure; ask the critic concrete yes/no questions; leave flow and taste to the
human. Vision models miss overlaps and occlusion, and their flow/consistency scores barely track humans; naive
self-refinement can make things worse, so one prioritised fix per round, at most 3 rounds (research/shorts-quality papers
+ quality lanes).

## Gates (`scripts/gates.py`)
| gate | tool | threshold | on fail |
|---|---|---|---|
| storyboard lint | storyboard_lint.py | see storyboard.md | fix the script before any build |
| lint, layout, contrast (WCAG AA), runtime | `hyperframes check --strict` | errors fail | fix at the cause |
| Shorts safe zone | `--safe-zone shorts` | text outside fails | move text into x 48-888, y 288-1248 |
| unread lines | HyperFrames craft (`line_unread`) | 0.4 s for 1-2 words, ≈0.5 s + 0.3 s/word, last line 2 s | hold longer or cut words (captions track is exempt) |
| dead stretch | HyperFrames craft | > 3 s with nothing changing | add a state change or camera move |
| first frame empty | HyperFrames craft | frame 0 paints only background | frame 0 must show subject + question |
| media without id | HyperFrames lint | any | give `<audio>`/`<video>` an id (else the render is silent) |
| size / length | ffprobe | 1080x1920, ≤ 180 s, audio present | fix composition size or trim |
| frozen picture | freezedetect n=-80dB | > 3 s fail, > 2 s warn | -60/-50 dB call a small moving dot frozen, so -80 |
| black frames | blackdetect pix_th=0.03 | ≥ 0.4 s | dark navy grounds pass at 0.03 |
| loudness | ebur128 | -14 ±1.5 LUFS, peak ≤ -1 dBFS | re-run mix.py |
| silence | silencedetect -45 dB | > 1.6 s warns | tighten pauses |
| change per beat | frame difference (10 fps, 270x480) | peak < 0.6 fails, mean < 0.08 warns | the beat needs a visible change at its stressed word |
| longest still stretch | frame difference | > 3 s fails | |

Render settings: `SHORTS_RENDER_CHUNK` (seconds, default 6; `SHORTS_RENDER_CHUNK_TIMEOUT` 600 s per chunk, then retry; chunks keep browser memory bounded and are joined
losslessly with the final mix muxed on), `SHORTS_RENDER_WORKERS` (default auto; 1-2 on GPU-less Linux), `SHORTS_RENDER_QUALITY`.

## Critic (`shorts-critic` agent)
Inputs: `sheets/*.png`, `storyboard.json`, `art/sheet.json`. Never the builder's reasoning or code. Answer each with
yes / no / cannot-judge; every "no" gives time, beat, element and one code-level fix.
1. Frame 0 alone: can you say what the subject is and what question or tension it poses?
2. Frames only (muted): can you state the video's question and answer? (compare with `question`/`payoff` after)
3. For each beat, does the frame at the stressed word show the thing being said?
4. Is there one clear focal element in every tile?
5. Does the hero look the same everywhere (shape, colour, features)?
6. Is there one recurring stage, so consecutive beats read as one place changing? *(human)*
7. At each seam, is something carried across (object, position, direction), or is it a deliberate hard cut in the same world?
8. Does each beat show a change of state or a camera move with a target, not decoration drifting?
9. Is the information drawn (quantity, arrow, meter, comparison) rather than only written?
10. Is each frame composed for 9:16, with no large unintended empty region, and does the hero read at phone width?
11. Does every tile follow the art sheet (palette roles, type, one texture, one stroke/corner style)? *(human)*
12. Would this look be wrong for a different topic (accents, motif, treatment from the subject)?
13. Is it free of the banned defaults (styles.md)?
14. Do later beats escalate (new stakes, scale or surprise) instead of repeating? *(human)*
15. Does the ending visibly reuse or resolve an earlier image?
Auto-fix priority: 1, 3, 4, 5, 10, then the rest. Items 6, 11, 14 go to the human.

Critics are noisy: two fresh critics disagree on taste (one asked for a countdown, the next for a static number). When the
human settles such a choice, write it to `critique/decisions.md` (one line each, with the reason); the critic then judges
execution only. Stop iterating when the score stops rising or findings start contradicting decisions: that is the point
where the human's eye is worth more than another round.

## Loop
render → gates → sheets → critic → apply the top fix (or, when several findings live in the same scene, that
scene's fixes together) → snapshot the changed beats → re-render. Max 3 rounds; keep the best version (by gates passed,
then rubric yes-count). Save `critique/critique-N.md` each round. Then `review.py` and the human.
