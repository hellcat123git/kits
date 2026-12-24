#!/usr/bin/env python3
"""Spaced-repetition queue for plain-markdown flashcards.

Cards live in learning/cards/*.md (Obsidian spaced-repetition syntax):
  front::back            one card
  front:::back           two cards (both directions)
  multi-line question    a block (separated by blank lines) with a line that is just "?";
  ?                      lines above = front, lines below = back
  answer
Scheduling state: learning/review.json. FSRS (py `fsrs`, pinned via review.sh) when available,
otherwise a Leitner fallback (1, 2, 4, 8, 16, 32, 64 days). No network, no other dependencies.

Commands: sync | due [--limit N] | rate <id> again|hard|good|easy | stats | export-anki <out.tsv>
Run with: scripts/review.sh <command> (from the project root; LEARN_DIR overrides ./learning).
"""
import hashlib, json, os, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(os.environ.get("LEARN_DIR", "learning"))
STATE = ROOT / "review.json"
NOW = datetime.now(timezone.utc)
try:
    from fsrs import Scheduler, Card, Rating
    ENGINE = "fsrs"
except ImportError:
    ENGINE = "leitner"
RATINGS = {"again": 1, "hard": 2, "good": 3, "easy": 4}
LEITNER = [1, 2, 4, 8, 16, 32, 64]


def split_outside_code(line, sep):
    """Split on the first `sep` that is not inside `backticks`, or return None."""
    i, tick = 0, False
    while i < len(line):
        if line[i] == "`":
            tick = not tick
        elif not tick and line.startswith(sep, i) and not line.startswith(sep + ":", i):
            return line[:i].strip(), line[i + len(sep):].strip()
        i += 1
    return None


def blocks(text):
    """Blank-line separated blocks; blank lines inside ``` fences don't split, '#' notes outside fences are dropped."""
    out, cur, fence = [], [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            fence = not fence
        if not fence and not line.strip():
            if cur:
                out.append(cur); cur = []
            continue
        if not fence and line.startswith("#") and not line.strip().startswith("```"):
            continue
        cur.append(line)
    if cur:
        out.append(cur)
    return out


def parse_cards():
    cards = []
    for f in sorted((ROOT / "cards").glob("*.md")):
        deck = f.stem
        text = re.sub(r"^<!--.*?-->\s*$", "", f.read_text(encoding="utf-8"), flags=re.S | re.M)
        for lines in blocks(text):
            stripped = [l.strip() for l in lines]
            if "?" in stripped:
                i = stripped.index("?")
                front, back = "\n".join(lines[:i]).strip(), "\n".join(lines[i + 1:]).strip()
                if front and back:
                    cards.append((deck, front, back))
                continue
            for l in lines:
                two = split_outside_code(l, ":::")
                if two:
                    cards += [(deck, two[0], two[1]), (deck, two[1], two[0])]
                    continue
                one = split_outside_code(l, "::")
                if one:
                    cards.append((deck, one[0], one[1]))
    return [{"id": hashlib.sha1(f"{d}\0{fr}".encode()).hexdigest()[:10], "deck": d, "front": fr, "back": bk}
            for d, fr, bk in cards if fr and bk]


def load():
    return json.loads(STATE.read_text()) if STATE.exists() else {"engine": ENGINE, "cards": {}}


def save(st):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, indent=1, sort_keys=True))
    tmp.replace(STATE)


def sync(st):
    found = {c["id"]: c for c in parse_cards()}
    added = 0
    for cid, c in found.items():
        e = st["cards"].get(cid)
        if e is None:
            st["cards"][cid] = {"deck": c["deck"], "front": c["front"], "back": c["back"],
                                "due": NOW.isoformat(), "reps": 0, "lapses": 0}
            added += 1
        else:
            e["back"] = c["back"]           # answer text edits keep the schedule
    gone = [cid for cid in st["cards"] if cid not in found]
    for cid in gone:
        st["cards"][cid]["orphan"] = True
    for cid in found:
        st["cards"][cid].pop("orphan", None)
    return added, len(gone)


def rate(st, cid, rating):
    e = st["cards"].get(cid)
    if not e:
        sys.exit(f"unknown card {cid}")
    r = RATINGS[rating]
    if ENGINE == "fsrs":
        card = Card.from_dict(e["fsrs"]) if "fsrs" in e else Card()
        card, _ = Scheduler().review_card(card, Rating(r), review_datetime=NOW)
        e["fsrs"] = card.to_dict()
        e["due"] = card.due.isoformat()
    else:
        box = e.get("box", 0)
        box = 0 if r == 1 else min(len(LEITNER) - 1, box + (2 if r == 4 else 1 if r >= 2 else 0) - (1 if r == 2 else 0))
        e["box"] = box
        e["due"] = (NOW + timedelta(days=LEITNER[box] if r > 1 else 0, minutes=10 if r == 1 else 0)).isoformat()
    e["reps"] += 1
    e["lapses"] += r == 1
    e["last"] = {"at": NOW.isoformat(), "rating": rating}
    return e["due"]


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, st = argv[0], load()
    if cmd == "sync":
        a, g = sync(st); save(st)
        print(json.dumps({"engine": ENGINE, "added": a, "missing_from_files": g, "total": len(st["cards"])}))
    elif cmd == "due":
        sync(st); save(st)
        lim = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else 20
        due = sorted(((cid, e) for cid, e in st["cards"].items()
                      if not e.get("orphan") and datetime.fromisoformat(e["due"]) <= NOW), key=lambda x: x[1]["due"])
        print(json.dumps([{"id": cid, "deck": e["deck"], "front": e["front"], "back": e["back"]}
                          for cid, e in due[:lim]], ensure_ascii=False, indent=1))
    elif cmd == "rate":
        if len(argv) < 3 or argv[2] not in RATINGS:
            sys.exit("usage: rate <id> again|hard|good|easy")
        due = rate(st, argv[1], argv[2]); save(st)
        print(json.dumps({"id": argv[1], "next_due": due, "engine": ENGINE}))
    elif cmd == "stats":
        sync(st); save(st)
        live = [e for e in st["cards"].values() if not e.get("orphan")]
        due = sum(datetime.fromisoformat(e["due"]) <= NOW for e in live)
        decks = {}
        for e in live:
            decks.setdefault(e["deck"], [0, 0])[0] += 1
            decks[e["deck"]][1] += e["lapses"]
        future = sorted(e["due"] for e in live if datetime.fromisoformat(e["due"]) > NOW)
        print(json.dumps({"engine": ENGINE, "cards": len(live), "due_now": due, "next_due": future[0] if future else None, "new": sum(e["reps"] == 0 for e in live),
                          "decks": {d: {"cards": c, "lapses": l} for d, (c, l) in decks.items()}}))
    elif cmd == "export-anki":
        out = Path(argv[1] if len(argv) > 1 else "learning/anki-export.tsv")
        rows = ["#separator:tab", "#html:true", "#deck column:3", "#tags column:4"]
        for c in parse_cards():
            esc = lambda s: s.replace("\t", " ").replace("\n", "<br>")
            rows.append(f"{esc(c['front'])}\t{esc(c['back'])}\tlearning::{c['deck']}\tkits-learning")
        out.write_text("\n".join(rows) + "\n", encoding="utf-8")
        print(json.dumps({"wrote": str(out), "cards": len(rows) - 4}))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
