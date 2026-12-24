#!/usr/bin/env python3
"""Static validation of kit manifests, skills and agents (no network)."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []
err = errors.append


def frontmatter(p):
    t = p.read_text()
    if not t.startswith("---\n"):
        err(f"{p}: frontmatter must start on line 1"); return {}
    end = t.find("\n---", 4)
    fm = {}
    for line in t[4:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2)
    return fm


idx = json.loads((ROOT / "kits/index.json").read_text())
names = set()
for k in idx["kits"]:
    n = k["name"]
    if n in names: err(f"index: duplicate kit {n}")
    names.add(n)
    for f in ("summary", "use_when", "type"):
        if f not in k: err(f"index: {n} missing {f}")
    if k["type"] == "external":
        if not re.fullmatch(r"[0-9a-f]{40}", k.get("sha", "")): err(f"index: {n} sha must be 40 hex chars")
        continue
    d = ROOT / "kits" / k["path"]
    m = json.loads((d / "kit.json").read_text())
    if m["name"] != n: err(f"{d}/kit.json: name {m['name']} != index {n}")
    if not re.fullmatch(r"\d{4}\.\d{1,2}\.\d+", m.get("version", "")): err(f"{n}: version must be CalVer YYYY.M.PATCH")
    for s in m.get("skills", []):
        sk = d / "skills" / s / "SKILL.md"
        if not sk.exists(): err(f"{n}: missing {sk}"); continue
        fm = frontmatter(sk)
        if fm.get("name") != s: err(f"{sk}: name must equal folder name '{s}'")
        desc = fm.get("description", "")
        if not desc: err(f"{sk}: description required")
        if len(desc) > 1024: err(f"{sk}: description {len(desc)} chars > 1024")
        extra = set(fm) - {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
        if extra: err(f"{sk}: non-portable frontmatter keys {sorted(extra)} (kit skills must work in every harness)")
        lines = len(sk.read_text().splitlines())
        if lines > 500: err(f"{sk}: {lines} lines > 500")
        for ref in re.findall(r"`((?:references|scripts)/[\w./-]+)`", sk.read_text()):
            if not (sk.parent / ref.split()[0]).exists(): err(f"{sk}: references missing file {ref}")
    for a in m.get("agents", []):
        ag = d / "agents" / f"{a}.md"
        if not ag.exists(): err(f"{n}: missing {ag}"); continue
        fm = frontmatter(ag)
        for f in ("name", "description"):
            if not fm.get(f): err(f"{ag}: {f} required")
        if fm.get("name") != a: err(f"{ag}: name must equal file name")
    for o in m.get("output_styles", []):
        os_ = d / "output-styles" / f"{o}.md"
        if not os_.exists(): err(f"{n}: missing {os_}"); continue
        fm = frontmatter(os_)
        for f in ("name", "description"):
            if not fm.get(f): err(f"{os_}: {f} required")
    if m.get("instructions") and not (d / m["instructions"]).exists(): err(f"{n}: missing {m['instructions']}")
    for s, v in m.get("mcp", {}).get("servers", {}).items():
        if "type" not in v: err(f"{n}: mcp server {s} needs a type (entries without type are skipped)")

pins = json.loads((ROOT / "pins.json").read_text())
hk = next((p for p in pins["pins"] if p["id"] == "hackathon-kit"), None)
ext = next((k for k in idx["kits"] if k["name"] == "hackathon"), None)
if hk and ext and hk["sha"] != ext["sha"]: err("pins.json hackathon-kit sha != kits/index.json sha")
if not re.fullmatch(r"\d{4}\.\d{1,2}\.\d+", (ROOT / "VERSION").read_text().strip()): err("VERSION must be CalVer")

ve = ROOT / "kits/shorts/skills/shorts-director/scripts/versions.env"
if ve.exists():
    env = dict(re.findall(r"^([A-Z_]+)=\"?([^\"\n]*)\"?", ve.read_text(), re.M))
    byid = {p["id"]: p for p in pins["pins"]}
    for key, pid in (("HYPERFRAMES_VERSION", "hyperframes"), ("GSAP_VERSION", "gsap"), ("KOKORO_ONNX_VERSION", "kokoro-onnx"), ("SOUNDFILE_VERSION", "soundfile")):
        if pid in byid and env.get(key) != byid[pid]["version"]:
            err(f"versions.env {key}={env.get(key)} != pins.json {pid} {byid[pid]['version']}")
    for pkg in env.get("FONTSOURCE_PACKAGES", "").split():
        name, _, ver = pkg.rpartition("@")
        pid = "fontsource-" + name.split("/")[-1]
        if pid in byid and byid[pid]["version"] != ver:
            err(f"versions.env {name}@{ver} != pins.json {byid[pid]['version']}")

print("\n".join(errors) or "validate: all manifests, skills and agents OK")
sys.exit(1 if errors else 0)
