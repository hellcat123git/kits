"""Original blocky characters: bevelled boxes on jointed pivots, sculpted-strand hair, a drawn face on the front.

A character faces -Y. All sizes are metres; a standing adult is about 1.75 tall.
"""
import math
import random

import bpy
from mathutils import Vector as V


def mat(name, color, rough=0.5, emit=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    rgb = tuple((int(color[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
    b.inputs["Base Color"].default_value = rgb
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = rgb
        b.inputs["Emission Strength"].default_value = emit
    return m


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def pivot(name, parent, loc):
    e = link(bpy.data.objects.new(name, None))
    e.parent, e.location = parent, loc
    return e


def box(parent, loc, size, material, bevel=0.03, taper=1.0, name="b"):
    """A rounded box. taper scales the bottom face, for torsos and skirts."""
    x, y, z = (s / 2 for s in size)
    v = [(sx * x * (taper if sz < 0 else 1), sy * y * (taper if sz < 0 else 1), sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    o.parent, o.location = parent, loc
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.harden_normals = bevel, 4, True
    return o


def strand(parent, points, radii, material):
    """One clump of hair: a tapered tube through the points."""
    c = bpy.data.curves.new("s", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u, c.use_fill_caps = "3D", 1.0, 2, 8, True
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(points) - 1)
    for p, co, r in zip(s.bezier_points, points, radii):
        p.co, p.radius, p.handle_left_type, p.handle_right_type = co, r, "AUTO", "AUTO"
    c.materials.append(material)
    o = link(bpy.data.objects.new("s", c))
    o.parent = parent
    return o


def hair(head, style, material, shine, seed):
    """Strands flow from the crown over the skull; the fringe stops above the eyes."""
    rng = random.Random(seed)
    j = lambda a: rng.uniform(-a, a)
    box(head, (0, 0.03, 0.135), (0.50, 0.44, 0.22), material, 0.10)  # skull cap under the strands
    box(head, (0, 0.17, 0.0), (0.49, 0.14, 0.40), material, 0.06)
    crown = V((0.02, 0.06, 0.27))
    # fringe
    for i in range(11):
        x = -0.24 + i * 0.048
        sweep = 0.07 if style == "spiky" else 0.03
        low = 0.115 + j(0.02) + (0.02 if abs(x) < 0.1 else -0.02)
        strand(head, [crown + V((x * 0.3, 0, 0)), V((x * 0.8, -0.22 + j(0.015), 0.245 + j(0.015))), V((x + sweep * 0.5, -0.268, 0.19)),
                      V((x + sweep, -0.258, low))], [0.035, 0.045, 0.032, 0.002], material if i % 4 else shine)
    # sides and back
    n = 22
    for i in range(n):
        a = math.radians(-20 + 220 * i / (n - 1))  # from one temple, round the back, to the other
        x, y = math.cos(a) * 0.255, math.sin(a) * 0.235 + 0.02
        if style == "long":
            tip = V((x * 1.08 + j(0.02), y * 1.05 + 0.03, -0.42 + j(0.05)))
            pts = [crown, V((x, y, 0.17)), V((x * 1.06, y * 1.04, -0.08)), tip]
            rad = [0.035, 0.058, 0.052, 0.004]
        else:
            tip = V((x * 1.22 + j(0.05), y * 1.22 + j(0.04), (0.0 if y > 0 else 0.08) + j(0.05)))
            pts = [crown, V((x * 0.92, y * 0.92, 0.24 + j(0.02))), V((x * 1.1, y * 1.1, 0.13)), tip]
            rad = [0.035, 0.055, 0.038, 0.002]
        strand(head, pts, rad, shine if i % 5 == 2 else material)
    # a few wild ones on top
    for i in range(9 if style == "spiky" else 3):
        a = rng.uniform(0, 6.28)
        end = V((math.cos(a) * 0.24, math.sin(a) * 0.2 + 0.03, 0.29 + rng.uniform(0.02, 0.09)))
        strand(head, [crown, (crown + end) / 2 + V((0, 0, 0.06)), end], [0.04, 0.032, 0.002], material)


def build(who, spec, face_png):
    """spec: skin, top, trim, legs, shoes, hair, shine (hex), style, skirt (bool), height (scale)."""
    m = lambda key, **k: mat(f"{who}_{key}", spec[key], **k)
    skin, top, trim, legs, shoes = m("skin", rough=0.45), m("top", rough=0.75), m("trim", rough=0.6), m("legs", rough=0.8), m("shoes", rough=0.35)
    root = link(bpy.data.objects.new(who, None))
    rig = {"root": root}
    hips = rig["hips"] = pivot("hips", root, (0, 0, 0.72))
    for s, x in (("L", -0.115), ("R", 0.115)):
        leg = rig["leg" + s] = pivot("leg" + s, hips, (x, 0, 0))
        knee = rig["knee" + s] = pivot("knee" + s, leg, (0, 0, -0.34))
        box(leg, (0, 0, -0.17), (0.2, 0.22, 0.37), legs, 0.04)
        box(knee, (0, 0, -0.16), (0.195, 0.215, 0.35), legs, 0.04)
        box(knee, (0, -0.035, -0.345), (0.21, 0.31, 0.11), shoes, 0.045)
    chest = rig["chest"] = pivot("chest", hips, (0, 0, 0.02))
    box(chest, (0, 0, 0.30), (0.54, 0.30, 0.58), top, 0.07, taper=0.86)
    box(chest, (0, 0, 0.04), (0.485, 0.285, 0.08), trim, 0.02)
    box(chest, (0, -0.152, 0.32), (0.028, 0.012, 0.46), trim, 0.005)  # front placket
    box(chest, (0, -0.01, 0.585), (0.30, 0.27, 0.07), trim, 0.03)  # collar
    for k in (-1, 1):
        box(chest, (k * 0.13, -0.155, 0.17), (0.15, 0.02, 0.12), trim, 0.01)  # pockets
    if spec.get("skirt"):
        box(hips, (0, 0, -0.22), (0.62, 0.44, 0.52), legs, 0.05, taper=1.0).scale = (1, 1, 1)
    for s, k in (("L", -1), ("R", 1)):
        arm = rig["arm" + s] = pivot("arm" + s, chest, (k * 0.355, 0, 0.50))
        elbow = rig["elbow" + s] = pivot("elbow" + s, arm, (0, 0, -0.29))
        box(arm, (0, 0, -0.13), (0.17, 0.19, 0.34), top, 0.055)
        box(elbow, (0, 0, -0.11), (0.165, 0.185, 0.26), top, 0.045)
        box(elbow, (0, 0, -0.245), (0.18, 0.20, 0.05), trim, 0.015)  # cuff
        hand = rig["hand" + s] = pivot("hand" + s, elbow, (0, 0, -0.33))
        box(hand, (0, 0, 0), (0.15, 0.17, 0.13), skin, 0.05)
        box(hand, (-k * 0.075, -0.055, -0.005), (0.055, 0.07, 0.085), skin, 0.025)  # thumb
    box(chest, (0, 0, 0.635), (0.17, 0.16, 0.09), skin, 0.04)  # neck
    neck = rig["neck"] = pivot("neck", chest, (0, 0, 0.64))
    head = rig["head"] = pivot("head", neck, (0, 0, 0.25))
    box(head, (0, 0, 0), (0.48, 0.44, 0.46), skin, 0.085, name="skull")
    for k in (-1, 1):
        box(head, (k * 0.25, 0.01, -0.02), (0.05, 0.09, 0.12), skin, 0.022)  # ears
    hair(head, spec["style"], m("hair", rough=0.28), m("shine", rough=0.22), sum(map(ord, who)))
    # the face: a flat picture just proud of the front of the head, lit like the skin
    me = bpy.data.meshes.new("face")
    h = 0.215
    me.from_pydata([(-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    fm = bpy.data.materials.new(f"{who}_face")
    fm.use_nodes = True
    nt = fm.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(face_png)
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Emission Strength"].default_value = 0.22  # eyes stay readable in shadow
    b.inputs["Roughness"].default_value = 0.6
    me.materials.append(fm)
    face = link(bpy.data.objects.new("face", me))
    face.parent, face.location = head, (0, -0.2225, -0.005)
    rig["tex"] = tex
    root.scale = (spec.get("height", 1.0),) * 3
    return rig


def set_face(rig, path):
    if rig["tex"].image.filepath != path:
        rig["tex"].image = bpy.data.images.load(path, check_existing=True)


def pose(rig, **angles):
    """angles in degrees: name=(x, y, z). +x on an arm swings it forward (towards -Y)."""
    for name, o in rig.items():
        if name in ("root", "tex"):
            continue
        a = angles.get(name, (0, 0, 0))
        x = -a[0] if name[:-1] in ("arm", "elbow", "leg", "knee", "hand") else a[0]
        o.rotation_euler = tuple(math.radians(q) for q in (x, a[1], a[2]))
