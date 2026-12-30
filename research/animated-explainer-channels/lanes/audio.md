# Lane: audio        Run: 2026-12-30   Calls used: 21/22
## Questions
- Q1 Better open TTS than Kokoro: answered on licence/features; "sounds better" NOT verified by ear
- Q2 Free music: answered
- Q3 SFX: answered (models partly)
- Q4 Mix chain: answered (settings are engineering defaults)
- Q5 Why cheap audio sounds amateur: weak evidence (practitioner blogs only)

## Queries run
- web: best open source TTS December 2026; TTS arena leaderboard open weights 2026; Qwen3-TTS problems; VoxCPM2 issues
- web: ACE-Step licence; YouTube AI music/SFX; voiceover chain; story sound design; YouTube inauthentic content; CC0 SFX; Stability licence / Ming review
- HF model API + READMEs; GitHub raw READMEs (Ming, VibeVoice)
- Failed: artificialanalysis.ai does not resolve (outside allowed domains); gh search (GraphQL blocked); Chatterbox issue search returned nothing

## Candidates
| name | link | what | licence | VRAM/size | fit 0-3 | evidence |
|---|---|---|---|---|---|---|
| VoxCPM2 | https://huggingface.co/openbmb/VoxCPM2 | voice design from text, cloning with style prompt, 48 kHz | apache-2.0 | ~8 GB | 3 | AU4 |
| Chatterbox | https://huggingface.co/ResembleAI/chatterbox | cloning + exaggeration/cfg dial | mit | 500M params | 3 | AU5 |
| Chatterbox-Turbo | https://huggingface.co/ResembleAI/chatterbox-turbo | [laugh] [cough] [chuckle] tags, English | mit | 350M | 2 | AU6 |
| Qwen3-TTS VoiceDesign / CustomVoice | https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign | instruct-controlled voice and emotion | apache-2.0 | 1.7B, VRAM UNVERIFIED | 3 | AU7 |
| Ming-3.0-tts-0.5B | https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B | design, clone, emotion, 14 sound tags, UK_George / US_Emma | mit | 3.0 GB download; tested on H800/H20 only | 2 | AU8 |
| Fish drama-3 | https://huggingface.co/fishaudio/drama-3 | tops open-weight ranking (snippet) | fish community licence, terms NOT read | ? | 1 | AU2 |
| Breeze TTS 2 | https://huggingface.co/BreezeBlue/Breeze-TTS-2 | high ranked | research / non-commercial weights AND outputs | ? | 0 | AU9 |
| ACE-Step 1.5 | https://huggingface.co/ACE-Music/Ace-Step1.5 | text-to-music, instrumental | mit; card says outputs usable commercially | card: <4 GB | 3 | AU11 |
| MOSS-SoundEffect v2.0 | https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0 | text-to-SFX up to 30 s | apache-2.0 | VRAM UNVERIFIED | 2 | AU12 |
| Kenney audio / Freesound (CC0 filter) | https://www.kenney.nl/assets/rpg-audio | recorded SFX | CC0 (Freesound is per file) | none | 3 | AU13 |
| Stable Audio Open 1.0 | https://huggingface.co/stabilityai/stable-audio-open-1.0 | SFX/loops | Stability community: free under $1M revenue; gated | ? | 1 | AU14 |

Rejected for licence: MusicGen (cc-by-nc-4.0), MMAudio (cc-by-nc-4.0) [AU10]. IndexTTS-2/2.5 (custom "other"/untagged, not read). HunyuanVideo-Foley (Tencent community licence, not read). VibeVoice (MIT tag, but repo marks TTS code disabled, notes spontaneous singing) [AU15].

## Findings
- Vendor/SEO guides most often name Qwen3-TTS as general pick, Kokoro as the small/CPU pick [AU1]
- Artificial Analysis open-weight order per search snippet: Fish Drama 3 1285, Breeze TTS 2 1236, Ming-3.0-tts 1175. Top two are not freely commercial; Ming is the best permissive one. UNVERIFIED (page not reachable; snippets disagree across dates) [AU2]
- TTS Arena top is dominated by closed models [AU2]
- Qwen3-TTS anecdotes: unprompted laughs/sighs on long passages; cloned emotion flat. Chatterbox: artefacts at end of long clips and start of clips at high exaggeration + low cfg [AU3]
- VoxCPM2 own card: design/style vary between runs, generate 1-3 takes [AU4]
- Chatterbox card: default exaggeration 0.5 / cfg 0.5; for drama cfg ~0.3, exaggeration ~0.7+; outputs carry inaudible Perth watermark [AU5]
- Ming card: weak point is emotion that the text itself does not imply [AU8]
- YouTube: July 2026 clarification targets repetitive/mass-produced channels; AI use alone is not disqualifying [AU16]
- Voice chain consensus: noise reduction, EQ (HPF, cut 200-400 Hz, presence 1.5-5 kHz), compression, de-ess 5-8 kHz, limit; about -14 LUFS, true peak below -1 dBTP [AU17]
- Practitioner consensus on amateur faults: audio treated as afterthought, uneven levels, slack pacing, voice not matching tone; no rigorous study found [AU18]
- Local ffmpeg has loudnorm, sidechaincompress, deesser, acompressor, afir, arnndn, alimiter, firequalizer. pedalboard not listed by pip [local check]

## Recommended recipe
1. Audition (user listens; agent cannot hear): same 6 lines (calm narration, whisper, shout, sad, laugh, child voice) through VoxCPM2, Chatterbox, Qwen3 VoiceDesign, Ming 0.5B on Kaggle T4.
2. Cast: design one reference clip per character (VoxCPM2 or Qwen VoiceDesign), keep the file, clone from it for every line. No real people's voices.
3. Generate per sentence/short line, 3 takes, fixed seeds logged. Auto-reject: transcribe (Whisper) and compare text, check duration outliers, trim silence. Then place pauses in the timeline rather than in TTS.
   `pip install voxcpm` ; `VoxCPM.from_pretrained("openbmb/VoxCPM2")`; design = "(description, emotion)text"; clone = reference_wav_path
   `pip install chatterbox-tts` ; `generate(text, audio_prompt_path=ref, exaggeration=0.7, cfg_weight=0.3)`
   `pip install -U qwen-tts` ; `generate_voice_design(...)` (method name UNVERIFIED) / `generate_custom_voice(instruct=...)`
   Separate environment per model (dependency pins differ; UNVERIFIED).
4. Music: ACE-Step 1.5 instrumental, several candidates per mood, 2-3 cues per video not one loop. Keep seed + prompt as provenance. Do not register in Content ID.
5. SFX: CC0 recordings first (footsteps, doors, whooshes, ambience); MOSS-SoundEffect only for gaps. Always lay a low ambience bed per scene.
6. Mix (starting values, mine, tune by ear): per voice `highpass=f=80, equalizer=f=300:t=q:w=1:g=-2, equalizer=f=3500:t=q:w=1:g=2, acompressor=threshold=-18dB:ratio=3:attack=10:release=120, deesser`; one shared short room reverb (low wet) on characters, narrator drier; music about 15-20 dB under voice plus `sidechaincompress` (ratio ~4, attack 20 ms, release 400 ms); master two-pass `loudnorm=I=-14:TP=-1.5:LRA=11` then 48 kHz.
7. Delivery: write for the ear (short sentences, punctuation for acting), vary pace, leave 0.3-1.0 s before reveals, J-cut sound into next scene.

## Counter-evidence / problems
- No independent listening test shows VoxCPM2/Chatterbox beat Kokoro for this use. Audition required.
- Emotion in open models is inconsistent; take selection by a human matters.
- T4 has 16 GB per card and weak bfloat16 support; P100 may not work with current PyTorch wheels (UNVERIFIED, general knowledge). Prefer T4.
- Kaggle weekly GPU quota UNVERIFIED. CPU-only TTS on the 4-CPU box likely slow (UNVERIFIED).
- Model-generated music/SFX licence does not give exclusivity or immunity from false Content ID claims [AU19]

## Gaps and suggested depth checks
- Allow artificialanalysis.ai in network settings to confirm rankings
- Read Fish Audio Community License (drama-3 may allow small creators; unknown)
- Popular animated-story channels' audio was not analysed directly (no video/audio access in this lane)
- ACE-Step training-data claim is vendor's own

## Sources
- AU1 https://www.cekura.ai/blogs/open-source-tts — blog — 2026-12-30 — search-snippet
- AU2 https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice/open-weights — registry — search-snippet
- AU3 https://spokio.pro/chatterbox-vs-qwen3-tts-technical-comparison (+ https://github.com/BobbyJoeCool/Voicewright/issues/39) — blog — search-snippet
- AU4 https://huggingface.co/openbmb/VoxCPM2 — registry — api/README
- AU5 https://huggingface.co/ResembleAI/chatterbox — registry — api/README
- AU6 https://huggingface.co/ResembleAI/chatterbox-turbo — registry — README
- AU7 https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign — registry — api/README
- AU8 https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B (+ https://github.com/inclusionAI/Ming-3.0-tts) — registry — README
- AU9 https://huggingface.co/BreezeBlue/Breeze-TTS-2 — registry — README
- AU10 https://huggingface.co/facebook/musicgen-large , https://huggingface.co/hkchengrex/MMAudio — registry — api
- AU11 https://huggingface.co/ACE-Music/Ace-Step1.5 — registry — README
- AU12 https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0 — registry — README
- AU13 https://www.kenney.nl/assets/rpg-audio — docs — search-snippet
- AU14 https://stability.ai/license — docs — search-snippet
- AU15 https://github.com/microsoft/VibeVoice — repo — README
- AU16 https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/ — blog — search-snippet
- AU17 https://www.sageaudio.com/articles/how-to-make-voice-over-sound-better — blog — search-snippet
- AU18 https://c-istudios.com/video-editing-mistakes-that-kill-engagement-and-reduce-watch-time/ — blog — search-snippet
- AU19 https://air.io/en/air-music/monetize-ai-music-on-youtube — blog — search-snippet
