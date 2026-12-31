# Lane: blender-assets   Run: 2026-12-31   Calls used: 28/30
## Questions
- Q1 CC0 rigged+animated characters without login, with faces? answered (no single pack has both body clips and faces)
- Q2 CC0 interiors/town/Poly Haven: answered, with gaps (kitchen appliances, dentist chair)
- Q3 Blender skills for Claude Code: answered (metadata only; skill text not reviewed)
- Q4 Fastest Kaggle T4 render: partly (timings are from Colab T4, not Kaggle)

## Queries run
- gh: quaternius glb / kenney assets mirror / CC0 characters glb animated / vrm sample models CC0 / blender claude code skills / cmu mocap bvh
- WebSearch: Universal Animation Library; EEVEE headless EGL; T4 Cycles OptiX seconds per frame (nothing for T4)
- curl/ranged GET on raw.githubusercontent.com, api.polyhaven.com, dl.polyhaven.org, download.blender.org

## Access
- Refused by session proxy (not retried): kenney.nl, itch.io, poly.pizza, opengameart.org, mixamo.com, static.makehumancommunity.org, arweave.net.
  quaternius.com also failed (000); files.makehumancommunity.org returned 466. These say nothing about reachability from Kaggle.

## Candidates
| name | link | what | stars | pushed | license | fit 0-3 | label | evidence |
|---|---|---|---|---|---|---|---|---|
| madjin/vrm-samples | github.com/madjin/vrm-samples @e16eb187 | VRoid humans with face blendshapes, no clips | 108 | 2022-09 | CC0 in file metadata (the 4 below only) | 3 | use (faces) | BA1 |
| J-Ponzo/gltf-universal-animation-library | @e24c23cf | Quaternius UAL1 mannequin + 46 clips | 7 | 2025-06 | CC0 | 3 | use (body clips) | BA2 |
| Vuena/free-low-poly-characters-cc0 | @2c7dcbfc | 8 blocky chars, 10 clips incl wave; no morphs in file tested | 20 | 2026-11 | CC0 | 1 | fallback | BA3 |
| mintdotgg/free-animated-3d-characters | @48c62fa8 | 5 chars, 20 clips (greeting; no sit/talk); no morphs in file tested | 1 | 2026-12 | CC0 | 0 | skip | BA4 |
| mintdotgg/free-low-poly-models | @b16f8323 | low-poly props: door, city-bus, beds, desk, chairs, sofa, lamps | 3 | 2026-12 | CC0 (LICENSE) | 3 | use | BA5 |
| KayKit-Furniture-Bits-1.0 | @96d5930a | 53 gltf furniture | 14 | 2023-09 | CC0 (LICENSE.txt) | 3 | use | BA6 |
| KayKit-City-Builder-Bits-1.0 | | 41 gltf buildings/street | 51 | 2023-09 | CC0 | 2 | use (street) | BA7 |
| Poly Haven | api.polyhaven.com | 1088 HDRIs, 879 textures, 522 models | n/a | live | CC0 (site policy, not re-fetched) | 2 | use (HDRI/texture) | BA8 |
| saturday06/VRM-Addon-for-Blender | @589393c8 | VRM import into Blender 2.93-5.3 | 1814 | 2026-12 | MIT | 3 | use | BA9 |
| EL4CTEO/blender-skills | @b41afe28 | 28 skills: animation, camera framing, lighting, rendering | 8634 | 2026-12 | MIT | 2 | read | BA10 |
| RobLe3/cc-blender-skill | @a2634b58 | 32 SKILL.md incl animation-quality-gate, cameras, texture-state-animation | 287 | 2026-10 | MIT | 2 | read | BA11 |
| arjun988/blender-skills | @7867ac6d | ~105 SKILL.md (duplicated per harness): cinematography, qa-review | 10508 | 2026-12 | MIT | 1 | read selectively | BA12 |
| manfye/blender-film-making | @ab6335b5 | headless Cycles short pipeline with frame review | 51 | 2026-12 | MIT | 2 | read | BA13 |
| nocodehack/make-short | @5a17d351 | 2D characters in 3D Blender world | 101 | 2026-11 | MIT | 1 | read | BA14 |
| sunxiayi/make-blender-education-video-skill | @8fcc2095 | educational video skill | 94 | 2026-07 | MIT | 1 | read | BA14 |

## Findings
- VRM files HairSample_Male, HairSample_Female, Sendagaya_Shino, Sakurada_Fumiriya (vroid/beta/): embedded license CC0; 39-41 morph targets; presets A I U E O, Blink(_L/_R), Angry, Fun, Joy, Sorrow, Surprised. 15-19 MB, HTTP 200. Anime style; no animation clips. [BA1]
- UAL1 gltf (2.46 MB) clips include Idle_Loop, Idle_Talking_Loop, Walk_Loop, Walk_Formal_Loop, Sitting_Enter/Exit/Idle_Loop/Talking_Loop, Interact, PickUp_Table, Driving_Loop. No wave, hug or phone. [BA2]
- UAL to VRM needs a bone-name retarget with rest-pose correction (my inference, untested).
- CMU mocap BVH mirror is reachable (una-dinosauria/cmu-mocap, HTTP 206); may hold wave/hug motions, clips not checked; CMU terms are not CC0. [BA15]
- mint glbs verified 206 with glTF magic: brown-wooden-door 30 KB, city-bus 77 KB, bunk-bed 35 KB, computer-desk 7 KB. No fridge, stove, house or dentist chair seen in the file list I filtered. [BA5]
- Poly Haven: HDRI 2k kloofendal_48d_partly_cloudy_puresky HEAD 200, 5,451,493 bytes, application/octet-stream. [BA8]
- Blender: 4.5.18 LTS tar.xz HEAD 200, 377,791,068 bytes; 5.2.6 HEAD 200, 384,196,244 bytes; folders up to 5.3 exist. [BA16]
- Headless EEVEE falls back to Mesa llvmpipe silently on Colab; fix is an EGL vendor JSON /usr/share/glvnd/egl_vendor.d/10_nvidia.json pointing at libEGL_nvidia.so.0, then check the renderer name. Blender 5.3 defaults to Vulkan. Kaggle behaviour UNVERIFIED. [BA17][BA18]
- Third-party measurements on Colab T4 (2 vCPU) [BA18]: Cycles OptiX 720p 128spl 22.4 s (CUDA 19.0, CPU 58.5) in a probe; in a persistent process OptiX 13.4 s/frame, 10.3 s with persistent data, 9.1 s adaptive 0.05 + denoise (resolution of this set not captured); EEVEE 16spl first frame 86 s then 2.8-4.7 s; a 1440-frame 1080p 16spl EEVEE film about 13 s/frame plus about 13 min shader compile; 640x360 64spl Cycles 6.5 s.
- Estimate (mine): 2.5 min = 3600 frames at 24 fps. At 10 s/frame that is 10 h on one GPU, about 5 h split over two T4s (one process per GPU). Animating on twos (12 fps) halves it.

## Counter-evidence / problems
- Star counts of the new skill repos are very high for their age; treat popularity as weak evidence.
- Skill repos were not read for hooks or install scripts beyond file names; EL4CTEO ships install.ps1/.sh and plugin.json. Copy single SKILL.md files after review instead of installing.
- arjun988 is MCP-oriented per its description.

## Gaps
- Kaggle T4 x2 timing and EEVEE-on-GPU test (render one frame, print gpu.platform.renderer_get()).
- Kitchen appliances, dentist chair, exterior house with porch: not verified; build from primitives.
- UAL2 clip list and mirror; hug/phone/wave clips; 100Avatars VRM (arweave blocked).

## Sources
- BA1 https://github.com/madjin/vrm-samples — repo — 2026-12-31 — fetch
- BA2 https://github.com/J-Ponzo/gltf-universal-animation-library — repo — 2026-12-31 — fetch
- BA3 https://github.com/Vuena/free-low-poly-characters-cc0 — repo — 2026-12-31 — fetch
- BA4 https://github.com/mintdotgg/free-animated-3d-characters — repo — 2026-12-31 — fetch
- BA5 https://github.com/mintdotgg/free-low-poly-models — repo — 2026-12-31 — fetch
- BA6 https://github.com/KayKit-Game-Assets/KayKit-Furniture-Bits-1.0 — repo — 2026-12-31 — fetch
- BA7 https://github.com/KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0 — repo — 2026-12-31 — fetch
- BA8 https://api.polyhaven.com — docs — 2026-12-31 — api
- BA9 https://github.com/saturday06/VRM-Addon-for-Blender — repo — 2026-12-31 — api
- BA10 https://github.com/EL4CTEO/blender-skills — repo — 2026-12-31 — api
- BA11 https://github.com/RobLe3/cc-blender-skill — repo — 2026-12-31 — api
- BA12 https://github.com/arjun988/blender-skills — repo — 2026-12-31 — api
- BA13 https://github.com/manfye/blender-film-making — repo — 2026-12-31 — fetch
- BA14 https://github.com/nocodehack/make-short , https://github.com/sunxiayi/make-blender-education-video-skill — repo — 2026-12-31 — api
- BA15 https://github.com/una-dinosauria/cmu-mocap — repo — 2026-12-31 — fetch
- BA16 https://download.blender.org/release/ — docs — 2026-12-31 — fetch
- BA17 https://github.com/towndaily/colab-blender-l4-gpu-fix — repo — 2026-12-31 — fetch
- BA18 https://github.com/Duanhongzz/colab-gpu (docs/measurements.md) — repo — 2026-12-31 — fetch
