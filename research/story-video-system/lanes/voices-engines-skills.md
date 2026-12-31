# Lane: voices-engines-skills        Run: 2026-12-31   Calls used: 32/35

## Questions
- Q1 free voice model with controllable emotion + consistent clone: answered on paper; no audio heard, nothing run
- Q2 faster free Blender alternative: partly (speed not measured)
- Q3 skills/agents for cinematography, story, critique: answered; few hard numbers exist in them

## Queries run
- HF api/raw: 16+ model ids, LICENSE files of IndexTTS2/2.5, S2-Pro, Drama-3, Higgs 3, ZONOS3-Small
- websearch: TTS arena; AA open-weights Elo; Higgs vs Drama-3; Qwen3 clone emotion; Higgs on T4
- gh search: cinematography / storyboard / animation principles / screenwriting / blender animation skills
- fetch: artificialanalysis.ai failed (host not in allowed network domains), so all Elo is search-summary only

## Candidates: voices
| model (HF id, sha) | licence (how checked) | emotion control | T4 fit | Elo (secondhand) | verdict |
|---|---|---|---|---|---|
| IndexTeam/IndexTTS-2 (740dcaff) | bilibili licence, file read: commercial OK below 100M MAU and RMB 1bn revenue | emo_vector, emo_audio_prompt, emo_alpha, use_emo_text; timbre ref separate | likely (fp16); VRAM UNVERIFIED | none found | first choice |
| bosonai/higgs-tts-3-4b (239f63fb) | research/NC, file read: Creator Use Grant allows monetised video with a Boson credit | inline <\|emotion:..\|>, <\|style:..\|>, <\|prosody:..\|>, <\|sfx:..\|> + clone | 9.3 GB weights; fp16 on T4 UNVERIFIED | ~1030 | second; A/B it |
| fishaudio/drama-3 (9718202c) | community licence, file read: commercial free below USD 500k revenue; no hosted service | free-text bracket stage directions + clone | no: 41.5 GB (int4 24 GB), SGLang/vLLM, measured on H200 | ~1275-1286, top open | hosted playground only |
| Qwen/Qwen3-TTS-12Hz-1.7B-{Base,CustomVoice,VoiceDesign} (fd4b2543/0c0e3051/5ecdb673) | apache-2.0 tag, no LICENSE file in HF repo | instruct only on CustomVoice (preset speakers) and VoiceDesign; Base clone has no instruct in README | yes | ~931 | weak for acted clone |
| ResembleAI/chatterbox (5bb1f6ee) | mit tag, no LICENSE file in HF repo | exaggeration (default 0.5), cfg_weight; Turbo has [laugh] tags | yes | ~1024 (HD ~1109, hosted) | one intensity knob, no emotion choice |
| fishaudio/s2-pro (1de9996b) | research licence, file read: commercial needs separate licence | tags | - | ~1121 | rejected |
| BreezeBlue/Breeze-TTS-2 (3e28c515) | research/NC name (file not read) | ? | ? | ~1215 | rejected |
| IndexTeam/IndexTTS-2.5 (c39ce5ba) | same bilibili terms (grep) | as IndexTTS2 (UNVERIFIED) | UNVERIFIED | none | try if 2 disappoints |
| Zyphra/ZONOS3-Mini (8843977b) | apache-2.0 tag, no LICENSE file | card claims word-level emotion/pace; API syntax not found in card | yes (0.1B active, CPU/phone claimed) | none found | cheap third A/B |
| Zyphra/ZONOS3-Small (39209811) | Apache LICENSE file | natural-language tags | no: repo asks for H100 80 GB (transformers path untested) | none | rejected |
| Zyphra/ZONOS2 (65f1e80f) | apache-2.0 tag | not checked | ? | none | superseded |
| canopylabs/orpheus-3b-0.1-ft (4206a56e) | apache-2.0 tag | tags | yes | none | stale (2025) |
| FunAudioLLM/Fun-CosyVoice3-0.5B-2512 (29e01c4e) | apache-2.0 tag | not checked | yes | none | not studied |
| microsoft/VibeVoice-1.5B (c00898d2) | mit tag | not checked | yes | none | not studied |
| maya-research/maya1 (b1b9b38c) | apache-2.0 tag | not checked | ? | none | not studied |
| openbmb/VoxCPM2 (7936080b) | apache-2.0 tag | current model | yes | none | baseline |
| Higgs Audio v2 | NOT checked (API returned no JSON) | - | - | - | superseded by 3 |

## Install and API (not run)
IndexTTS2 [VS1]: repo pins requires-python >=3.10,<3.12, torch 2.8, transformers 4.52.1. Kaggle is 3.12 so do NOT pip into
the system env; `git clone` at a pinned SHA, `uv sync --all-extras` (uv fetches Python), run with `uv run`.
  tts = IndexTTS2(cfg_path="checkpoints_2/config.yaml", model_dir="checkpoints_2", use_fp16=True)
  tts.infer(spk_audio_prompt=CHAR_REF, text=line, output_path=out, emo_vector=[0,0,0.6,0,0,0,0,0], use_random=False)
  vector order [happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]; or emo_audio_prompt=ACTED.wav, emo_alpha=0.9;
  use_emo_text with emo_alpha ~0.6 or lower (README advice).
Higgs 3 [VS3]: official path is SGLang-Omni (torch 2.15, transformers 5.19, Docker): impractical on Kaggle T4.
Community trust_remote_code port multimodalart/higgs-audio-v3-tts-4b-transformers @30f01593 [VS4] (needs transformers>=5.5;
third-party code, read its .py files first): AutoModelForCausalLM.from_pretrained(repo, trust_remote_code=True, dtype=...);
model.generate_speech(text, tokenizer, reference_audio=ref, reference_sample_rate=sr, reference_text=...). Card uses bfloat16;
T4 has no native bf16, so fp16/float32 split is an open test.
Qwen3 [VS5]: `pip install -U qwen-tts` (pins transformers==4.57.3, downgrades a preinstalled 5.x: use a venv);
generate_voice_design(text, language, instruct) -> create_voice_clone_prompt -> generate_voice_clone. Drop flash_attention_2 on T4.
Chatterbox [VS6]: `pip install chatterbox-tts` pins torch==2.6.0, transformers==5.2.0, numpy<2: use a venv.
  model.generate(text, audio_prompt_path=ref, exaggeration=0.7, cfg_weight=0.3)  (README "expressive" tip)

## Recipe to fix "flat or exaggerated" (my inference, untested)
1. One clean reference clip per character, fixed for the whole film (timbre).
2. Emotion set per line separately from timbre; start low (vector value or alpha 0.4-0.6), 3 takes, pick by ear.
3. For the lines that matter, have a person act the line and pass it as emo_audio_prompt.
4. User listens to a blind A/B of the same 6 lines: IndexTTS2 vs Higgs 3 vs current VoxCPM2.

## Engines
- Godot 4.8-stable (MIT, tag commit 6b1d9928, 123k stars): `--write-movie out.avi --fixed-fps 30 --resolution 1280x720`;
  non-real-time, AVI(MJPEG)/PNG/OGV. It is the only realistic "faster" option; the user's "free Blender alternative" is
  unidentified. GPL Blockbench is a low-poly modeller/animator, not a batch renderer. Armory (5.6k) is built on Blender;
  UPBGE is a Blender fork: neither is an alternative.
- Caveats (UNVERIFIED, from general knowledge): --headless uses a dummy display driver and renders no frames, so a
  cloud box needs xvfb + llvmpipe or a Kaggle GPU. Moving means rebuilding sets, rigs, camera code.
- Verdict: do not switch for quality. Switch only if render time is proven the bottleneck after a one-shot benchmark
  against Blender Eevee. Weak sets and acting are asset/direction problems. Speed comparison not measured.

## Skills (top 5, files read; all MIT LICENSE files; none installed)
1. svenkatreddy/universal-video-skills @5b4b426e (52 stars): camera-language.md + blocking-and-action.md.
   Adopt: each shot states size + angle + one move; 35/50/85mm; one move per shot; close-ups are spent sparingly;
   eye level by choice, low = power, high = vulnerable; push-in = realization; write the continuous performance
   (positions, props, eyelines, exit state) before the shot list; every character has a nameable verb; strike,
   witness reaction, then line; readable with sound off. Risk: has scripts; copy the .md only.
2. EL4CTEO/blender-skills @b41afe28 (8.6k): blender-camera-framing + blender-animation + asset-qa/review_shots.py.
   Adopt: automated framing gate, 5% safe margin (9:16: 192 px reserved at bottom of 1920), min-fill 0.9 for hero subjects;
   sample every 4th frame then all; block stepped, check silhouette flat-shaded, then splines; check foot drift/knee flips.
   Risk: has install.sh and Python runners; read before running.
3. remi-kailli/blender-procedural-animation-skill @66dc2e97 (347): acting-and-shots.md, visual-quality-contract.md.
   Adopt: per beat note want/trigger/start/key/end; timing and spacing separate; symptom table (floating, same tempo,
   frozen face); silent watch test; accent placed just after a word, not on it; review motion at real speed AND frame by
   frame (stills do not prove rhythm); clay + 1:1 crop detail tiers (meso bevels, contact shadows). Deliberately sets no
   shot-length or lens quotas.
4. zenstory-ai/drama-skills @11e51cd7 (6.5k, Chinese): short-drama-storyboard/references/shot-craft.md, short-drama-review.
   Adopt: every shot states what the viewer newly learns; always show how the hit character takes a heavy line; hide
   reveals (back, shoe, foreground occlusion) until the reveal shot; 24mm depth, 35/50mm natural, 85/135mm compression;
   cut on action; shot length follows performance; independent reviewer with Blocker/Major/Minor tickets and local fixes.
5. mira1di/dramaturg @f9359c36 (1 star): story critic. Adopt: state the story's intent before judging; every finding has a
   quote + location or is labelled impression; severity set before softening; no praise padding; 3-6 named lenses.
Not read: DenisHumen/cinema-skills, dylantarre/animation-principles, eternityspring/shuohao-skills, LottieFiles (UI motion).

## Counter-evidence / problems found
- No file read gives fixed shot lengths or a tested "hook" formula; any such number would be invented.
- Elo boards measure mostly provider voices, not cloned acted dialogue; summaries disagree between snapshots.

## Gaps
- Listening test; IndexTTS2 and Higgs VRAM/runtime on T4; Higgs fp16; ZONOS3-Mini emotion syntax; Godot vs Blender timing;
  Drama-3 attribution clauses; CosyVoice3/VibeVoice/Maya1 emotion APIs.

## Sources
- VS1 https://github.com/index-tts/index-tts — repo — 2026-12-31 — fetch
- VS2 https://huggingface.co/IndexTeam/IndexTTS-2/blob/main/LICENSE.txt — docs — 2026-12-31 — fetch
- VS3 https://huggingface.co/bosonai/higgs-tts-3-4b — docs — 2026-12-31 — api
- VS4 https://huggingface.co/multimodalart/higgs-audio-v3-tts-4b-transformers — repo — 2026-12-31 — api
- VS5 https://github.com/QwenLM/Qwen3-TTS — repo — 2026-12-31 — fetch
- VS6 https://github.com/resemble-ai/chatterbox — repo — 2026-12-31 — fetch
- VS7 https://huggingface.co/fishaudio/drama-3 — docs — 2026-12-31 — api
- VS8 https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice — docs — 2026-12-31 — search-snippet
- VS9 https://huggingface.co/Zyphra/ZONOS3-Mini — docs — 2026-12-31 — api
- VS10 https://github.com/Zyphra/ZONOS3-Small — repo — 2026-12-31 — fetch
- VS11 https://github.com/godotengine/godot-docs/blob/master/tutorials/animation/creating_movies.rst — docs — 2026-12-31 — fetch
- VS12 https://github.com/svenkatreddy/universal-video-skills — repo — 2026-12-31 — fetch
- VS13 https://github.com/EL4CTEO/blender-skills — repo — 2026-12-31 — fetch
- VS14 https://github.com/remi-kailli/blender-procedural-animation-skill — repo — 2026-12-31 — fetch
- VS15 https://github.com/zenstory-ai/drama-skills — repo — 2026-12-31 — fetch
- VS16 https://github.com/mira1di/dramaturg — repo — 2026-12-31 — fetch
