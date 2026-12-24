#!/usr/bin/env bash
# Usage: storyboard.sh <youtube-id> <outdir>
# "Watch" a video without downloading it: fetch YouTube's storyboard sheets (~1 frame/s, 160x90 per frame,
# 5x5 grid per sheet = ~25 s) + metadata + auto-captions (if not rate-limited). Then Read the sheets as images.
set -euo pipefail
id="$1"; out="$2"; mkdir -p "$out"
yt-dlp -q --no-warnings -f sb0 -o "$out/$id.%(ext)s" "https://www.youtube.com/watch?v=$id" >/dev/null 2>&1 || true
yt-dlp -q --no-warnings --skip-download --print "%(id)s|%(title)s|%(channel)s|%(upload_date)s|%(view_count)s|%(duration)s|%(width)sx%(height)s" \
  "https://www.youtube.com/watch?v=$id" > "$out/$id.meta.txt" 2>/dev/null || true
yt-dlp -q --no-warnings --skip-download --write-auto-subs --sub-langs en --sub-format vtt -o "$out/$id" \
  "https://www.youtube.com/watch?v=$id" >/dev/null 2>&1 || true
python3 -I - "$out/$id.mhtml" "$out" "$id" <<'PY'
import sys,os,re
src,out,vid=sys.argv[1:4]
if not os.path.exists(src): print("no storyboard"); sys.exit(0)
d=open(src,'rb').read(); b=re.search(rb'boundary="([^"]+)"',d).group(1)
n=0
for p in d.split(b'--'+b):
    if re.search(rb'(?i)content-type: image',p[:400]):
        sep=b'\r\n\r\n' if b'\r\n\r\n' in p[:600] else b'\n\n'
        h,_,body=p.partition(sep); L=int(re.search(rb'(?i)content-length: (\d+)',h).group(1))
        n+=1; open(os.path.join(out,f'{vid}.sheet{n:02d}.jpg'),'wb').write(body[:L])
os.remove(src); print(f"{n} sheets (each 5x5 frames, left-to-right, top-to-bottom, ~1 s apart)")
PY
cat "$out/$id.meta.txt" 2>/dev/null; ls "$out" | grep -c vtt >/dev/null && echo "captions: yes" || echo "captions: none"
