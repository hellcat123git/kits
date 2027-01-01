#!/usr/bin/env python3
"""Vertical blocky-story test: the opening of "The Number" (first 11.3 s).
  scene.py <timing.json> <out dir> [--size 540x960] [--samples 16] [--fps 12] [--only 0.5,4.8] [--part i/n] [--gpu]
"""
import argparse
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import char  # noqa: E402
import face  # noqa: E402
import lips  # noqa: E402
from char import box, link, mat, pivot, strand  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("timing"); ap.add_argument("out"); ap.add_argument("--size", default="540x960"); ap.add_argument("--samples", type=int, default=16)
ap.add_argument("--fps", type=int, default=12); ap.add_argument("--only"); ap.add_argument("--part", default="0/1"); ap.add_argument("--gpu", action="store_true")
args = ap.parse_args()
T = json.load(open(args.timing))
END = 11.35
FACES = os.path.join(args.out, "faces")

MUM = dict(skin="#f0bd98", top="#d9774a", trim="#f6e6c8", legs="#37606a", shoes="#6b3a2a", hair="#3b1d14", shine="#7a3b1f", style="long", skirt=True, height=1.0)
LEO = dict(skin="#eeb48e", top="#e8e2d6", trim="#e0a526", legs="#2c3550", shoes="#c9452f", hair="#1d1512", shine="#5a3a28", style="spiky", height=0.94)
PEOPLE = {"mum": (MUM, dict(female=True, iris=(96, 120, 70), brow=(60, 30, 20))), "leo": (LEO, dict(female=False, iris=(160, 100, 40), brow=(30, 20, 18)))}
PLACE = {"mum": (0.62, 0.42, -38), "leo": (-0.62, -0.05, 58)}  # x, y, facing (0 = towards camera side -Y)


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def pop(u):  # overshoots, then settles
    u = max(0.0, min(1.0, u))
    return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2


def lamp(kind, loc, power, color, size=0.5, aim=(0, 0, 1.1)):
    d = bpy.data.lights.new("l", kind)
    d.energy, d.color = power, color
    if kind == "AREA":
        d.size = size
    if kind == "SUN":
        d.angle = math.radians(4)
    o = link(bpy.data.objects.new("l", d))
    o.location = loc
    o.rotation_euler = (V(aim) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def kitchen():
    rng = random.Random(7)
    wall, tile, wood, dark, cream = mat("wall", "#e7b47c", 0.9), mat("tile", "#5d9a93", 0.25), mat("wood", "#8a5330", 0.5), mat("woodd", "#5b3420", 0.5), mat("cream", "#f3e4c6", 0.6)
    green, leaf, terra, steel = mat("green", "#3f6b52", 0.6), mat("leaf", "#4f8a3c", 0.55), mat("terra", "#b85c38", 0.6), mat("steel", "#b9c2c6", 0.25)
    for i in range(16):  # floorboards
        box(None, (-3.0 + i * 0.4, 0, -0.05), (0.39, 7, 0.1), wood if i % 2 else dark, 0.008)
    y = 1.55
    # back wall built around the window, so the sun can come through it
    wx, wz, ww, wh = -0.55, 1.72, 1.35, 1.15
    box(None, ((-3.5 + wx - ww / 2) / 2, y, 2.6), (wx - ww / 2 + 3.5, 0.16, 5.4), wall, 0)
    box(None, ((3.5 + wx + ww / 2) / 2, y, 2.6), (3.5 - wx - ww / 2, 0.16, 5.4), wall, 0)
    box(None, (wx, y, (wz - wh / 2) / 2), (ww, 0.16, wz - wh / 2), wall, 0)
    box(None, (wx, y, (5.3 + wz + wh / 2) / 2), (ww, 0.16, 5.3 - wz - wh / 2), wall, 0)
    sky = mat("sky", "#ffb46a", 1, emit=1.15)
    box(None, (wx, y + 0.6, wz), (2.4, 0.02, 2.0), sky, 0)
    for dx, dz, sx, sz in ((0, wh / 2, ww + 0.12, 0.09), (0, -wh / 2, ww + 0.2, 0.11), (-ww / 2, 0, 0.09, wh), (ww / 2, 0, 0.09, wh), (0, 0, 0.045, wh), (0, 0.08, ww, 0.045)):
        box(None, (wx + dx, y - 0.09, wz + dz), (sx, 0.09, sz), cream, 0.012)
    for k in (-1, 1):  # curtains
        for i in range(4):
            box(None, (wx + k * (ww / 2 + 0.05 + i * 0.065), y - 0.14 - (i % 2) * 0.03, wz + 0.02), (0.075, 0.05, wh + 0.28), mat("curtain", "#b8463c", 0.9), 0.025)
    for i in range(22):  # splash-back tiles
        for k in range(3):
            box(None, (-2.1 + i * 0.2, y - 0.085, 1.0 + k * 0.14 - (0.2 if -1.25 < -2.1 + i * 0.2 < 0.15 else 0)), (0.188, 0.015, 0.128), tile, 0.006)
    # counter and cupboards
    box(None, (0.25, y - 0.36, 0.86), (4.4, 0.62, 0.06), cream, 0.015)
    for i in range(7):
        x = -1.7 + i * 0.62
        box(None, (x, y - 0.33, 0.43), (0.59, 0.55, 0.82), green, 0.012)
        box(None, (x, y - 0.615, 0.43), (0.49, 0.02, 0.68), green, 0.02)
        box(None, (x + 0.17, y - 0.64, 0.66), (0.03, 0.03, 0.13), steel, 0.01)
    for z, x0 in ((1.72, 0.45), (2.18, 0.65)):  # shelves with jars and plants
        box(None, (x0 + 0.55, y - 0.2, z), (1.3, 0.24, 0.045), dark, 0.01)
        x = x0
        while x < x0 + 1.15:
            h, w = rng.uniform(0.13, 0.27), rng.uniform(0.09, 0.15)
            m_ = rng.choice([cream, terra, tile, steel, green])
            box(None, (x, y - 0.2, z + 0.022 + h / 2), (w, w, h), m_, w * 0.28)
            box(None, (x, y - 0.2, z + 0.045 + h), (w * 0.6, w * 0.6, 0.04), dark, 0.012)
            x += w + rng.uniform(0.05, 0.16)
    for px, pz in ((-1.45, 0.89), (1.75, 2.2), (1.55, 0.89)):
        box(None, (px, y - 0.3, pz + 0.09), (0.18, 0.18, 0.18), terra, 0.04, taper=0.75)
        for i in range(16):
            a, r = rng.uniform(0, 6.28), rng.uniform(0.07, 0.2)
            top = V((px + math.cos(a) * r, y - 0.3 + math.sin(a) * r * 0.6, pz + 0.2 + rng.uniform(0.02, 0.26)))
            strand(None, [V((px, y - 0.3, pz + 0.17)), (V((px, y - 0.3, pz + 0.3)) + top) / 2, top], [0.008, 0.03, 0.004], leaf)
    # fridge, kettle, pan
    box(None, (-2.0, y - 0.42, 0.95), (0.82, 0.68, 1.9), mat("fridge", "#e9eef0", 0.2), 0.08)
    box(None, (-1.67, y - 0.78, 1.25), (0.035, 0.04, 0.55), steel, 0.012)
    for i in range(5):
        box(None, (-2.22 + rng.random() * 0.4, y - 0.77, 1.1 + rng.random() * 0.6), (0.1, 0.012, 0.1), rng.choice([terra, tile, cream, leaf]), 0.004)
    box(None, (0.32, y - 0.38, 1.02), (0.22, 0.22, 0.25), mat("kettle", "#c63d2f", 0.15), 0.09)
    box(None, (0.47, y - 0.38, 1.07), (0.1, 0.05, 0.05), dark, 0.02)
    # hanging lamp
    box(None, (-0.05, 0.25, 2.95), (0.012, 0.012, 0.7), dark, 0)
    box(None, (-0.05, 0.25, 2.57), (0.36, 0.36, 0.14), mat("shade", "#d8902f", 0.4), 0.06, taper=1.5)
    box(None, (-0.05, 0.25, 2.49), (0.13, 0.13, 0.05), mat("bulb", "#ffd58a", 1, emit=9), 0.025)
    # table, chair, breakfast
    box(None, (-0.05, -0.28, 0.70), (0.72, 0.62, 0.05), wood, 0.014)
    for dx in (-0.3, 0.3):
        for dy in (-0.25, 0.25):
            box(None, (-0.05 + dx, -0.28 + dy, 0.34), (0.06, 0.06, 0.68), dark, 0.01)
    chair = pivot("chair", None, (PLACE["leo"][0], PLACE["leo"][1], 0))
    chair.rotation_euler = (0, 0, math.radians(PLACE["leo"][2]))
    box(chair, (0, 0.04, 0.44), (0.46, 0.44, 0.06), dark, 0.02)
    box(chair, (0, 0.26, 0.74), (0.46, 0.05, 0.56), dark, 0.03)
    for dx in (-0.19, 0.19):
        for dy in (-0.14, 0.22):
            box(chair, (dx, dy, 0.21), (0.05, 0.05, 0.42), dark, 0.01)
    box(None, (-0.18, -0.2, 0.765), (0.22, 0.22, 0.09), mat("bowl", "#3a6ea5", 0.2), 0.045, taper=0.65)
    box(None, (-0.18, -0.2, 0.815), (0.17, 0.17, 0.012), cream, 0.004)
    box(None, (0.14, -0.38, 0.79), (0.1, 0.1, 0.13), cream, 0.035)
    # dust in the window light
    mote = mat("mote", "#c98f55", 1, emit=0.7)
    return [box(None, (rng.uniform(-1.3, 1.3), rng.uniform(0.5, 1.3), rng.uniform(0.9, 2.3)), (0.004,) * 3, mote, 0) for _ in range(70)]


def number():
    c = bpy.data.curves.new("num", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude, c.bevel_depth = "11", 0.34, "CENTER", "CENTER", 0.04, 0.008
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if os.path.exists(font):
        c.font = bpy.data.fonts.load(font)
    c.materials.append(mat("numf", "#ff6a00", 0.3, emit=0.45))
    o = link(bpy.data.objects.new("num", c))
    glow = lamp("POINT", (PLACE["mum"][0], PLACE["mum"][1] - 0.25, 2.2), 0, (1.0, 0.55, 0.15))
    return o, glow


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    motes = kitchen()
    rigs = {who: char.build(who, spec, face.cached(FACES, who, emotion="neutral", shape="rest", blink=0.0, look=(0.0, 0.0), **extra))
            for who, (spec, extra) in PEOPLE.items()}
    for who, r in rigs.items():
        x, y, f = PLACE[who]
        r["root"].location, r["root"].rotation_euler = (x, y, 0), (0, 0, math.radians(f))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (0.16, 0.20, 0.34, 1), 0.55
    lamp("SUN", (-1.6, 3.6, 3.6), 5.0, (1.0, 0.72, 0.42), aim=(0.1, 0.0, 1.0))  # low morning sun through the window: rim light
    lamp("AREA", (-1.7, -1.5, 2.1), 34, (1.0, 0.83, 0.66), 1.1)                  # key
    lamp("AREA", (2.2, -1.0, 1.3), 18, (0.45, 0.60, 1.0), 1.4)                   # cool fill
    lamp("AREA", (1.5, 0.9, 2.5), 22, (1.0, 0.62, 0.32), 0.5)                    # edge from the lamp side
    lamp("POINT", (-0.05, 0.25, 2.4), 14, (1.0, 0.7, 0.35))
    cam = bpy.data.cameras.new("c"); cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36
    co = link(bpy.data.objects.new("c", cam)); sc.camera = co
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.samples, cy.use_denoising, cy.use_adaptive_sampling, cy.max_bounces = args.samples, True, True, 6
    cy.transparent_max_bounces = 12
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in args.size.split("x"))
    sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 95
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.25
    sc.render.use_persistent_data = True
    if args.gpu:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices:
            d.use = d.type == "OPTIX"
        cy.device, cy.denoiser, cy.denoising_use_gpu = "GPU", "OPENIMAGEDENOISE", False
    return rigs, motes, number(), co


def act(rigs, t):
    """Faces, gestures and small movements for this moment."""
    talk = {who: lips.mouth(T, who, t) for who in rigs}
    loud = {who: T["mouth"][who][min(int(t * 30), len(T["mouth"][who]) - 1)] for who in rigs}
    # emotion over time
    emo = {"leo": "sleepy" if t < 1.75 else "shock" if t < 4.5 else "worry" if t < 7.3 else "shock" if t < 9.3 else "worry",
           "mum": "happy" if t < 9.3 else "tease"}
    for who, r in rigs.items():
        seed = 0.0 if who == "mum" else 1.7
        ph = (t + seed * 1.9) % 3.1
        blink = 0.0 if emo[who] == "shock" else max(0.0, 1 - abs(ph - 0.1) / 0.1)
        other = "leo" if who == "mum" else "mum"
        dx = PLACE[other][0] - PLACE[who][0]
        look = (0.35 if dx > 0 else -0.35, -0.5 if who == "leo" and t > 1.75 else 0.0)
        if who == "mum" and 4.5 <= t < 11.3 or who == "leo" and 7.3 <= t < 9.3:
            look = (look[0] * 0.3, look[1] * 0.6)
        char.set_face(r, face.cached(FACES, who, emotion=emo[who], shape=talk[who], blink=round(blink * 2) / 2, look=look, **PEOPLE[who][1]))
        br = math.sin(t * 2.4 + seed)
        bob = loud[who] * math.sin(t * 11 + seed)
        if who == "mum":
            wave = ease((t - 4.5) / 0.3) * (1 - ease((t - 5.6) / 0.35))
            open_ = ease((t - 5.9) / 0.35) * (1 - ease((t - 7.1) / 0.3))
            hair_ = ease((t - 9.35) / 0.35)
            idle = dict(armL=(6 + 2 * br, 0, 7), armR=(6 + 2 * br, 0, -7), elbowL=(14, 0, 0), elbowR=(14, 0, 0))
            if wave:
                idle["armR"] = (6 + 45 * wave, -38 * wave, -7 - 12 * wave)
                idle["elbowR"] = (14 + 105 * wave, math.sin(t * 13) * 22 * wave, 0)
            if open_:
                for s, k in (("L", 1), ("R", -1)):
                    idle["arm" + s] = (6 + 30 * open_, 0, k * (7 - 2 * open_))
                    idle["elbow" + s] = (14 + 62 * open_ + 8 * bob, k * 20 * open_, 0)
            if hair_:
                idle["armR"] = (6 + 62 * hair_, -30 * hair_, -7 - 40 * hair_)
                idle["elbowR"] = (14 + 130 * hair_ + 6 * math.sin(t * 5), 0, 0)
            char.pose(r, chest=(br * 0.8, 0, 0), head=(5 * bob, 7 * hair_ - 3 * open_ + 2 * math.sin(t * 1.3), -6 + 4 * math.sin(t * 0.7)), **idle)
        else:
            shock = ease((t - 1.8) / 0.25)
            back = pop((t - 7.3) / 0.35)
            r["root"].location.z = -0.17 + (0.025 * math.sin(min(max((t - 1.8) / 0.3, 0), 1) * math.pi))
            point = ease((t - 7.9) / 0.3) * (1 - ease((t - 9.3) / 0.3))
            arms = dict(armL=(38, 0, 5), armR=(38, 0, -5), elbowL=(52, 0, 0), elbowR=(52, 0, 0), legL=(88, 0, -4), legR=(88, 0, 4), kneeL=(-88, 0, 0), kneeR=(-88, 0, 0))
            if point:
                arms["armR"] = (38 + 62 * point, 0, -5)
                arms["elbowR"] = (52 - 32 * point + 5 * bob, 0, 0)
            char.pose(r, chest=(br * 0.6 - 6 * shock * (1 - ease((t - 3) / 1)) - 5 * back * (t < 9.3), 0, 0),
                      head=(-13 * shock + 4 * bob + (3 * math.sin(t * 2) if t < 1.75 else 0), 3 * math.sin(t * 0.9), 4), **arms)


def head_pos(rig):
    bpy.context.view_layer.update()
    return rig["head"].matrix_world.translation.copy()


def shoot(co, rigs, t):
    """Six shots. The speaker is always the subject, seen from within 20 degrees of straight on."""
    cam = co.data
    H = {w: head_pos(r) for w, r in rigs.items()}

    def frame(target, facing, yaw, height, rise, lens=55, fstop=None, roll=0.0):
        a = math.radians(facing + yaw)
        d = V((math.sin(a), -math.cos(a), 0))
        dist = height * lens / 36
        pos = V(target) + d * dist + V((0, 0, rise))
        cam.lens = lens
        co.location = pos
        co.rotation_euler = (V(target) - pos).to_track_quat("-Z", "Y").to_euler()
        co.rotation_euler.rotate_axis("Z", math.radians(roll))
        cam.dof.use_dof = fstop is not None
        if fstop:
            cam.dof.focus_distance, cam.dof.aperture_fstop = (V(target) - pos).length, fstop

    m, l = H["mum"], H["leo"]
    if t < 1.75:
        u = ease(t / 1.75)
        frame((0.02, 0.15, 1.22), 0, -6 + 9 * u, 3.15 - 0.55 * u, -0.25, lens=40)
    elif t < 3.45:
        u = ease((t - 1.75) / 0.7)
        frame(m + V((0, 0, -0.12 + 0.32 * u)), PLACE["mum"][2], 14, 2.1 - 0.5 * u - 0.1 * (t - 1.75) / 1.7, -0.45, lens=45, fstop=1.4)
    elif t < 4.45:
        u = (t - 3.45) / 1.0
        shake = V((math.sin(t * 47), 0, math.cos(t * 61))) * 0.012 * max(0, 1 - u * 2.5)
        frame(m + V((0, 0, 0.24)) + shake, PLACE["mum"][2], 7, 1.12 - 0.09 * u, -0.3, lens=70, fstop=1.2, roll=-4 + 2 * u)
    elif t < 7.3:
        u = (t - 4.45) / 2.85
        frame(m + V((0, 0, -0.03)), PLACE["mum"][2], 12 - 9 * u, 1.42 - 0.2 * u, -0.04, lens=65, fstop=1.4)
    elif t < 9.3:
        u = ease((t - 7.3) / 0.3)
        frame(l + V((0, 0, -0.04)), PLACE["leo"][2], -16, 1.7 - 0.55 * u - 0.1 * (t - 7.3) / 2, 0.22, lens=65, fstop=1.4, roll=3)
    else:
        u = (t - 9.3) / 2.05
        frame(m + V((0, 0, -0.06)), PLACE["mum"][2], -14 + 6 * u, 1.75 - 0.22 * ease(u), -0.1, lens=60, fstop=1.6)


def main():
    rigs, motes, (num, glow), co = build()
    rest = [o.location.copy() for o in motes]
    os.makedirs(args.out, exist_ok=True)
    if args.only:
        frames = [int(round(float(s) * args.fps)) for s in args.only.split(",")]
    else:
        i, n = map(int, args.part.split("/"))
        frames = list(range(int(END * args.fps)))[i::n]
    t0 = time.time()
    for k, f in enumerate(frames):
        t = f / args.fps
        act(rigs, t)
        shoot(co, rigs, t)
        for j, (o, p) in enumerate(zip(motes, rest)):
            o.location = p + V((math.sin(t * 0.5 + j) * 0.05, 0, (t * 0.025 + j * 0.01) % 0.2))
        s = pop((t - 1.79) / 0.35) if t >= 1.79 else 0.0
        num.hide_render = s <= 0
        head = head_pos(rigs["mum"])
        num.location = head + V((0, 0, 0.56 + 0.025 * math.sin(t * 3)))
        num.scale = (max(s, 0.001),) * 3
        num.rotation_euler = (math.radians(90), 0, co.rotation_euler.z + math.sin(t * 2.2) * 0.12)
        glow.location = num.location + V((0, -0.22, -0.05))
        glow.data.energy = 9 * s
        bpy.context.scene.render.filepath = os.path.join(args.out, f"f-{f:05d}.jpg")
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {k + 1}/{len(frames)} avg {(time.time() - t0) / (k + 1):.1f}s", flush=True)


main()
