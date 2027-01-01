"""Mouth shape per moment, from the words actually spoken (pronunciation dictionary) gated by the voice's loudness.

Shapes: rest, MBP (lips pressed), FV (teeth on lip), AA, EE, OH, OO, CON (other consonants, small open).
"""
import re

import cmudict

DICT = cmudict.dict()
VOWEL = {"AA": "AA", "AE": "AA", "AH": "AA", "AY": "AA", "AW": "AA", "EH": "EE", "EY": "EE", "IH": "EE", "IY": "EE",
         "AO": "OH", "OW": "OH", "OY": "OH", "ER": "OH", "UH": "OO", "UW": "OO"}


def shapes(word):
    """[(shape, weight)] for one word. Vowels last longer than consonants."""
    w = re.sub(r"[^a-z']", "", word.lower().replace("’", "'"))
    pron = (DICT.get(w) or DICT.get(w.replace("favourite", "favorite")) or [None])[0]
    if not pron:  # unknown word: one open-close per vowel group
        return [(s, k) for _ in re.findall(r"[aeiouy]+", w) or ["a"] for s, k in (("CON", 1), ("AA", 2))]
    out = []
    for ph in pron:
        p = ph.rstrip("012")
        if p in VOWEL:
            out.append((VOWEL[p], 2.2))
        elif p in ("M", "B", "P"):
            out.append(("MBP", 1.1))
        elif p in ("F", "V"):
            out.append(("FV", 1.0))
        elif p in ("W",):
            out.append(("OO", 1.0))
        else:
            out.append(("CON", 0.7))
    return out


def timeline(line):
    """[(start, end, shape)] for a line from timing.json. A word lasts until the next one, capped by how long it takes to say."""
    words = line["words"]
    out = []
    for i, (word, start) in enumerate(words):
        seq = shapes(word)
        total = sum(k for _, k in seq)
        nxt = words[i + 1][1] if i + 1 < len(words) else line["end"]
        end = min(nxt, start + 0.075 * total + 0.08)
        t = start
        for shape, k in seq:
            d = (end - start) * k / total
            out.append((t, t + d, shape))
            t += d
    return out


def mouth(timing, who, t, lead=0.04):
    """Shape for character `who` at time t. The picture leads the sound slightly, as animators do."""
    t += lead
    for line in timing["lines"]:
        if line["who"] != who or not line["start"] <= t <= line["end"]:
            continue
        env = timing["mouth"][who]
        i = int(t * 30)
        if max(env[max(0, i - 1):i + 2] or [0]) < 0.03:  # silence inside a line
            return "rest"
        for a, b, s in timeline(line):
            if a <= t < b:
                return s
    return "rest"
