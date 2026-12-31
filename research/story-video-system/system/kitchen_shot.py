import bpy, sys, math, time; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from lib import *; import toon, motion, sets
A, out = sys.argv[1:3]; reset()
lib = motion.Library(f"{A}/anim/ual.gltf", ["Idle_Loop", "Idle_Talking_Loop", "Sitting_Idle_Loop"])
marks = sets.kitchen(A + "/ph")
top, arm, objs, faces = toon.cast(A, "mum", *marks["counter"]); motion.Body(lib, top, arm).pose(*lib.sample("Idle_Talking_Loop", 0.9)); toon.face(faces, Joy=0.55, A=0.3)
top, arm, objs, faces = toon.cast(A, "leo", *marks["seat_l"]); motion.Body(lib, top, arm).pose(*lib.sample("Sitting_Idle_Loop", 0.4)); toon.face(faces, Surprised=0.8, O=0.2)
camera((1.25, -2.75, 1.42), (-0.12, 0.25, 1.08), lens=48, fstop=1.4)
t0 = time.time(); render(out, 1280, 720, 48); print("render seconds", round(time.time() - t0, 1))
