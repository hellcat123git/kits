import math, sys, time; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from lib import *
A, out = sys.argv[1:3]; reset()
floor = material("floor", "#8a5c3c", 0.45); wall = material("wall", "#e6c79a", 0.9); tile = material("tile", "#7fa79a", 0.35)
plane("floor", (8, 8), (0, 0, 0), mat=floor); plane("back", (8, 3.2), (0, 1.6, 1.6), (math.pi / 2, 0, 0), wall); plane("left", (8, 3.2), (-2.8, 0, 1.6), (math.pi / 2, 0, math.pi / 2), wall)
for i in range(-12, 12): 
    for j in range(5): plane("t", (0.19, 0.19), (i * 0.2, 1.59, 0.9 + j * 0.2), (math.pi / 2, 0, 0), tile)
_, t = model(A, "painted_wooden_table", (0, 0, 0))
top = t.z
model(A, "painted_wooden_chair_01", (-0.85, 0.15, 0), math.radians(80)); model(A, "painted_wooden_chair_01", (0.85, 0.15, 0), math.radians(-80))
model(A, "painted_wooden_cabinet", (-1.7, 1.25, 0), height=1.25); model(A, "painted_wooden_shelves", (1.6, 1.35, 0), height=1.9)
model(A, "potted_plant_02", (-2.35, 0.7, 0), height=1.0); model(A, "ceramic_vase_01", (-1.85, 1.2, 1.25), height=0.32); model(A, "ceramic_vase_03", (-1.45, 1.22, 1.25), height=0.22)
model(A, "carrot_cake", (0.05, -0.05, top), height=0.14); model(A, "wooden_cutting_board", (0.45, 0.1, top), 0.5); model(A, "food_apple_01", (-0.4, 0.05, top), height=0.09); model(A, "brass_pan_01", (1.55, 1.2, 1.0), height=0.12)
model(A, "fancy_picture_frame_01", (0.2, 1.57, 1.95), height=0.5); model(A, "alarm_clock_01", (-0.55, 0.2, top), height=0.14)
world(f"{A}/artist_workshop.hdr", 0.35, 1.2)
area((-2.5, -1.2, 2.4), (0, 0.3, 0.9), 70, (1.0, 0.82, 0.6), 1.2); area((2.2, -0.4, 1.9), (0, 0.5, 1), 18, (0.65, 0.78, 1.0), 2.0)
camera((0.35, -3.1, 1.35), (0, 0.1, 0.98), lens=42, fstop=1.6)
t0 = time.time(); render(out); print("render seconds", round(time.time() - t0, 1))
