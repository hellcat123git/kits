#!/usr/bin/env python3
"""Upload a finished Short to YouTube with the Data API v3 (standard library only). PRIVATE by default.

Usage:
  upload.py <project>                      dry run: shows exactly what would be sent
  upload.py <project> --yes                uploads (after the human approved the review page)
Options: --client-secret .shorts-secrets/client_secret.json  --token .shorts-secrets/token.json

Reads <project>/publish.json:
  {"title": "...", "description": "...", "tags": ["..."], "category_id": "27",
   "privacy": "private" | "unlisted" | "public", "publish_at": "2027-01-10T15:00:00Z" (needs privacy private),
   "synthetic": false, "made_for_kids": false, "video": "render.mp4"}
Setup (once, by the human): Google Cloud project -> enable "YouTube Data API v3" -> OAuth client of type
"Desktop app" -> download JSON to .shorts-secrets/client_secret.json (gitignored). The first run opens a
browser sign-in on a local loopback port and stores a refresh token in .shorts-secrets/token.json (chmod 600).
While the OAuth app is in "Testing", Google expires refresh tokens after 7 days: you'll sign in again.
Costs 1 quota unit per upload from a separate 100/day upload bucket (Nov 2026 change; check current docs).
Never automate publishing without a human approval step: see the kit's publish rules.
"""
import argparse
import base64
import hashlib
import http.server
import json
import os
import secrets
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser

SCOPE = "https://www.googleapis.com/auth/youtube.upload"
CHUNK = 8 * 1024 * 1024


def post_form(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(), method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def oauth(client_path, token_path):
    cs = json.load(open(client_path))
    c = cs.get("installed") or cs.get("web")
    if not c:
        sys.exit("client secret must be an OAuth 'Desktop app' client JSON")
    if os.path.exists(token_path):
        tok = json.load(open(token_path))
        if tok.get("expires_at", 0) > time.time() + 60:
            return tok["access_token"]
        if tok.get("refresh_token"):
            try:
                new = post_form(c["token_uri"], {"client_id": c["client_id"], "client_secret": c["client_secret"],
                                                 "refresh_token": tok["refresh_token"], "grant_type": "refresh_token"})
                tok.update(access_token=new["access_token"], expires_at=time.time() + new.get("expires_in", 3600))
                save(token_path, tok)
                return tok["access_token"]
            except Exception as ex:  # noqa: BLE001
                print(f"refresh failed ({ex}); signing in again", file=sys.stderr)
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(48)).rstrip(b"=").decode()
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if q.get("state", [""])[0] == state and "code" in q:
                got["code"] = q["code"][0]
                msg = b"Signed in. You can close this tab."
            else:
                msg = b"Sign-in failed or state mismatch."
            self.send_response(200)
            self.end_headers()
            self.wfile.write(msg)

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_port}"
    url = c["auth_uri"] + "?" + urllib.parse.urlencode({
        "client_id": c["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256"})
    print("Open this URL to sign in (opening your browser):\n" + url)
    webbrowser.open(url)
    th = threading.Thread(target=srv.handle_request)
    th.start()
    th.join(timeout=300)
    srv.server_close()
    if "code" not in got:
        sys.exit("no sign-in within 5 minutes")
    tok = post_form(c["token_uri"], {"client_id": c["client_id"], "client_secret": c["client_secret"], "code": got["code"],
                                     "code_verifier": verifier, "grant_type": "authorization_code", "redirect_uri": redirect})
    tok["expires_at"] = time.time() + tok.get("expires_in", 3600)
    save(token_path, tok)
    return tok["access_token"]


def save(path, tok):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        json.dump(tok, f)
    os.chmod(path, 0o600)


def body(pub):
    privacy = pub.get("privacy", "private")
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": bool(pub.get("made_for_kids", False)),
              "containsSyntheticMedia": bool(pub.get("synthetic", False))}
    if pub.get("publish_at"):
        if privacy != "private":
            sys.exit("publish_at needs privacy 'private' (YouTube publishes it at that time)")
        status["publishAt"] = pub["publish_at"]
    title = pub["title"].strip()
    if len(title) > 100:
        sys.exit(f"title is {len(title)} characters (max 100)")
    if len(pub.get("description", "")) > 5000:
        sys.exit("description over 5000 characters")
    return {"snippet": {"title": title, "description": pub.get("description", ""), "tags": pub.get("tags", []),
                        "categoryId": str(pub.get("category_id", "27"))}, "status": status}


def upload(token, video, meta):
    size = os.path.getsize(video)
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(meta).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    with urllib.request.urlopen(req, timeout=60) as r:
        loc = r.headers["Location"]
    sent = 0
    with open(video, "rb") as f:
        while sent < size:
            chunk = f.read(CHUNK)
            end = sent + len(chunk) - 1
            put = urllib.request.Request(loc, data=chunk, method="PUT", headers={
                "Authorization": f"Bearer {token}", "Content-Length": str(len(chunk)), "Content-Range": f"bytes {sent}-{end}/{size}"})
            try:
                with urllib.request.urlopen(put, timeout=300) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                if e.code != 308:
                    raise SystemExit(f"upload failed: HTTP {e.code} {e.read()[:400]!r}")
                rng = e.headers.get("Range")
                sent = int(rng.split("-")[1]) + 1 if rng else sent + len(chunk)
                f.seek(sent)
                print(f"  {sent * 100 // size}%")
    sys.exit("upload ended without a response")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--yes", action="store_true", help="really upload (only after the human approved)")
    ap.add_argument("--client-secret", default=".shorts-secrets/client_secret.json")
    ap.add_argument("--token", default=".shorts-secrets/token.json")
    a = ap.parse_args()
    pub = json.load(open(os.path.join(a.project, "publish.json")))
    video = os.path.join(a.project, pub.get("video", "render.mp4"))
    if not os.path.exists(video):
        sys.exit(f"{video} not found")
    post = json.load(open(os.path.join(a.project, "gates", "post.json"))) if os.path.exists(os.path.join(a.project, "gates", "post.json")) else {}
    if not post.get("ok"):
        sys.exit("post-render gates have not passed (gates.py --post); not uploading")
    meta = body(pub)
    print(json.dumps(meta, indent=2))
    print(f"video: {video} ({os.path.getsize(video) / 1e6:.1f} MB)")
    if not a.yes:
        print("\nDry run. Re-run with --yes after the human has approved the review page.")
        return
    token = oauth(a.client_secret, a.token)
    res = upload(token, video, meta)
    vid = res.get("id")
    out = {"id": vid, "url": f"https://youtube.com/shorts/{vid}", "studio": f"https://studio.youtube.com/video/{vid}/edit",
           "privacy": res.get("status", {}).get("privacyStatus"), "uploaded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(out, open(os.path.join(a.project, "upload.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
