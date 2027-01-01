# ink: 2D cartoons that look printed, drawn entirely in code

Story scenes in the style of an old engraved illustration: a flat-coloured hero in a hatched, muted world.
Characters, sets and story are original. First scene: "Pip and the penny" (about 36 s, 1920x1080).

| File | What it does |
|---|---|
| `ink.js` | The drawing engine: brush outlines that swell and thin, woodcut ticks on the shaded side, flat shade, paper texture |
| `people.js` | Pip, Captain Brine, a crowd built from dials, gulls, coins. A pose is a handful of numbers |
| `sets.js` | The harbour, the captain's cabin, coin heaps. Each layer is painted once, then moved by the camera |
| `film.js` | The shots. `draw(t, timing, frame)` paints any moment, timed from the recorded words |
| `render.js` | Saves frames from Chromium: the whole film in about half a minute on four CPU cores |
| `voices.py` | Kaggle job: designs a voice per character from a written description, records takes, composes music |
| `voices_local.py` | The same recording on an ordinary CPU, for when no GPU is free: about 10 s per second of speech |
| `sound.py` | `pick` chooses takes and writes the timing; `mix` adds effects, ducks the music, sets loudness |

```bash
./make_font.sh
python3 voices.py script.json <narrator reference.wav> kernel.py   # push kernel.py to Kaggle, download the takes
python3 sound.py pick script.json <takes> <work>
python3 sound.py mix <work>
node render.js <work>/timing.json <work>/frames
```
Stills for a quick look: `node render.js <timing.json> <out> 1.5,4,9.2`
