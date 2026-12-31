import bpy, sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from lib import *; import toon, motion
A, out = sys.argv[1:3]; reset()
lib = motion.Library(f"{A}/anim/ual.gltf", ["Idle_Loop", "Idle_Talking_Loop", "Walk_Loop", "Sitting_Idle_Loop", "Sitting_Talking_Loop"])
shown = [("Idle_Loop", 0.3), ("Idle_Talking_Loop", 0.9), ("Walk_Loop", 0.3), ("Sitting_Talking_Loop", 0.8)]
for i, (clip, t) in enumerate(shown):
    top, arm, objs, faces = toon.load(f"{A}/vrm/HairSample_Male.vrm", x=(i - 1.5) * 0.95, rz=math.pi + 0.35)
    body = motion.Body(lib, top, arm); body.pose(*lib.sample(clip, t)); toon.face(faces, Fun=0.7)
plane("floor", (9, 9), (0, 0, 0), mat=material("f", "#c9a27a", 0.6)); plane("back", (9, 3.2), (0, 1.5, 1.6), (math.pi / 2, 0, 0), material("w", "#cfe0ea", 0.9))
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.8, 0.82, 0.9, 1); bg.inputs["Strength"].default_value = 0.7
area((-2, -2, 2.6), (0, 0, 1), 60, (1, 0.9, 0.8), 1.5)
camera((0, -5.4, 1.3), (0, 0, 0.82), lens=55, fstop=4)
render(out, 1280, 720, 16)
