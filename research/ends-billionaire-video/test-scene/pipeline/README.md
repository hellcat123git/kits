# One-shot pipeline

```bash
pipeline/make.sh shot.json <toolchain-dir> <work-dir> 1.2,2.1,4.0   # still frames into sheet.jpg (design loop)
pipeline/make.sh shot.json <toolchain-dir> <work-dir>               # voices, frames, sound, video, checks
```
- `shot.json`: page, length, spoken lines (time, voice, speaker), music and sound-effect cues.
- The page's `draw(t, T)` gets `T.mouth[speaker]`, per-frame loudness from the real audio, for lip-sync.
- `check.py` covers length, loudness and frozen stretches. Design, acting and timing still need eyes and ears.
- `<toolchain-dir>` is a project made by the shorts kit's `new.sh` (voice engine). `font.js` (Patrick Hand, OFL,
  `@fontsource/patrick-hand@6.0.2`, base64 `@font-face` injected by script) is generated locally and not committed.
