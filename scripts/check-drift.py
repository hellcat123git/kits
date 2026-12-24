#!/usr/bin/env python3
"""check-drift.py: compare pins.json with the latest upstream versions. Stdlib only, no tokens.

  python3 scripts/check-drift.py [--out drift/]   write drift.md + drift.json (+ GITHUB_OUTPUT has_drift)
  python3 scripts/check-drift.py --lint           fail if kit files use unpinned refs (@latest, npx without version)

Drift mode always exits 0 (report only). Lint exits 1 on findings.
"""
import argparse, datetime as dt, json, os, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "kits-check-drift"}
STALE_DAYS = 40


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def get_text(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def vkey(v):
    return [int(x) for x in re.findall(r"\d+", v)] or [0]


def ls_remote(repo, *opts, patterns=()):
    try:
        return subprocess.run(["git", "ls-remote", *opts, f"https://github.com/{repo}", *patterns],
                              capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def latest_tag(repo, like):
    tags = [l.split("refs/tags/")[1] for l in ls_remote(repo, "--tags", "--refs").splitlines() if "refs/tags/" in l]
    prefix = re.match(r"^\D*", like).group(0) if like else ""
    tags = [t for t in tags if t.startswith(prefix) and re.search(r"\d", t)]
    return max(tags, key=vkey) if tags else None


def branch_head(repo, ref):
    out = ls_remote(repo, patterns=(f"refs/heads/{ref}",))
    return out.split()[0] if out else None


def url_ok(url):
    req = urllib.request.Request(url, method="GET", headers={**UA, "Accept": "application/json, text/event-stream"})
    try:
        urllib.request.urlopen(req, timeout=20)
        return True
    except urllib.error.HTTPError as e:
        return e.code in (400, 401, 405, 406)   # MCP endpoints reject bare GET but are alive
    except Exception:
        return False


def changelog_slice(url, old, new):
    text = get_text(url)
    out, on = [], False
    for line in text.splitlines():
        m = re.match(r"^## \[?v?(\d+\.\d+\.\d+)", line)
        if m:
            v = m.group(1)
            on = vkey(old) < vkey(v) <= vkey(new)
        if on:
            out.append(line)
    return "\n".join(out)


def check(pin):
    t = pin["type"]
    r = {"id": pin["id"], "type": t, "role": pin.get("role", "pin")}
    try:
        if t == "npm":
            latest = get_json(f"https://registry.npmjs.org/{pin['name'].replace('/', '%2F')}/latest")["version"]
            r.update(pinned=pin["version"], latest=latest, drift=vkey(latest) > vkey(pin["version"]))
        elif t == "pypi":
            latest = get_json(f"https://pypi.org/pypi/{pin['name']}/json")["info"]["version"]
            r.update(pinned=pin["version"], latest=latest, drift=vkey(latest) > vkey(pin["version"]))
        elif t == "github-tag":
            latest = latest_tag(pin["repo"], pin["version"])
            r.update(pinned=pin["version"], latest=latest, drift=bool(latest) and vkey(latest) > vkey(pin["version"]))
        elif t == "github-branch":
            head = branch_head(pin["repo"], pin["ref"])
            r.update(pinned=pin["sha"][:12], latest=head[:12] if head else None, latest_full=head,
                     drift=bool(head) and head != pin["sha"])
        elif t == "url":
            alive = url_ok(pin["url"])
            r.update(pinned=pin["url"], latest="reachable" if alive else "UNREACHABLE", drift=not alive)
        else:
            r.update(error=f"unknown type {t}", drift=False)
        if r.get("latest") is None:
            r["error"] = "could not read upstream"
    except Exception as e:  # network errors are reported, never fatal
        r.update(error=str(e)[:200], drift=False)
    return r


def drift_mode(out_dir: Path):
    pins = json.loads((ROOT / "pins.json").read_text())
    rows = [check(p) for p in pins["pins"]]
    checked = dt.date.fromisoformat(pins["checked_at"])
    age = (dt.date.today() - checked).days
    stale = age > STALE_DAYS
    has_drift = any(r["drift"] for r in rows) or stale
    out_dir.mkdir(parents=True, exist_ok=True)
    md = [f"# Drift report {dt.date.today()}", "",
          f"pins.json last checked {pins['checked_at']} ({age} days ago){' — STALE' if stale else ''}.", "",
          "| id | type | role | pinned | latest | drift |", "|---|---|---|---|---|---|"]
    for r in rows:
        mark = "**YES**" if r["drift"] else ("error: " + r["error"] if r.get("error") else "no")
        md.append(f"| {r['id']} | {r['type']} | {r['role']} | {r.get('pinned', '')} | {r.get('latest', '')} | {mark} |")
    cc = next((p for p in pins["pins"] if p["id"] == "claude-code"), None)
    ccr = next((r for r in rows if r["id"] == "claude-code"), None)
    if cc and ccr and ccr.get("drift"):
        try:
            sl = changelog_slice(cc["changelog"], cc["version"], ccr["latest"])
            (out_dir / "claude-code-changelog.md").write_text(sl + "\n")
            hits = [l for l in sl.splitlines() if re.search(
                r"(?i)breaking|deprecat|removed|renamed|hook|skill|plugin|marketplace|mcp|permission|AGENTS\.md|CLAUDE\.md|subagent|settings", l)]
            md += ["", f"## Claude Code {cc['version']} → {ccr['latest']}: lines touching kit formats ({len(hits)})", ""]
            md += hits[:80]
        except Exception as e:
            md += ["", f"(could not read Claude Code changelog: {e})"]
    (out_dir / "drift.md").write_text("\n".join(md) + "\n")
    (out_dir / "drift.json").write_text(json.dumps({"stale": stale, "has_drift": has_drift, "rows": rows}, indent=2))
    print("\n".join(md[:len(rows) + 6]))
    gho = os.environ.get("GITHUB_OUTPUT")
    if gho:
        with open(gho, "a") as f:
            f.write(f"has_drift={'true' if has_drift else 'false'}\n")
    return 0


LINT_PATTERNS = [
    (re.compile(r"@latest\b"), "uses @latest (pin an exact version)"),
    (re.compile(r"npx\s+(-y\s+)?(@?[a-z0-9][\w./-]*)(?=\s|$|\")(?!@)"), "npx package without @version"),
    (re.compile(r"curl[^|\n]*\|\s*(ba)?sh\b"), "pipes curl into a shell"),
]
LINT_GLOBS = ["kits/**/*.json", "kits/**/*.sh", "kits/**/SKILL.md", "kits/**/agents/*.md", ".mcp.json"]


def lint_mode():
    findings = []
    for g in LINT_GLOBS:
        for p in ROOT.glob(g):
            for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
                if "kits-lint: ignore" in line:
                    continue
                for pat, why in LINT_PATTERNS:
                    m = pat.search(line)
                    if m and not (why.startswith("npx") and "@" in m.group(2)[1:]):
                        findings.append(f"{p.relative_to(ROOT)}:{n}: {why}: {line.strip()[:120]}")
    print("\n".join(findings) or "lint: no unpinned references found")
    return 1 if findings else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="drift")
    ap.add_argument("--lint", action="store_true")
    a = ap.parse_args()
    sys.exit(lint_mode() if a.lint else drift_mode(ROOT / a.out if not os.path.isabs(a.out) else Path(a.out)))
