import json
from pathlib import Path

import bpy
from mathutils import Vector


root=Path(__file__).resolve().parent
pack=root/"Coastal-City-Asset-Kit.blend"
manifest=json.loads((root/"asset-manifest.json").read_text(encoding="utf-8"))
names=[row["collection"] for row in manifest["assets"]]
assert len(names)==len(set(names))==17
with bpy.data.libraries.load(str(pack),link=False) as (source,target):
    assert set(names).issubset(source.collections)
    target.collections=names

for collection in target.collections:
    bpy.context.scene.collection.children.link(collection)
    assert collection.asset_data and collection.preview.image_size[0]>0,collection.name
bpy.context.view_layer.update()

characters={}
for collection in target.collections:
    if not collection.name.startswith("CHAR | "):
        continue
    rig,=list(o for o in collection.all_objects if o.type=="ARMATURE")
    assert len(rig.data.bones)==16,rig.name
    assert all(not o.animation_data or not o.animation_data.action for o in collection.all_objects),rig.name
    arm=rig.pose.bones["Forearm.L"]
    attachment,=list(o for o in rig.children if o.parent_bone=="Hand.L")
    start=attachment.matrix_world.translation.copy()
    arm.rotation_mode="XYZ"
    arm.rotation_euler.x=.54
    bpy.context.view_layer.update()
    displacement=(attachment.matrix_world.translation-start).length
    assert displacement>.047, (rig.name,displacement)
    arm.rotation_euler.x=0
    eyes=[o for o in collection.all_objects if o.name.startswith("Eye group")]
    open_mouth,=list(o for o in collection.all_objects if o.name.startswith("Open mouth"))
    smile,=list(o for o in collection.all_objects if o.name.startswith("Closed grin"))
    rig["Blink"]=1.0
    rig["Mouth Open"]=1.0
    rig.update_tag()
    bpy.context.view_layer.update()
    assert len(eyes)==2 and all(abs(o.scale.z-.09)<1e-4 for o in eyes),rig.name
    assert not open_mouth.hide_render and smile.hide_render,rig.name
    rig["Blink"]=0.0
    rig["Mouth Open"]=0.0
    rig.update_tag()
    characters[rig.name]={"bones":len(rig.data.bones),"hand_moves_m":round(displacement,3),"face_controls":True}

scooter=bpy.data.collections["PROP | Mint Dock Scooter"]
fork,=list(o for o in scooter.objects if o.name.startswith("CONTROL | Scooter steering"))
front,=list(o for o in scooter.objects if o.name.startswith("CONTROL | Scooter Front wheel"))
assert front.parent==fork
mirror=next(o for o in fork.children if o.name.split(".")[0]=="Scooter mirror")
mirror_start=mirror.matrix_world.translation.copy()
fork.rotation_euler.z=.55
bpy.context.view_layer.update()
assert (mirror.matrix_world.translation-mirror_start).length>.075

pool=bpy.data.collections["SET | Vista Motel Pool Deck"]
steps=[o for o in pool.objects if o.name.startswith("Outdoor access stair tread")]
trunks=[o for o in pool.objects if o.name.startswith("Trunk")]
assert len(steps)==15 and trunks
for step in steps:
    for trunk in trunks:
        step_points=[step.matrix_world@Vector(point) for point in step.bound_box]
        trunk_points=[trunk.matrix_world@Vector(point) for point in trunk.bound_box]
        touches=all(min(v[axis] for v in step_points)<max(v[axis] for v in trunk_points)
                    and min(v[axis] for v in trunk_points)<max(v[axis] for v in step_points) for axis in range(3))
        assert not touches,(step.name,trunk.name)

sets={}
for row in manifest["assets"]:
    if row["category"]=="Location":
        collection=bpy.data.collections[row["collection"]]
        instances={o.instance_collection.name for o in collection.objects if o.instance_type=="COLLECTION"}
        assert instances==set(row["instanced_dependencies"]),(collection.name,instances)
        sets[collection.name]=len(collection.objects)
report={"appended":len(target.collections),"characters":characters,"sets":sets,"independent_scooter_steering":True}
print(json.dumps(report,indent=2),flush=True)
(root/"append-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
