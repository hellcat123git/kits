## Shorts (kits: shorts)
- To make a YouTube Short or short explainer, use the `shorts-director` skill and follow its 12 steps in order; stop at
  each ★ step for the human (brief, storyline pick, style pick, review, publish).
- One world, one hero, changing state: never one picture per sentence. No composition code before `storyboard_lint.py` is clean.
- Style values only from the locked art sheet (`art/`). Gate failures are fixed at the cause, not by loosening thresholds.
- The `shorts-critic` agent sees only contact sheets, the storyboard and the art sheet. One fix per round, at most 3 rounds.
- Nothing uploads without the human's explicit approval of `review.html`; uploads are private by default. No unattended
  generate-and-upload loops.
- Projects live in `shorts/<slug>/`; secrets in `.shorts-secrets/` (never commit it).
