#!/usr/bin/env python3
"""Lint a Short's storyboard.json before any voice, asset or code work (pure code, no model judgement).

Usage: storyboard_lint.py <storyboard.json> [--timing timing.json] [--sfx-dir audio/sfx] [--json]
Exit 1 when there are errors. Warnings are printed but do not fail; fix them or say why in storyboard notes.
Rules come from research/shorts-quality (watch, story and papers lanes); thresholds are starting values.
"""
import argparse
import json
import os
import re
import sys

CHANGES = {"add", "move", "state", "camera", "cut", "reveal", "count", "draw"}
CAMERA = {"hold", "push", "pull", "pan", "travel", "zoom_through", "follow", "reveal", "tilt", "kick"}
TRANSITIONS = {"none", "cut", "match", "morph", "travel", "zoom_through", "whip", "wipe"}
ROLES = {"hook", "setup", "rung", "mechanism", "twist", "payoff", "button", "context", "turn"}
ENDINGS = {"callback", "button", "replay", "loop", "sequel"}
TELLS = ["delve", "in today's video", "let's dive in", "buckle up", "mind-blowing", "you won't believe", "game-changer",
         "in this video we", "stay tuned", "without further ado", "it's important to note", "tapestry", "smash that"]


def words(s):
    return re.findall(r"[A-Za-z0-9%'’.-]+", s or "")


def sentences(s):
    return [x for x in re.split(r"(?<=[.!?])\s+", (s or "").strip()) if x]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard")
    ap.add_argument("--timing")
    ap.add_argument("--sfx-dir")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    sb = json.load(open(a.storyboard))
    v, beats = sb.get("video", {}), sb.get("beats", [])
    timing = json.load(open(a.timing)) if a.timing and os.path.exists(a.timing) else None
    errs, warns = [], []
    E = lambda m: errs.append(m)
    Wn = lambda m: warns.append(m)

    for k in ["question", "payoff", "hook", "stage", "hero", "continuity", "ending", "archetype", "style"]:
        if not v.get(k):
            E(f"video.{k} is missing")
    if not beats:
        E("no beats")
        return report(errs, warns, a.json)

    wps = float(v.get("wps", 2.8))
    target = float(v.get("duration_target_s", 45))
    total_words = sum(len(words(b.get("vo"))) for b in beats)
    budget = target * wps
    if abs(total_words - budget) > 0.25 * budget:
        E(f"script has {total_words} words; budget for {target:.0f} s at {wps} words/s is ~{budget:.0f} (±10%)")
    elif abs(total_words - budget) > 0.10 * budget:
        Wn(f"script has {total_words} words; budget ~{budget:.0f} (±10%)")
    if target > 180:
        E("Shorts are at most 180 s")

    # timeline estimate (or real timing)
    times, t = {}, 0.0
    for b in beats:
        d = len(words(b.get("vo"))) / wps + float(b.get("pause_after_s", 0) or 0)
        times[b.get("n")] = (t, t + d)
        t += d
    if timing:
        times = {x["n"]: (x["start"], x["end"]) for x in timing.get("beats", [])}
        t = timing.get("duration", t)
    total = t

    ns = [b.get("n") for b in beats]
    if ns != list(range(1, len(beats) + 1)):
        E(f"beats must be numbered 1..{len(beats)} in order (got {ns})")
    if beats[0].get("role") != "hook":
        E("beat 1 must be the hook")
    hook = v.get("hook") or {}
    if not hook.get("frame0"):
        E("video.hook.frame0 is empty: frame 0 must already show the subject and the question")
    if len(words(hook.get("line"))) > 12:
        Wn("hook line is over 12 words")

    stage_id = (v.get("stage") or {}).get("id")
    hero_id = (v.get("hero") or {}).get("id")
    states = set((v.get("stage") or {}).get("states") or [])
    persist_hits = 0
    kinds = set()
    prev_after = None
    run, last_cam = 0, None
    sfx_names = set()
    if a.sfx_dir and os.path.isdir(a.sfx_dir):
        sfx_names = {os.path.splitext(f)[0] for f in os.listdir(a.sfx_dir)}
    roles = []
    for b in beats:
        n = b.get("n")
        tag = f"beat {n}"
        roles.append(b.get("role"))
        vo = b.get("vo", "")
        if b.get("role") not in ROLES:
            E(f"{tag}: role '{b.get('role')}' not in {sorted(ROLES)}")
        if not vo.strip():
            E(f"{tag}: vo is empty")
        for s in sentences(vo):
            nw = len(words(s))
            if nw > 24:
                E(f"{tag}: sentence of {nw} words (max 20): '{s[:60]}...'")
            elif nw > 20:
                Wn(f"{tag}: sentence of {nw} words (aim ≤ 20)")
        low = vo.lower()
        for tell in TELLS:
            if tell in low:
                Wn(f"{tag}: narration cliché '{tell}'")
        if b.get("change") not in CHANGES:
            E(f"{tag}: change must be one of {sorted(CHANGES)} (every beat shows a visible change)")
        if not (b.get("on_screen") or "").strip():
            E(f"{tag}: on_screen is empty (what does a muted viewer see?)")
        if not (b.get("change_desc") or "").strip():
            Wn(f"{tag}: change_desc is empty")
        st = b.get("stress")
        if st and st.lower().strip(".,!?") not in [x.lower().strip(".,!?") for x in words(vo)]:
            E(f"{tag}: stress word '{st}' is not in the vo")
        if not st:
            Wn(f"{tag}: no stress word (the accent motion has nothing to land on)")
        sb_, sa = b.get("state_before"), b.get("state_after")
        if prev_after is not None and sb_ != prev_after:
            E(f"{tag}: state_before '{sb_}' != previous state_after '{prev_after}' (states must chain)")
        for s in (sb_, sa):
            if states and s and s not in states:
                Wn(f"{tag}: state '{s}' not listed in video.stage.states")
        prev_after = sa
        persists = b.get("persists") or []
        if stage_id in persists or hero_id in persists:
            persist_hits += 1
        cam = b.get("camera") or {}
        if cam.get("verb") not in CAMERA:
            E(f"{tag}: camera.verb must be one of {sorted(CAMERA)}")
        elif cam.get("verb") != "hold" and not cam.get("target"):
            E(f"{tag}: camera.{cam.get('verb')} needs a target element id")
        key = (cam.get("verb"), cam.get("target"))
        run = run + 1 if key == last_cam else 1
        last_cam = key
        if run == 4:
            Wn(f"{tag}: same camera move 4 beats in a row ({key}); vary it")
        tr = b.get("transition_in", "none")
        if tr not in TRANSITIONS:
            E(f"{tag}: transition_in '{tr}' not in {sorted(TRANSITIONS)}")
        if tr not in ("none", "cut"):
            kinds.add(tr)
        ov = b.get("text_overlay")
        if ov and len(words(ov)) > 4:
            Wn(f"{tag}: text_overlay over 4 words")
        start, stop = times.get(n, (0, 0))
        if stop - start > 5.0 and not b.get("internal_motion"):
            Wn(f"{tag}: lasts {stop - start:.1f} s (> 5 s); split it or list internal_motion")
        for fx in b.get("sfx") or []:
            if sfx_names and fx.get("name") not in sfx_names:
                Wn(f"{tag}: sfx '{fx.get('name')}' not found in {a.sfx_dir}")

    share = persist_hits / len(beats)
    if share < 0.8:
        E(f"stage or hero persists on {share:.0%} of beats (need ≥ 80%): one world, not one picture per sentence")
    if len(kinds) > 2:
        E(f"{len(kinds)} transition kinds besides cut ({sorted(kinds)}); use at most 2")
    for lp in v.get("open_loops") or []:
        o, p = lp.get("opened_beat"), lp.get("paid_beat")
        if p not in ns or o not in ns or p <= o:
            E(f"open loop {lp} is not paid by a later beat")
    if "payoff" not in roles:
        E("no beat has role 'payoff'")
    else:
        pn = beats[roles.index("payoff")]["n"]
        pstart = times[pn][0]
        if total and pstart < 0.6 * total:
            Wn(f"payoff starts at {pstart:.1f} s of {total:.1f} s; it usually lands in the last 25-40%")
        tail = total - times[pn][1]
        if tail > 6:
            Wn(f"{tail:.1f} s after the payoff beat ends; keep only a short button (≤ 4 s)")
    end = v.get("ending") or {}
    if end.get("type") not in ENDINGS:
        E(f"ending.type must be one of {sorted(ENDINGS)}")
    if end.get("echoes_beat") not in ns:
        E("ending.echoes_beat must name the beat the ending calls back (usually 1)")
    pivots = sum(1 for b in beats if re.match(r"^(but|even|now|then|until|so|and then|except|here's)\b", (b.get("vo") or "").strip().lower()))
    if len(beats) >= 6 and pivots == 0:
        Wn("no spoken pivot ('But…', 'Even…', 'Now…'): does the script escalate, or is it a list?")
    stats = {"beats": len(beats), "words": total_words, "est_duration_s": round(total, 1), "persist_share": round(share, 2),
             "transition_kinds": sorted(kinds)}
    return report(errs, warns, a.json, stats)


def report(errs, warns, as_json, stats=None):
    if as_json:
        print(json.dumps({"ok": not errs, "errors": errs, "warnings": warns, "stats": stats or {}}, indent=2))
    else:
        if stats:
            print("stats:", json.dumps(stats))
        for e in errs:
            print("ERROR  ", e)
        for w in warns:
            print("warn   ", w)
        print(f"{'FAIL' if errs else 'OK'}: {len(errs)} errors, {len(warns)} warnings")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
