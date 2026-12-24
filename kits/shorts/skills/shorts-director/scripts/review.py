#!/usr/bin/env python3
"""Build review.html: one page with the render, contact sheets, gates, critique, claims and the human checklist.

Usage: review.py <project>    then open <project>/review.html in a browser (all paths are relative).
"""
import argparse
import glob
import html
import json
import os


def load(path, default=None):
    try:
        return json.load(open(path))
    except Exception:  # noqa: BLE001
        return default


def read(path):
    return open(path).read() if os.path.exists(path) else ""


HUMAN = [
    "Does it feel like one place changing, not separate slides? (critic can't judge flow well)",
    "Does every frame follow the art sheet, and would this look be wrong for a different topic?",
    "Do later beats escalate (new stakes, scale or surprise) instead of repeating a list?",
    "Is every fact right (see claims), and is nothing misleading even if technically true?",
    "Would you watch it to the end on your phone, with sound and muted?",
    "AI disclosure: does it show realistic people, places or events that didn't happen? If yes, tick 'altered or synthetic' on upload.",
    "Music and SFX: do you have the right to use every sound?",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    a = ap.parse_args()
    p = a.project
    sb = load(os.path.join(p, "storyboard.json"), {})
    pre = (load(os.path.join(p, "gates", "pre.json"), {}) or {}).get("summary", {})
    post = load(os.path.join(p, "gates", "post.json"), {}) or {}
    crit = sorted(glob.glob(os.path.join(p, "critique", "critique-*.md")))
    claims = read(os.path.join(p, "claims.md"))
    sheets = sorted(os.path.basename(x) for x in glob.glob(os.path.join(p, "sheets", "*.png")))
    e = html.escape

    def gate(rep, name):
        if not rep:
            return f"<p><b>{name}</b>: not run</p>"
        s = f"<p><b>{name}</b>: <span class={'ok' if rep.get('ok') else 'bad'}>{'PASS' if rep.get('ok') else 'FAIL'}</span></p><ul>"
        s += "".join(f"<li class=bad>{e(x)}</li>" for x in rep.get("fail", []))
        s += "".join(f"<li>{e(x)}</li>" for x in rep.get("warn", [])[:15])
        return s + "</ul>"

    rows = "".join(
        f"<tr><td>{b.get('n')}</td><td>{e(b.get('role', ''))}</td><td>{e(b.get('vo', ''))}</td><td>{e(b.get('on_screen', ''))}</td>"
        f"<td>{e(str((b.get('camera') or {}).get('verb', '')))} {e(str((b.get('camera') or {}).get('target', '')))}</td>"
        f"<td>{e(b.get('transition_in', ''))}</td></tr>" for b in sb.get("beats", []))
    v = sb.get("video", {})
    page = f"""<!doctype html><meta charset=utf-8><title>Review: {e(v.get('title_working') or os.path.basename(os.path.abspath(p)))}</title>
<style>body{{font:15px/1.45 system-ui,sans-serif;margin:24px;max-width:1500px;color:#111}} .grid{{display:grid;grid-template-columns:420px 1fr;gap:28px}}
video{{width:405px;border-radius:12px;background:#000}} img{{max-width:100%;border:1px solid #ddd;margin:6px 0}} .ok{{color:#0a7d32;font-weight:700}} .bad{{color:#c0172b}}
table{{border-collapse:collapse;font-size:13px}} td,th{{border:1px solid #ddd;padding:4px 6px;vertical-align:top}} pre{{white-space:pre-wrap;background:#f6f6f6;padding:10px;border-radius:8px}}
label{{display:block;margin:6px 0}}</style>
<h1>{e(v.get('title_working') or 'Untitled Short')}</h1>
<p><b>Question:</b> {e(v.get('question', ''))}<br><b>Payoff:</b> {e(v.get('payoff', ''))}<br><b>Style:</b> {e(v.get('style', ''))} · <b>Archetype:</b> {e(v.get('archetype', ''))} · <b>Continuity:</b> {e(json.dumps(v.get('continuity', {})))}</p>
<div class=grid><div><video src="render.mp4" controls playsinline></video>
<h2>Gates</h2>{gate(pre, 'Before render')}{gate(post, 'After render')}
<h2>Your checklist</h2>{''.join(f'<label><input type=checkbox> {e(x)}</label>' for x in HUMAN)}
<p>Approve by telling Claude "approved", or list what to fix. Nothing is uploaded until you approve.</p></div>
<div><h2>Contact sheets</h2>{''.join(f'<p>{e(s)}</p><img src="sheets/{e(s)}">' for s in sheets) or '<p>run sheet.py</p>'}</div></div>
<h2>Critique</h2>{''.join(f'<h3>{e(os.path.basename(c))}</h3><pre>{e(read(c))}</pre>' for c in crit) or '<p>no critique yet</p>'}
<h2>Claims</h2><pre>{e(claims) or 'no claims.md yet'}</pre>
<h2>Storyboard</h2><table><tr><th>#</th><th>role</th><th>voice</th><th>on screen</th><th>camera</th><th>in</th></tr>{rows}</table>
"""
    open(os.path.join(p, "review.html"), "w").write(page)
    print(f"wrote {os.path.join(p, 'review.html')}")


if __name__ == "__main__":
    main()
