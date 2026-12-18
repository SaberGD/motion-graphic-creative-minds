import bpy, sys
from mathutils import Vector
KIT=r"D:/reels/github/cartoon-short-v2/coastal_city/asset_kit/out/Coastal-City-Asset-Kit.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
names=["SET | Pelican Boardwalk Arcade","CHAR | Juno","CHAR | Hana","PROP | Tide Soda Vending Machine"]
with bpy.data.libraries.load(KIT,link=False) as (src,dst):
    dst.collections=[n for n in src.collections if n in names]
sc=bpy.context.scene
for c in dst.collections:
    if c.name in names: sc.collection.children.link(c)
bpy.context.view_layer.update()
def bbox(col):
    pts=[o.matrix_world@Vector(v) for o in col.all_objects if o.type=="MESH" for v in o.bound_box]
    if not pts: return None
    return [round(min(p[i] for p in pts),3) for i in range(3)],[round(max(p[i] for p in pts),3) for i in range(3)]
for c in dst.collections: print(c.name, bbox(c), len(c.all_objects))
for n in ("Juno","Hana"):
    r=bpy.data.objects["RIG | "+n]
    print(n, r.location[:], list(r.keys()))
    for b in r.pose.bones:
        print("  ",b.name, [round(x,3) for x in (r.matrix_world@b.head)], [round(x,3) for x in (r.matrix_world@b.tail)], b.rotation_mode)
for o in bpy.data.objects:
    if "soda" in o.name.lower() and (o.type=="EMPTY" or o.instance_type=="COLLECTION"):
        print("OBJ",o.name,o.type,o.instance_type,o.instance_collection.name if o.instance_collection else None,[round(x,3) for x in o.location],[round(x,3) for x in o.rotation_euler],o.parent.name if o.parent else None)
flap=bpy.data.objects["CONTROL | Soda dispensing flap"]
print("flap",flap.location[:],flap.rotation_euler[:],[c.name for c in flap.children])
