"""Load a VRM character with Blender's built-in glTF importer (a .vrm file is a binary glTF) and expose its face shapes."""
import bpy, json, math, os, shutil, struct, tempfile, mathutils
def read_json(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n])
def load(path, x=0.0, y=0.0, rz=0.0):
    glb = os.path.join(tempfile.mkdtemp(), os.path.basename(path)[:-4] + ".glb"); shutil.copy(path, glb)
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    top = arm
    while top.parent: top = top.parent
    top.location = (x, y, 0); top.rotation_mode = "XYZ"; top.rotation_euler.z = rz
    j = read_json(path); groups = j["extensions"]["VRM"]["blendShapeMaster"]["blendShapeGroups"]
    meshes = [o for o in new if o.type == "MESH" and o.data.shape_keys]
    faces = {}
    for g in groups:
        binds = []
        for b in g.get("binds", []):
            name = j["meshes"][b["mesh"]]["name"]
            for o in meshes:
                if o.data.name.split(".")[0] == name.split(".")[0] and len(o.data.shape_keys.key_blocks) > b["index"] + 1:
                    binds.append((o.data.shape_keys.key_blocks[b["index"] + 1], b["weight"] / 100))
        faces[g["name"]] = binds
    return top, arm, new, faces
def face(faces, **weights):
    for binds in faces.values():
        for k, _ in binds: k.value = 0
    for name, v in weights.items():
        for k, w in faces.get(name, []): k.value = min(1, k.value + v * w)
def aim(arm, bone, child, direction):
    """Rotate a pose bone so the line from its head to its child's head points along `direction` (armature space)."""
    bpy.context.view_layer.update()
    pb, ch = arm.pose.bones.get(bone), arm.pose.bones.get(child)
    if not pb or not ch: return
    cur = (ch.head - pb.head).normalized(); want = mathutils.Vector(direction).normalized()
    q = cur.rotation_difference(want).to_matrix().to_4x4(); loc = pb.matrix.to_translation()
    pb.matrix = mathutils.Matrix.Translation(loc) @ q @ mathutils.Matrix.Translation(-loc) @ pb.matrix
def aim_legs(arm, apart=0.025):
    bpy.context.view_layer.update()
    for side in "LR":
        b = f"J_Bip_{side}_"; k = 1 if arm.data.bones[b + "LowerLeg"].head_local.x > 0 else -1
        aim(arm, b + "UpperLeg", b + "LowerLeg", (k * apart, 0.02, -1)); aim(arm, b + "LowerLeg", b + "Foot", (k * apart / 2, -0.02, -1))
def lower_arms(arm, out=0.2):
    """VRM rest pose is a T; bring both arms down to the sides."""
    bpy.context.view_layer.update()
    for side in "LR":
        b = f"J_Bip_{side}_"
        pb = arm.pose.bones.get(b + "UpperArm"); ch = arm.pose.bones.get(b + "LowerArm")
        if not pb or not ch: continue
        sx = 1 if ch.head.x > pb.head.x else -1
        aim(arm, b + "UpperArm", b + "LowerArm", (sx * out, 0, -1))
        aim(arm, b + "LowerArm", b + "Hand", (sx * out * 0.5, -0.12, -1))

def lit(objs, emit=0.32):
    """VRM materials are unlit, which makes characters look pasted on. Add a diffuse response so room light and shadows reach them."""
    done = set()
    for o in objs:
        if o.type != "MESH": continue
        for s in o.material_slots:
            m = s.material
            if not m or m in done: continue
            done.add(m); nt = m.node_tree
            em = next((n for n in nt.nodes if n.type == "EMISSION"), None)
            if not em: continue
            k = 0.62 if any(x in m.name for x in ("Eye", "FaceMouth", "Brow", "Eyeline", "Eyelash")) else (0.45 if "Face_00" in m.name else emit)
            inp = em.inputs["Color"]; src = inp.links[0].from_socket if inp.links else None
            dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); add = nt.nodes.new("ShaderNodeAddShader"); mul = nt.nodes.new("ShaderNodeVectorMath")
            mul.operation = "SCALE"; mul.inputs["Scale"].default_value = 1 - k
            if src: nt.links.new(src, mul.inputs[0])
            else: mul.inputs[0].default_value = inp.default_value[:3]
            targets = [l.to_socket for l in em.outputs[0].links]
            em.inputs["Strength"].default_value = k
            nt.links.new(mul.outputs[0], dif.inputs["Color"]); nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(dif.outputs[0], add.inputs[1])
            for t in targets: nt.links.new(add.outputs[0], t)
def tint(objs, part, rgb):
    """Multiply every pixel of the textures whose material name contains `part` (for light or mid-tone textures)."""
    import numpy as np
    for o in objs:
        if o.type != "MESH": continue
        for s in o.material_slots:
            if part not in s.material.name: continue
            for n in s.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and not n.image.get("tinted"):
                    img = n.image; px = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(px); a = px.reshape(-1, 4)
                    a[:, :3] = np.clip(a[:, :3] * np.array(rgb, np.float32), 0, 1); img.pixels.foreach_set(px); img.pack(); img["tinted"] = True
def grey(objs, part, gain):
    import numpy as np
    for o in objs:
        if o.type != "MESH": continue
        for s in o.material_slots:
            if part not in s.material.name: continue
            for n in s.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and not n.image.get("tinted"):
                    img = n.image; px = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(px); a = px.reshape(-1, 4)
                    a[:, :3] = ((a[:, :3] @ np.array([0.3, 0.59, 0.11], np.float32)) * gain)[:, None]; img.pixels.foreach_set(px); img.pack(); img["tinted"] = True
def recolour(objs, part, rgb, max_lum=0.45):
    """Tint the dark pixels of the clothing texture whose material name contains `part`."""
    import numpy as np
    for o in objs:
        if o.type != "MESH": continue
        for s in o.material_slots:
            if part not in s.material.name: continue
            for n in s.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and not n.image.get("tinted"):
                    img = n.image; px = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(px); a = px.reshape(-1, 4)
                    lum = a[:, :3] @ np.array([0.3, 0.59, 0.11]); m = lum < max_lum
                    a[m, :3] = np.clip(np.outer(0.35 + lum[m] * 3.2, rgb), 0, 1)
                    img.pixels.foreach_set(px); img.pack(); img["tinted"] = True
def drop(objs, part):
    """Delete the polygons that use a material (e.g. a school bow tie)."""
    import bmesh
    for o in objs:
        if o.type != "MESH": continue
        idx = [i for i, s in enumerate(o.material_slots) if part in s.material.name]
        if not idx: continue
        for i in idx:
            m = o.material_slots[i].material; nt = m.node_tree
            tr = nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0]
            for out in [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]: nt.links.new(tr, out.inputs["Surface"])
CAST = {"leo": ("HairSample_Male", 0.95), "mum": ("Sendagaya_Shino", 1.06), "sam": ("Sakurada_Fumiriya", 0.97),
        "driver": ("Sakurada_Fumiriya", 1.03), "dentist": ("HairSample_Male", 1.05), "doctor": ("Sakurada_Fumiriya", 1.07)}
def cast(assets, who, x=0.0, y=0.0, rz=0.0):
    model, scale = CAST[who]
    top, arm, objs, faces = load(f"{assets}/vrm/{model}.vrm", x, y, rz)
    top.scale = [c * scale for c in top.scale]
    if who == "mum":
        recolour(objs, "Tops", (0.55, 0.27, 0.12)); recolour(objs, "Bottoms", (0.07, 0.2, 0.22)); drop(objs, "AccessoryNeck");
    if who == "doctor": tint(objs, "Tops", (2.6, 2.6, 2.7)); tint(objs, "Bottoms", (1.6, 1.7, 1.9)); grey(objs, "Hair", 0.75)
    if who == "driver": recolour(objs, "Tops", (0.1, 0.3, 0.18)); tint(objs, "Hair", (0.42, 0.42, 0.45))
    if who == "dentist": tint(objs, "Tops", (0.3, 0.72, 0.7)); recolour(objs, "Hair", (0.75, 0.45, 0.2), 0.7)
    lit(objs)
    return top, arm, objs, faces
