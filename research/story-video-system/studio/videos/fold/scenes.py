"""Shots for "Fold a sheet of paper 42 times". Everything is papercraft, because the film is about paper.

Each builder makes a scene and returns update(t, dur, words): t is seconds from the start of the shot, words maps a
lower-case spoken word to its start time inside the shot.
"""
import math
import random

import bpy
from mathutils import Vector as V

from beats import FOLD, beats as _timing
from craft import (bokeh, book, crumple, cutting_mat, facade, gable, hanging_stars, layered_paper, level_material, paper, paper_cloud, paper_mountain,
                   paper_planet, paper_tree, pencil, scissors, sway, wood)
from kit import box, cylinder, ease, emission, grid_mesh, link, mat, mesh_obj, paper_block, soft_out, span, sphere, torus, world

CREAM, RED = (0.9, 0.86, 0.76), (0.82, 0.055, 0.035)


# ---------------------------------------------------------------- shared pieces
def _desk(rig, seed=1, clutter=True):
    """A craft desk at night: wooden table, cutting mat, books and tools, a lit shelf far out of focus."""
    rng = random.Random(seed)
    world((0.05, 0.035, 0.05), (0.01, 0.012, 0.03))
    box("table", (34, 17, 0.5), (0, 2.0, -0.28), wood(), bevel=0.05)
    cutting_mat(7.4, 5.2, (0.1, 0.3, -0.016), 0.06)
    box("backwall", (60, 0.3, 30), (0, 15, 6), paper("backwall", (0.05, 0.06, 0.12), 2), bevel=0)
    for z in (1.2, 4.6, 8.0):
        box("shelf", (40, 1.6, 0.18), (0, 13.6, z), wood("shelfwood", (0.05, 0.02, 0.01), (0.2, 0.09, 0.04)), bevel=0.01)
        x = -11.0
        while x < 11:
            w, h = rng.uniform(0.3, 0.75), rng.uniform(1.6, 2.7)
            if rng.random() < 0.84:
                c = rng.choice([(0.5, 0.1, 0.06), (0.07, 0.2, 0.3), (0.55, 0.33, 0.08), (0.1, 0.25, 0.17), (0.5, 0.42, 0.33), (0.2, 0.09, 0.2)])
                box("sb", (w, 1.1, h), (x + w / 2, 13.4, z + 0.09 + h / 2), paper(f"sb{c}", c, 8), bevel=0.02)
            x += w + 0.05
    bokeh(rng, 46, (-9, 9), (11.6, 12.4), (0.6, 10.5), r=0.085, strength=16)
    rig.light((-3.8, -2.4, 5.4), 430, (1.0, 0.78, 0.52), 1.5)
    rig.light((4.6, -2.6, 3.4), 120, (0.42, 0.6, 1.0), 2.4)
    rig.light((1.8, 5.2, 3.6), 260, (1.0, 0.5, 0.24), 1.0)
    rig.light((0, 10.5, 9.5), 420, (1.0, 0.6, 0.32), 5.0, aim=(0, 13.5, 4))
    if clutter:
        book((-3.35, 3.5, 0), (2.5, 1.8, 0.42), (0.08, 0.19, 0.3), 0.15)
        book((-3.2, 3.55, 0.42), (2.2, 1.6, 0.34), (0.5, 0.11, 0.06), -0.08)
        book((-3.3, 3.5, 0.76), (1.9, 1.4, 0.3), (0.5, 0.33, 0.1), 0.3)
        crumple((3.0, 2.6, 0.38), 0.45, 3)
        crumple((3.75, 1.7, 0.26), 0.32, 8)
        crumple((-2.55, 1.9, 0.24), 0.3, 14)
    return rng


class Stack:
    """A paper tower with a red top sheet. grow(h) sets its height; layer lines keep a constant world spacing."""

    def __init__(self, w, d, line, at=(0, 0, 0), glow=0.0):
        self.line, self.at = line, V(at)
        self.body = box("stack", (w, d, 1.0), at, layered_paper("stackpaper", CREAM, line, emit=glow), bevel=0)
        self.cap = box("cap", (w * 1.05, d * 1.05, min(w, d) * 0.07), at, mat("stacktop", RED, 0.55, emit=glow * 0.8), bevel=min(w, d) * 0.015)

    def grow(self, h):
        h = max(h, self.line * 0.2)
        self.body.scale.z = h
        self.body.location = self.at + V((0, 0, h / 2))
        self.cap.location = self.at + V((0, 0, h + self.cap.dimensions.z / 2))


def doubling(t, beats, heights):
    """Height that jumps (with a small overshoot) from one doubling to the next at each beat."""
    h = heights[0]
    for at, nxt in zip(beats, heights[1:]):
        k = span(t, at, at + 0.22)
        if k > 0:
            h = h + (nxt - h) * (soft_out(k) + 0.08 * math.sin(k * math.pi))
    return h


# ---------------------------------------------------------------- one sheet floats down
def desk(rig):
    _desk(rig, 1)
    scissors((1.25, 2.3, 0.0), -0.9)
    pencil((-1.1, 2.35, 0.04), (0.85, 0.5, 0.05), rot=(math.pi / 2, 0, 1.2))
    crumple((0.15, 3.1, 0.34), 0.38, 5)
    book((0.9, 4.7, 0), (2.6, 1.5, 0.5), (0.07, 0.2, 0.3), 0.1)
    bokeh(random.Random(4), 14, (-3, 3), (7, 9), (0.4, 3.0), r=0.06, strength=14)
    sheet = grid_mesh("sheet", 26, 36, 2.1, 2.97, paper("under", CREAM, 30), thickness=0.012)
    sheet.data.materials.append(paper("redtop", RED, 30))
    for p in sheet.data.polygons:
        p.material_index = 1
    sheet.modifiers["solid"].material_offset = -1
    sheet.modifiers["solid"].material_offset_rim = -1
    sheet.modifiers["solid"].offset = -1.0
    base = [v.co.copy() for v in sheet.data.vertices]

    def update(t, dur, words):
        u = soft_out(span(t, 0.0, 1.25))
        sheet.location = (0, 0.1, 0.03 + 2.4 * (1 - u))
        sheet.rotation_euler = (0.35 * (1 - u) * math.sin(t * 6), 0.25 * (1 - u) * math.cos(t * 5), -0.45 + 0.33 * u + 0.03 * t)
        w = words.get("watch", dur - 1.0)
        lift = ease(span(t, w, w + 0.9))
        for v, co in zip(sheet.data.vertices, base):
            flutter = 0.14 * (1 - u) * math.sin(co.y * 2.4 + t * 9)
            k = max(0.0, (co.x / 1.05 + co.y / 1.485) - 0.7)
            v.co = (co.x - lift * k * k * 0.3, co.y - lift * k * k * 0.4, co.z + flutter + lift * k * k * 0.8)
        sheet.data.update()
        d = 9.4 - 1.9 * ease(t / dur)
        rig.cam((0.5 - 0.5 * t / dur, -d * 0.74, d * 0.66), (0, 0.45, 0.2), lens=55, fstop=1.4, focus=(0, 0, 0.1))

    return update


# ---------------------------------------------------------------- real folds on the spoken counts
def folding(rig):
    _desk(rig, 2)
    scissors((1.75, 2.0, 0.0), -1.0)
    pencil((-0.7, 2.3, 0.04), (0.85, 0.5, 0.05), rot=(math.pi / 2, 0, 1.2))
    pencil((-0.9, 2.55, 0.04), (0.06, 0.3, 0.45), rot=(math.pi / 2, 0, 1.3))
    crumple((-1.75, 0.9, 0.2), 0.26, 5)
    crumple((0.55, 2.75, 0.24), 0.3, 6, (0.82, 0.5, 0.12))
    book((0.2, 3.7, 0), (2.6, 1.5, 0.5), (0.07, 0.2, 0.3), 0.1)
    book((0.1, 3.7, 0.5), (2.2, 1.4, 0.36), (0.5, 0.33, 0.1), -0.12)
    bokeh(random.Random(4), 14, (-3, 3), (7, 9), (0.4, 3.0), r=0.06, strength=14)
    sheetm, top = paper("under", CREAM, 30), paper("redtop", RED, 30)
    root = link(bpy.data.objects.new("root", None))
    state = {}
    sizes = [(2.1, 2.97, 0.035)]
    for _ in range(4):
        w, d, th = sizes[-1]
        sizes.append((d, w / 2, th * 2))

    def update(t, dur, words):
        cues = _timing("folding", dur, words)
        done = sum(1 for c in cues if t >= c + FOLD)
        flap = ease(span(t, cues[done], cues[done] + FOLD)) if done < 4 else 0.0
        if done == 0 and flap == 0:  # the half-sheet lifts and drops twice, as if testing the fold
            k = span(t, 0.35, cues[0] - 0.12)
            flap = 0.17 * abs(math.sin(2 * math.pi * k)) * (0.6 + 0.4 * k)
        spin = 1.0 if done == 0 else ease(span(t, cues[done - 1] + FOLD, cues[done - 1] + FOLD + 0.14))
        for o in state.get("objs", []):
            bpy.data.objects.remove(o)
        w, d, th = sizes[done]
        if done < 4:
            left = paper_block("l", w / 2, d, th, sheetm, top, layers=2 ** done)
            left.location = (-w / 4, 0, 0)
            right = paper_block("r", w / 2, d, th, sheetm, top, layers=2 ** done, origin_x=-w / 4)
            right.location = (0, 0, th)
            right.rotation_euler = (0, -math.pi * flap, 0)
            for v in right.data.vertices:
                v.co.z -= th
            # the underside ends on top, so it is red as well
            for p in right.data.polygons:
                if p.normal.z < -0.9 and p.center.z < -th * 0.95:
                    p.material_index = 1
            objs = [left, right]
        else:
            objs = [paper_block("w", w, d, th, sheetm, top, layers=16)]
        for o in objs:
            o.parent = root
        state["objs"] = objs
        root.rotation_euler = (0, 0, -0.35 + (1 - spin) * -math.pi / 2)
        root.location = (0, 0, 0.005)
        if done < 4 and flap > 0:
            root.location.x = (w / 4) * flap * math.cos(root.rotation_euler.z)
            root.location.y = (w / 4) * flap * math.sin(root.rotation_euler.z)
        last = cues[3] + 0.5
        z = ease(span(t, cues[0] - 0.3, last))
        dc = 8.6 - 4.6 * z - 0.25 * span(t, last, dur)
        rig.cam((dc * (0.1 + 0.12 * t / dur), -dc * (0.74 + 0.1 * z), dc * (0.62 - 0.17 * z)), (0, 0.15 + 0.1 * z, 0.22), lens=52, fstop=1.8, focus=(0, 0, th))

    return update


# ---------------------------------------------------------------- fold 10: next to a coffee mug
def mug(rig):
    _desk(rig, 3)
    glaze = mat("glaze", (0.02, 0.2, 0.26), 0.16)
    cylinder("mug", 0.46, 0.95, (0.72, 0.15, 0.475), glaze, bevel=0.05)
    torus("lip", 0.43, 0.035, (0.72, 0.15, 0.945), mat("lipm", (0.75, 0.68, 0.55), 0.25))
    cylinder("coffee", 0.41, 0.02, (0.72, 0.15, 0.93), mat("coffee", (0.05, 0.016, 0.005), 0.08), bevel=0.0)
    torus("handle", 0.24, 0.06, (1.19, 0.15, 0.5), glaze, rot=(math.pi / 2, 0, 0))
    for k in range(3):
        torus("band", 0.463, 0.012, (0.72, 0.15, 0.3 + 0.1 * k), mat("lipm", (0.75, 0.68, 0.55), 0.25))
    pencil((-1.5, -1.15, 0.05), (0.85, 0.5, 0.05), rot=(math.pi / 2, 0, 1.15))
    steamm = bpy.data.materials.new("steam")
    steamm.use_nodes = True
    nt = steamm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr, em, mx = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (0.9, 0.85, 0.8, 1), 0.5
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    sc = nt.nodes.new("ShaderNodeMath")
    sc.operation, sc.inputs[1].default_value = "MULTIPLY", 0.1
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    nt.links.new(inv.outputs[0], sc.inputs[0])
    nt.links.new(sc.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    puffs = [sphere(f"s{i}", 0.13, (0.72, 0.15, 1.1), steamm, detail=3) for i in range(9)]
    stack = Stack(0.62, 0.62, 0.03, at=(-0.62, 0, 0))

    def update(t, dur, words):
        stack.grow(doubling(t, _timing("mug", dur, words), [0.032, 0.064, 0.128, 0.256, 0.512, 1.024]))
        for i, s in enumerate(puffs):
            ph = (t * 0.33 + i / 9) % 1
            s.location = (0.72 + 0.1 * math.sin(ph * 6 + i * 0.4), 0.15, 0.98 + ph * 0.9)
            s.scale = ((0.5 + ph) * math.sin(math.pi * ph),) * 2 + (1.5 * math.sin(math.pi * ph) + 0.01,)
        z = ease(t / dur)
        rig.cam((-0.9 + 1.5 * z, -7.3 + 0.8 * z, 2.5 - 0.5 * z), (0.17, 0, 0.66), lens=51, fstop=1.3, focus=(-0.3, -0.1, 0.6))

    return update


# ---------------------------------------------------------------- fold 14: next to a fridge
def fridge(rig):
    world((0.03, 0.04, 0.08), (0.01, 0.01, 0.03))
    rng = random.Random(2)
    tiles = [paper("tileA", (0.5, 0.42, 0.33), 12), paper("tileB", (0.09, 0.2, 0.22), 12)]
    for i in range(-7, 8):
        for j in range(-9, 4):
            box("tile", (0.395, 0.395, 0.03), (i * 0.4, j * 0.4, -0.015 - rng.uniform(0, 0.004)), tiles[(i + j) % 2], bevel=0.006)
    box("wall", (9, 0.2, 5), (0, 1.25, 2.5), paper("wallp", (0.5, 0.26, 0.15), 6), bevel=0)
    for k in range(-16, 17):  # wallpaper stripes, slightly raised card
        box("strip", (0.07, 0.012, 3.4), (k * 0.26, 1.145, 2.65), paper("strip", (0.6, 0.35, 0.2), 10), bevel=0)
    box("wain", (9, 0.05, 0.95), (0, 1.13, 0.475), paper("wain", (0.07, 0.17, 0.18), 10), bevel=0.01)
    box("rail", (9, 0.09, 0.06), (0, 1.11, 0.97), paper("rail", (0.75, 0.66, 0.5), 10), bevel=0.01)
    body, seam = paper("frbody", (0.1, 0.36, 0.38), 14, rough=0.55), paper("frseam", (0.03, 0.12, 0.13), 14)
    box("fr", (0.8, 0.62, 1.68), (0.52, 0.72, 0.87), seam, bevel=0.05)
    box("d1", (0.8, 0.07, 1.1), (0.52, 0.375, 0.59), body, bevel=0.045)
    box("d2", (0.8, 0.07, 0.53), (0.52, 0.375, 1.435), body, bevel=0.045)
    brass = mat("brass", (0.85, 0.55, 0.2), 0.22, metal=1.0)
    for z, h in ((0.85, 0.4), (1.36, 0.2)):
        box("h", (0.03, 0.05, h), (0.2, 0.315, z), brass, bevel=0.012)
    for x, z, w, h, c in ((0.55, 1.5, 0.15, 0.19, (0.9, 0.85, 0.7)), (0.74, 1.42, 0.13, 0.13, (0.9, 0.55, 0.1)), (0.6, 0.86, 0.2, 0.26, (0.88, 0.86, 0.8)), (0.79, 0.72, 0.12, 0.15, (0.8, 0.3, 0.25))):
        n = box("note", (w, 0.006, h), (x, 0.334, z), paper(f"note{c}", c, 30), bevel=0)
        n.rotation_euler.y = rng.uniform(-.16, .16)
        cylinder("mag", 0.02, 0.02, (x, 0.325, z + h * 0.38), mat(f"mg{c}", (1 - c[0] * 0.7, c[2] * 0.4, c[1] * 0.4), 0.3), rot=(math.pi / 2, 0, 0), sides=24, bevel=0.003)
    box("crate", (0.5, 0.34, 0.2), (0.52, 0.72, 1.81), paper("crate", (0.5, 0.33, 0.16), 14), bevel=0.01)
    for k in range(5):
        sphere("orange", 0.085, (0.36 + 0.08 * k, 0.66 + 0.06 * (k % 2), 1.94), paper("orange", (0.9, 0.32, 0.03), 16), detail=3)
    # window with the Moon we are heading for
    box("win", (0.92, 0.05, 1.0), (-0.42, 1.12, 2.35), paper("winframe", (0.85, 0.78, 0.64), 10), bevel=0.01)
    box("night", (0.78, 0.03, 0.86), (-0.42, 1.09, 2.35), emission("nightm", (0.02, 0.05, 0.17), 1.0), bevel=0)
    cylinder("wm", 0.13, 0.01, (-0.3, 1.07, 2.52), emission("wmoon", (1.0, 0.9, 0.68), 3.0), rot=(math.pi / 2, 0, 0), bevel=0)
    for k in range(14):
        sphere("ws", 0.007, (-0.42 + rng.uniform(-.36, .36), 1.07, 2.35 + rng.uniform(-.4, .4)), emission("wst", (1, 0.95, 0.85), 6), detail=1)
    for a, b in (((0.03, 0.04, 0.9), (-0.42, 1.06, 2.35)), ((0.8, 0.04, 0.03), (-0.42, 1.06, 2.35))):
        box("bar", a, b, paper("winframe", (0.85, 0.78, 0.64), 10), bevel=0)
    # plant
    cylinder("pot", 0.15, 0.26, (-1.12, 0.75, 0.13), paper("pot", (0.72, 0.28, 0.14), 14), bevel=0.015)
    for k in range(15):
        a = rng.uniform(0, 6.28)
        o = mesh_obj("leaf", [(0, 0, 0), (0.07, 0.03, 0.28), (0, 0.13, 0.6), (-0.07, 0.03, 0.28)], [(0, 1, 2), (0, 2, 3)], paper(f"lf{k % 3}", [(0.05, 0.25, 0.12), (0.1, 0.36, 0.16), (0.03, 0.18, 0.13)][k % 3], 14))
        o.location, o.rotation_euler, o.scale = (-1.12, 0.75, 0.24), (-rng.uniform(0.0, 0.8), 0, a), (1, 1, rng.uniform(0.7, 1.25))
    # pendant lamp
    cylinder("cord", 0.008, 1.5, (-0.1, 0.35, 3.45), mat("cordm", (0.03, 0.03, 0.03), 0.6), sides=8, bevel=0)
    sphere("bulb", 0.07, (-0.1, 0.35, 2.66), emission("bulb", (1.0, 0.66, 0.3), 26), detail=3)
    rig.light((-0.1, 0.1, 2.6), 42, (1.0, 0.68, 0.38), 0.25, aim=(0, 0.3, 0))
    rig.light((-2.3, -2.6, 2.6), 62, (1.0, 0.78, 0.56), 1.6, aim=(0, 0.5, 0.9))
    rig.light((2.4, -2.2, 1.6), 30, (0.4, 0.6, 1.0), 1.2, aim=(0, 0.5, 0.9))
    stack = Stack(0.46, 0.46, 0.032, at=(-0.42, 0.35, 0))

    def update(t, dur, words):
        stack.grow(doubling(t, _timing("fridge", dur, words), [0.102, 0.205, 0.41, 0.819, 1.638]))
        z = ease(t / dur)
        rig.cam((-0.9 + 0.9 * z, -5.3 + 0.4 * z, 1.0 + 0.45 * z), (0.03, 0.4, 1.02), lens=52, fstop=1.6, focus=(-0.2, 0.2, 0.9))

    return update


# ---------------------------------------------------------------- fold 23: past the tallest building
def tower(rig):
    world((0.95, 0.3, 0.1), (0.015, 0.02, 0.1), mid=(0.28, 0.1, 0.24))
    rng = random.Random(7)
    box("ground", (70, 44, 1), (0, 6, -0.5), paper("ground", (0.05, 0.055, 0.1), 3), bevel=0)
    tones = [(0.5, 0.2, 0.14), (0.1, 0.19, 0.3), (0.45, 0.33, 0.2), (0.2, 0.13, 0.27), (0.07, 0.24, 0.27), (0.42, 0.13, 0.17), (0.3, 0.28, 0.32)]
    walls = [facade(f"fc{i}", c, (rng.uniform(0.11, 0.16), rng.uniform(0.13, 0.19)), 0.42) for i, c in enumerate(tones)]
    roofs = [paper(f"rf{i}", tuple(x * 0.6 for x in c), 14) for i, c in enumerate(tones)]
    protos = []
    step = 1.15
    for i in range(-10, 11):
        for j in range(-4, 22):
            x, y = i * step + (0.3 if j % 2 else 0), j * step
            if abs(x) < 2.0 and -2.5 < y < 1.9 or (abs(x - 0.1) < 0.55 and y < 0):
                if y < -0.9 and rng.random() < 0.8:
                    for _ in range(3):
                        paper_tree(protos, rng, (x + rng.uniform(-.4, .4), y + rng.uniform(-.4, .4), 0), rng.uniform(0.18, 0.3))
                continue
            w, d = rng.uniform(0.55, 0.9), rng.uniform(0.55, 0.9)
            h = rng.uniform(0.35, 1.5) * (1.0 + 0.08 * max(0, j)) * (1.9 if rng.random() < 0.14 else 1)
            k = rng.randrange(len(walls))
            box("b", (w, d, h), (x, y, h / 2), walls[k], bevel=0)
            if h < 1.0 and rng.random() < 0.65:
                gable("roof", w, d, rng.uniform(0.2, 0.4), (x, y, h), rng.choice(roofs))
            else:
                box("par", (w * 1.05, d * 1.05, 0.05), (x, y, h + 0.02), roofs[k], bevel=0)
                if rng.random() < 0.6:
                    box("up", (w * 0.55, d * 0.55, h * 0.3), (x, y, h * 1.15), walls[k], bevel=0)
                if rng.random() < 0.3:
                    cylinder("ant", 0.012, 0.5, (x, y, h * 1.3 + 0.2), mat("antm", (0.1, 0.1, 0.12), 0.5), sides=6, bevel=0)
            if rng.random() < 0.5:
                paper_tree(protos, rng, (x + 0.55, y - 0.45, 0), rng.uniform(0.18, 0.28))
    lamp = emission("lampm", (1.0, 0.62, 0.25), 26)
    for j in range(-6, 24):
        for x in (-0.33, 0.47):
            sphere("sl", 0.022, (x, j * 0.55 - 1.0, 0.2), lamp, detail=1)
    head, tail = emission("head", (1, 0.9, 0.65), 22), emission("tail", (1, 0.07, 0.03), 14)
    cars = []
    for k in range(11):
        side = k % 2
        c = box("car", (0.1, 0.2, 0.07), (0, 0, 0), paper(f"car{k % 4}", [(0.8, 0.1, 0.06), (0.85, 0.6, 0.1), (0.1, 0.4, 0.5), (0.85, 0.82, 0.75)][k % 4], 20), bevel=0.01)
        for dx in (-0.03, 0.03):
            s = sphere("hl", 0.013, (dx, -0.105, 0), head if side else tail, detail=1)
            s.parent = c
        cars.append((c, side, rng.uniform(0, 12)))
    # the record tower: three folded-paper wings stepping back as they rise
    skin = facade("spire", (0.2, 0.34, 0.46), (0.085, 0.12), 0.62, warm=(1.0, 0.72, 0.38), strength=2.4)
    band = emission("bandm", (1.0, 0.8, 0.5), 5.0)
    cx, cy, z = 1.02, 0.45, 0.0
    for k, h in enumerate((1.7, 1.35, 1.15, 0.95, 0.8, 0.6, 0.45)):
        r = 0.56 * 0.8 ** k
        for a in range(3):
            ang = a * 2 * math.pi / 3 + 0.5
            hh = h * (1.0 - 0.13 * a) if k else h
            o = box("wing", (r, r * 0.62, hh), (cx + math.cos(ang) * r * 0.42, cy + math.sin(ang) * r * 0.42, z + hh / 2), skin, bevel=0)
            o.rotation_euler.z = ang
        cylinder("corex", r * 0.44, h, (cx, cy, z + h / 2), skin, sides=8, bevel=0)
        cylinder("bd", r * 0.5, 0.025, (cx, cy, z + h), band, sides=8, bevel=0)
        z += h
    cylinder("needle", 0.022, 8.28 - z, (cx, cy, z + (8.28 - z) / 2), paper("needle", (0.7, 0.66, 0.6), 20), sides=6, bevel=0)
    beacon = sphere("beacon", 0.055, (cx, cy, 8.28), emission("beacon", (1.0, 0.08, 0.04), 40), detail=2)
    clouds = [(paper_cloud(rng, (x, y, zz), w, 14), x, s) for x, y, zz, w, s in ((-3.6, 7, 6.2, 1.7, 0.12), (3.3, 5, 7.6, 1.3, -0.1), (2.6, 12, 4.8, 2.4, 0.07), (-2.7, 3.5, 8.6, 1.0, -0.14))]
    stack = Stack(0.72, 0.72, 0.13, at=(-0.98, 0, 0), glow=0.06)
    rig.sun((math.radians(66), 0, math.radians(-48)), 2.3, (1.0, 0.56, 0.3))
    rig.sun((math.radians(50), 0, math.radians(70)), 0.55, (0.35, 0.5, 1.0))

    def update(t, dur, words):
        b = _timing("tower", dur, words)
        h = doubling(t, b, [0.13, 0.26, 0.52, 1.05, 2.1, 4.2, 8.39])
        stack.grow(h)
        for c, side, off in cars:
            y = ((off + t * 0.9) % 12) - 3.0
            c.location = (0.17, 9 - y - 3, 0.05) if side else (-0.05, y, 0.05)
        for o, x, s in clouds:
            o.location.x = x + s * t
        beacon.scale = ((1.3 if int(t * 2.5) % 2 else 0.6),) * 3
        u = ease(span(t, 0.1, b[-1] + 0.5))
        cz = 1.5 + 4.6 * u
        rig.cam((-2.2 + 2.6 * u, -12.5 - 7.6 * u, cz + 1.9), (0.05, 0, cz - 0.45), lens=52, fstop=1.2, focus=(-0.3, 0, cz))

    return update


# ---------------------------------------------------------------- fold 27: higher than Everest
def peak(rig):
    world((0.9, 0.5, 0.34), (0.03, 0.08, 0.28), mid=(0.33, 0.33, 0.58))
    rng = random.Random(5)
    layers = level_material("strata", [(0.045, 0.1, 0.11), (0.06, 0.15, 0.15), (0.09, 0.19, 0.2), (0.13, 0.22, 0.28), (0.2, 0.27, 0.38), (0.33, 0.4, 0.52), (0.55, 0.62, 0.73), (0.88, 0.9, 0.94)],
                            [0.07, 0.16, 0.27, 0.38, 0.49, 0.58, 0.68])
    paper_mountain("everest", 2.9, 1.8, 8.85, 7.6, 3, layers, 24, 360)
    paper_mountain("near", -7.2, 6.0, 5.4, 6.4, 11, layers, 16, 240)
    paper_mountain("far", 9.5, 14.0, 6.4, 9.0, 23, layers, 16, 220)
    paper_mountain("far2", -3.5, 21.0, 7.2, 10.0, 31, layers, 16, 220)
    for k, (x, h) in enumerate(((-15, 5.0), (3.5, 5.6), (16, 6.0))):
        paper_mountain(f"ridge{k}", x, 25.0, h, 9.5, 40 + k, layers, 12, 150)
    box("ground", (70, 44, 1), (0, 4, -0.56), paper("valley", (0.045, 0.1, 0.11), 2), bevel=0)
    protos = []
    for _ in range(420):
        x, y = rng.uniform(-9, 9), rng.uniform(-9, 1)
        if abs(x + 1.9) < 0.9 and abs(y) < 0.9:
            continue
        if (x - 2.9) ** 2 + (y - 1.8) ** 2 < 36:
            continue
        paper_tree(protos, rng, (x, y, -0.06), rng.uniform(0.35, 0.75))
    clouds = [(paper_cloud(rng, (x, y, z), w, 20), x, s) for x, y, z, w, s in (
        (-5.2, -1.5, 3.9, 2.4, 0.2), (0.6, -3.0, 2.7, 1.9, -0.16), (5.0, -2.6, 5.0, 2.2, -0.2), (-4.4, 4.0, 8.2, 2.6, 0.14), (4.6, 7.0, 10.6, 2.8, -0.12), (-0.2, 10.0, 7.0, 3.2, 0.1), (-6.0, 9.0, 11.5, 2.6, 0.1))]
    # a tiny flag on the summit and a paper plane circling it
    cylinder("pole", 0.03, 1.5, (2.75, 1.7, 9.0), mat("antm", (0.1, 0.1, 0.12), 0.5), sides=6, bevel=0)
    plane = mesh_obj("plane", [(0, 0.55, 0), (-0.34, -0.4, 0.07), (-0.05, -0.4, 0.05), (0, -0.4, -0.15), (0.05, -0.4, 0.05), (0.34, -0.4, 0.07)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], paper("planep", (0.95, 0.93, 0.88), 20, emit=0.1))
    stack = Stack(0.85, 0.85, 0.24, at=(-1.9, -0.6, -0.05), glow=0.05)
    rig.sun((math.radians(60), 0, math.radians(-52)), 3.6, (1.0, 0.72, 0.5))
    rig.sun((math.radians(55), 0, math.radians(65)), 0.9, (0.42, 0.56, 1.0))

    def update(t, dur, words):
        b = _timing("peak", dur, words)
        h = doubling(t, b, [0.84, 1.68, 3.36, 6.71, 13.42])
        stack.grow(h)
        for o, x, s in clouds:
            o.location.x = x + s * t
        a = 2.4 + t * 0.75
        plane.location = (0.6 + 3.3 * math.cos(a), -1.0 + 2.2 * math.sin(a), 9.6 + 0.25 * math.sin(t * 2))
        plane.rotation_euler = (0.05, -0.4, a)
        u = ease(span(t, 0.1, b[-1] + 0.6))
        cz = 3.6 + 6.0 * u
        rig.cam((-3.8 + 3.0 * u, -22 - 9.5 * u, cz + 2.4), (0.25, 0, cz - 0.7), lens=52, fstop=1.0, focus=(-1.5, -0.6, cz))

    return update


# ---------------------------------------------------------------- Earth, Moon, and paper stars on threads
OCEAN = [(0.01, 0.05, 0.17), (0.014, 0.1, 0.27), (0.025, 0.19, 0.38), (0.06, 0.33, 0.46), (0.72, 0.56, 0.3), (0.2, 0.36, 0.1), (0.08, 0.25, 0.09), (0.05, 0.17, 0.09), (0.88, 0.9, 0.92)]
LAND_AT = [0.2, 0.33, 0.44, 0.5, 0.54, 0.62, 0.7, 0.84]


def _earth(loc, radius, relief, steps=18, detail=7, seed=4.0, freq=1.15):
    return paper_planet("earth", radius, loc, level_material("earthm", OCEAN, LAND_AT), freq, steps, relief, detail=detail, seed=seed)


def _moon(loc, radius):
    rng = random.Random(9)
    craters = []
    for _ in range(70):
        v = V((rng.gauss(0, 1), rng.gauss(0, 1) - 0.5, rng.gauss(0, 1))).normalized()
        craters.append((v, rng.uniform(0.07, 0.16) if rng.random() < 0.8 else rng.uniform(0.22, 0.36)))

    def shape(p, h):
        h = 0.62 + 0.45 * (h - 0.5)
        for c, r in craters:
            d = (p - c).length / r
            if d < 1.25:
                h += 0.16 if d > 1.0 else -0.34 * (1 - d * d) - 0.08
        return h

    m = level_material("moonm", [(0.2, 0.17, 0.17), (0.33, 0.29, 0.27), (0.5, 0.45, 0.4), (0.66, 0.6, 0.52), (0.8, 0.74, 0.64), (0.92, 0.87, 0.77)], [0.2, 0.36, 0.5, 0.62, 0.78])
    return paper_planet("moon", radius, loc, m, 1.7, 12, 0.07, detail=7, seed=2.0, shape=shape)


def _orbiters(rng, centre, radius, n):
    """Small paper clouds floating just above the planet, facing the camera side."""
    out = []
    for _ in range(n):
        a, b = rng.uniform(-1.25, 1.25), rng.uniform(-0.2, 1.1)
        d = V((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b) * 0.8, math.sin(b))).normalized()
        c = paper_cloud(rng, V(centre) + d * radius * 1.13, radius * rng.uniform(0.1, 0.19))
        c.rotation_euler = (0, math.asin(max(-1, min(1, d.x))) * 0.8, 0)
        out.append(c)
    return out


def space(rig):
    world((0.012, 0.014, 0.05), (0.004, 0.005, 0.02))
    rng = random.Random(3)
    radius = 16.0
    earth = _earth((0, 5, -radius - 0.4), radius, 0.035, 26, detail=8, seed=7.5, freq=2.3)
    clouds = [(paper_cloud(rng, (x, y, z), w), x, s) for x, y, z, w, s in ((-3.4, -0.5, 0.9, 1.5, 0.1), (3.0, 1.5, 1.4, 1.7, -0.1), (1.4, -4.0, -0.3, 1.1, -0.14), (-2.4, 5.0, 2.0, 1.6, 0.08), (4.4, -2.4, 0.2, 1.3, -0.08))]
    stars = hanging_stars(rng, 34, (-7.5, 7.5), (2, 16), (4.5, 19), (0.1, 0.34), 40)
    bokeh(rng, 60, (-16, 16), (24, 34), (-2, 30), r=0.07, strength=12)
    # satellite with gold wings
    sat = link(bpy.data.objects.new("sat", None))
    foil = mat("foil", (1.0, 0.62, 0.16), 0.28, metal=0.7, emit=0.1)
    parts = [box("sb", (0.34, 0.34, 0.5), (0, 0, 0), foil, bevel=0.03), cylinder("dish", 0.2, 0.05, (0, -0.24, 0.1), paper("dish", (0.9, 0.88, 0.84), 20), rot=(math.pi / 2, 0, 0), bevel=0.01)]
    for s in (-1, 1):
        for k in range(3):
            parts.append(box("pv", (0.3, 0.02, 0.42), (s * (0.38 + 0.33 * k), 0, 0), paper("pv", (0.04, 0.12, 0.36), 24), bevel=0))
    for p in parts:
        p.parent = sat
    stack = Stack(0.62, 0.62, 0.19, at=(-0.35, 0, -0.9), glow=0.16)
    rig.sun((math.radians(56), 0, math.radians(-58)), 3.4, (1.0, 0.86, 0.68))
    rig.light((7, -5, 3), 800, (0.3, 0.5, 1.0), 4, aim=(0, 0, 3))

    def update(t, dur, words):
        b = _timing("space", dur, words)
        h = doubling(t, b, [1.6, 2.9, 5.6, 10.6])
        stack.grow(h)
        earth.rotation_euler = (0.25, 0, 0.4 + 0.012 * t)
        for o, x, s in clouds:
            o.location.x = x + s * t
        sway(stars, t)
        k = t / dur
        sat.location = (2.9 - 1.3 * k, 1.0, 5.4 + 1.0 * k)
        sat.rotation_euler = (0.3, -0.35, 0.5 + 0.35 * t)
        u = ease(span(t, 0.1, b[-1] + 0.6))
        cz = 2.2 + 5.1 * u
        rig.cam((1.6 - 1.8 * u, -15 - 6.5 * u, cz + 2.2), (0, 0, cz - 0.7), lens=48, fstop=1.0, focus=(-0.3, -0.2, cz))

    return update


def _moon_world(rig):
    world((0.014, 0.015, 0.055), (0.004, 0.005, 0.022))
    rng = random.Random(11)
    earth = _earth((-0.6, 2, -5.6), 4.9, 0.055)
    clouds = _orbiters(rng, (-0.6, 2, -5.6), 4.9, 11)
    moon = _moon((1.95, 2.6, 16.4), 2.55)
    cylinder("mthread", 0.012, 30, (1.95, 2.6, 33.5), mat("threadm", (0.35, 0.37, 0.45), 0.6), sides=6, bevel=0)
    stars = hanging_stars(rng, 64, (-9, 9), (4, 18), (1, 30), (0.14, 0.42), 50)
    near = hanging_stars(rng, 5, (-5.5, 5.5), (-14, -9), (2, 18), (0.14, 0.24), 50)
    bokeh(rng, 110, (-22, 22), (26, 40), (-12, 46), r=0.1, strength=10)
    stack = Stack(0.42, 0.42, 0.32, at=(-0.45, 0.4, -1.5), glow=0.3)
    rig.sun((math.radians(60), 0, math.radians(-55)), 3.6, (1.0, 0.86, 0.68))
    rig.light((9, -7, 6), 1500, (0.3, 0.48, 1.0), 5, aim=(0, 2, 6))
    rig.light((-8, 8, 20), 900, (1.0, 0.5, 0.25), 3, aim=(2, 2.6, 16))
    return earth, moon, stack, stars + near, clouds


def moon_hook(rig):
    earth, moon, stack, stars, clouds = _moon_world(rig)

    def update(t, dur, words):
        hit = words.get("moon", dur - 0.5)
        u = span(t, 0.1, hit)
        stack.grow(1.9 + 19.0 * (0.35 * u + 0.65 * u ** 2.2) + 1.2 * soft_out(span(t, hit, hit + 0.3)))
        moon.rotation_euler = (0, 0, 0.05 * t + 0.05 * math.sin(t * 2) * span(t, hit, hit + 0.1))
        sway(stars, t)
        v = ease(t / dur)
        rig.cam((2.6 - 2.9 * v, -35 - 2.5 * v, 5.0 + 2.8 * v), (0.25, 2, 7.9 + 1.7 * v), lens=49, fstop=1.2, focus=(-0.2, 0.6, 7))

    return update


def moon(rig):
    earth, moon_o, stack, stars, clouds = _moon_world(rig)

    def update(t, dur, words):
        hit = words.get("moon", dur - 0.7)
        b = _timing("moon", dur, words)
        h = doubling(t, b, [1.9] + [1.9 + 19.7 * (1.55 ** i - 1) / (1.55 ** 12 - 1) for i in range(1, 13)])
        stack.grow(h)
        moon_o.rotation_euler = (0, 0, 0.5 + 0.06 * t)
        sway(stars, t)
        f = ease(span(t, 0.2, b[-1] + 0.35))
        smooth = 1.9 + 19.7 * (1.55 ** (12 * span(t, b[0], b[-1] + 0.25)) - 1) / (1.55 ** 12 - 1)  # the tower without its jumps
        aim = smooth + 2.3 - 5.8 * ease(span(smooth, 9.0, 21.0))  # keep the red top in the lower middle, then let it pass the Moon
        punch = soft_out(span(t, hit, hit + 0.6))
        rig.cam((2.4 - 3.0 * f, -19 - 6.5 * f + 2.5 * punch, aim - 2.2 * f + 1.2 * (1 - f)), (0.55, 1.5, aim), lens=50, fstop=1.0, focus=(-0.3, 0.3, min(aim, h)))

    return update


# ---------------------------------------------------------------- the real record: a long corridor of toilet paper
def record(rig):
    world((0.05, 0.035, 0.05), (0.012, 0.012, 0.03))
    rng = random.Random(21)
    tiles = [paper("fa", (0.44, 0.36, 0.27), 8), paper("fb", (0.1, 0.17, 0.22), 8)]
    for j in range(-4, 38):
        for i in range(-4, 5):
            box("ft", (1.18, 1.18, 0.04), (i * 1.2, j * 1.2, -0.022 - rng.uniform(0, 0.004)), tiles[(i + j) % 2], bevel=0.008)
    wallm, trim = paper("cw", (0.36, 0.13, 0.1), 4), paper("ct", (0.72, 0.55, 0.32), 6)
    shade, frame = emission("sconce", (1.0, 0.6, 0.26), 16), paper("fr", (0.6, 0.42, 0.16), 10)
    for s in (-1, 1):
        box("cwall", (0.3, 52, 8), (s * 4.6, 20, 4), wallm, bevel=0)
        box("skirt", (0.1, 52, 0.5), (s * 4.42, 20, 0.25), trim, bevel=0.01)
        box("dado", (0.1, 52, 0.12), (s * 4.42, 20, 1.9), trim, bevel=0.01)
        for k in range(13):
            y = 0.5 + k * 3.6
            box("pil", (0.34, 0.5, 8), (s * 4.34, y, 4), trim, bevel=0.02)
            sphere("sc", 0.17, (s * 4.0, y, 3.5), shade, detail=3)
            box("pic", (0.06, 1.3, 1.5), (s * 4.42, y + 1.8, 3.4), frame, bevel=0.02)
            c = rng.choice([(0.1, 0.3, 0.36), (0.75, 0.5, 0.15), (0.16, 0.26, 0.15), (0.7, 0.62, 0.5)])
            box("art", (0.04, 1.05, 1.25), (s * 4.38, y + 1.8, 3.4), paper(f"art{c}", c, 8), bevel=0)
            if k < 8:
                rig.light((s * 3.8, y, 3.4), 36, (1.0, 0.62, 0.32), 0.3, aim=(0, y + 1, 0))
    for k in range(13):
        box("arch", (9, 0.4, 0.5), (0, 0.5 + k * 3.6, 7.0), trim, bevel=0.02)
    box("end", (9.2, 0.3, 8), (0, 45.6, 4), wallm, bevel=0)
    cylinder("porthole", 2.3, 0.2, (0, 45.4, 3.7), emission("night2", (0.05, 0.12, 0.4), 1.6), rot=(math.pi / 2, 0, 0), bevel=0)
    torus("ring", 2.35, 0.2, (0, 45.3, 3.7), trim, rot=(math.pi / 2, 0, 0))
    cylinder("endmoon", 1.15, 0.1, (0.2, 45.2, 3.9), emission("endmoonm", (1.0, 0.9, 0.7), 4.0), rot=(math.pi / 2, 0, 0), bevel=0)
    tissue = paper("tissue", (0.9, 0.88, 0.86), 16, rough=0.95)
    cylinder("roll", 0.78, 1.15, (-0.95, 0.2, 0.78), tissue, rot=(0, math.pi / 2, 0), bevel=0.05)
    for x in (-1.535, -0.365):
        cylinder("core", 0.28, 0.015, (x, 0.2, 0.78), mat("card", (0.3, 0.17, 0.08), 0.8), rot=(0, math.pi / 2, 0), bevel=0)
        cylinder("hole", 0.22, 0.02, (x, 0.2, 0.78), mat("holem", (0.03, 0.015, 0.01), 0.9), rot=(0, math.pi / 2, 0), bevel=0)
    verts, faces, n = [], [], 500
    for i in range(n + 1):
        s = i / n
        y = -0.2 + s * 46.0
        x = -0.95 + (1.5 * math.sin(y * 0.33) + 0.5 * math.sin(y * 0.9)) * min(1.0, y / 6 if y > 0 else 0)
        z = 0.012 + 0.035 * max(0.0, math.sin(y * 2.7)) * min(1, max(0, y) / 3)
        for side in (-0.55, 0.55):
            verts.append((x + side, y, z + (0.006 if side > 0 else 0)))
    for i in range(n):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    o = mesh_obj("strip", verts, faces, tissue)
    for p in o.data.polygons:
        p.use_smooth = True
    for k in range(1, 90):  # perforations
        i = int(k / 90 * n) * 2
        a, b = V(verts[i]), V(verts[i + 1])
        line = box("perf", ((b - a).length, 0.014, 0.004), (a + b) / 2 + V((0, 0, 0.006)), mat("perfm", (0.5, 0.48, 0.46), 0.9), bevel=0)
        line.rotation_euler.z = math.atan2(b.y - a.y, b.x - a.x)
    stack = Stack(0.72, 0.72, 0.035, at=(0.95, -0.9, 0), glow=0.02)
    rig.light((-3.2, -5.5, 5.0), 420, (1.0, 0.8, 0.58), 1.8)
    rig.light((3.6, -4.5, 2.5), 110, (0.42, 0.58, 1.0), 1.5)

    def update(t, dur, words):
        stack.grow(doubling(t, _timing("record", dur, words), [0.03, 0.08, 0.16, 0.3, 0.52, 0.76, 1.0]))
        k = words.get("kilometre", dur * 0.6)
        u = ease(span(t, k - 1.0, k + 1.6))
        v = ease(t / dur)
        rig.cam((0.7 - 0.5 * v, -7.4 - 1.5 * u, 1.9 + 2.7 * u), (0.02, 0.3 + 3.0 * u, 0.85 + 0.2 * u), lens=46, fstop=1.4, focus=(0.2, -0.6, 0.6))

    return update


SHOTS = {f.__name__: f for f in (moon_hook, desk, folding, mug, fridge, tower, peak, space, moon, record)}
