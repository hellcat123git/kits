import bpy, sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from lib import *; import toon
A = sys.argv[1]; reset()
for n in ["Sendagaya_Shino", "HairSample_Male", "Sakurada_Fumiriya"]:
    top, arm, objs, faces = toon.load(f"{A}/{n}.vrm")
    print("==", n)
    for o in objs:
        if o.type == "MESH":
            for s in o.material_slots:
                m = s.material; t = [x.image.name for x in m.node_tree.nodes if x.type == "TEX_IMAGE"]
                print("  ", o.name, "|", m.name, "|", t[:2], [x.type for x in m.node_tree.nodes][:8])
    for o in list(objs): bpy.data.objects.remove(o)
