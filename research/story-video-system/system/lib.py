"""Shared Blender helpers: append a Poly Haven model and place it by its footprint, simple room surfaces, lights, camera."""
import bpy, math, mathutils
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name, color, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[((int(color[i:i+2], 16) / 255) ** 2.2) for i in (1, 3, 5)], 1); b.inputs["Roughness"].default_value = rough
    return m
def plane(name, size, loc, rot=(0, 0, 0), mat=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    if mat: o.data.materials.append(mat)
    return o
def model(root, name, loc, rz=0.0, height=None):
    path = f"{root}/{name}/{name}.blend"
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = src.objects
    objs = [o for o in dst.objects if o and o.type in ("MESH", "EMPTY", "CURVE")]
    named = [o for o in objs if o.name.lower().startswith(name.lower()[:8])]  # some files carry leftover meshes
    if named: objs = named
    for o in objs: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    meshes = [o for o in objs if o.type == "MESH"]
    pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
    lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    holder = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(holder)
    pivot = mathutils.Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in objs:
        if o.parent not in objs: o.parent = holder; o.matrix_parent_inverse = mathutils.Matrix.Translation(-pivot)
    s = height / (hi.z - lo.z) if height else 1.0
    holder.location = loc; holder.rotation_euler = (0, 0, rz); holder.scale = (s, s, s)
    return holder, (hi - lo) * s
def world(hdri, strength=0.6, rz=0.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdri); mp = n.new("ShaderNodeMapping"); tc = n.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value[2] = rz; l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], env.inputs["Vector"])
    l.new(env.outputs["Color"], n["Background"].inputs["Color"]); n["Background"].inputs["Strength"].default_value = strength
def area(loc, target, power, color=(1, 1, 1), size=1.5):
    d = bpy.data.lights.new("a", "AREA"); d.energy = power; d.color = color; d.size = size; o = bpy.data.objects.new("a", d); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (mathutils.Vector(target) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def camera(loc, target, lens=50, fstop=1.8):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    o.location = loc; d = mathutils.Vector(target) - mathutils.Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.dof.use_dof = True; c.dof.focus_distance = d.length; c.dof.aperture_fstop = fstop; return o
def render(out, w=960, h=540, samples=48):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.filepath = out; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    bpy.ops.render.render(write_still=True)
