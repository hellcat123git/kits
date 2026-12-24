# Lane: oss        Run: 2026-12-24   Calls used: ~19/20 tool calls (shell calls bundle many API/raw fetches)

## Questions
- Q1 Composition/render and speed on Apple Silicon — partly (speed: only a competitor's benchmark)
- Q2 Free natural TTS, commercial OK — answered (quality not listened to)
- Q3 Word-timed captions — answered (Mac speed UNVERIFIED)
- Q4 Depth / 2.5D parallax — answered
- Q5 Image gen (Mac, Kaggle) and video gen (Kaggle) — partly (no M5 Air timings; one T4 user report for video)
- Q6 Music/SFX — answered for licences (Freesound not checked)
- Q7 Thumbnails, background removal — answered

## Queries run
- npm / pypi JSON: 19 packages → useful
- huggingface model API: 30+ repos (licence tags) → useful
- gh-scout meta: 25 repos → useful
- github-raw READMEs/LICENSEs: Remotion, DA-V2, Wan, HunyuanVideo, CogVideo, DepthPro, DepthFlow, mflux, ACE-Step, LTX, mlx-audio, Chatterbox, Piper → useful
- exa: "Kaggle P100 T4 removed 2026", "Wan TI2V-5B Kaggle T4", "Pixabay music Content ID claim" → useful; "Remotion HyperFrames render speed Mac" → rate-limited
- web search: HyperFrames vs Remotion speed; Stability licence; YouTube Audio Library; mflux M5 Air → partly
- DeepWiki: HyperFrames local TTS/captions/depth → useful

## Candidates
Versions and stars are live (2026-12-24). "M5" / "T4" = from docs or licence pages, NOT run. "-" = not checked.

| name | link | what (version) | stars | pushed | license (code / weights) | M5 / Kaggle T4 | commercial | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|---|---|
| HyperFrames | github.com/heygen-com/hyperframes | HTML to MP4, 0.10.68 | 113185 | 2026-12-24 | Apache-2.0 | yes / - | yes | 3 | default | OS1, OS2, OS20 |
| Remotion | github.com/remotion-dev/remotion | React to MP4, 4.0.551 | 81263 | 2026-12-24 | own licence: free for individuals and up to 3 employees | yes / - | yes if eligible | 3 | alternative | OS3 |
| Motion Canvas | github.com/motion-canvas/motion-canvas | core 3.17.2 (npm last 2025-02-16) | 21600 | 2026-07-02 | MIT | UNVERIFIED | yes | 1 | skip | OS1 |
| Manim CE | github.com/ManimCommunity/manim | 0.22.1, math/diagram scenes | 44820 | 2026-12-24 | MIT | UNVERIFIED | yes | 2 | add-on | OS1 |
| MoviePy | github.com/Zulko/moviepy | 2.2.1 | 15409 | 2026-08-26 | MIT | UNVERIFIED | yes | 1 | glue only | OS1 |
| FFmpeg | ffmpeg.org | encode/mux; VideoToolbox on Mac (UNVERIFIED here) | - | - | UNVERIFIED (LGPL/GPL by build) | UNVERIFIED | yes | 3 | dependency | - |
| Kokoro-82M | huggingface.co/hexgrad/Kokoro-82M | kokoro 0.9.4; mlx-audio 0.6.13 | 11005 | 2025-08-06 | Apache-2.0 / Apache-2.0 | yes (MLX) / yes likely | yes | 3 | default TTS | OS4, OS6 |
| Chatterbox | github.com/resemble-ai/chatterbox | 0.1.7; multilingual V3, Turbo 350M, emotion tags | 29202 | 2026-11-04 | MIT / MIT | MLX port in mlx-audio / UNVERIFIED | yes (watermark terms not checked; clone only own voice) | 3 | expressive option | OS4, OS6, OS7 |
| Orpheus | github.com/canopyai/Orpheus-TTS | Llama-3b TTS | 6442 | 2025-12-05 | Apache-2.0 / apache tag, gated (Llama base terms UNVERIFIED) | llama.cpp path / - | likely | 1 | skip | OS4 |
| Piper | github.com/OHF-Voice/piper1-gpl | 1.9.2 | 6737 | 2026-12-21 | GPL-3.0 / per-voice MODEL_CARD (repo tag MIT) | CPU | check each voice | 1 | fallback | OS8 |
| F5-TTS | github.com/SWivid/F5-TTS | 1.2.0 | 15811 | 2026-12-24 | MIT / CC-BY-NC-4.0 | - | NO (weights) | 0 | avoid | OS4 |
| edge-tts | github.com/rany2/edge-tts | 7.4.2, calls Microsoft online service | 12920 | 2026-12-24 | NOASSERTION / hosted | online | unclear (ToS not read) | 0 | avoid | OS1 |
| whisper.cpp | github.com/ggml-org/whisper.cpp | word timing, Metal | 56418 | 2026-12-11 | MIT | yes / - | yes | 3 | default captions | OS9 |
| mlx-whisper | pypi.org/project/mlx-whisper | 0.4.3 (2025-08-29) | - | - | MIT | yes / no | yes | 3 | alternative | OS1 |
| WhisperX | github.com/m-bain/whisperX | 3.8.6, forced alignment | 27120 | 2026-11-21 | BSD-2-Clause (alignment model licences not checked) | CPU on Mac (UNVERIFIED) / yes likely | yes | 2 | if timing is off | OS9 |
| stable-ts | github.com/jianfch/stable-ts | 2.19.1 | 2291 | 2026-05-30 | MIT | - | yes | 1 | ARCHIVED | OS9 |
| Depth Anything V2 Small | huggingface.co/depth-anything/Depth-Anything-V2-Small | 24.8M params; Core ML build exists | 9406 | 2026-03-24 | Apache-2.0 / Apache-2.0 | yes / yes | yes | 3 | default depth | OS10 |
| DA V2 Base / Large | huggingface.co/depth-anything | 97.5M / 335.3M params | - | - | weights CC-BY-NC-4.0 | - | NO | 0 | avoid | OS10 |
| DA3-BASE | huggingface.co/depth-anything/DA3-BASE | newer depth model | - | - | weights Apache-2.0 | UNVERIFIED | yes | 2 | test vs V2-Small | OS10 |
| Depth Pro | github.com/apple/ml-depth-pro | sharp metric depth; also inside mflux | - | - | weights apple-amlr: research only | yes | NO | 0 | avoid | OS11 |
| MiDaS | github.com/isl-org/MiDaS | older depth | - | - | not checked | - | - | 0 | superseded (opinion) | - |
| DepthFlow | github.com/BrokenSource/DepthFlow | image + depth to parallax video, 1.0.1, torch + GLSL | 1614 | 2026-11-13 | AGPL-3.0; README encourages commercial use | UNVERIFIED on Mac | yes for output (per README) | 2 | dependency candidate | OS12 |
| mflux | github.com/filipstrand/mflux | MLX image gen 0.25.0 | - | - | MIT / per model | yes / no | per model | 3 | default image tool | OS13 |
| Z-Image-Turbo | huggingface.co/Tongyi-MAI/Z-Image-Turbo | 6B; ~31GB full, 4-bit build available | - | - | Apache-2.0 | yes via mflux (quantized) / likely | yes | 3 | default image model | OS13, OS14 |
| FLUX.2 klein 4B | huggingface.co/black-forest-labs/FLUX.2-klein-4B | image + edit | - | - | Apache-2.0 (9B variants: other) | likely / likely | yes | 3 | alternative | OS14 |
| FLUX.1 schnell | huggingface.co/black-forest-labs/FLUX.1-schnell | gated download | - | - | Apache-2.0 | quantized / needs offload or quant (UNVERIFIED) | yes | 2 | alternative | OS14 |
| FLUX.1 dev | huggingface.co/black-forest-labs/FLUX.1-dev | - | - | - | flux-1-dev non-commercial | - | model use NO | 0 | avoid | OS14 |
| FLUX 3 Image klein | huggingface.co/black-forest-labs/flux-3-image-klein | 5.6B; 9.2GB at q8 (README, M4 Pro) | - | - | FLUX Kommunity: non-commercial, plus commercial OUTPUTS for users under US$5M | yes / - | outputs yes if under US$5M (read licence) | 2 | optional | OS13 |
| Qwen-Image | huggingface.co/Qwen/Qwen-Image | strong text | - | - | Apache-2.0 | heavy for 16GB (UNVERIFIED) | yes | 1 | optional | OS14 |
| SDXL 1.0 | huggingface.co/stabilityai/stable-diffusion-xl-base-1.0 | - | - | - | openrail++ | yes / yes | yes with use restrictions | 2 | fallback | OS14 |
| SD 3.5 medium | huggingface.co/stabilityai/stable-diffusion-3.5-medium | gated | - | - | Stability Community (free under US$1M) | likely / likely | yes under threshold | 1 | optional | OS14, OS18 |
| ComfyUI / Draw Things | github.com/comfyanonymous/ComfyUI ; drawthings.ai | GUI runners (MPS / native) | - | - | not checked | yes / ComfyUI yes | per model | 1 | optional | OS16 |
| Wan2.2 TI2V-5B | huggingface.co/Wan-AI/Wan2.2-TI2V-5B | T2V + I2V 720p24 | 20695 | 2026-09-21 | Apache-2.0 / Apache-2.0 | no (not tried) / yes, slow | yes | 2 | hero shots only | OS15, OS16 |
| Wan2.1 T2V-1.3B | huggingface.co/Wan-AI/Wan2.1-T2V-1.3B | 480p, 8.19GB VRAM | - | - | Apache-2.0 | - / yes | yes | 2 | fast drafts | OS15 |
| LTX-Video / LTX-2.3 | github.com/Lightricks/LTX-2 | fast video gen | 11818 (LTX-Video) | 2026-11-02 | code Apache / LTX community licence (threshold US$10M revenue); old 2B v0.9.x has own licences, not read | - / 2B likely, 2.3 UNVERIFIED | yes under threshold (read terms) | 2 | test | OS17 |
| HunyuanVideo 1.5 | huggingface.co/tencent/HunyuanVideo-1.5 | min 14GB with offload | - | - | Tencent community; excludes EU, UK, South Korea | - / tight | yes inside territory (read terms) | 1 | optional | OS19 |
| CogVideoX 2B / 5B | github.com/zai-org/CogVideo | diffusers from 4GB / 5GB | - | - | 2B Apache-2.0; 5B custom | - / yes | 2B yes | 1 | dated | OS19 |
| ACE-Step 1.5 | github.com/ace-step/ACE-Step-1.5 | music gen; MLX macOS scripts | - | - | MIT / MIT tag | yes / yes | yes by licence (Content ID risk not assessed) | 3 | default AI music | OS21 |
| Stable Audio Open | huggingface.co/stabilityai/stable-audio-open-1.0 | SFX/loops, gated | - | - | Stability Community (free under US$1M) | UNVERIFIED | yes under threshold | 2 | SFX option | OS18 |
| MusicGen | huggingface.co/facebook/musicgen-small | - | - | - | weights CC-BY-NC-4.0 | - | NO | 0 | avoid | OS22 |
| YouTube Audio Library | support.google.com/youtube/answer/3376882 | music + SFX | - | - | Standard (no credit) or CC (credit) | any | yes, per track terms | 3 | default music | OS23 |
| Pixabay music | pixabay.com | stock music | - | - | Content License; some tracks are Content ID registered | any | yes, claims possible | 2 | backup | OS24 |
| rembg + BiRefNet | github.com/danielgatis/rembg | 2.0.97, cut out foreground | 26359 | 2026-12-23 | MIT / BiRefNet MIT | yes (CPU) / yes | yes (other bundled models differ; pick birefnet) | 3 | default cutout | OS25 |
| RMBG-2.0 | huggingface.co/briaai/RMBG-2.0 | cutout | - | - | bria-rmbg-2.0, gated (terms not read) | - | assume NO without licence | 0 | avoid | OS25 |
| Satori | github.com/vercel/satori | HTML/CSS to SVG thumbnails | 14322 | 2026-12-18 | MPL-2.0 | yes | yes | 2 | optional; a HyperFrames/Remotion still also works | OS26 |

## Findings
- Kaggle retired the P100 on 2026-09-15; T4 x2 (16 GB each) remains. Do not plan around P100 [OS27].
- One Kaggle user: Wan2.2 FastWan on a T4, 1280x704, 121 frames (24fps, ~5 s), 20 steps took about 23 minutes; 864x480, 81 frames, 3 steps about 191 s including model download. GPU queue can be long [OS16]. So generated video suits a few hero shots, not whole videos (inference).
- Non-commercial traps: F5-TTS, MusicGen, DA V2 Base/Large, Depth Pro (research only), FLUX.1 dev. Depth Pro ships inside mflux, whose code is MIT, so the tool licence does not cover the weights [OS4][OS10][OS11][OS13][OS14].
- HyperFrames has offline Kokoro TTS, Whisper/Parakeet word timings, parallax catalog components and u2net_human_seg cut-outs (DeepWiki summary, not verified in code) [OS20]. It may cover most of the local stack with one install.
- Render speed: the only number found is from a competing tool (raea), on an M5 Pro, six components at 720p: raea 7.2 s, Remotion 4.0.390 25 s, HyperFrames 0.9.25 34.5 s [OS28]. Treat as weak. Remotion under Rosetta can be up to 2x slower, so use native arm64 Node [OS29]. FFmpeg-only filters vs browser renderers on M5: UNVERIFIED.
- DepthFlow claims up to 8k50fps with an RTX 3060-class GPU; no Mac figure [OS12].
- mflux notes about 30% faster denoising with bfloat16 on M5 for Z-Image; no M5 Air seconds-per-image found [OS13].

## Recommended free default stack
| step | default | backup |
|---|---|---|
| render/compose | HyperFrames on M5 (Apache-2.0) | Remotion (free for an individual); Manim for diagrams |
| encode/mux | FFmpeg | - |
| voice | Kokoro-82M (mlx-audio or HyperFrames built-in) | Chatterbox |
| captions | whisper.cpp or mlx-whisper (large-v3-turbo), animate in composition | WhisperX |
| images | mflux + Z-Image-Turbo 4-bit on M5 | FLUX.2 klein 4B; batch on Kaggle T4 |
| depth / parallax | DA V2 Small + 2.5D layers/shader in the composition | DepthFlow |
| cut-out | rembg with BiRefNet | - |
| AI video (optional) | Wan2.2 TI2V-5B (I2V) on Kaggle T4, few shots | Wan2.1 1.3B, LTX |
| music / SFX | YouTube Audio Library | ACE-Step 1.5; Freesound CC0 (not checked) |
| thumbnail | still frame from the render tool + generated art | Satori / Pillow |

## Counter-evidence / problems found
- A 16 GB M5 Air shares memory between OS, browser renderer and models: run image gen, TTS and render one at a time (inference). The Air is fanless, so long batches may throttle (inference).
- Wan README's consumer-GPU claim is for a 4090-class card; T4 needs offload/fp16 and is slow [OS15][OS16].
- Piper voices: project says research/personal intent and each MODEL_CARD carries its own licence [OS8].
- Pixabay tracks can draw Content ID claims [OS24].
- Parallax from one depth map breaks at large camera moves (edge stretching): general knowledge, UNVERIFIED here; keep moves small or use separate fg/bg layers.

## Gaps and suggested depth checks
- Time on the actual M5: 30 s HyperFrames vs Remotion render; Z-Image 4-bit seconds per image; Kokoro real-time factor.
- Listen to Kokoro vs Chatterbox; check Chatterbox watermark.
- Kaggle weekly quota and terms (SD/RK lanes). AIKosh not covered.
- Read in full: LTX-2 LICENSE-2, FLUX Kommunity licence, Stability licence text (stability.ai blocked by proxy; threshold is from search summary), Llama terms for Orpheus.
- Freesound, FFmpeg licence/VideoToolbox, ComfyUI/Draw Things, MiDaS not checked.

## Sources
- OS1 https://pypi.org + https://registry.npmjs.org (package JSON); GitHub search API metadata — registry — 2026-12-24 — api
- OS2 https://github.com/heygen-com/hyperframes — repo — 2026-12-24 — api
- OS3 https://raw.githubusercontent.com/remotion-dev/remotion/main/LICENSE.md — docs — 2026-12-24 — fetch
- OS4 https://huggingface.co/api/models/{Kokoro-82M,chatterbox,F5-TTS,orpheus} (e.g. https://huggingface.co/SWivid/F5-TTS) — registry — 2026-12-24 — api
- OS6 https://github.com/Blaizzy/mlx-audio — repo — 2026-12-24 — fetch
- OS7 https://github.com/resemble-ai/chatterbox — repo — 2026-12-24 — fetch
- OS8 https://raw.githubusercontent.com/OHF-Voice/piper1-gpl/main/docs/VOICES.md — docs — 2026-12-24 — fetch
- OS9 https://github.com/ggml-org/whisper.cpp — repo — 2026-12-24 — api
- OS10 https://raw.githubusercontent.com/DepthAnything/Depth-Anything-V2/main/README.md — docs — 2026-12-24 — fetch
- OS11 https://huggingface.co/apple/DepthPro/raw/main/LICENSE — docs — 2026-12-24 — fetch
- OS12 https://github.com/BrokenSource/DepthFlow — repo — 2026-12-24 — fetch
- OS13 https://github.com/filipstrand/mflux — repo — 2026-12-24 — fetch
- OS14 https://huggingface.co/api/models (image model licence tags) — registry — 2026-12-24 — api
- OS15 https://raw.githubusercontent.com/Wan-Video/Wan2.2/main/README.md — docs — 2026-12-24 — fetch
- OS16 https://www.kaggle.com/discussions/general/767584 — forum — 2026-12-24 — search-snippet
- OS17 https://raw.githubusercontent.com/Lightricks/LTX-2/main/LICENSE-2 — docs — 2026-12-24 — fetch
- OS18 https://stability.ai/license — docs — 2026-12-24 — search-snippet
- OS19 https://huggingface.co/tencent/HunyuanVideo-1.5 ; https://github.com/zai-org/CogVideo — docs — 2026-12-24 — fetch
- OS20 https://deepwiki.com/search/ebdbe99b-557e-45db-bd56-5f1a5877449e — docs — 2026-12-24 — api
- OS21 https://github.com/ace-step/ACE-Step-1.5 — repo — 2026-12-24 — fetch
- OS22 https://huggingface.co/facebook/musicgen-small — registry — 2026-12-24 — api
- OS23 https://support.google.com/youtube/answer/3376882 — docs — 2026-12-24 — search-snippet
- OS24 https://pixabay.com/blog/posts/how-to-clear-a-youtube-content-id-claim-with-a-pix-190/ — blog — 2026-12-24 — search-snippet
- OS25 https://huggingface.co/ZhengPeng7/BiRefNet ; https://huggingface.co/briaai/RMBG-2.0 ; https://github.com/danielgatis/rembg — registry — 2026-12-24 — api
- OS26 https://github.com/vercel/satori — repo — 2026-12-24 — api
- OS27 https://www.kaggle.com/discussions/product-announcements/735239 — forum — 2026-12-24 — search-snippet
- OS28 https://www.revid.ai/raea-vs-remotion — blog — 2026-12-24 — search-snippet
- OS29 https://www.remotion.dev/docs/troubleshooting/rosetta — docs — 2026-12-24 — search-snippet
