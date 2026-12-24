#!/usr/bin/env python3
"""Measure writing style from samples (no dependencies).
  voice_stats.py profile <samples...> [--out content/voice.stats.json]
  voice_stats.py compare <draft> [--profile content/voice.stats.json]
  voice_stats.py diff <draft1> <sent1> [<draft2> <sent2> ...]
Markdown code blocks, inline code, links and headings are ignored."""
import json, re, statistics, sys
from collections import Counter
from pathlib import Path


def clean(text):
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(("#", ">", "|")))


def measure(text):
    t = clean(text)
    paras = [p for p in re.split(r"\n\s*\n", t) if p.strip()]
    sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“(])", " ".join(t.split())) if s.strip()]
    words = re.findall(r"[A-Za-z0-9’']+", t)
    n = max(len(words), 1)
    lens = [len(re.findall(r"[A-Za-z0-9’']+", s)) for s in sents] or [0]
    per_k = lambda c: round(1000 * c / n, 2)
    q = sorted(lens)
    pct = lambda p: q[min(len(q) - 1, int(p * len(q)))]
    lower = [w.lower() for w in words]
    openers = Counter(" ".join(re.findall(r"[A-Za-z’']+", s)[:2]).lower() for s in sents if s)
    return {
        "words": len(words), "sentences": len(sents), "paragraphs": len(paras),
        "sentence_mean": round(statistics.mean(lens), 1), "sentence_stdev": round(statistics.pstdev(lens), 1),
        "sentence_p10": pct(0.1), "sentence_p90": pct(0.9),
        "sentences_per_paragraph": round(len(sents) / max(len(paras), 1), 1),
        "em_dash_per_k": per_k(t.count("—") + t.count(" -- ")), "semicolon_per_k": per_k(t.count(";")),
        "colon_per_k": per_k(t.count(":")), "paren_per_k": per_k(t.count("(")),
        "question_per_k": per_k(t.count("?")), "exclaim_per_k": per_k(t.count("!")),
        "contraction_pct": round(100 * sum(1 for w in words if re.search(r"[a-z][’']\w", w.lower())) / n, 2),
        "i_per_k": per_k(sum(w in ("i", "i'm", "i’m", "me", "my") for w in lower)),
        "you_per_k": per_k(sum(w in ("you", "your", "you're", "you’re") for w in lower)),
        "top_openers": [o for o, _ in openers.most_common(8)],
    }


KEYS = ["sentence_mean", "sentence_stdev", "sentences_per_paragraph", "em_dash_per_k", "semicolon_per_k", "colon_per_k",
        "paren_per_k", "question_per_k", "exclaim_per_k", "contraction_pct", "i_per_k", "you_per_k"]


def main(a):
    if not a:
        sys.exit(__doc__)
    if a[0] == "profile":
        out = a[a.index("--out") + 1] if "--out" in a else "content/voice.stats.json"
        files = [f for f in a[1:] if f != "--out" and f != out]
        per = {f: measure(Path(f).read_text(encoding="utf-8")) for f in files}
        prof = {"samples": len(per), "words": sum(m["words"] for m in per.values()), "ranges": {}}
        for k in KEYS:
            vals = [m[k] for m in per.values()]
            prof["ranges"][k] = {"min": min(vals), "max": max(vals), "mean": round(statistics.mean(vals), 2)}
        prof["confidence"] = "low (under 1,500 words)" if prof["words"] < 1500 else "ok"
        prof["top_openers"] = Counter(o for m in per.values() for o in m["top_openers"]).most_common(10)
        drift = {f: [k for k in KEYS if len(per) > 2 and not (min(per[g][k] for g in per if g != f) * 0.7 <= m[k] <=
                 max(per[g][k] for g in per if g != f) * 1.3 + 0.5)] for f, m in per.items()}
        prof["odd_samples"] = {f: d for f, d in drift.items() if len(d) >= 3}
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(json.dumps(prof, indent=1))
        print(json.dumps({"wrote": out, **{k: prof[k] for k in ("samples", "words", "confidence", "odd_samples")},
                          "ranges": prof["ranges"]}, indent=1))
    elif a[0] == "compare":
        pf = a[a.index("--profile") + 1] if "--profile" in a else "content/voice.stats.json"
        prof = json.loads(Path(pf).read_text())
        m = measure(Path(a[1]).read_text(encoding="utf-8"))
        res = {}
        for k in KEYS:
            r = prof["ranges"][k]
            lo, hi = r["min"] * 0.85, r["max"] * 1.15 + 0.5
            res[k] = {"draft": m[k], "range": [r["min"], r["max"]], "status": "ok" if lo <= m[k] <= hi else "DRIFT"}
        print(json.dumps({"draft_words": m["words"], "drift": [k for k, v in res.items() if v["status"] == "DRIFT"], "detail": res},
                         indent=1))
    elif a[0] == "diff":
        pairs = list(zip(a[1::2], a[2::2]))
        moved = Counter()
        for d, s in pairs:
            md, ms = measure(Path(d).read_text(encoding="utf-8")), measure(Path(s).read_text(encoding="utf-8"))
            for k in KEYS:
                delta = ms[k] - md[k]
                noise = 1.5 if k.endswith("_per_k") else max(0.1 * abs(md[k]), 0.5)
                if abs(delta) > noise:
                    moved[(k, "up" if delta > 0 else "down")] += 1
        print(json.dumps({"pairs": len(pairs), "consistent_moves": [f"{k} {d} in {c}/{len(pairs)}" for (k, d), c in moved.most_common()
                          if c >= max(2, len(pairs) // 2 + 1)], "all_moves": {f"{k} {d}": c for (k, d), c in moved.items()}}, indent=1))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
