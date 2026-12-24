# Mac test checklist (shorts kit)

Built and tested on Linux (cloud, software GPU). Run these on the M-series Mac and note what fails.

1. Tools: `brew install node ffmpeg python uv`; `node --version` must be >= 22.19.
2. Install into a test project: `scripts/kits install shorts --target ~/shorts-test --yes`, then
   `cd ~/shorts-test && S=.claude/skills/shorts-director/scripts`.
3. Scaffold: `bash $S/new.sh test` (npm install, fonts, Kokoro venv). Expect about 1 minute plus a 338 MB voice model on first use.
4. Copy the example in: `cp -r .claude/skills/shorts-director/examples/cold-battery/* shorts/test/`, then
   `python3 $S/art.py shorts/test --style night-vector --override shorts/test/art/overrides.json`.
5. Voice with real word timing (blocked in the cloud, should work on a Mac): `python3 $S/voice.py shorts/test --voice am_michael --align`.
   Check that `timing.json` says `"aligned": true`.
6. `python3 $S/mix.py shorts/test`. Expect -14.0 LUFS.
7. `python3 $S/gates.py shorts/test --all`. Note the render time; the cloud box took about 8x real time on software GL.
   The Mac's GPU should be much faster. Renders go in 6 s chunks (`SHORTS_RENDER_CHUNK`, 0 = one pass) joined losslessly;
   try `SHORTS_RENDER_WORKERS=auto` (default) and report the time. If it stalls: `SHORTS_RENDER_WORKERS=1`.
8. `python3 $S/sheet.py shorts/test && python3 $S/review.py shorts/test && open shorts/test/review.html`.
9. Watch `render.mp4` on your phone, with sound. Report: does the zoom into the phone feel smooth, are captions in time,
   do the sounds fit (countdown ticks, frost, power-down, dive, bubbles, shutter, sag, shutdown, power-up, bell),
   is the voice always clear over the wind/hum/pads, anything that sounds cheap or harsh.
10. Optional: the upload dry run `python3 $S/upload.py shorts/test` (needs `.shorts-secrets/client_secret.json`; see references/publish.md).
