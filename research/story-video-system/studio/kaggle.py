"""Push a GPU script kernel, wait for it, download its output. The session proxy adds the real credential."""
import json, os, time, urllib.parse, urllib.request

API = "https://www.kaggle.com/api/v1"
USER = os.environ.get("KAGGLE_USER", "akshiththomas1")
HEAD = {"Content-Type": "application/json", "Authorization": "Basic ZHVtbXk6ZHVtbXk="}


def _call(path, body=None):
    req = urllib.request.Request(API + path, json.dumps(body).encode() if body else None, HEAD)
    return json.load(urllib.request.urlopen(req, timeout=180))


def push(slug, script):
    r = _call("/kernels/push", {"slug": f"{USER}/{slug}", "newTitle": slug, "text": open(script).read(), "language": "python", "kernelType": "script",
                                "isPrivate": True, "enableGpu": True, "enableInternet": True, "datasetDataSources": [], "competitionDataSources": [],
                                "kernelDataSources": [], "modelDataSources": [], "categoryIds": []})
    if r.get("error"):
        raise RuntimeError(r["error"])
    return r


def status(slug):
    return _call(f"/kernels/status?userName={USER}&kernelSlug={slug}")


def wait(slug, every=60):
    while True:
        s = status(slug)
        if s["status"] not in ("queued", "running"):
            return s
        time.sleep(every)


def download(slug, out):
    os.makedirs(out, exist_ok=True)
    token, names = "", []
    while True:
        r = _call(f"/kernels/output?userName={USER}&kernelSlug={slug}" + (f"&pageToken={urllib.parse.quote(token)}" if token else ""))
        for f in r.get("files", []):
            name = os.path.basename(f["fileName"])
            urllib.request.urlretrieve(f["url"], os.path.join(out, name))
            names.append(name)
        token = r.get("nextPageToken", "")
        if not token:
            return names
