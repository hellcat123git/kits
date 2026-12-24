---
name: voice
description: Builds an evidence-backed profile of how the user writes from their own samples (measured rhythm, openings, stance, habits, and things they never do), saves it to content/voice.md, then checks drafts against it. Use when the user says "learn my writing style", "make it sound like me", "set up my voice", "does this sound like me?", or before drafting in their voice for the first time.
license: MIT
compatibility: Any agent with file access; scripts/voice_stats.py needs python3 only.
metadata:
  kit: content
  version: 2026.12.0
---

# Voice

Removing AI tells makes text sound less like a model; it doesn't make it sound like the writer. This skill does the second part.
Every rule in the profile cites evidence (a measurement, a quote from their samples, an edit they made, or something they said).
"Conversational but authoritative" with nothing under it is a rule the model will ignore.

## calibrate
1. **Samples**: ask for 3-10 pieces they wrote themselves, ≥ 1,500 words total, one register per profile (newsletter ≠ LinkedIn ≠
   docs: use `content/voice.<register>.md` for extra registers). Prefer writing done without AI help. Ask which piece they're proudest
   of (the reference sample). Under 1,500 words: calibrate anyway, mark `confidence: low`. Never calibrate from someone else's writing.
   Best extra evidence: **edit pairs** (an AI draft and the version they actually sent).
   Put samples in `content/samples/` (gitignored by the kit: they may be private).
2. **Measure**: `python3 scripts/voice_stats.py profile content/samples/*.md` → sentence and paragraph length (mean and spread),
   punctuation per 1,000 words, contractions, I/you rates, common openers. Spread matters more than mean. With edit pairs:
   `voice_stats.py diff draft1.md sent1.md [draft2.md sent2.md …]` shows which way their edits push.
3. **Read** every sample for what numbers miss, each with a verbatim quote: how pieces and paragraphs open and close, signature
   moves, plain-word choices, stance (hedge or state flatly; argue, explain or tell stories), humor. And **absences**: things a
   model would do that they never do. Absences are the strongest rules but start `provisional (0 of 6 samples)`.
4. **Ask ≤ 5 questions**, only where samples are silent or contradict each other, mostly to confirm absences ("You never use
   emoji: a rule?"). Record answers as `writer said`.
5. **Write `content/voice.md`** (`references/profile-template.md`): a 5-line summary first, then rules with evidence. Describe tone
   and moves; don't list favourite phrases to reuse (models parrot them). Say plainly that it is an approximation.

## check (draft vs profile)
`python3 scripts/voice_stats.py compare <draft> --profile content/voice.stats.json` flags measures outside the writer's range;
then read for the profile's moves and absences. Report drift as notes (`L12: three sentences of 25+ words in a row; your spread is
6-31, mostly short`). Don't rewrite unless asked.

## refine
When a draft misses, fix the one rule that caused it, test it on one paragraph, and log the change at the bottom of voice.md.
