# What we learned making story videos (raw material for a kit)

Updated 2027-01-01. "Verdict" lines are the user's reactions; the rest is our own reading of why.

## Attempts
| Attempt | Verdict | Why, as far as we can tell |
|---|---|---|
| Plain vector bakery scene (Pip v1) | "not at all good" | One line width, no shading, empty set, one camera angle |
| 3D toy look in the browser | "not close to the clip" | Stiff poses, plain materials, the style did not match the goal |
| "The Number", 3D people in Blender | story liked, animation "bad" | Real acting in 3D needs far more than posed meshes; lip sync drew attention to itself |
| Blocky characters | "not as good as the reel" | Same problem, smaller |
| Dot-grid motion graphics | too many sounds, weak visuals | Effects on every beat; nothing to look at |
| Papercraft "fold to the Moon" | finished, verdict pending | One material for everything gives instant style; 942 frames took about five hours on two free GPUs |
| Ink engine (this one) | silent preview: "Yes, keep this look" | Style found first, then everything built from the same few drawing rules; voices still to be judged |
| Style samples: collage and flat vector of the same 10 s | collage: "also a good style", kept for another channel; no verdict on flat | One puppet and one timing, three painters: a style can be compared in minutes |
| Style samples: comic book, paper theatre, pixel art | verdict pending | Each look needs its own staging (panels, a stage, a game screen), not only new paint |

## Rules that held up
1. **Find the style before the story.** Study the reference at full size and list what the *drawing* does. Here: line width
   varies, shade is hatching on one side, the hero is flat colour, the world is muted, every frame is crowded.
2. **Put those rules in an engine, not in each picture.** `shape()` does fill, shade, ticks and outline for everything, so a
   fish and a captain belong to the same world.
3. **Contrast the hero.** Pip has the only saturated blue and yellow, and no hatching.
4. **Fast renders win.** 864 frames in 31 s against hours for 3D. More review rounds mattered more than realism.
5. **Every phrase gets its own picture.** If one camera angle lasts over about 3 s while someone talks, cut or move.
6. **Nothing freezes.** After a pose lands, keep small motion: breathing, blinks, swaying, a background gag.
7. **Characters move on twos** (12 poses a second) while the camera moves on every frame.
8. **Let the joke sit.** Music drops out before the last line.
9. **Sparse sound.** One effect per story event, not per movement.
10. **Look at contact sheets, name the three weakest things, fix them, repeat.** Automatic checks only catch breakage.
11. **Original cast and voices.** Borrow craft from a reference, never its characters, setting or voice recordings. Voices are
    designed from written descriptions.

12. **Test a style on one 10-second scene with the final sound** before building a video in it.
13. **Real pictures add detail code cannot.** Museum open-access collections give public-domain photos and prints: check the
    public-domain flag per picture, keep a credits file, and use places and objects, not photos of real people.
14. **Stage the scene in the style's own language.** A comic tells it in panels and captions, a theatre with curtains and
    strings, a game with a score counter and text boxes. Repainting the same shot is not enough.
15. **Text boxes must not cover the face.** The joke is in the expression; check every still with text on it.

## Mistakes worth a check
- Props in front of faces (lamp post over the hero's face).
- Elbows bending upwards: check both bend directions for each arm pose.
- Brush roughness scales with line width, so huge objects look torn. Draw them small and scale up.
- Evenly spaced coins on a ridge look like rope. Scatter them.
- Labels and captions can hide the thing they describe.
- Read the transcript of every line: "day thirty? Five million" ran together as "thirty-five million", so the line was reworded.
- Voice design tends to come out higher than asked. Check the pitch in Hz; a slower playback gives an older, bigger voice.
- A GPU job can sit behind other jobs (two at a time on Kaggle). Queue voices first.

- A fresh reviewer beats self-review. The first ink-critic run found three real faults we had missed: the captain looked smug on
  the line where he should look beaten, falling coins covered the chalkboard title, and the coin texture had a visible seam.
- The punchline needs its own close-up, and the face must show the opposite of the earlier confidence.

## Towards the kit
- Skills: style study, ink engine, story beats, voices and sound, review loop.
- Agents: a frame critic that compares contact sheets with the reference and returns three ranked faults
  (`ink/agents/ink-critic.md`).
- Gate: the kit ships only when the user has accepted a finished video made with it.
