import bpy, sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from lib import *; import toon
A, out = sys.argv[1:3]; reset()
shown = [("HairSample_Male", {"Fun": 1}), ("HairSample_Female", {"Joy": 1}), ("Sendagaya_Shino", {"Sorrow": 1}), ("Sakurada_Fumiriya", {"Surprised": 1, "O": .5})]
for i, (n, expr) in enumerate(shown):
    top, arm, objs, faces = toon.load(f"{A}/{n}.vrm", x=(i - 1.5) * 0.72, rz=math.pi)
    bpy.context.view_layer.update(); toon.lower_arms(arm); toon.face(faces, **expr)
    print("CHAR", n, "faces", {k: len(v) for k, v in faces.items() if k in ("A", "Joy", "Blink")})
plane("floor", (8, 8), (0, 0, 0), mat=material("f", "#c9a27a", 0.6)); plane("back", (8, 3.2), (0, 1.2, 1.6), (math.pi / 2, 0, 0), material("w", "#cfe0ea", 0.9))
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.8, 0.82, 0.9, 1); bg.inputs["Strength"].default_value = 0.7
area((-2, -2, 2.6), (0, 0, 1), 60, (1, 0.9, 0.8), 1.5)
camera((0, -5.0, 1.15), (0, 0, 0.86), lens=55, fstop=4)
render(out, 1280, 720, 24)
