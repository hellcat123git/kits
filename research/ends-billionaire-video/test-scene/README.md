# Test scene: "Pip and the penny" (16 s, 1920x1080)

All art is drawn by code; voice is local Kokoro; music and effects are synthesized. No paid services.

Rebuild (needs node, ffmpeg, Playwright + Chromium):

    bash <shorts skill>/scripts/new.sh bakery --root /some/tmp        # pinned voice toolchain
    python3 voice.py /some/tmp/bakery out/audio
    node render.js out/audio/timing.json out/frames
    /some/tmp/bakery/.venv/bin/python audio.py out/audio out/frames/cues.json out/mix.wav
    ffmpeg -framerate 30 -i out/frames/f%05d.jpg -i out/mix.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac out/scene.mp4
