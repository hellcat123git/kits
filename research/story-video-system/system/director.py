"""director.py <assets> <timing.json> <out_dir> [--stills | --fps 12] [--set NAME] [--size WxH] [--samples N] [--part i/n]
Builds each set once, then poses, lip-syncs, frames and renders every shot that uses it.
Writes frames plus meta-<set>.json (where the floating numbers go) for compose.py."""
import argparse, bpy, json, math, os, sys, time, mathutils
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import toon, motion, sets, style
from shots import SHOTS
V = mathutils.Vector
ap = argparse.ArgumentParser(); ap.add_argument("assets"); ap.add_argument("timing"); ap.add_argument("out")
ap.add_argument("--stills", action="store_true"); ap.add_argument("--fps", type=int, default=12); ap.add_argument("--set"); ap.add_argument("--shots")
ap.add_argument("--toon", action="store_true"); ap.add_argument("--size", default="1280x720"); ap.add_argument("--samples", type=int, default=32); ap.add_argument("--part", default="0/1"); ap.add_argument("--gpu", action="store_true")
args = ap.parse_args()
W, H = map(int, args.size.split("x")); T = json.load(open(args.timing)); os.makedirs(args.out, exist_ok=True)
LINES = {l["id"]: l for l in T["lines"]}
STARTS = []
for i, s in enumerate(SHOTS):
    l = LINES[s["at"][0]]; w = min(s["at"][1], len(l["words"]) - 1)
    STARTS.append(0.0 if i == 0 else (l["words"][w][1] - 0.1 if w else l["start"] - 0.12))
ENDS = STARTS[1:] + [T["duration"]]
HEIGHTS = {"ecu": 0.34, "close": 0.56, "medium": 0.92, "cowboy": 1.3, "full": 2.0, "wide": 2.75}
EMO = {"calm": {}, "flat": {"Sorrow": 0.12}, "fun": {"Fun": 0.8}, "happy": {"Fun": 1.0}, "joy": {"Fun": 1.0, "Joy": 0.3}, "sleepy": {"Blink": 0.5}, "shock": {"Surprised": 1.0},
       "worry": {"Sorrow": 0.55, "Surprised": 0.3}, "sad": {"Sorrow": 0.9}, "cry": {"Sorrow": 1.0, "Blink": 0.3}, "shut": {"Blink": 1.0, "Sorrow": 0.6},
       "firm": {"Angry": 0.45}, "tearsmile": {"Fun": 0.6, "Sorrow": 0.5}}
SPEAKS = lambda who, t: ((T.get("mouth") or {}).get(who) or [])
def mouth_at(who, t):
    a = SPEAKS(who, t); i = int(round(t * 30)); return a[i] if 0 <= i < len(a) else 0.0
CLIPS = ["Idle_Loop", "Idle_Talking_Loop", "Walk_Loop", "Sitting_Idle_Loop", "Sitting_Talking_Loop"]

def gesture(body, act, t):
    """Arm poses the clip library lacks, as bone directions in armature space (+Y is the character's front)."""
    arm = body.arm
    def side(s):
        u, l = arm.pose.bones[f"J_Bip_{s}_UpperArm"], arm.pose.bones[f"J_Bip_{s}_LowerArm"]
        return 1 if l.bone.head_local.x > u.bone.head_local.x else -1
    def put(s, upper, fore, hand=None):
        k = side(s); b = f"J_Bip_{s}_"
        toon.aim(arm, b + "UpperArm", b + "LowerArm", (k * upper[0], upper[1], upper[2])); toon.aim(arm, b + "LowerArm", b + "Hand", (k * fore[0], fore[1], fore[2]))
        toon.aim(arm, b + "Hand", b + "Middle1", hand and (k * hand[0], hand[1], hand[2]) or (k * fore[0], fore[1], fore[2]))
    br = math.sin(t * 2.2) * 0.02
    if act == "wave": put("R", (0.85, 0.15, -0.35), (0.25 + math.sin(t * 9) * 0.35, 0.15, 1), (math.sin(t * 9) * 0.45, 0.1, 1))
    elif act == "phone": put("R", (0.5, 0.22, -0.82), (-0.42, 0.02, 1.0), (-0.25, -0.1, 1))
    elif act == "hug":
        for s in "LR": put(s, (0.42, 0.9, -0.05 + br), (-0.75, 0.65, 0.05))
    elif act == "cross":
        put("L", (0.18, 0.3, -0.9), (-0.95, 0.42, 0.12 + br)); put("R", (0.18, 0.3, -0.9), (-0.95, 0.5, 0.2 + br))
    elif act == "hold":
        for s in "LR": put(s, (0.18, 0.2, -0.95), (-0.3, 0.95, 0.12 + br))
    elif act == "clasp":
        for s in "LR": put(s, (0.16, 0.25, -0.93), (-0.62, 0.55, -0.45 + br))
    elif act == "shrug":
        for s in "LR": put(s, (0.3, 0.15, -0.93), (0.55, 0.75, 0.18 + br * 3))
    elif act == "chin": put("R", (0.12, 0.45, -0.85), (-0.55, 0.3, 0.8), (-0.3, 0.1, 1))
    elif act == "head": put("R", (0.75, 0.35, 0.1), (-0.75, 0.0, 0.65 + br))
    elif act == "explain":
        for s, ph_ in (("L", 0.0), ("R", 1.7)): put(s, (0.22, 0.3, -0.9), (0.15 + math.sin(t * 3 + ph_) * 0.12, 0.9, 0.3 + math.sin(t * 4.2 + ph_) * 0.18))
    elif act == "point": put("R", (0.6, 0.6, -0.4), (0.25, 0.95, 0.2), (0.1, 1, 0.1))
    bpy.context.view_layer.update()
    fingers(body, {"wave": 0.0, "explain": 0.12, "shrug": 0.1, "hug": 0.3, "point": 1.3, "phone": 0.9}.get(act, 0.35), 0.0 if act == "point" else None)

def turn_head(body, yaw, pitch):
    """yaw: + turns toward the character's left. pitch: + looks up."""
    base_q = body.arm.matrix_world.to_quaternion()
    for name, k in (("J_Bip_C_Neck", 0.4), ("J_Bip_C_Head", 0.6)):
        bpy.context.view_layer.update(); pb = body.arm.pose.bones[name]
        side = base_q.inverted() @ (mathutils.Quaternion((0, 0, 1), body.top.rotation_euler.z) @ V((1, 0, 0)))
        up = base_q.inverted() @ V((0, 0, 1))
        q = mathutils.Quaternion(up, yaw * k) @ mathutils.Quaternion(side, pitch * k)
        loc = pb.matrix.to_translation(); M = mathutils.Matrix.Translation
        pb.matrix = M(loc) @ q.to_matrix().to_4x4() @ M(-loc) @ pb.matrix

def skirt(body, objs):
    """Give the mother a long skirt so the school uniform model reads as an adult."""
    bpy.context.view_layer.update(); arm = body.arm
    hips = arm.matrix_world @ arm.pose.bones["J_Bip_C_Hips"].head; knee = arm.matrix_world @ arm.pose.bones["J_Bip_L_LowerLeg"].head
    top, bot = hips.z + 0.1, max(0.13, knee.z - 0.3)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.25, radius2=0.128, depth=top - bot, end_fill_type="NOTHING", location=(hips.x, hips.y, (top + bot) / 2))
    o = bpy.context.object; o.scale.y = 0.85; o.data.materials.append(material("skirt", "#1c3b40", 0.95)); bpy.ops.object.shade_smooth()
    bpy.context.view_layer.update(); w = o.matrix_world.copy(); o.parent = arm; o.parent_type = "BONE"; o.parent_bone = "J_Bip_C_Hips"; o.matrix_world = w
    return o

def glasses(body):
    bpy.context.view_layer.update(); arm = body.arm; frame = material("gl", "#3a2620", 0.3)
    eyes = [arm.matrix_world @ arm.pose.bones[f"J_Adj_{s}_FaceEye"].head for s in "LR"]
    fwd = arm.matrix_world.to_quaternion() @ V((0, 1, 0)); fwd.z = 0; fwd.normalize(); side = (eyes[0] - eyes[1]).normalized()
    parts = []; r = min(0.031, 0.45 * (eyes[0] - eyes[1]).length * 1.18)  # lens centres sit 1.36x the eye spacing apart: rings must not overlap
    for e in eyes:
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0024, location=e + fwd * 0.082 + (e - (eyes[0] + eyes[1]) / 2) * 0.18)
        o = bpy.context.object; o.rotation_euler = fwd.to_track_quat("Z", "Y").to_euler(); parts.append(o)
    mid = (eyes[0] + eyes[1]) / 2 + fwd * 0.084
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0018, depth=max(0.008, (eyes[0] - eyes[1]).length * 1.36 - 2 * r), location=mid + V((0, 0, 0.006))); o = bpy.context.object; o.rotation_euler = side.to_track_quat("Z", "Y").to_euler(); parts.append(o)
    for o in parts:
        o.data.materials.append(frame); bpy.context.view_layer.update(); w = o.matrix_world.copy(); o.parent = arm; o.parent_type = "BONE"; o.parent_bone = "J_Bip_C_Head"; o.matrix_world = w

def fingers(body, curl, index=None):
    """Set finger curl directly (0 = open hand); the clip library idles with half-closed fists."""
    for s in "LR":
        for f in ("Index", "Middle", "Ring", "Little"):
            for i in (1, 2, 3):
                pb = body.arm.pose.bones.get(f"J_Bip_{s}_{f}{i}")
                if not pb: continue
                c = curl if (index is None or f != "Index" or s != "R") else index
                sx = 1 if pb.bone.head_local.x > 0 else -1
                axis = pb.bone.matrix_local.to_quaternion().inverted() @ V((0, 1, 0))
                pb.rotation_quaternion = mathutils.Quaternion(axis, sx * c)

def make_tears():
    m_ = material("tear", "#bfe6ff", 0.05); out = []
    if args.toon:  # flat pale blue; a glossy drop reflects the dark sky and reads as a mole
        nt = m_.node_tree; e_ = nt.nodes.new("ShaderNodeEmission"); e_.inputs["Color"].default_value = (0.55, 0.82, 1.0, 1)
        nt.links.new(e_.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    for i in range(2):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0085, location=(0, 0, -6)); o = bpy.context.object; o.scale = (0.8, 0.5, 1.5); o.data.materials.append(m_); bpy.ops.object.shade_smooth(); out.append(o)
    return out

def make_props(ph):
    d = {}
    white, dark, red = material("plw", "#f2f2ee", 0.2), material("phone", "#17181c", 0.25), material("case", "#a4533a", 0.5)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.02, vertices=40); plate = bpy.context.object; plate.data.materials.append(white)
    _, _sz = model(ph, "carrot_cake", (0, 0, 0.0), height=0.07); cake = bpy.context.scene.collection.objects[-1] if False else bpy.data.objects.get("carrot_cake")
    holder = [o for o in bpy.context.scene.collection.objects if o.name.startswith("carrot_cake") and o.type == "EMPTY"][-1]
    holder.parent = plate; holder.location = (0, 0, 0.012); d["plate"] = plate
    d["phone"] = sets.box("phoneprop", (0.075, 0.016, 0.155), (0, 0, -5), dark, 0.008)
    d["report"] = sets.box("report", (0.2, 0.008, 0.26), (0, 0, -5), white, 0.002)
    green = material("tick", "#2f9e57", 0.6)
    for (dx, dz, sx, ang) in [(-0.038, -0.012, 0.055, 0.75), (0.022, 0.012, 0.12, -0.85)]:
        k = sets.box("tickbar", (sx, 0.004, 0.022), (0, 0, -5), green, 0.001); k.parent = d["report"]; k.location = (dx, -0.008, dz); k.rotation_euler = (0, ang, 0)
    case = sets.box("suitcase", (0.46, 0.2, 0.56), (0, 0, -5), red, 0.05)
    h = sets.box("handle", (0.18, 0.04, 0.05), (0, 0, -5), dark, 0.015); h.parent = case; h.location = (0, 0, 0.31); d["suitcase"] = case
    return d

def descendants(o): return [o] + [x for c_ in o.children for x in descendants(c_)]
def show(o, on):
    for x in descendants(o): x.hide_render = x.hide_viewport = not on

def build(set_name, idx):
    if args.toon: toon.lit = lambda objs, emit=0: None
    reset(); lib = motion.Library(f"{args.assets}/anim/ual.gltf", CLIPS)
    sets.SETS[set_name](args.assets + "/ph")
    people = {}
    for who in sorted({w for i in idx for w in SHOTS[i]["cast"]}):
        top, arm, objs, faces = toon.cast(args.assets, who)
        body = motion.Body(lib, top, arm)
        if who == "mum": body.pose(*lib.sample("Idle_Loop", 0)); toon.aim_legs(body.arm); skirt(body, objs)
        if who == "mum": glasses(body)
        people[who] = (body, faces)
    props = make_props(args.assets + "/ph")
    if args.toon:
        for body, _ in people.values(): style.outline(descendants(body.top))
    for who in people: props["tears:" + who] = make_tears()
    return lib, people, props

def pose_shot(i, t, lib, people, props):
    s = SHOTS[i]; dt = t - STARTS[i]; dur = max(ENDS[i] - STARTS[i], 0.05)
    for k_, p in props.items():
        for o_ in (p if isinstance(p, list) else [p]): show(o_, False)
    for who, (body, faces) in people.items():
        st = s["cast"].get(who); show(body.top, st is not None)
        if not st: continue
        seed = sum(map(ord, who)) * 0.37; m_ = mouth_at(who, t); talking = m_ > 0.04 or any(mouth_at(who, t + d) > 0.05 for d in (-0.35, -0.18, 0.18, 0.35))
        x, y, face, act = st["x"], st["y"], st["face"], st["act"]
        clip = "Idle_Talking_Loop" if talking and act == "idle" else "Idle_Loop"
        if act == "sit": clip = "Sitting_Talking_Loop" if talking else "Sitting_Idle_Loop"
        if act == "walk":
            walk_t = math.hypot(st["to"][0] - x, st["to"][1] - y) / 0.95; u = min(1.0, dt / min(walk_t, dur))
            x, y = x + (st["to"][0] - x) * u, y + (st["to"][1] - y) * u
            clip = "Walk_Loop" if u < 0.999 else "Idle_Loop"
        body.top.location = (x, y, st.get("lift", 0)); body.top.rotation_euler = (0, 0, math.pi + math.radians(face))
        body.pose(*lib.sample(clip, t + seed)); bpy.context.view_layer.update()
        if act != "walk" and clip in ("Idle_Loop", "Idle_Talking_Loop"):  # the library idles with feet far apart; stand naturally
            for side in "LR":
                b = f"J_Bip_{side}_"; u_, l_ = body.arm.pose.bones[b + "UpperLeg"], body.arm.pose.bones[b + "LowerLeg"]
                k = 1 if l_.bone.head_local.x > 0 else -1
                toon.aim(body.arm, b + "UpperLeg", b + "LowerLeg", (k * 0.025, 0.02, -1)); toon.aim(body.arm, b + "LowerLeg", b + "Foot", (k * 0.012, -0.02, -1))
            if act == "idle": toon.lower_arms(body.arm, 0.16) if not talking else None
        if act not in ("idle", "walk", "sit"): gesture(body, act, t + seed)
        else: fingers(body, 0.3)
        # who do they look at: the other person in the shot, else the camera side
        others = [o for o in s["cast"] if o != who]
        yaw = 0.0
        if others:
            o = s["cast"][others[0]]; want = math.atan2(o["x"] - x, -(o["y"] - y))  # facing angle that points at them
            yaw = max(-0.75, min(0.75, math.atan2(math.sin(want - math.radians(face)), math.cos(want - math.radians(face))) * 0.7))
        tall = {"leo": 1.5, "mum": 1.62, "sam": 1.62, "driver": 1.72, "dentist": 1.66, "doctor": 1.68}
        level = 0.0 if not others else max(-0.3, min(0.3, math.atan2(tall[others[0]] - (tall[who] if act != "sit" else 1.15), 1.1)))
        turn_head(body, yaw + 0.05 * math.sin(t * 0.8 + seed), 0.16 + level + st.get("lookup", 0) * 0.45 + 0.025 * math.sin(t * 1.3 + seed) + m_ * 0.06 * math.sin(t * 8))
        w = dict(EMO[st["emo"]]); ease = min(1.0, dt / 0.35 + 0.35)
        w = {k: v * ease for k, v in w.items()}
        phase = (t + seed) % 3.3
        if phase < 0.14: w["Blink"] = max(w.get("Blink", 0), 1 - abs(phase - 0.07) / 0.07)
        if m_ > 0.04:
            v = ("A", "O", "E", "I", "A", "U")[int(t * 9) % 6]; w[v] = min(1.0, m_ * 1.1)
            for k in ("Surprised", "Joy", "Fun"): 
                if k in w: w[k] *= 0.6
        toon.face(faces, **w)
        if st["emo"] in ("cry", "tearsmile"):
            bpy.context.view_layer.update(); fwd = V((math.sin(math.radians(face)), -math.cos(math.radians(face)), 0))
            for k, (sd, o) in enumerate(zip("LR", props["tears:" + who])):
                eye = body.arm.matrix_world @ body.arm.pose.bones[f"J_Adj_{sd}_FaceEye"].head
                run = (dt * 0.35 + k * 0.4) % 1.0
                o.location = eye + fwd * 0.055 + V((0, 0, -0.022 - run * 0.055)); show(o, True)
        if st.get("prop"):
            bpy.context.view_layer.update(); p = props[st["prop"]]; show(p, True)
            hr = body.arm.matrix_world @ body.arm.pose.bones["J_Bip_R_Hand"].head; hl = body.arm.matrix_world @ body.arm.pose.bones["J_Bip_L_Hand"].head
            fwd = V((math.sin(math.radians(face)), -math.cos(math.radians(face)), 0))
            p.location = hr + fwd * 0.04 + V((0, 0, 0.05)) if st["prop"] == "phone" else (hr + hl) / 2 + fwd * 0.08 + V((0, 0, {"plate": 0.03, "report": -0.04}.get(st["prop"], 0.06)))
            p.rotation_euler = (0, 0, math.radians(face))
    cam = s["cam"]
    if cam.get("floorprop") == "plate": p = props["plate"]; show(p, True); p.location = (-0.45, 0.35, 0.03); p.rotation_euler = (0, 0, 0)
    if cam.get("floorprop") == "suitcase": p = props["suitcase"]; show(p, True); p.location = (0.02, -0.3, 0.29); p.rotation_euler = (0, 0, 0.3)
    bpy.context.view_layer.update()

def head_of(body):
    eyes = [body.arm.pose.bones.get(f"J_Adj_{x}_FaceEye") for x in "LR"]
    if all(eyes): return body.arm.matrix_world @ ((eyes[0].head + eyes[1].head) / 2)
    return body.arm.matrix_world @ body.arm.pose.bones["J_Bip_C_Head"].head + V((0, 0, 0.07 * body.top.scale.z))

def frame_camera(i, t, people, cam_obj):
    s = SHOTS[i]; c_ = s["cam"]; u = max(0.0, min(1.0, (t - STARTS[i]) / max(ENDS[i] - STARTS[i], 0.05))); u = u * u * (3 - 2 * u)
    height = c_.get("height") or HEIGHTS[c_["size"]]
    if c_["on"]:
        heads = [head_of(people[w][0]) for w in c_["on"]]
        mid = sum(heads, V()) / len(heads); eye = max(h.z for h in heads)
        if len(heads) > 1: height = max(height, (max(h.x for h in heads) - min(h.x for h in heads) + 0.75) * H / W)
        head_room = c_.get("headroom", 0.0)
        # eyes sit on the upper third; numbers need clear space above the hair
        if head_room: height = max(height, (0.24 + head_room) / 0.6)  # widen rather than push the face out of frame
        top_needed = eye + 0.24 + head_room
        cz = eye - height * (0.08 if c_["size"] == "ecu" else 0.17)
        if (head_room or c_["size"] not in ("ecu", "close")) and top_needed > cz + height * 0.5: cz = top_needed - height * 0.5
        focus = heads[c_["on"].index(c_["focus"])] if c_.get("focus") else V((mid.x, mid.y, eye))
        target = V((mid.x, mid.y, cz))
    else:
        target = V(c_["at_point"]); focus = target
    if c_.get("move") == "push": height *= 1.07 - 0.13 * u
    else: height *= 1.025 - 0.05 * u
    lens = {"ecu": 85, "close": 70, "medium": 55, "cowboy": 50, "full": 40, "wide": 32}[c_["size"]]
    dist = height * lens / (36 * H / W)
    ang = math.radians(c_["angle"] + (2.0 * (u - 0.5)))
    pos = target + V((math.sin(ang) * dist, -math.cos(ang) * dist, 0.06 * height))
    pos.z = max(0.35, pos.z)
    if s["set"] in ("kitchen", "bedroom", "clinic", "dorm"): pos.x = max(pos.x, -2.15)
    cam_obj.location = pos; cam_obj.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
    cd = cam_obj.data; cd.lens = lens; cd.dof.use_dof = True; cd.dof.focus_distance = (focus - pos).length
    cd.dof.aperture_fstop = {"ecu": 2.4, "close": 2.2, "medium": 2.0, "cowboy": 2.2, "full": 3.2, "wide": 4.0}[c_["size"]]

def number_points(i, people, cam_obj):
    from bpy_extras.object_utils import world_to_camera_view
    out = {}; bpy.context.view_layer.update()
    for who, (text, col) in SHOTS[i]["num"].items():
        h = head_of(people[who][0]) + V((0, 0, 0.3))
        p = world_to_camera_view(bpy.context.scene, cam_obj, h)
        out[who] = [round(p.x * W), round((1 - p.y) * H), text, col]
    return out

def configure():
    if args.toon: toon.lit = lambda objs, emit=0: None
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; cy = sc.cycles
    cy.samples = args.samples; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03; cy.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.15
    sc.render.image_settings.file_format = "PNG" if args.stills else "JPEG"; sc.render.image_settings.quality = 93
    if args.gpu:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices: d.use = d.type == "OPTIX"
        cy.device = "GPU"; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_use_gpu = False  # Kaggle has no OptiX denoiser weights
        print("GPU devices:", [d.name for d in pr.devices if d.use], flush=True)

part, parts = map(int, args.part.split("/"))
names = [args.set] if args.set else list(sets.SETS)
only = [int(x) for x in args.shots.split(",")] if args.shots else None
FPS = args.fps; t0 = time.time(); done = 0
for set_name in names:
    idx = [i for i, s in enumerate(SHOTS) if s["set"] == set_name and (only is None or i in only)]
    if not idx: continue
    jobs = []
    for i in idx:
        if args.stills: jobs.append((i, STARTS[i] + (ENDS[i] - STARTS[i]) * 0.6, f"shot-{i:03d}.png"))
        else: jobs += [(i, f / FPS, f"f-{f:05d}.jpg") for f in range(int(round(STARTS[i] * FPS)), int(round(ENDS[i] * FPS)))]
    jobs = jobs[part::parts]
    if not jobs: continue
    lib, people, props = build(set_name, idx); configure()
    if args.toon:
        style.toonify({s_.material.name for body, _ in people.values() for o_ in descendants(body.top) if o_.type == "MESH" for s_ in o_.material_slots if s_.material and s_.material.name != "ink"}); sc_ = bpy.context.scene; sc_.view_settings.view_transform = "Standard"; sc_.view_settings.look = "None"; sc_.cycles.transparent_max_bounces = 48; sc_.cycles.use_denoising = False
    cam_obj = camera((0, -3, 1.2), (0, 0, 1), 50, 2.0); meta = {}
    for i, t, name in jobs:
        sc = bpy.context.scene
        pose_shot(i, t, lib, people, props); frame_camera(i, t, people, cam_obj)
        night = SHOTS[i]["cam"].get("mood") == "night"
        sc.view_settings.exposure = -0.75 if night else 0.15
        if args.toon:
            sc.view_settings.exposure = 0.0; e_ = SHOTS[i]["cast"]; emos = {c_["emo"] for c_ in e_.values()}
            style.mood("night" if night or set_name in ("void",) else "dread" if emos & {"shock", "cry"} else "cold" if emos & {"sad", "worry", "shut"} else "gold" if set_name == "porch" else "warm")
        meta[name] = {"shot": i, "t": t, "num": number_points(i, people, cam_obj)}
        sc.render.filepath = os.path.join(args.out, name)
        bpy.ops.render.render(write_still=True); done += 1
        print(f"FRAME {name} {set_name} avg {(time.time() - t0) / done:.1f}s", flush=True)
    json.dump(meta, open(os.path.join(args.out, f"meta-{set_name}-{part}.json"), "w"))
