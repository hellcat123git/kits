"""Papercraft pieces: textured paper, cut-out shapes, layered terrain, lit buildings, desk clutter."""
import math
import random

import bpy
from mathutils import Vector as V
from mathutils import noise

from kit import box, cylinder, emission, link, mat, mesh_obj, sphere, torus


def _nodes(m):
    return m.node_tree.nodes, m.node_tree.links


def _fibre(m, scale, strength=0.12):
    """Fine fibre bump and faint mottling, so a surface reads as card instead of plastic."""
    n, l = _nodes(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    no = n.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = scale, 6, 0.75
    l.new(tc.outputs["Object"], no.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = strength, 0.6 / scale
    l.new(no.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return no


def paper(name, color, scale=28.0, rough=0.82, emit=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = mat(name, color, rough, emit=emit)
    n, l = _nodes(m)
    no = _fibre(m, scale)
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(no.outputs["Fac"], mix.inputs["Factor"])
    mix.inputs["A"].default_value = (*(c * 0.8 for c in color), 1)
    mix.inputs["B"].default_value = (*(min(1, c * 1.15) for c in color), 1)
    l.new(mix.outputs["Result"], n["Principled BSDF"].inputs["Base Color"])
    return m


def wood(name="wood", dark=(0.035, 0.014, 0.006), light=(0.16, 0.07, 0.028), plank=2.2):
    """Table planks: rings stretched along X, a seam between planks, glossier on the hard grain."""
    m = mat(name, light, 0.4)
    n, l = _nodes(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])

    def math_node(op, a, c=None):
        x = n.new("ShaderNodeMath")
        x.operation = op
        l.new(a, x.inputs[0])
        if c is not None:
            x.inputs[1].default_value = c
        return x.outputs[0]

    row = math_node("DIVIDE", sep.outputs["Y"], plank)
    idx = math_node("FLOOR", row)
    seam = math_node("LESS_THAN", math_node("FRACT", row), 0.012)
    comb = n.new("ShaderNodeCombineXYZ")
    l.new(math_node("MULTIPLY", sep.outputs["X"], 0.22), comb.inputs[0])
    l.new(math_node("MULTIPLY", sep.outputs["Y"], 2.1), comb.inputs[1])
    l.new(math_node("MULTIPLY", idx, 7.3), comb.inputs[2])
    no = n.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 1.7, 10, 1.1
    l.new(comb.outputs[0], no.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.36, (*dark, 1), 0.66, (*light, 1)
    l.new(no.outputs["Fac"], r.inputs["Fac"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(seam, mix.inputs["Factor"])
    l.new(r.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (0.006, 0.003, 0.002, 1)
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.28, 0.5
    l.new(no.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.15, 0.03
    l.new(no.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def cutout(name, outline, thickness, material, rim=None):
    """A flat shape cut from card, standing in the XZ plane, `thickness` deep along Y. outline: [(x, z)] star-shaped about 0,0."""
    n = len(outline)
    verts = [(x, -thickness / 2, z) for x, z in outline] + [(x, thickness / 2, z) for x, z in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = mesh_obj(name, verts, faces, material)
    o.data.materials.append(rim or material)
    for p in o.data.polygons[2:]:
        p.material_index = 1
    return o


def cloud_outline(rng, width=1.0):
    """Union of circles on a flat base, traced by angle from the centre."""
    blobs = [(-0.52, 0.02, 0.24), (-0.2, 0.16, 0.34), (0.2, 0.2, 0.3), (0.52, 0.03, 0.22), (0.0, 0.0, 0.3)]
    blobs = [(x + rng.uniform(-.06, .06), z + rng.uniform(-.03, .05), r * rng.uniform(0.9, 1.15)) for x, z, r in blobs]
    out = []
    for i in range(120):
        a = 2 * math.pi * i / 120
        dx, dz, best = math.cos(a), math.sin(a), 0.05
        for x, z, r in blobs:
            b = dx * x + dz * z
            disc = b * b - (x * x + z * z - r * r)
            if disc >= 0:
                best = max(best, b + math.sqrt(disc))
        x, z = dx * best, dz * best
        out.append((x * width, max(-0.14, z) * width))
    return out


def paper_cloud(rng, loc, width, thread=None):
    """Three stacked card layers, each a little smaller and brighter, optionally hanging on a thread."""
    root = link(bpy.data.objects.new("cloud", None))
    root.location = loc
    tones = [(0.55, 0.66, 0.82), (0.74, 0.82, 0.92), (0.93, 0.95, 0.98)]
    for k, tone in enumerate(tones):
        s = width * (1 - 0.2 * k)
        o = cutout("cl", cloud_outline(rng, s), 0.03 * width, paper(f"cloud{k}", tone, 20, emit=0.05), paper("rim", (0.97, 0.97, 0.97)))
        o.location = (0.05 * k * width, -0.1 * width * k, -0.02 * k * width)
        o.parent = root
    if thread:
        t = cylinder("thread", 0.006 * width, thread, (0, 0, thread / 2), mat("threadm", (0.5, 0.5, 0.55), 0.6), sides=6, bevel=0)
        t.parent = root
    return root


def star_outline(r, inner=0.45, points=5):
    return [((r if i % 2 == 0 else r * inner) * math.sin(math.pi * i / points), (r if i % 2 == 0 else r * inner) * math.cos(math.pi * i / points)) for i in range(points * 2)]


def folded_star(name, r, material):
    """A five-point star with raised centre, like folded foil card."""
    ring = [(x, 0.0, z) for x, z in star_outline(r)]
    verts = ring + [(0, -r * 0.28, 0), (0, r * 0.28, 0)]
    n = len(ring)
    faces = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]
    return mesh_obj(name, verts, faces, material)


def hanging_stars(rng, count, xs, ys, zs, size=(0.12, 0.34), top=40.0):
    """Gold and white paper stars on threads; returns objects that can sway."""
    gold = mat("foil", (1.0, 0.62, 0.16), 0.28, metal=0.7, emit=0.35)
    pale = paper("palestar", (0.9, 0.9, 0.95), emit=0.25)
    thread = mat("threadm", (0.35, 0.37, 0.45), 0.6)
    protos = [folded_star("sp", 1.0, gold).data, folded_star("sp", 1.0, pale).data]
    for o in [o for o in bpy.context.scene.objects if o.name.startswith("sp")]:
        bpy.data.objects.remove(o)
    out = []
    for _ in range(count):
        p = V((rng.uniform(*xs), rng.uniform(*ys), rng.uniform(*zs)))
        s = rng.uniform(*size)
        o = link(bpy.data.objects.new("hstar", rng.choice(protos)))
        o.location, o.scale = p, (s, s, s)
        o.rotation_euler = (0, rng.uniform(-.3, .3), rng.uniform(-.7, .7))
        cylinder("thread", 0.008, top - p.z, (p.x, p.y, (p.z + s + top) / 2), thread, sides=5, bevel=0)
        out.append((o, rng.uniform(0, 6), o.rotation_euler.z))
    return out


def sway(stars, t):
    for o, ph, home in stars:
        o.rotation_euler.z = home + 0.35 * math.sin(t * 1.1 + ph)


def bokeh(rng, count, xs, ys, zs, r=0.05, strength=18.0):
    """Out-of-focus string lights for the far background."""
    tones = [emission(f"bk{k}", c, strength) for k, c in enumerate([(1.0, 0.55, 0.2), (1.0, 0.72, 0.42), (1.0, 0.35, 0.18), (0.45, 0.65, 1.0)])]
    for _ in range(count):
        sphere("bk", r * rng.uniform(0.6, 1.3), (rng.uniform(*xs), rng.uniform(*ys), rng.uniform(*zs)), rng.choices(tones, (5, 5, 2, 2))[0], detail=2)


# ------------------------------------------------------------------ layered terrain
def level_material(name, colors, thresholds, edge=0.0):
    """Colours chosen per pixel from the vertex attribute `level` (0..1), with hard steps like separate sheets."""
    m = mat(name, colors[0], 0.85)
    n, l = _nodes(m)
    at = n.new("ShaderNodeAttribute")
    at.attribute_name = "level"
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    e = r.color_ramp.elements
    while len(e) < len(colors):
        e.new(0.5)
    for el, c, p in zip(e, colors, [0.0] + list(thresholds)):
        el.position, el.color = p, (*c, 1)
    l.new(at.outputs["Fac"], r.inputs["Fac"])
    l.new(r.outputs["Color"], n["Principled BSDF"].inputs["Base Color"])
    _fibre(m, 30.0, 0.1)
    return m


def _terrace(h, steps):
    """Quantise 0..1 into flat sheets joined by short steep risers."""
    x = h * steps
    f = x - math.floor(x)
    k = max(0.0, min(1.0, (f - 0.82) / 0.18))
    return (math.floor(x) + k * k * (3 - 2 * k)) / steps


def paper_mountain(name, cx, cy, height, radius, seed, material, steps=22, res=300):
    verts, lv, raw = [], [], []
    for j in range(res + 1):
        for i in range(res + 1):
            x, y = (i / res - 0.5) * 2 * radius, (j / res - 0.5) * 2 * radius
            a = math.hypot(x, y) / radius
            base = max(0.0, 1.0 - a) ** 1.3
            ridge = 1.0 - abs(noise.noise(V((x * 0.42, y * 0.42 + seed, 1.7))))
            n = noise.fractal(V((x * 0.3 + seed, y * 0.3, 0.0)), 1.0, 2.1, 4)
            raw.append((x, y, max(0.0, base * (0.78 + 0.36 * ridge * ridge) + n * 0.09 * base)))
    top = max(r[2] for r in raw)
    for x, y, h in raw:
        h = _terrace(min(0.9999, h / top), steps)
        verts.append((cx + x, cy + y, h * height - (0.05 if h < 1e-4 else 0)))
        lv.append(h)
    faces = [(j * (res + 1) + i, j * (res + 1) + i + 1, (j + 1) * (res + 1) + i + 1, (j + 1) * (res + 1) + i) for j in range(res) for i in range(res)]
    o = mesh_obj(name, verts, faces, material)
    o.data.attributes.new("level", "FLOAT", "POINT").data.foreach_set("value", lv)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(35))
    return o


def paper_planet(name, radius, loc, material, freq, steps, relief, detail=7, seed=0.0, shape=None):
    """A ball built from layered sheets: noise is cut into terraces and stored as `level` for the colours."""
    o = sphere(name, radius, loc, material, detail=detail)
    lv = []
    for v in o.data.vertices:
        p = v.co.normalized()
        h = 0.5 + 0.62 * noise.fractal(p * freq + V((seed, seed * 0.7, 0)), 0.9, 2.1, 5)
        if shape:
            h = shape(p, h)
        h = _terrace(max(0.0, min(0.9999, h)), steps)
        v.co = p * radius * (1 + relief * h)
        lv.append(h)
    o.data.attributes.new("level", "FLOAT", "POINT").data.foreach_set("value", lv)
    return o


# ------------------------------------------------------------------ city
def facade(name, color, cell=(0.13, 0.17), lit=0.5, warm=(1.0, 0.6, 0.22), strength=3.2):
    """Card wall with a grid of cut windows, some of them lit from inside. Works on any box, no extra geometry."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = paper(name, color, 16)
    n, l = _nodes(m)
    b = n["Principled BSDF"]
    base = b.inputs["Base Color"].links[0].from_socket
    geo = n.new("ShaderNodeNewGeometry")
    ps, ns = n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeSeparateXYZ")
    l.new(geo.outputs["Position"], ps.inputs[0])
    l.new(geo.outputs["True Normal"], ns.inputs[0])

    def M(op, a, c=None, d=None):
        x = n.new("ShaderNodeMath")
        x.operation = op
        for k, s in enumerate((a, c, d)):
            if s is None:
                continue
            if isinstance(s, (int, float)):
                x.inputs[k].default_value = s
            else:
                l.new(s, x.inputs[k])
        return x.outputs[0]

    side = M("GREATER_THAN", M("ABSOLUTE", ns.outputs["X"]), 0.5)
    wall = M("LESS_THAN", M("ABSOLUTE", ns.outputs["Z"]), 0.5)
    u = M("ADD", M("MULTIPLY", ps.outputs["Y"], side), M("MULTIPLY", ps.outputs["X"], M("SUBTRACT", 1.0, side)))
    cu, cv = M("DIVIDE", u, cell[0]), M("DIVIDE", ps.outputs["Z"], cell[1])
    fu, fv = M("FRACT", cu), M("FRACT", cv)
    inside = M("MULTIPLY", M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", fu, 0.5)), 0.27), M("LESS_THAN", M("ABSOLUTE", M("SUBTRACT", fv, 0.5)), 0.3))
    window = M("MULTIPLY", inside, wall)
    comb = n.new("ShaderNodeCombineXYZ")
    l.new(M("FLOOR", cu), comb.inputs[0])
    l.new(M("FLOOR", cv), comb.inputs[1])
    l.new(side, comb.inputs[2])
    wn = n.new("ShaderNodeTexWhiteNoise")
    l.new(comb.outputs[0], wn.inputs["Vector"])
    on = M("MULTIPLY", window, M("LESS_THAN", wn.outputs["Value"], lit))
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(window, mix.inputs["Factor"])
    l.new(base, mix.inputs["A"])
    mix.inputs["B"].default_value = (*(c * 0.18 for c in color), 1)
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (*warm, 1)
    glow = M("MULTIPLY", on, M("MULTIPLY_ADD", wn.outputs["Value"], strength, strength * 0.35))
    l.new(glow, b.inputs["Emission Strength"])
    return m


def gable(name, w, d, h, loc, material):
    x, y = w / 2 * 1.08, d / 2 * 1.08
    o = mesh_obj(name, [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (0, -y, h), (0, y, h)], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)], material)
    o.location = loc
    return o


def paper_tree(protos, rng, loc, s):
    """Three stacked card cones."""
    if not protos:
        for k, c in enumerate([(0.05, 0.22, 0.15), (0.1, 0.32, 0.17), (0.03, 0.16, 0.17)]):
            verts, faces = [], []
            for z0, r, h in ((0.25, 0.42, 0.55), (0.55, 0.34, 0.5), (0.85, 0.24, 0.5)):
                b, n = len(verts), 10
                verts += [(r * (1 if i % 2 else 0.78) * math.cos(2 * math.pi * i / n), r * (1 if i % 2 else 0.78) * math.sin(2 * math.pi * i / n), z0) for i in range(n)] + [(0, 0, z0 + h)]
                faces += [(b + i, b + (i + 1) % n, b + n) for i in range(n)]
            o = mesh_obj("treeproto", verts, faces, paper(f"leaf{k}", c, 20))
            protos.append(o.data)
            bpy.data.objects.remove(o)
    o = link(bpy.data.objects.new("tree", rng.choice(protos)))
    o.location, o.scale, o.rotation_euler.z = loc, (s, s, s * rng.uniform(0.9, 1.3)), rng.uniform(0, 3)
    return o


# ------------------------------------------------------------------ desk clutter
def book(loc, size, color, rot=0.0):
    """Cover boards, a page block, and a foil line on the spine."""
    w, d, h = size
    root = link(bpy.data.objects.new("book", None))
    root.location, root.rotation_euler.z = loc, rot
    c = paper(f"cover{color}", color, 24, rough=0.6)
    parts = [box("bt", (w, d, h * 0.1), (0, 0, h * 0.95), c, bevel=0.008), box("bb", (w, d, h * 0.1), (0, 0, h * 0.05), c, bevel=0.008),
             box("sp", (w, h * 0.1, h), (0, -d / 2 + h * 0.05, h / 2), c, bevel=0.008),
             box("pg", (w * 0.96, d * 0.95, h * 0.82), (0, 0, h / 2), mat("pages", (0.82, 0.76, 0.62), 0.9, stripes=90), bevel=0),
             box("ft", (w * 0.5, 0.004, h * 0.12), (0, -d / 2 - 0.002, h * 0.5), mat("foil2", (0.9, 0.6, 0.2), 0.3, metal=0.9), bevel=0)]
    for p in parts:
        p.parent = root
    return root


def pencil(loc, color, length=1.75, rot=(math.pi / 2, 0, 0.6)):
    root = link(bpy.data.objects.new("pencil", None))
    root.location, root.rotation_euler = loc, rot
    r = 0.036
    bits = [cylinder("pb", r, length, (0, 0, 0), mat(f"pc{color}", color, 0.3), sides=6, bevel=0),
            cylinder("pe", r, 0.12, (0, 0, -length / 2 - 0.1), mat("eraser", (0.8, 0.28, 0.28), 0.8)),
            cylinder("pf", r * 1.04, 0.09, (0, 0, -length / 2 - 0.02), mat("ferrule", (0.75, 0.7, 0.55), 0.25, metal=1.0), bevel=0)]
    tip = mesh_obj("pt", [(r * math.cos(k * math.pi / 3), r * math.sin(k * math.pi / 3), length / 2) for k in range(6)] + [(0, 0, length / 2 + 0.16)],
                   [(k, (k + 1) % 6, 6) for k in range(6)], mat("cedar", (0.62, 0.38, 0.2), 0.7))
    lead = sphere("pl", 0.011, (0, 0, length / 2 + 0.15), mat("lead", (0.02, 0.02, 0.025), 0.4), detail=2)
    for b in bits + [tip, lead]:
        b.parent = root
    return root


def crumple(loc, r, seed, color=(0.9, 0.87, 0.8)):
    """A screwed-up ball of paper."""
    o = sphere("crumple", r, loc, paper(f"crumple{color}", color, 12), detail=4)
    for v in o.data.vertices:
        p = v.co.normalized()
        c = noise.voronoi(p * 1.5 + V((seed, 0, 0)))[0]
        v.co = p * r * (0.66 + 0.5 * c[0] + 0.12 * noise.noise(p * 2.2 + V((seed, 1, 2))))
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def cutting_mat(w, d, loc=(0, 0, 0), rot=0.0):
    """Self-healing mat with printed grid lines."""
    m = mat("mat", (0.012, 0.085, 0.075), 0.62)
    n, l = _nodes(m)
    tc = n.new("ShaderNodeTexCoord")
    br = n.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = br.inputs["Row Height"].default_value = 0.5
    br.inputs["Mortar Size"].default_value, br.inputs["Mortar Smooth"].default_value = 0.008, 0.0
    br.inputs["Color1"].default_value = br.inputs["Color2"].default_value = (0.012, 0.085, 0.075, 1)
    br.inputs["Mortar"].default_value = (0.25, 0.45, 0.36, 1)
    l.new(tc.outputs["Object"], br.inputs["Vector"])
    l.new(br.outputs["Color"], n["Principled BSDF"].inputs["Base Color"])
    o = box("cmat", (w, d, 0.03), loc, m, bevel=0.01)
    o.rotation_euler.z = rot
    return o


def scissors(loc, rot):
    root = link(bpy.data.objects.new("scissors", None))
    root.location, root.rotation_euler.z = loc, rot
    steel, grip = mat("blade", (0.8, 0.82, 0.86), 0.18, metal=1.0), mat("grip", (0.75, 0.12, 0.05), 0.3)
    for s in (-1, 1):
        b = mesh_obj("bl", [(0.05 * s, -0.1, 0), (-0.05 * s, -0.1, 0), (-0.02 * s, 1.1, 0), (0.05 * s, -0.1, 0.025), (-0.05 * s, -0.1, 0.025), (-0.02 * s, 1.1, 0.02)],
                     [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], steel)
        b.rotation_euler.z, b.location.z = 0.2 * s, 0.02 + 0.014 * s
        g = torus("gr", 0.17, 0.045, (0.2 * s, -0.42, 0.045), grip)
        g.scale = (0.85, 1.25, 1)
        for o in (b, g):
            o.parent = root
    p = cylinder("pv", 0.04, 0.05, (0, 0, 0.04), steel)
    p.parent = root
    return root


# ------------------------------------------------------------------ the hero: a tower of paper
def layered_paper(name, color, line, emit=0.0):
    """Edge-on sheets: every layer gets its own tint and slight shade, with a dark gap line, so the tower looks stacked by hand."""
    m = mat(name, color, 0.75)
    n, l = _nodes(m)
    b = n["Principled BSDF"]
    geo = n.new("ShaderNodeNewGeometry")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(geo.outputs["Position"], sep.inputs[0])

    def M(op, a, c=None):
        x = n.new("ShaderNodeMath")
        x.operation = op
        l.new(a, x.inputs[0])
        if c is not None:
            if isinstance(c, (int, float)):
                x.inputs[1].default_value = c
            else:
                l.new(c, x.inputs[1])
        return x.outputs[0]

    wob = n.new("ShaderNodeTexNoise")
    wob.inputs["Scale"].default_value = 0.35 / line * 0.25
    l.new(geo.outputs["Position"], wob.inputs["Vector"])
    z = M("ADD", M("DIVIDE", sep.outputs["Z"], line), M("MULTIPLY", wob.outputs["Fac"], 0.5))
    sheet, frac = M("FLOOR", z), M("FRACT", z)
    wn = n.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "1D"
    l.new(sheet, wn.inputs["W"])
    ramp = n.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (color[0] * 0.74, color[1] * 0.66, color[2] * 0.55, 1)
    e[1].position, e[1].color = 1.0, (min(1, color[0] * 1.06), min(1, color[1] * 1.04), color[2], 1)
    x = e.new(0.9)
    x.color = (color[0], color[1] * 0.95, color[2] * 0.84, 1)
    x = e.new(0.93)
    x.color = (0.82, 0.2, 0.1, 1)
    x = e.new(0.97)
    x.color = (color[0], color[1], color[2], 1)
    l.new(wn.outputs["Value"], ramp.inputs["Fac"])
    gap = M("GREATER_THAN", frac, 0.86)
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(gap, mix.inputs["Factor"])
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (color[0] * 0.3, color[1] * 0.2, color[2] * 0.13, 1)
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.7, line * 0.35
    l.new(M("SUBTRACT", M("MULTIPLY", wn.outputs["Value"], 0.7), gap), bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    if emit:
        l.new(mix.outputs["Result"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m
