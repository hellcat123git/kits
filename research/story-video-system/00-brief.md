# Brief (2026-12-31)
Goal: a repeatable system that turns a script into a good-looking, well-acted 2-3 minute cartoon story video, for free.
Problems with the current cut: stiff hand-built characters and animation, weak sets, background and characters look pasted
together, no shot design, voices flat.
Constraints: free tools and licences that allow monetised video; cloud box (4 CPU, 15 GB, no GPU) plus Kaggle T4 x2;
third-party code pinned and read before use.
Decisions needed: render engine (Blender vs Godot vs other), character and set sources, skills/agents worth installing,
voice model, review loop.
Mode: deep. Lanes run one at a time: blender-assets (running), engines-and-skills, voices.
