# Assets: SVG first, generated images only under a style lock

## Order of preference
1. **Code-drawn SVG** in the composition: characters, devices, diagrams, maps, UI. Consistent by construction (one
   element reused), sharp at any zoom (zoom-throughs need that), free, editable by Claude. Default for every preset.
2. **Public-domain / licensed media**: NASA, Wikimedia Commons (check each file's licence), Library of Congress, Natural
   Earth (maps). Pexels / Pixabay: free to use, but don't build a video around stock that doesn't show the claim.
3. **Generated images** (backgrounds, textures, props), only on your own machine with a commercial-use model, and only
   under a style lock: fixed prompt suffix from the art sheet, same seed family, palette-mapped to the sheet colours,
   cut out (BiRefNet), depth-mapped for 2.5D. Never realistic people, real places presented as real, or logos.
4. **Generated video**: avoid. Free GPUs are slow and the motion reads as AI. If used: one 1.5-3 s hero shot, one action,
   no hands, no faces; disclose if realistic.

## Free tools that run on a Mac (Apple Silicon), commercial use allowed (checked Dec 2026)
| job | tool | licence | note |
|---|---|---|---|
| images | mflux 0.25.0 + Z-Image-Turbo | MIT / Apache-2.0 | avoid FLUX.1 dev (non-commercial) |
| cut-outs | rembg 2.0.97 with **BiRefNet** set explicitly | MIT | rembg's default model is non-commercial for paid use |
| depth for 2.5D | Depth Anything V2 **Small** | Apache-2.0 | Base/Large are non-commercial |
| background removal for video | `hyperframes remove-background` | Apache-2.0 | local model download |
| voice | Kokoro-82M via `hyperframes tts` | Apache-2.0 | voices: `hyperframes tts --list` |
| word timing | `hyperframes transcribe` (whisper.cpp) | MIT | model download on first use |
| music | YouTube Audio Library, your own | per track | avoid MusicGen (non-commercial); HyperFrames' MusicGen fallback is off-limits for monetised videos |
| SFX | `scripts/sfx.py` (generated, no licence issues), Freesound CC0 | – | |
Kaggle's free GPUs are for experiments: its terms are non-commercial, so don't produce monetised videos there.

## Consistency rules
- One DOM element (or one `<symbol>`) per reused thing: hero, props, stage. Change its state, not its drawing.
- The hero keeps one colour (`video.hero.fixed_color`) through every colour-script section.
- Generated images: write the prompt suffix into `art/overrides.json` (`"prompt_suffix": "flat vector, #0E1B3D ground, amber
  accents, no text"`) and keep a registry `assets/registry.json` (`id, file, prompt, seed, licence`).
- Every third-party file gets a line in `assets/CREDITS.md` (source, licence, link).
