"""judge.py <takes-dir> <out.json>: an audio model listens to every take and scores the acting against direction.json.
Its opinion is a proxy for ears, not a replacement: it only ever ranks takes of the same line."""
import base64, glob, json, os, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
direction = json.load(open(f"{HERE}/direction.json"))
takes, out = sys.argv[1:3]
done = json.load(open(out)) if os.path.exists(out) else {}
lock, last = threading.Lock(), [0.0]
def throttle():  # stay under the free API's rate limit
    with lock:
        wait = last[0] + 1.6 - time.time()
        if wait > 0: time.sleep(wait)
        last[0] = time.time()
def judge(path):
    name = os.path.basename(path)[:-4]
    wav = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "wav", "-"], capture_output=True, check=True).stdout
    ask = ('Listen to this voice line. Ignore what the words mean; judge only HOW it sounds. Reply with JSON only: {"emotion": one of '
           '["neutral","warm","happy","excited","surprised","curious","amused","serious","tense","scared","worried","sad","tender","angry"], '
           '"intensity": 1 (flat) to 5 (over the top), "natural": 1 (robotic or hammy) to 10 (like a real actor)}')
    body = {"model": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning", "temperature": 0, "max_tokens": 3000, "messages": [{"role": "system", "content": "/no_think"},
            {"role": "user", "content": [{"type": "text", "text": ask}, {"type": "input_audio", "input_audio": {"data": base64.b64encode(wav).decode(), "format": "wav"}}]}]}
    for attempt in range(4):
        throttle()
        r = subprocess.run(["curl", "-s", "-m", "150", "https://integrate.api.nvidia.com/v1/chat/completions", "-H", "Content-Type: application/json", "-H", "Authorization: Bearer dummy", "--data", "@-"],
                           input=json.dumps(body).encode(), capture_output=True).stdout
        try:
            m = json.loads(r)["choices"][0]["message"]; text = m.get("content") or m.get("reasoning_content") or ""
            v = json.loads(re.findall(r"\{[^{}]*\"emotion\"[^{}]*\}", text)[-1]); str(v["emotion"]); int(v["natural"]); int(v["intensity"])
            return name, v
        except Exception: time.sleep(5 * (attempt + 1))
    return name, None
todo = [f for f in sorted(glob.glob(f"{takes}/[a-k][0-9]-*.wav")) if os.path.basename(f)[:-4] not in done]
with ThreadPoolExecutor(5) as ex:
    for i, (name, v) in enumerate(ex.map(judge, todo)):
        if v: done[name] = v
        if i % 20 == 19: json.dump(done, open(out, "w"))
json.dump(done, open(out, "w"))
import match
best = {l: max((match.score(done[k], direction[l]), k) for k in done if k.startswith(l + "-")) for l in direction if any(k.startswith(l + "-") for k in done)}
weak = [l for l, (sc, k) in best.items() if sc < match.GOOD]
print(len(done), "takes judged;", len(best), "lines;", len(weak), "weak:", " ".join(weak))
