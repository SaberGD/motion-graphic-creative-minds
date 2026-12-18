"""Assemble editable prop, character and location collections in a Blender library."""

import argparse
import json
import math
from pathlib import Path
import sys
from uuid import NAMESPACE_URL, uuid5

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/"delivery")]
from build_demo import aim, neon_bloom, sunset
from characters import CAST, build_character
from city_style import box, lettering, mesh, paint, tube
from locations import LOCATIONS, instance
from props import PROPS

CATALOG={section:str(uuid5(NAMESPACE_URL,f"coastal-city-kit/{section.lower()}"))
         for section in ("Characters","Locations","Props")}


def new_collection(name, scene=None):
    group=bpy.data.collections.new(name)
    if scene is not None:
        scene.collection.children.link(group)
    return group


def asset(name, description, section):
    group=new_collection(name)
    group.asset_mark()
    group.asset_data.description=description
    group.asset_data.author="Coastal City"
    group.asset_data.catalog_id=CATALOG[section]
    group.asset_data.tags.new(section)
    group.use_fake_user=True
    return group


def configure(scene, quality):
    scene.render.engine="BLENDER_EEVEE"
    scene.view_settings.view_transform="Standard"
    scene.eevee.taa_render_samples=24 if quality==100 else 12
    scene.render.resolution_x,scene.render.resolution_y=1440,1000
    scene.render.resolution_percentage=quality
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=94
    scene.render.fps=30
    scene.frame_set(1)
    scene.unit_settings.system="METRIC"


def camera(scene, where, look, lens):
    data=bpy.data.cameras.new("Static preview lens")
    data.lens=lens
    obj=bpy.data.objects.new("Camera | preview framing",data)
    scene.collection.objects.link(obj)
    obj.location=where
    aim(obj,look)
    scene.camera=obj


def studio(scene):
    stage=new_collection("Preview furniture only",scene)
    profile=[(-25,-.015),(2.8,-.015)]
    profile.extend((2.8+3.8*math.sin(i*math.pi/60),3.785-3.8*math.cos(i*math.pi/60)) for i in range(1,31))
    profile.append((6.6,8.50))
    points=[(x,y,z) for y,z in profile for x in (-22,22)]
    backdrop=mesh(stage,"Curved studio backdrop",points,
                  [(i,i+1,i+3,i+2) for i in range(0,len(points)-2,2)],[paint("studio floor","B9A5B8")])
    for polygon in backdrop.data.polygons:
        polygon.use_smooth=True
    world=bpy.data.worlds.new(scene.name+" atmosphere")
    scene.world=world
    bg=world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value=(.24,.20,.31,1)
    bg.inputs["Strength"].default_value=.52
    sun=bpy.data.lights.new("Studio warm key","SUN")
    sun.energy=2.32
    sun.angle=math.radians(8)
    obj=bpy.data.objects.new(sun.name,sun)
    stage.objects.link(obj)
    obj.location=(-4.72,-6.16,7.31)
    aim(obj,(0,0,.53))
    return stage


def hero_plinth(group, name, position, width=1.15):
    x,y=position
    tube(group,"Cast presentation plinth",(x,y,.005),(x,y,.077),width/2,width/2,
         paint("studio plinth","6C6582"),sides=36)
    box(group,"Cast name plate",(x,y-width/2+.014,.05),(width*.85,.052,.114),paint("ink"),.024)
    lettering(group,name.upper(),(x,y-width/2-.016,.055),.105,paint("cream"))


def cast_stage(scene, title, actors, quality):
    scene.name=title
    configure(scene,quality)
    stage=studio(scene)
    for i,(actor,group) in enumerate(actors):
        x=(i-1.5)*1.23
        hero_plinth(stage,actor,(x,0))
        instance(stage,group,f"Preview | {actor}",(x,0,.073),.05*(i-1.5))
    camera(scene,(.70,-8.8,2.89),(0,-.02,1.07),51)


def props_stage(props,quality):
    scene=bpy.data.scenes.new("03 | Prop lineup")
    configure(scene,quality)
    stage=studio(scene)
    placements={"arcade":(-2.82,0,0,.22),"vending":(-1.48,.13,0,.15),
                "scooter":(-.01,-.26,0,.87),"cart":(1.32,-.27,0,-.25),
                "lounger":(2.66,-.13,0,-.24),"umbrella":(2.89,.77,0,.07)}
    for part in PROPS:
        *at,angle=placements[part.key]
        instance(stage,props[part.key],"Preview | "+part.name,at,angle)
    camera(scene,(.87,-11.5,4.2),(0,.28,.91),52)
    return scene


def stage_location(info,group,quality):
    scene=bpy.data.scenes.new(f"{10+list(LOCATIONS).index(info):02} | {info.name}")
    configure(scene,quality)
    # This is the actual collection in its location scene, so the props can be edited in place.
    scene.collection.children.link(group)
    lights=new_collection("Preview | Dusk, light and sky",scene)
    sunset(scene,lights)
    neon_bloom(scene)
    compositor=scene.compositing_node_group
    next(n for n in compositor.nodes if n.type=="R_LAYERS").scene=scene
    camera(scene,info.camera,info.target,info.lens)
    return scene


def entries(collection,kind):
    controls=sorted(o.name for o in collection.all_objects if o.name.startswith("CONTROL | "))
    rigs=[o for o in collection.all_objects if o.type=="ARMATURE"]
    return {"collection":collection.name,"category":kind,"description":collection.asset_data.description,
            "controls":controls,"rigs":[{"name":o.name,"bones":len(o.data.bones),
                                         "facial_controls":["Blink","Mouth Open","Eye Direction"]} for o in rigs],
            "instanced_dependencies":sorted({o.instance_collection.name for o in collection.all_objects
                                              if o.instance_type=="COLLECTION" and o.instance_collection})}


def set_viewport(scenes):
    # Material colors are visible in Solid mode with a faster first open on any GPU.
    if bpy.context.window:
        bpy.context.window.scene=scenes[0]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.shading.color_type="MATERIAL"


def preview_icon(group, path):
    with bpy.context.temp_override(id=group):
        status=bpy.ops.ed.lib_id_load_custom_preview(filepath=str(path))
    if "FINISHED" not in status or not group.preview or not group.preview.image_size[0]:
        raise RuntimeError(f"Blender could not set the Asset Browser thumbnail for {group.name}")


def prop_and_cast_icons(actors,props,folder):
    scene=bpy.data.scenes.new("Asset icon staging")
    configure(scene,100)
    scene.render.resolution_x=scene.render.resolution_y=384
    lighting=studio(scene)
    display=instance(lighting,actors[0][1],"One asset for the icon",(0,0,0))
    camera(scene,(.9,-4,1.88),(0,0,.92),52)
    if bpy.context.window:
        bpy.context.window.scene=scene
    stages={"arcade":((1.42,-3.69,1.90),(0,0,.87)),"vending":((1.57,-4.05,2.12),(0,0,.91)),
            "scooter":((2.91,-3.42,2.01),(0,0,.57)),"cart":((1.95,-2.27,1.90),(0,0,.46)),
            "lounger":((2.63,-3.42,2.48),(0,0,.47)),"umbrella":((2.12,-5.28,3.08),(0,0,1.08))}
    shots=[(label.lower(),group,(.64,-4.00,1.88),(0,0,1.01)) for label,group in actors]
    shots.extend((slug,group,*stages[slug]) for slug,group in props.items())
    for slug,group,where,look in shots:
        display.instance_collection=group
        scene.camera.location=where
        aim(scene.camera,look)
        path=folder/f"{slug}.jpg"
        scene.render.filepath=str(path)
        bpy.ops.render.render(scene=scene.name,write_still=True)
        preview_icon(group,path)
    objects=list(scene.objects)
    bpy.data.scenes.remove(scene)
    bpy.data.collections.remove(lighting)
    for obj in objects:
        bpy.data.objects.remove(obj,do_unlink=True)


def build(output, quality, stills):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    starter=bpy.context.scene
    cats=[]
    actors=[]
    for design,summary in CAST:
        group=asset(f"CHAR | {design.name}",summary,"Characters")
        build_character(group,design)
        cats.append(entries(group,"Character"))
        actors.append((design.name,group))
    props={}
    for part in PROPS:
        group=asset(f"PROP | {part.name}",part.description,"Props")
        part.build(group)
        props[part.key]=group
        cats.append(entries(group,"Prop"))
    scenes={"01-new-cast":starter}
    cast_stage(starter,"01 | New cast",actors[:4],quality)
    original=bpy.data.scenes.new("02 | Returning cast")
    cast_stage(original,original.name,actors[4:],quality)
    scenes["02-returning-cast"]=original
    scenes["03-props"]=props_stage(props,quality)
    for i,info in enumerate(LOCATIONS,10):
        group=asset(f"SET | {info.name}",info.description,"Locations")
        info.build(group,props)
        cats.append(entries(group,"Location"))
        scenes[f"{i}-{info.key}"]=stage_location(info,group,quality)

    readme=(HERE/"CLAUDE.md").read_text(encoding="utf-8")
    bpy.data.texts.new("Coastal City | Claude handoff").write(readme)
    if bpy.data.actions:
        raise RuntimeError("Static asset library unexpectedly contains animation actions")
    set_viewport(list(scenes.values()))
    # Save the asset library with full preview settings, then render at the requested QA scale.
    for scene in scenes.values():
        configure(scene,100)
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    catalog=output.with_name("blender_assets.cats.txt")
    catalog.write_text("VERSION 1\n\n"+"\n".join(f"{value}:Coastal City/{name}:Coastal City-{name}"
                                                   for name,value in CATALOG.items())+"\n",encoding="utf-8")
    manifest={"name":"Coastal City Asset Kit","scene_units":"meters","front":"-Y","up":"Z",
              "scene_previews":{slug:scene.name for slug,scene in scenes.items()},"assets":cats}
    output.with_name("asset-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(f"Saved {len(cats)} assets and {len(scenes)} preview scenes",flush=True)
    if stills:
        preview=output.parent/"preview"
        preview.mkdir(exist_ok=True)
        for slug,scene in scenes.items():
            configure(scene,quality)
            if bpy.context.window:
                bpy.context.window.scene=scene
            scene.render.filepath=str(preview/f"{slug}.jpg")
            bpy.ops.render.render(scene=scene.name,write_still=True)
        for i,info in enumerate(LOCATIONS,10):
            group=bpy.data.collections[f"SET | {info.name}"]
            preview_icon(group,preview/f"{i}-{info.key}.jpg")
        thumbnails=preview/"thumbs"
        thumbnails.mkdir(exist_ok=True)
        prop_and_cast_icons(actors,props,thumbnails)
        set_viewport(list(scenes.values()))
        for scene in scenes.values():
            configure(scene,100)
        bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--stills",action="store_true")
    parser.add_argument("--quality",type=int,default=100,help="Percent scale for preview renders")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if args.output.suffix.lower()!=".blend" or not 15<=args.quality<=100:
        parser.error("use a .blend path and preview quality from 15 to 100")
    output=args.output.resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    build(output,args.quality,args.stills)


if __name__=="__main__":
    main()
