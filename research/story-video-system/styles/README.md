# styles: one 10-second scene painted in different looks

The same puppet and timing (`common.js`) drawn by swappable painters, so a style can be judged before a whole video is built.

| File | Look |
|---|---|
| `collage.js` | Cut-out collage: 1850s pictures, torn paper, realistic pennies, moved in steps of 1/12 s |
| `flat.js` | Flat vector: gradients, rim light, glow, smooth movement |
| `cutouts.py` | Downloads and cuts out the pictures, renders the penny and paper, writes `assets.js` (not committed) |

```bash
python3 cutouts.py <download folder>
node render.js collage <frames folder>
node render.js flat <frames folder> 1.6,4.4,7.9
```
A new style needs `setup()`, `draw(t)` and a `piece(name, points, colour, options)` painter for `kid()`.
Picture credits: `CREDITS.md`.
