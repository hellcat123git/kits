"""The story's rooms. Each builder dresses a set and returns named character marks as (x, y, facing)."""
import math; import bpy; from lib import *
PI = math.pi
def shell(width, depth, height, floor, wall, back_y, side_x=None):
    plane("floor", (width, depth), (0, 0, 0), mat=floor)
    plane("back", (width, height), (0, back_y, height / 2), (PI / 2, 0, 0), wall)
    if side_x is not None: plane("side", (depth, height), (side_x, 0, height / 2), (PI / 2, 0, PI / 2), wall)
def box(name, size, loc, mat, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat)
    m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = 2; return o
def glow(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m
def window(x, y, z, w, h, sky=(0.55, 0.75, 1.0), strength=2.2):
    frame = material("frame", "#f4efe6", 0.5)
    plane("sky", (w, h), (x, y - 0.012, z), (PI / 2, 0, 0), glow("skym", sky, strength))
    for dx in (-w / 2, 0, w / 2): box("jamb", (0.06, 0.07, h + 0.06), (x + dx, y - 0.04, z), frame)
    for dz in (-h / 2, 0, h / 2): box("rail", (w + 0.06, 0.07, 0.06), (x, y - 0.04, z + dz), frame)
    box("sill", (w + 0.2, 0.18, 0.05), (x, y - 0.09, z - h / 2 - 0.04), frame)
    area((x, y - 0.15, z), (x, y - 2, z - 0.6), 35, (0.85, 0.92, 1.0), w)
def planks(width, depth, colors=("#9a6b43", "#8d603b", "#a5754b"), w=0.17):
    mats = [material(f"plank{i}", c, 0.45) for i, c in enumerate(colors)]
    n = int(width / w)
    for i in range(n): box("plank", (w - 0.006, depth, 0.02), (-width / 2 + i * w, 0, -0.008), mats[(i * 7) % len(mats)], 0.003)
def kitchen(ph):
    wall = material("wall", "#f0d9b0", 0.9); tile = material("tile", "#8fbfb0", 0.25); wood = material("counter", "#b98558", 0.35); unit = material("unit", "#6f9d93", 0.45); metal = material("metal", "#c9c9c9", 0.25)
    shell(7, 7, 3.0, material("sub", "#6b4a32"), wall, 1.7, -2.7); planks(7, 7)
    for i in range(14):
        for j in range(4): box("tile", (0.19, 0.012, 0.14), (0.15 + i * 0.2, 1.694, 0.99 + j * 0.15), tile, 0.004)
    for i in range(5):
        box("unit", (0.55, 0.6, 0.84), (0.45 + i * 0.57, 1.39, 0.44), unit); box("knob", (0.16, 0.025, 0.025), (0.45 + i * 0.57, 1.075, 0.73), metal)
    box("top", (2.92, 0.66, 0.05), (1.59, 1.37, 0.89), wood)
    window(-0.85, 1.69, 1.72, 1.15, 0.95)
    for dx, col in ((-0.72, "#e8b84b"), (0.72, "#e8b84b")): box("curtain", (0.22, 0.05, 1.15), (-0.85 + dx, 1.62, 1.72), material("curtain", col, 0.95), 0.02)
    box("shelf", (1.5, 0.24, 0.035), (1.5, 1.57, 1.78), wood)
    for n, x, h in [("ceramic_vase_01", 0.95, 0.3), ("ceramic_vase_03", 1.35, 0.2), ("potted_plant_02", 1.95, 0.34)]: model(ph, n, (x, 1.55, 1.8), height=h)
    _, t = model(ph, "painted_wooden_table", (0, 0, 0), height=0.74)
    model(ph, "painted_wooden_chair_01", (-0.95, 0.05, 0), PI / 2, height=0.92); model(ph, "painted_wooden_chair_01", (0.95, 0.05, 0), -PI / 2, height=0.92)
    for n, x, y, h in [("carrot_cake", 0.12, -0.05, 0.12), ("food_apple_01", -0.38, 0.12, 0.085), ("alarm_clock_01", 0.55, 0.2, 0.14)]: model(ph, n, (x, y, 0.74), height=h)
    model(ph, "brass_pan_01", (1.9, 1.3, 0.92), height=0.1); model(ph, "wooden_cutting_board", (0.9, 1.35, 0.92), 0.4)
    model(ph, "painted_wooden_cabinet", (-2.25, 1.25, 0), height=1.15)
    world(f"{ph}/artist_workshop.hdr", 0.45, 1.2)
    area((-2.3, -1.4, 2.6), (0, 0.2, 0.9), 45, (1.0, 0.84, 0.65), 1.6); area((1.8, -1.8, 2.0), (0, 0.5, 1.1), 18, (0.8, 0.87, 1.0), 2.0)
    area((0, 1.0, 2.8), (0, 0.6, 0), 14, (1.0, 0.9, 0.75), 0.8)
    return {"counter": (0.45, 0.72, PI - 0.25), "seat_l": (-0.92, 0.05, PI + PI / 2), "seat_r": (0.92, 0.05, PI - PI / 2), "door": (-2.0, -0.2, PI + PI / 2)}

# ---- the other rooms -------------------------------------------------------------------------
def light3(key=(1.0, 0.84, 0.65), power=45, fill=(0.8, 0.87, 1.0)):
    area((-2.3, -1.6, 2.6), (0, 0.2, 0.9), power, key, 1.6); area((1.9, -1.9, 2.0), (0, 0.4, 1.1), power * 0.4, fill, 2.0)
    area((0.2, 1.0, 2.7), (0, 0.3, 0.6), power * 0.35, (1.0, 0.9, 0.75), 0.8)
def room(ph, wall_hex, floor_colors, back=1.6, side=-2.6, hdri=0.35):
    wall = material("wall", wall_hex, 0.92); shell(7, 7, 3.0, material("sub", "#5a3d28"), wall, back, side); planks(7, 7, floor_colors)
    box("skirt", (7, 0.03, 0.12), (0, back - 0.02, 0.06), material("trim", "#f2ebdd", 0.5))
    world(f"{ph}/artist_workshop.hdr", hdri, 1.2)
def door(x, y, colour="#7d4f32", open_=False):
    trim = material("dtrim", "#f2ebdd", 0.5); d = material("door", colour, 0.45); brass = material("brass", "#d9b25a", 0.25)
    for dx in (-0.55, 0.55): box("jamb", (0.09, 0.08, 2.2), (x + dx, y, 1.1), trim)
    box("lintel", (1.19, 0.08, 0.09), (x, y, 2.22), trim); box("leaf", (1.0, 0.05, 2.15), (x, y, 1.08), d)
    for z in (0.55, 1.5): box("panel", (0.7, 0.02, 0.7), (x, y - 0.035, z), d, 0.025)
    box("handle", (0.11, 0.06, 0.035), (x + 0.37, y - 0.06, 1.02), brass)
def picture(x, y, z, w, h, col):
    box("pframe", (w + 0.07, 0.03, h + 0.07), (x, y, z), material("pf", "#3c2a1e", 0.4)); box("art", (w, 0.02, h), (x, y - 0.02, z), material("art", col, 0.8), 0.001)
def bed(x, y, cover="#3f6fa8"):
    wood = material("bwood", "#8a5a36", 0.45); sheet = material("sheet", "#f3efe6", 0.9); duvet = material("duvet", cover, 0.95)
    box("frame", (1.9, 1.0, 0.3), (x, y, 0.2), wood, 0.03); box("head", (0.09, 1.06, 0.95), (x + 0.98, y, 0.48), wood, 0.03)
    box("mattress", (1.82, 0.94, 0.16), (x, y, 0.4), sheet, 0.06); box("duvet", (1.2, 0.98, 0.1), (x - 0.3, y, 0.49), duvet, 0.05)
    box("pillow", (0.38, 0.62, 0.13), (x + 0.68, y, 0.53), sheet, 0.06)
def desk(x, y):
    w = material("dk", "#a8754b", 0.4); box("dtop", (1.15, 0.55, 0.05), (x, y, 0.75), w)
    for dx in (-0.52, 0.52):
        for dy in (-0.22, 0.22): box("dleg", (0.05, 0.05, 0.73), (x + dx, y + dy, 0.37), w)
    box("lampb", (0.14, 0.14, 0.02), (x + 0.36, y + 0.05, 0.79), material("lm", "#d9472e", 0.3)); box("lampp", (0.02, 0.02, 0.3), (x + 0.36, y + 0.05, 0.94), material("lm2", "#444444", 0.3))
    box("shade", (0.17, 0.17, 0.11), (x + 0.3, y + 0.03, 1.11), glow("lamp", (1.0, 0.75, 0.4), 4), 0.04)
    area((x + 0.3, y - 0.05, 1.05), (x, y - 0.2, 0.6), 8, (1.0, 0.72, 0.42), 0.2)
def books(x, y, z, n=9):
    cols = ["#b8433a", "#2f6b8f", "#d9a62e", "#4d7d4a", "#7a4f8f", "#e0d6c3"]; off = 0
    for i in range(n):
        w = 0.035 + (i * 13 % 5) * 0.008; h = 0.17 + (i * 7 % 4) * 0.02
        box("book", (w, 0.15, h), (x + off + w / 2, y, z + h / 2), material(f"bk{i % 6}", cols[i % 6], 0.6), 0.004); off += w + 0.004
def bedroom(ph):
    room(ph, "#5f7fa6", ("#7d5637", "#714c30", "#86603f"), 1.4, -2.4, 0.3)
    bed(0.75, 0.85); desk(-1.7, 1.05); model(ph, "painted_wooden_chair_01", (-0.75, 0.2, 0), 0.09, height=0.92); window(-0.15, 1.39, 1.75, 0.85, 0.8, sky=(0.25, 0.4, 0.75), strength=1.6)
    box("shelf", (1.1, 0.22, 0.035), (1.45, 1.27, 1.65), material("sh", "#a8754b")); books(1.0, 1.27, 1.67)
    picture(-1.55, 1.57, 1.95, 0.5, 0.68, "#d4543a"); picture(-0.95, 1.57, 1.75, 0.34, 0.44, "#e8b84b")
    box("rug", (1.9, 1.3, 0.012), (-0.5, -0.15, 0.006), material("rug", "#c2553f", 1.0))
    model(ph, "potted_plant_02", (-2.1, 0.2, 0), height=0.8); light3((1.0, 0.8, 0.6), 30)
def hall(ph):
    room(ph, "#c9b08f", ("#8a6244", "#7c5539", "#946b4a"), 0.85, None, 0.35)
    door(-0.95, 0.83); picture(0.6, 0.83, 1.65, 0.42, 0.55, "#6f9d93"); picture(1.2, 0.83, 1.5, 0.3, 0.3, "#d9a62e"); picture(-2.2, 0.83, 1.6, 0.5, 0.38, "#b8624a")
    model(ph, "painted_wooden_cabinet", (1.9, 0.55, 0), height=0.85); model(ph, "ceramic_vase_01", (1.9, 0.5, 0.85), height=0.3)
    box("runner", (5, 0.85, 0.012), (0, -0.1, 0.006), material("runner", "#8f3b34", 1.0)); light3((1.0, 0.8, 0.55), 32)
def clinic(ph):
    wall = material("wall", "#dbe9e6", 0.9); shell(7, 7, 3.0, material("lino", "#b9c4c2", 0.3), wall, 1.7, -2.8)
    world(f"{ph}/artist_workshop.hdr", 0.45, 1.2)
    white = material("cw", "#f4f6f6", 0.3); teal = material("ct", "#4f9a96", 0.5); metal = material("cm", "#b9bfc4", 0.2)
    box("band", (7, 0.02, 0.14), (0, 1.69, 0.95), teal)
    window(-1.5, 1.69, 1.75, 0.9, 0.85); box("couch", (1.4, 0.65, 0.13), (1.6, 1.25, 0.66), teal, 0.05)
    for dx in (-0.62, 0.62): box("cleg", (0.07, 0.55, 0.6), (1.6 + dx, 1.25, 0.3), metal)
    box("cab", (0.75, 0.4, 0.75), (-2.3, 1.35, 0.95 + 0.7), white); box("counter", (1.2, 0.55, 0.9), (-0.45, 1.4, 0.45), white); box("ctop", (1.26, 0.6, 0.05), (-0.45, 1.38, 0.92), teal)
    model(ph, "potted_plant_02", (2.45, 0.9, 0), height=1.05)
    for x, col in ((0.35, "#f0d9b0"), (0.95, "#c9dcf0")): picture(x, 1.67, 1.8, 0.42, 0.55, col)
    box("cross_v", (0.08, 0.03, 0.26), (2.0, 1.67, 2.0), material("red", "#d0453c")); box("cross_h", (0.26, 0.03, 0.08), (2.0, 1.66, 2.0), material("red2", "#d0453c"))
    light3((1.0, 0.95, 0.88), 40, (0.85, 0.93, 1.0))
def gable(x, y, w, h, wall_hex, roof_hex):
    box("house", (w, 1.2, h), (x, y, h / 2), material("hw" + wall_hex, wall_hex, 0.85), 0.02)
    mesh = bpy.data.meshes.new("roof"); a_, d = w / 2 + 0.18, 0.75
    v = [(-a_, -d, 0), (a_, -d, 0), (0, -d, w * 0.34), (-a_, d, 0), (a_, d, 0), (0, d, w * 0.34)]
    mesh.from_pydata(v, [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]); o = bpy.data.objects.new("roof", mesh)
    bpy.context.scene.collection.objects.link(o); o.location = (x, y, h); mesh.materials.append(material("r" + roof_hex, roof_hex, 0.7))
    for dx in (-w * 0.26, w * 0.26):
        for z in [zz for zz in (h * 0.3, h * 0.72)]:
            box("wf", (0.42, 0.04, 0.46), (x + dx, y - 0.61, z), material("wf", "#f4efe6"), 0.008); box("wg", (0.34, 0.03, 0.38), (x + dx, y - 0.63, z), material("glass", "#5d87ad", 0.08), 0.002)
def tree(x, y, s=1.0):
    box("trunk", (0.14 * s, 0.14 * s, 1.1 * s), (x, y, 0.55 * s), material("trunk", "#6b4a2f", 0.9), 0.04)
    for i, (dx, dz, r) in enumerate([(0, 1.45, 0.55), (-0.33, 1.2, 0.36), (0.35, 1.25, 0.38), (0.08, 1.85, 0.34)]):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r * s, location=(x + dx * s, y, dz * s)); o = bpy.context.object
        bpy.ops.object.shade_flat(); o.data.materials.append(material(f"leaf{i % 2}", ("#4f8f45", "#639f4c")[i % 2], 0.85))
def sun(energy=3.0, col=(1.0, 0.93, 0.8), rx=50, rz=-30):
    d = bpy.data.lights.new("sun", "SUN"); d.energy = energy; d.color = col; d.angle = 0.05; o = bpy.data.objects.new("sun", d)
    bpy.context.scene.collection.objects.link(o); o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); return o
def sky(colour, strength):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*colour, 1); bg.inputs["Strength"].default_value = strength
def street(ph):
    plane("ground", (40, 40), (0, 0, -0.01), mat=material("grass", "#6f9a50", 0.95))
    box("pave", (14, 1.8, 0.06), (0, 0, -0.03), material("pave", "#bdb6ab", 0.9)); box("road", (14, 2.2, 0.04), (0, 2.1, -0.03), material("road", "#4a4d52", 0.8))
    for i in range(-6, 7): box("dash", (0.5, 0.07, 0.01), (i * 1.1, 2.1, -0.005), material("dash", "#e9e4d6"))
    for x, w, h, wc, rc in [(-4.4, 2.2, 2.0, "#e8c07a", "#9c4a3c"), (-1.5, 2.0, 2.4, "#d98c78", "#54606e"), (1.3, 2.4, 1.9, "#9fc0b4", "#8a4f3d"), (4.3, 2.1, 2.3, "#cfd3e6", "#6a4a5c")]: gable(x, 5.6, w, h, wc, rc)
    for x, y, s in [(-3.0, 4.0, 1.0), (2.9, 3.9, 1.15), (6.0, 4.2, 0.9), (-6.0, 4.3, 1.1)]: tree(x, y, s)
    yellow = material("busy", "#eeb224", 0.35); dark = material("glass2", "#33495e", 0.1); black = material("tyre", "#1d1d20", 0.7)
    box("bus", (3.2, 1.0, 1.45), (1.5, 2.35, 1.1), yellow, 0.14)
    for i in range(5): box("bw", (0.46, 0.03, 0.52), (0.35 + i * 0.56, 1.83, 1.42), dark, 0.03)
    box("stripe", (3.22, 0.02, 0.1), (1.5, 1.835, 0.92), black)
    for x in (0.45, 2.55):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.33, depth=1.1, location=(x, 2.35, 0.36), rotation=(PI / 2, 0, 0)); bpy.context.object.data.materials.append(black)
    sky((0.45, 0.66, 0.95), 0.9); sun(3.2); area((-2, -2.5, 2.2), (0, 0, 1), 30, (1.0, 0.9, 0.8), 2)
def porch(ph):
    plane("ground", (40, 40), (0, 0, -0.14), mat=material("grass", "#678f4a", 0.95))
    planks(5.6, 2.4, ("#a9825c", "#9d7752", "#b38b64"))
    siding = [material("s0", "#c8d5c8", 0.8), material("s1", "#bfccbf", 0.8)]
    for i in range(17): box("siding", (5.6, 0.1, 0.17), (0, 1.22, 0.085 + i * 0.172), siding[i % 2], 0.012)
    door(0.95, 1.14, "#b4463a"); window(-1.25, 1.14, 1.55, 0.85, 0.8, sky=(1.0, 0.72, 0.4), strength=1.3)
    white = material("rail", "#f2ebdd", 0.5)
    for x in (-2.7, 2.7):
        box("post", (0.14, 0.14, 2.9), (x, -0.9, 1.45), white); box("toprail", (0.1, 2.1, 0.07), (x, 0.15, 0.9), white)
        for i in range(8): box("bal", (0.045, 0.045, 0.85), (x, -0.75 + i * 0.25, 0.45), white)
    box("roof", (5.8, 2.6, 0.12), (0, 0.1, 3.0), material("proof", "#8b5a46", 0.8))
    model(ph, "potted_plant_02", (-2.3, 0.85, 0), height=0.75); model(ph, "potted_plant_02", (2.2, 0.85, 0), height=0.6)
    for x, y, s in [(-5.0, 2.5, 1.2), (5.2, 1.8, 1.0)]: tree(x, y, s)
    sky((0.95, 0.66, 0.5), 0.75); sun(2.6, (1.0, 0.72, 0.45), 64, -38); area((-2, -2.3, 2.2), (0, 0, 1), 28, (1.0, 0.86, 0.7), 2)
def dorm(ph):
    room(ph, "#b9a5c9", ("#6e5342", "#634a3b", "#775a48"), 1.35, -2.2, 0.3)
    bed(1.25, 0.8, "#c2553f"); desk(-1.35, 1.0); window(0.0, 1.34, 1.8, 0.8, 0.75, sky=(0.12, 0.16, 0.38), strength=2.0)
    for i, (x, z, col) in enumerate([(-1.55, 1.75, "#e8b84b"), (-1.05, 1.95, "#4f9a96"), (-0.85, 1.55, "#f3efe6"), (1.2, 1.7, "#3f6fa8"), (1.75, 1.95, "#d4543a")]): picture(x, 1.33, z, 0.3 + (i % 2) * 0.1, 0.36, col)
    for i in range(14): box("fairy", (0.035, 0.035, 0.035), (-1.9 + i * 0.29, 1.32, 2.38 - 0.08 * abs(math.sin(i * 0.9))), glow(f"f{i}", (1.0, 0.7, 0.35), 9), 0.015)
    books(-1.8, 1.05, 0.78, 6); light3((1.0, 0.76, 0.55), 30)
def fridge(ph):
    room(ph, "#f0d9b0", ("#9a6b43", "#8d603b", "#a5754b"), 0.9, None, 0.45)
    steel = material("steel", "#e8ebee", 0.22); box("body", (1.25, 0.65, 1.95), (0, 0.45, 0.975), steel, 0.07); box("gap", (1.26, 0.012, 0.015), (0, 0.12, 0.82), material("gap", "#8b9096"))
    for z in (1.12, 0.62): box("fh", (0.06, 0.07, 0.34), (-0.5, 0.09, z), material("fhm", "#9aa0a6", 0.2))
    box("paper", (0.4, 0.006, 0.5), (0.03, 0.115, 1.3), material("paper", "#fbf8ef", 0.9), 0.001)
    ink = material("ink", "#2b2620", 0.9); crimson = material("crimson", "#8d2f2f", 0.8)
    for text, z, size, mat in [("WESTBROOK", 1.49, 0.047, crimson), ("UNIVERSITY", 1.442, 0.028, crimson), ("Dear Leo,", 1.385, 0.026, ink), ("You're in!", 1.318, 0.058, ink),
                               ("Term begins Monday.", 1.25, 0.024, ink), ("Move in: SUNDAY", 1.2, 0.03, ink), ("900 miles from home", 1.15, 0.019, ink)]:
        cur = bpy.data.curves.new("t", "FONT"); cur.body = text; cur.size = size; cur.align_x = "CENTER"; cur.materials.append(mat)
        o = bpy.data.objects.new("t", cur); bpy.context.scene.collection.objects.link(o); o.location = (0.03, 0.108, z); o.rotation_euler = (PI / 2, 0, 0)
    for x, z, col in [(0.03, 1.565, "#d9472e"), (-0.3, 1.62, "#3f6fa8"), (0.34, 0.98, "#eeb224")]: box("magnet", (0.055, 0.025, 0.055), (x, 0.1, z), material("mg" + col, col, 0.3), 0.012)
    picture(0.36, 0.11, 1.55, 0.16, 0.13, "#6f9d93"); model(ph, "potted_plant_02", (1.25, 0.4, 0), height=0.9); light3((1.0, 0.84, 0.65), 22)
def void(ph):
    plane("floor", (30, 30), (0, 0, 0), mat=material("vf", "#1c1a2b", 0.35)); plane("back", (30, 12), (0, 4.5, 6), (PI / 2, 0, 0), material("vb", "#262140", 1.0))
    sky((0.05, 0.05, 0.1), 1.0)
    area((-1.4, -1.5, 2.8), (0, 0, 1.2), 55, (1.0, 0.86, 0.7), 1.0); area((1.6, 1.0, 2.2), (0, 0, 1.2), 45, (0.45, 0.6, 1.0), 0.8); area((0, 3.2, 2.5), (0, 4.5, 1.0), 40, (0.6, 0.35, 0.8), 1.5)

SETS = {f.__name__: f for f in (kitchen, bedroom, hall, clinic, street, porch, dorm, fridge, void)}
