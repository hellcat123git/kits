"""fetch_polyhaven.py <dest> <id> ... : download CC0 models (.blend + textures) or an HDRI from Poly Haven's public API."""
import json, os, sys, urllib.request
def get(url, path=None):
    req = urllib.request.Request(url, headers={"User-Agent": "story-video-kit/0.1"})
    data = urllib.request.urlopen(req, timeout=120).read()
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(data)
    return data
dest = sys.argv[1]
for asset in sys.argv[2:]:
    kind, _, name = asset.partition(":")
    files = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
    if kind == "hdri":
        get(files["hdri"]["2k"]["hdr"]["url"], f"{dest}/{name}.hdr")
    else:
        entry = files["blend"]["1k"]["blend"]
        get(entry["url"], f"{dest}/{name}/{name}.blend")
        for rel, f in entry.get("include", {}).items(): get(f["url"], f"{dest}/{name}/{rel}")
    print("ok", asset, flush=True)
