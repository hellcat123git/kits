# Blocky story style

Original blocky characters with drawn faces, rendered in Blender (bpy 5.2.6). The face is a picture, so each mouth
shape follows the words actually spoken: `lips.py` (needs `cmudict==1.1.3`, BSD) looks up pronunciations and times
them from `timing.json`.

- `face.py` expressions and mouth shapes, `char.py` rig and hair, `scene.py` set, acting and camera, `post.py` glow, captions, sound.
- Rule: whoever is speaking is the subject of the shot, seen nearly front-on.
- Status: an 11 s test of the opening of "The Number". CPU render, about 10-15 s per 720x1280 frame.
