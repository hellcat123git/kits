#!/usr/bin/env python3
"""Characters, words, reading time and a channel-limit check for a draft.
usage: count.py <file> [--channel x|x-premium|linkedin|linkedin-article|youtube-title|youtube-description]
For X threads, posts are separated by a line containing only '---' (blank line above and below); each post is checked.
X lengths use X's weighting (approximation of twitter-text): every URL counts 23, most emoji and CJK characters count 2."""
import re, sys
LIMITS = {"x": 280, "x-premium": 25000, "linkedin": 3000, "linkedin-article": 125000,
          "youtube-title": 100, "youtube-description": 5000}   # checked 2026-12-24, see references/channels.md
URL = re.compile(r"https?://\S+")


def x_len(t):
    """Weighted length like X: URLs = 23; chars in Latin/common punctuation ranges = 1; others (emoji, CJK) = 2."""
    n = 23 * len(URL.findall(t))
    for c in URL.sub("", t):
        o = ord(c)
        n += 1 if (o <= 0x10FF or 0x2000 <= o <= 0x200D or 0x2010 <= o <= 0x201F or 0x2032 <= o <= 0x2037) else 2
    return n


args = sys.argv[1:]
if not args:
    sys.exit(__doc__)
text = open(args[0], encoding="utf-8").read()
ch = args[args.index("--channel") + 1] if "--channel" in args else None
body = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S) if text.startswith("---\n") else text   # drop frontmatter
words = len(re.findall(r"\b[\w'’-]+\b", body))
print(f"chars {len(body.strip())}  words {words}  reading {max(1, round(words / 230))} min  (spoken ~{max(1, round(words / 150))} min)")
if ch:
    if ch not in LIMITS:
        sys.exit(f"unknown channel {ch}; one of {', '.join(LIMITS)}")
    lim, over = LIMITS[ch], 0
    parts = [p.strip() for p in re.split(r"(?m)^---\s*$", body)] if ch.startswith("x") else [body.strip()]
    for i, p in enumerate(x for x in parts if x):
        n = x_len(p) if ch.startswith("x") else len(p)
        flag = "OVER" if n > lim else "ok"
        over += n > lim
        print(f"  {'post ' + str(i + 1) if len(parts) > 1 else ch}: {n}/{lim} {flag}")
    if ch == "youtube-description":
        stamps = re.findall(r"(?m)^\(?(\d{1,2}:)?(\d{1,2}):(\d{2})\)?\s", body)
        if stamps:
            secs = [int((h or "0:")[:-1]) * 3600 + int(m) * 60 + int(s) for h, m, s in stamps]
            ok = secs[0] == 0 and len(secs) >= 3 and all(b - a >= 10 for a, b in zip(secs, secs[1:]))
            print(f"  chapters: {len(secs)} {'ok' if ok else 'INVALID (need 00:00 first, >= 3, ascending, each >= 10 s)'}")
    sys.exit(1 if over else 0)
