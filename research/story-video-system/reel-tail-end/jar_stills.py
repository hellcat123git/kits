#!/usr/bin/env python3
"""Style frames for the "marble jar" version: one marble = 10 days; 639 marbles, 45 still to come.
  jar_stills.py <out dir> [--size 720x1280] [--samples 40]
"""
import argparse
import math
import os
import random

import bpy
from mathutils import Vector as V

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--room", help="HDRI file: lit room, wood table, haze, dust"); ap.add_argument("--only"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--samples", type=int, default=40)
args = ap.parse_args()
R, TOTAL, LEFT = 0.105, 639, 45


def mat(name, color, rough=0.3, emit=0.0, glass=False, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    if glass:
        b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.12
    return m


def obj(name, mesh, material=None):
    o = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(o)
    if material:
        o.data.materials.append(material)
    return o


def ball_mesh():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=32, ring_count=16)
    o = bpy.context.object; bpy.ops.object.shade_smooth(); me = o.data; bpy.data.objects.remove(o)
    return me


def jar():
    """A lathed glass jar with a rolled rim."""
    profile = [(0.0, 0.0), (0.92, 0.0), (1.04, 0.08), (1.07, 0.3), (1.07, 2.35), (1.0, 2.58), (0.84, 2.72), (0.84, 2.92), (0.9, 2.95), (0.9, 3.03), (0.8, 3.04),
               (0.79, 2.74), (0.95, 2.52), (1.02, 2.34), (1.02, 0.3), (0.99, 0.12), (0.9, 0.06), (0.0, 0.06)]
    n = 96
    verts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in profile for i in range(n)]
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(profile) - 1) for i in range(n)]
    me = bpy.data.meshes.new("jar"); me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    return obj("jar", me, mat("glass", (0.86, 0.94, 1.0), 0.02, glass=True))


def packed(count, rng):
    """Positions that fill the jar from the bottom up, slightly jittered so they look poured."""
    out, layer = [], 0
    step = R * 2.02
    while len(out) < count:
        z = 0.06 + R + layer * step * 0.86
        row = []
        off = (layer % 2) * R
        for j in range(-9, 10):
            for i in range(-9, 10):
                x = i * step + (j % 2) * R + off * 0.6; y = j * step * 0.866 + off * 0.5
                if math.hypot(x, y) <= 1.01 - R:
                    row.append(V((x + rng.uniform(-.008, .008), y + rng.uniform(-.008, .008), z + rng.uniform(-.012, .012))))
        rng.shuffle(row)
        out += row[: count - len(out)]
        layer += 1
    return out


def spilled(count, rng):
    """Used days: dull marbles lying on the floor around the jar."""
    out = []
    while len(out) < count:
        a, r = rng.uniform(0, 2 * math.pi), 1.25 + abs(rng.gauss(0, 1.15))
        p = V((r * math.cos(a), r * math.sin(a), R))
        if p.y < -3.2 or any((p - q).length < 2 * R for q in out):
            continue
        out.append(p)
    return out


def light(loc, power, color, size, aim=(0, 0, 1.2)):
    d = bpy.data.lights.new("a", "AREA"); d.energy, d.color, d.size = power, color, size
    o = obj("a", d); o.location = loc; o.rotation_euler = (V(aim) - V(loc)).to_track_quat("-Z", "Y").to_euler()


def wood():
    """Procedural planks: stretched noise for grain, with roughness and bump that follow it (PBR)."""
    m = mat("wood", (0.2, 0.09, 0.03), 0.35)
    nt = m.node_tree; n, l = nt.nodes, nt.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 5.0, 1.0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.6; no.inputs["Detail"].default_value = 9; no.inputs["Distortion"].default_value = 0.6
    l.new(mp.outputs["Vector"], no.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.35, (0.045, 0.018, 0.006, 1); e[1].position, e[1].color = 0.68, (0.27, 0.13, 0.045, 1)
    l.new(no.outputs["Fac"], ramp.inputs["Fac"]); l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = n.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.18, 0.5
    l.new(no.outputs["Fac"], rr.inputs["Value"]); l.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.04
    l.new(no.outputs["Fac"], bump.inputs["Height"]); l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def room(sc, w, rng):
    """Image-based lighting, a wooden table, an evening sun through hazy air, and dust in the beam."""
    n, l = w.node_tree.nodes, w.node_tree.links
    env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(args.room)
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = 2.2
    l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], env.inputs["Vector"])
    bg = n["Background"]; l.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.09
    bpy.data.objects["floor"].data.materials[0] = wood()
    d = bpy.data.lights.new("sun", "AREA"); d.energy, d.color, d.size = 650, (1.0, 0.62, 0.3), 0.55
    o = obj("sun", d); o.location = (-4.2, 2.4, 5.2); o.rotation_euler = (V((0, 0, 1.0)) - V(o.location)).to_track_quat("-Z", "Y").to_euler()
    haze = bpy.data.materials.new("haze"); haze.use_nodes = True; nt = haze.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"]); vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0.007; vol.inputs["Anisotropy"].default_value = 0.55
    nt.links.new(vol.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.0, 3.5)); box = bpy.context.object; box.scale = (14, 14, 7.2); box.data.materials.append(haze)
    mote = mat("mote", (1.0, 0.72, 0.4), 0.5, emit=1.4)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.008, subdivisions=1); dot = bpy.context.object; me = dot.data; bpy.data.objects.remove(dot); me.materials.append(mote)
    for _ in range(260):
        p = obj("dust", me); p.location = (rng.uniform(-3, 2.5), rng.uniform(-2.5, 2.5), rng.uniform(0.3, 5.5)); p.scale = (rng.uniform(0.25, 0.8),) * 3


def scene(state):
    """state: full | draining | end"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rng = random.Random(4)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.006, 0.014, 1)
    floor = bpy.data.meshes.new("f"); floor.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
    obj("floor", floor, mat("floor", (0.008, 0.011, 0.022), 0.16))
    jar()
    gold = mat("gold", (1.0, 0.46, 0.04), 0.12, emit=0.55)
    warm = [mat(f"warm{i}", c, 0.1, emit=0.28) for i, c in enumerate([(1.0, 0.5, 0.05), (1.0, 0.25, 0.04), (1.0, 0.68, 0.12), (0.9, 0.12, 0.08)])]
    grey = mat("grey", (0.07, 0.09, 0.14), 0.22, metal=0.3)
    me = ball_mesh()

    def ball(p, m):
        o = bpy.data.objects.new("m", me); sc.collection.objects.link(o); o.location = p
        o.data = me.copy(); o.data.materials.clear(); o.data.materials.append(m)

    inside = {"full": TOTAL, "draining": 320, "end": LEFT}[state]
    for p in packed(inside, rng):
        ball(p, gold if state == "end" else rng.choice(warm))
    if state != "full":
        for p in spilled(TOTAL - inside, rng):
            ball(p, grey)
    if state == "draining":  # a stream pouring over the lip
        for k in range(46):
            u = k / 46
            p = V((0.78 + 1.55 * u + rng.uniform(-.08, .08), -0.25 * u + rng.uniform(-.1, .1), 3.02 - 2.9 * u * u + rng.uniform(-.06, .06)))
            ball(p, grey if u > 0.45 else rng.choice(warm))
    light((-3.0, -2.5, 4.5), 150, (1.0, 0.86, 0.7), 1.2)
    light((3.6, -0.6, 2.6), 190, (0.35, 0.55, 1.0), 0.5)
    light((-2.6, 2.6, 2.4), 170, (1.0, 0.45, 0.25), 0.4)
    light((0.4, 3.0, 4.2), 120, (0.5, 0.65, 1.0), 2.0)
    if state == "end":
        d = bpy.data.lights.new("p", "POINT"); d.energy, d.color = 35, (1.0, 0.55, 0.1); o = obj("p", d); o.location = (0, 0, 0.9)
    if args.room:
        room(sc, w, rng)
    cam = bpy.data.cameras.new("c"); co = obj("c", cam); sc.camera = co
    cam.sensor_fit, cam.sensor_height = "VERTICAL", 36
    pos, target, lens, focus, stop = {"full": ((0.0, -8.4, 3.7), (0, 0, 1.72), 52, 7.6, 1.6),
                                      "draining": ((-1.6, -8.6, 4.6), (0.55, 0, 1.45), 48, 8.4, 1.4),
                                      "end": ((0.5, -5.6, 2.5), (0, 0, 1.05), 55, 4.9, 0.9)}[state]
    co.location = pos; cam.lens = lens
    co.rotation_euler = (V(target) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, focus, stop
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.transmission_bounces = args.samples, True, 10, 10
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in args.size.split("x"))
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.render.filepath = os.path.join(args.out, f"{state}.png")
    bpy.ops.render.render(write_still=True)
    print("DONE", state, flush=True)


for s in ((args.only,) if args.only else ("full", "draining", "end")):
    scene(s)
