"""Retarget the CC0 Universal Animation Library onto a VRM skeleton.
Clips are sampled once into plain world rotations, so any time can be evaluated and clips can be cross-faded."""
import bpy, mathutils
Q = mathutils.Quaternion; V = mathutils.Vector
def _map():
    m = {"DEF-hips": "Hips", "DEF-spine.001": "Spine", "DEF-spine.002": "Chest", "DEF-spine.003": "UpperChest", "DEF-neck": "Neck", "DEF-head": "Head"}
    m = {k: f"J_Bip_C_{v}" for k, v in m.items()}
    for s in "LR":
        for a, b in [("shoulder", "Shoulder"), ("upper_arm", "UpperArm"), ("forearm", "LowerArm"), ("hand", "Hand"), ("thigh", "UpperLeg"), ("shin", "LowerLeg"), ("foot", "Foot"), ("toe", "ToeBase")]:
            m[f"DEF-{a}.{s}"] = f"J_Bip_{s}_{b}"
        for a, b in [("f_index", "Index"), ("f_middle", "Middle"), ("f_ring", "Ring"), ("f_pinky", "Little"), ("thumb", "Thumb")]:
            for i in (1, 2, 3): m[f"DEF-{a}.0{i}.{s}"] = f"J_Bip_{s}_{b}{i}"
    return m
MAP = _map()
CHILD = {"DEF-hips": "DEF-spine.001", "DEF-spine.001": "DEF-spine.002", "DEF-spine.002": "DEF-spine.003", "DEF-spine.003": "DEF-neck", "DEF-neck": "DEF-head"}
for s in "LR":
    CHILD.update({f"DEF-{a}.{s}": f"DEF-{b}.{s}" for a, b in [("shoulder", "upper_arm"), ("upper_arm", "forearm"), ("forearm", "hand"), ("hand", "f_middle.01"), ("thigh", "shin"), ("shin", "foot"), ("foot", "toe")]})
class Library:
    def __init__(self, path, clips):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        arm = next(o for o in new if o.type == "ARMATURE"); scene = bpy.context.scene; mw = arm.matrix_world.copy()
        rest = {n: (mw @ arm.data.bones[n].matrix_local) for n in MAP if n in arm.data.bones}
        self.rest_rot = {n: m.to_quaternion() for n, m in rest.items()}
        self.rest_pos = {n: m.to_translation() for n, m in rest.items()}
        self.fps = scene.render.fps; self.clips = {}
        for name in clips:
            act = next(a for a in bpy.data.actions if a.name == name or a.name.startswith(name + "_Armature") or a.name.split(".")[0] == name)
            arm.animation_data_create(); arm.animation_data.action = act
            if hasattr(arm.animation_data, "action_slot") and act.slots: arm.animation_data.action_slot = act.slots[0]
            f0, f1 = (int(round(x)) for x in act.frame_range); frames = []
            for f in range(f0, f1 + 1):
                scene.frame_set(f)
                rot = {n: (mw @ arm.pose.bones[n].matrix).to_quaternion() for n in rest}
                hips = (mw @ arm.pose.bones["DEF-hips"].matrix).to_translation() - self.rest_pos["DEF-hips"]
                frames.append((rot, hips))
            self.clips[name] = frames
        for o in new: bpy.data.objects.remove(o)
        for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    def sample(self, name, t):
        frames = self.clips[name]; x = (t * self.fps) % (len(frames) - 1); i = int(x); u = x - i
        a, b = frames[i], frames[i + 1]
        return {n: a[0][n].slerp(b[0][n], u) for n in a[0]}, a[1].lerp(b[1], u)
class Body:
    """A VRM armature that can take library poses."""
    def __init__(self, lib, top, arm):
        self.lib, self.top, self.arm = lib, top, arm
        bpy.context.view_layer.update()
        local = top.matrix_world.inverted() @ arm.matrix_world  # armature relative to the placed root
        self.base = mathutils.Matrix.Rotation(3.14159265, 3, "Z").to_quaternion() @ local.to_quaternion()  # VRM 0 faces +Y; library faces -Y
        self.bones = list(arm.data.bones)  # parents come before children
        self.rest = {b.name: b.matrix_local.to_quaternion() for b in self.bones}
        heads = {b.name: self.base @ b.head_local for b in self.bones}
        self.fix = {}
        for s, t in MAP.items():
            if t not in self.rest: continue
            c = CHILD.get(s)
            if c and c in lib.rest_pos and MAP[c] in heads:
                self.fix[s] = (heads[MAP[c]] - heads[t]).rotation_difference(lib.rest_pos[c] - lib.rest_pos[s])
            else: self.fix[s] = Q()
        for side in "LR":
            for a in ("Index", "Middle", "Ring", "Little", "Thumb"):
                for i in (1, 2, 3):
                    k = next((s for s, t in MAP.items() if t == f"J_Bip_{side}_{a}{i}"), None)
                    if k in self.fix: self.fix[k] = self.fix.get(f"DEF-hand.{side}", Q())
        self.inverse = {t: s for s, t in MAP.items()}
        self.scale = heads["J_Bip_C_Hips"].z / lib.rest_pos["DEF-hips"].z
    def pose(self, rot, hips, facing_fix=True):
        solved = {}
        for b in self.bones:
            p = b.parent.name if b.parent else None
            carried = (solved[p] @ self.rest[p].inverted() @ self.rest[b.name]) if p else self.rest[b.name]
            src = self.inverse.get(b.name); basis = Q()
            if src and src in rot and src in self.fix:
                world = rot[src] @ self.lib.rest_rot[src].inverted() @ self.fix[src] @ (self.base @ self.rest[b.name])
                want = self.base.inverted() @ world
                basis = carried.inverted() @ want
            solved[b.name] = carried @ basis
            pb = self.arm.pose.bones[b.name]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = basis
            if b.name == "J_Bip_C_Hips":
                pb.location = self.rest[b.name].inverted() @ (self.base.inverted() @ (hips * self.scale))
    def key(self, frame):
        for pb in self.arm.pose.bones:
            if pb.name.startswith("J_Bip"):
                pb.keyframe_insert("rotation_quaternion", frame=frame)
                if pb.name == "J_Bip_C_Hips": pb.keyframe_insert("location", frame=frame)
