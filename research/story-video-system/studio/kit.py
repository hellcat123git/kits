"""Small Blender building kit shared by every video's scenes (geometry, materials, lights, camera, easing)."""
import math
import random

import bmesh
import bpy
from mathutils import Vector as V


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def span(t, a, b):
    return clamp((t - a) / max(b - a, 1e-6))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def soft_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mat(name, color, rough=0.5, emit=0.0, metal=0.0, stripes=0.0):
    """Principled material; stripes>0 draws thin darker layer lines along world Z, `stripes` per unit."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if stripes:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = stripes
        nt.links.new(sep.outputs["Z"], mul.inputs[0])
        frac = nt.nodes.new("ShaderNodeMath")
        frac.operation = "FRACT"
        nt.links.new(mul.outputs[0], frac.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.78
        nt.links.new(frac.outputs[0], gt.inputs[0])
        nt.links.new(gt.outputs[0], mix.inputs["Factor"])
        mix.inputs["A"].default_value = (*color, 1)
        mix.inputs["B"].default_value = (color[0] * 0.45, color[1] * 0.42, color[2] * 0.4, 1)
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
        if emit:
            nt.links.new(mix.outputs["Result"], b.inputs["Emission Color"])
    return m


def emission(name, color, strength):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


def mesh_obj(name, verts, faces, material=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if material:
        me.materials.append(material)
    return link(bpy.data.objects.new(name, me))


def _bevel(o, width, segments=2):
    if width > 0:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width, md.segments, md.limit_method = width, segments, "ANGLE"


_CUBE = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]
_CUBE_F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def box(name, size, loc, material, bevel=0.01):
    """A box whose mesh has the real X/Y size and unit Z (so scale.z can grow it)."""
    unit_z = name == "stack"
    sz = (size[0], size[1], 1.0 if unit_z else size[2])
    o = mesh_obj(name, [(x * sz[0], y * sz[1], z * sz[2]) for x, y, z in _CUBE], _CUBE_F, material)
    o.location = loc
    if unit_z:
        o.scale.z = size[2]
    else:
        _bevel(o, bevel)
    return o


def paper_block(name, w, d, th, paper, top, layers=1, origin_x=0.0):
    """A stack of `layers` sheets, z 0..th, with thin gaps between groups so the layers read, and a red top face.
    origin_x shifts the geometry so the object can rotate about a hinge on its edge."""
    groups = min(layers, 16)
    verts, faces, mats = [], [], []
    step = th / groups
    for g in range(groups):
        inset = 0.004 * (g % 2)
        z0, z1 = g * step, g * step + step * (0.82 if groups > 1 else 1.0)
        base = len(verts)
        for x in (-w / 2 + inset, w / 2 - inset):
            for y in (-d / 2 + inset, d / 2 - inset):
                for z in (z0, z1):
                    verts.append((x - origin_x, y, z))
        for i, f in enumerate(_CUBE_F):
            faces.append(tuple(base + k for k in f))
            mats.append(1 if (g == groups - 1 and i == 5) else 0)
    o = mesh_obj(name, verts, faces, paper)
    o.data.materials.append(top)
    for p, m in zip(o.data.polygons, mats):
        p.material_index = m
    return o


def grid_mesh(name, nx, ny, w, d, material, thickness=0.0):
    verts = [((i / nx - 0.5) * w, (j / ny - 0.5) * d, 0.0) for j in range(ny + 1) for i in range(nx + 1)]
    faces = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = mesh_obj(name, verts, faces, material)
    for p in o.data.polygons:
        p.use_smooth = True
    if thickness:
        md = o.modifiers.new("solid", "SOLIDIFY")
        md.thickness = thickness
        md.offset = 1.0
    return o


def _bm(name, build, material, smooth=True):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    build(bm)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(material)
    return link(bpy.data.objects.new(name, me))


def sphere(name, radius, loc, material, detail=4):
    o = _bm(name, lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=radius), material)
    o.location = loc
    return o


def cylinder(name, radius, height, loc, material, rot=(0, 0, 0), sides=64, bevel=0.02):
    o = _bm(name, lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=radius, radius2=radius, depth=height), material, smooth=sides > 12)
    o.location, o.rotation_euler = loc, rot
    _bevel(o, bevel, 3)
    if sides > 12:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def capsule(name, a, b, radius, material):
    a, b = V(a), V(b)
    o = cylinder(name, radius, (b - a).length, (a + b) / 2, material, bevel=0)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def torus(name, major, minor, loc, material, rot=(0, 0, 0)):
    n, m = 64, 12
    verts = [((major + minor * math.cos(2 * math.pi * j / m)) * math.cos(2 * math.pi * i / n),
              (major + minor * math.cos(2 * math.pi * j / m)) * math.sin(2 * math.pi * i / n),
              minor * math.sin(2 * math.pi * j / m)) for i in range(n) for j in range(m)]
    faces = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]
    o = mesh_obj(name, verts, faces, material)
    for p in o.data.polygons:
        p.use_smooth = True
    o.location, o.rotation_euler = loc, rot
    return o


def stars(count, near, far, seed=1):
    rng = random.Random(seed)
    meshes = []
    for k, strength in enumerate((1.5, 4.0, 10.0)):
        s = sphere(f"starproto{k}", 1.0, (0, 0, 0), emission(f"star{k}", (0.85, 0.9, 1.0), strength), detail=1)
        meshes.append(s.data)
        bpy.data.objects.remove(s)
    for _ in range(count):
        v = V((rng.uniform(-1, 1), rng.uniform(0.15, 1), rng.uniform(-0.75, 1))).normalized() * rng.uniform(near, far)
        o = link(bpy.data.objects.new("star", rng.choices(meshes, weights=(70, 24, 6))[0]))
        o.location = v
        o.scale = (v.length * rng.uniform(0.0006, 0.0012),) * 3


def world(low, high, mid=None):
    """Vertical gradient sky: `low` at the horizon to `high` overhead."""
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Generated"], sep.inputs[0])
    r = n.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*low, 1)
    e[1].position, e[1].color = 0.45, (*high, 1)
    if mid:
        x = e.new(0.16)
        x.color = (*mid, 1)
    l.new(sep.outputs["Z"], r.inputs["Fac"])
    l.new(r.outputs["Color"], n["Background"].inputs["Color"])


class Rig:
    """Camera and lights of one shot."""

    def __init__(self):
        cam = bpy.data.cameras.new("cam")
        cam.sensor_fit, cam.sensor_height = "VERTICAL", 36
        cam.dof.use_dof = True
        cam.clip_end = 2000
        self.camera = link(bpy.data.objects.new("cam", cam))
        bpy.context.scene.camera = self.camera

    def cam(self, pos, target, lens=50, fstop=2.8, focus=None):
        pos, target = V(pos), V(target)
        self.camera.location = pos
        self.camera.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
        d = self.camera.data
        d.lens, d.dof.aperture_fstop = lens, fstop
        d.dof.focus_distance = (V(focus if focus else target) - pos).length

    def light(self, loc, power, color, size, aim=(0, 0, 0.5)):
        d = bpy.data.lights.new("area", "AREA")
        d.energy, d.color, d.size = power, color, size
        o = link(bpy.data.objects.new("area", d))
        o.location = loc
        o.rotation_euler = (V(aim) - V(loc)).to_track_quat("-Z", "Y").to_euler()
        return o

    def sun(self, rot, strength, color):
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.color, d.angle = strength, color, math.radians(3)
        o = link(bpy.data.objects.new("sun", d))
        o.rotation_euler = rot
        return o
