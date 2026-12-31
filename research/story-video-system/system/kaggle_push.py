"""kaggle_push.py <slug> <script.py> [kernel_source ...] : push a private GPU script kernel over Kaggle's REST API.
Credentials are added by the session proxy; none are read here."""
import json, sys, urllib.request
slug, path, sources = sys.argv[1], sys.argv[2], sys.argv[3:]
body = {"slug": f"akshiththomas1/{slug}", "newTitle": slug, "text": open(path).read(), "language": "python", "kernelType": "script",
        "isPrivate": True, "enableGpu": True, "enableInternet": True, "datasetDataSources": [], "competitionDataSources": [],
        "kernelDataSources": sources, "modelDataSources": [], "categoryIds": []}
req = urllib.request.Request("https://www.kaggle.com/api/v1/kernels/push", json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Basic ZHVtbXk6ZHVtbXk="})
print(urllib.request.urlopen(req, timeout=120).read().decode()[:600])
