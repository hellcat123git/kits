"""When things happen inside each shot. Used by the 3D scenes, the on-screen numbers and the sound, so all three agree."""

FOLD = 0.28  # seconds one fold takes; the block then turns for 0.14 s


def _even(start, end, n):
    step = max(0.12, (end - start) / n)
    return [start + i * step for i in range(n)]


# shot: (cue word, first beat, latest end before the shot ends, folds shown before the first beat, folds after the last)
GROW = {"mug": ("mug", 0.25, 0.5, 5, 10), "fridge": ("fridge", 0.15, 0.4, 10, 14), "tower": ("building", 0.15, 0.4, 17, 23),
        "peak": ("everest", 0.2, 0.3, 23, 27), "space": ("space", 0.15, 0.3, 27, 30), "moon": ("moon", 0.25, 0.7, 30, 42),
        "record": ("twelve", 0.2, 0.5, 6, 12)}


def beats(shot, dur, words):
    if shot == "folding":
        return [words.get(w, d) - 0.22 for w, d in (("two", 1.4), ("four", 2.1), ("eight", 2.8), ("sixteen", 3.5))]
    if shot not in GROW:
        return []
    cue, start, margin, a, b = GROW[shot]
    hit = words.get(cue, dur - margin)
    end = hit - 0.1 if shot == "moon" else min(hit, dur - margin)
    return _even(start, end, b - a)
