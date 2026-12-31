"""Drawn (cel-shaded) look: flat two-tone shading, ink outlines on characters, one colour mood per shot. Works in Cycles."""
import bpy, mathutils
V = mathutils.Vector
# mood -> (set lit, set shadow, character lit, character shadow, sky). Sets take the colour; faces stay readable.
MOODS = {
    "warm": ((1.05, 0.86, 0.62), (0.55, 0.34, 0.34), (1.04, 0.98, 0.90), (0.72, 0.52, 0.56), (1.0, 0.70, 0.36)),
    "cold": ((0.30, 0.46, 0.78), (0.10, 0.14, 0.34), (0.82, 0.90, 1.08), (0.42, 0.46, 0.76), (0.08, 0.14, 0.34)),
    "dread": ((0.56, 0.07, 0.10), (0.16, 0.01, 0.07), (1.05, 0.78, 0.72), (0.58, 0.26, 0.34), (0.20, 0.01, 0.04)),
    "gold": ((1.10, 0.74, 0.36), (0.55, 0.24, 0.18), (1.12, 0.96, 0.76), (0.72, 0.42, 0.36), (1.0, 0.55, 0.18)),
    "night": ((0.16, 0.22, 0.52), (0.04, 0.05, 0.18), (0.62, 0.70, 1.0), (0.24, 0.26, 0.52), (0.02, 0.03, 0.12))}
def shade_group(name="cel"):
    g = bpy.data.node_groups.get(name)
    if g: return g
    g = bpy.data.node_groups.new(name, "ShaderNodeTree"); n, l = g.nodes, g.links
    g.interface.new_socket("Color", in_out="INPUT", socket_type="NodeSocketColor"); g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput"); geo = n.new("ShaderNodeNewGeometry")
    dot = n.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = V((-0.55, -0.65, 0.5)).normalized(); l.new(geo.outputs["Normal"], dot.inputs[0])
    step = n.new("ShaderNodeMapRange"); step.inputs["From Min"].default_value = 0.08; step.inputs["From Max"].default_value = 0.13; l.new(dot.outputs["Value"], step.inputs["Value"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.name = "tone"; l.new(step.outputs[0], mix.inputs[0])
    mul = n.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; l.new(gi.outputs[0], mul.inputs[0]); l.new(mix.outputs[2], mul.inputs[1]); l.new(mul.outputs[0], go.inputs[0])
    return g
def mood(name):
    lit, dark, clit, cdark, sky = MOODS[name]
    for group, hi, lo in (("cel", lit, dark), ("celc", clit, cdark), ("celf", clit, clit)):
        t = shade_group(group).nodes["tone"]; t.inputs[6].default_value = (*lo, 1); t.inputs[7].default_value = (*hi, 1)
    w = bpy.context.scene.world
    if w:
        bg = w.node_tree.nodes["Background"]
        for k in list(bg.inputs["Color"].links): w.node_tree.links.remove(k)
        bg.inputs["Color"].default_value = (*sky, 1); bg.inputs["Strength"].default_value = 1.0
def toonify(character_materials=()):
    """Replace every surface shader with flat colour passed through the two-tone group. Lamps and glowing panels are left alone."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("cel") or m.name in ("lamp", "skym", "ink", "tear", "gl"): continue
        nt = m.node_tree; em = next((n for n in nt.nodes if n.type == "EMISSION"), None); bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        src = em or bsdf
        if not src: continue
        inp = src.inputs["Color" if em else "Base Color"]; g = nt.nodes.new("ShaderNodeGroup")
        # faces are flat, as in drawn animation: a hard shadow edge across a face reads as dirt
        g.node_tree = shade_group("celf" if any(x in m.name for x in ("Face", "Eye", "Brow")) else "celc" if m.name in character_materials else "cel")
        if inp.links: nt.links.new(inp.links[0].from_socket, g.inputs[0])
        else: g.inputs[0].default_value = inp.default_value[:]
        if em:
            nt.links.new(g.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
        else:
            e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(g.outputs[0], e.inputs["Color"])
            for k in list(bsdf.outputs[0].links): nt.links.new(e.outputs[0], k.to_socket)
        m["cel"] = 1
def outline(objs, width=0.0035):
    ink = bpy.data.materials.get("ink")
    if not ink:
        ink = bpy.data.materials.new("ink"); ink.use_nodes = True; nt = ink.node_tree; out = nt.nodes["Material Output"]
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (0.012, 0.006, 0.012, 1); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader"); geo = nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(geo.outputs["Backfacing"], mx.inputs[0]); nt.links.new(e.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    for o in objs:
        if o.type != "MESH" or "Face" in o.name or any(s_.material and s_.material.name in ("gl", "tear") for s_ in o.material_slots): continue  # thin props thicken into blobs
        o.data.materials.append(ink)
        s = o.modifiers.new("ink", "SOLIDIFY"); s.thickness = width; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = len(o.material_slots) - 1
