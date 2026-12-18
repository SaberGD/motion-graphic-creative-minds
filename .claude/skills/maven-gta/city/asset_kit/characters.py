"""Character variants and bone parenting for the static Coastal City library."""

import math

import bpy
from mathutils import Vector

from cast import ARJUN, LUIS, MAYA, NIA, CharacterDesign, make_character, mat, pose
from city_style import box, lettering, oval, paint, pivot, stroke, tube


JUNO = CharacterDesign("Juno", 1.065, .91, "774757", "302541", "topknot",
                       "E48268", "F5CD97", "776EAA", "65AA9E", "shorts")
HANA = CharacterDesign("Hana", .89, .86, "DEA47F", "42304E", "bob",
                       "9B83B1", "8DCCC1", "646B98", "EDD4AF", "tech")
RAMI = CharacterDesign("Rami", 1.09, 1.28, "AC7058", "413046", "short curls",
                       "72938E", "D08165", "AC6C60", "5D4B61", "workwear")
MARISOL = CharacterDesign("Marisol", .97, 1.14, "BD8064", "9B859F", "visor",
                          "E69291", "F6DAA8", "74839C", "DAA77D", "attendant")

CAST = (
    (JUNO, "Boardwalk skater in a coral jersey, knee pads and high-top shoes."),
    (HANA, "Arcade technician with a violet bob, round mint frames and a work vest."),
    (RAMI, "Broad-shouldered marina mechanic in patched rust overalls."),
    (MARISOL, "Pool attendant with a silver bob, striped visor and windbreaker."),
    (MAYA, "Returning courier with a braid, reflective straps and a backpack."),
    (ARJUN, "Returning water-taxi captain with a beard, visor and brass trim."),
    (NIA, "Returning party guest with curly puffs, gold hoops and a violet dress."),
    (LUIS, "Returning fruit vendor with a moustache and mustard apron."),
)
NEW_CAST = frozenset(("Juno", "Hana", "Rami", "Marisol"))


def face_circle(group, name, center, rx, rz, width, material, parent):
    x, y, z = center
    points = [(x + rx * math.cos(i*math.tau/40), y, z + rz * math.sin(i*math.tau/40))
              for i in range(41)]
    return stroke(group, name, points, width, material, parent)


def style_hair(group, design, head, hair, accent):
    name = design.name
    if name == "Juno":
        knot = pivot(group, "Topknot control pivot", (0, .083, .247), head)
        accent_hair = mat(design, "hair highlighted", "54415D")
        oval(group, "Wrapped topknot", (0, .023, .121), (.151, .131, .135), hair, knot)
        for i in range(10):
            theta = i*math.tau/10
            curve = [(math.cos(theta)*r, .03+math.sin(theta)*r, z)
                     for r,z in ((.051,.015),(.123,.092),(.102,.187),(.040,.226))]
            stroke(group, "Topknot loc groove", curve, .025, accent_hair, knot)
        tube(group, "Satin loc tie", (0,.033,.005), (0,.033,.045), .099,.107,accent,knot,sides=18)
        for side in (-1,1):
            earring = face_circle(group,"Gold earring",(side*.210,-.092,-.095),.041,.047,.008,
                                  paint("marigold"),head)
            earring.rotation_euler.z = .13*side
        return knot
    if name == "Hana":
        for side in (-1,1):
            lock=oval(group,"Bob side panel",(.194*side,.030,-.047),(.083,.151,.201),hair,head)
            lock.rotation_euler.y=.19*side
            face_circle(group,"Mint glasses rim",(.093*side,-.268,.044),.078,.074,.012,accent,head)
            stroke(group,"Glasses temple",[(side*.170,-.260,.042),(side*.225,-.101,.025)],.011,accent,head)
        stroke(group,"Glasses bridge",[(-.019,-.267,.052),(0,-.276,.067),(.019,-.267,.052)],.011,accent,head)
        for i in range(4):
            piece=oval(group,"Cut fringe",(-.143+.077*i,-.146,.190-.014*i),(.087,.067,.063),hair,head)
            piece.rotation_euler.y=-.32
        stroke(group,"Enamel barrettes",[(.111,-.192,.172),(.178,-.174,.159)],.013,paint("cream"),head)
    elif name == "Rami":
        for i in range(13):
            angle = i*math.tau/13
            oval(group,"Short curl",(.164*math.cos(angle),.024+.122*math.sin(angle),.190+.016*(i%3)),
                 (.086,.076,.077),hair,head)
        oval(group,"Short beard",(0,-.078,-.172),(.193,.144,.085),hair,head)
        for side in (-1,1):
            piece=oval(group,"Rounded moustache",(.052*side,-.239,-.084),(.059,.019,.022),hair,head)
            piece.rotation_euler.y=.21*side
    else:
        shade=mat(design,"silver highlight","D3BACA")
        for side in (-1,1):
            for i in range(4):
                oval(group,"Silver wave",((.166+.018*i)*side,.072+i*.016,.120-.063*i),
                     (.082,.107,.078),shade if i%2==0 else hair,head)
            oval(group,"Pearl stud",(side*.227,-.079,-.066),(.021,.017,.021),paint("cream"),head)
        oval(group,"Fabric visor band",(0,-.01,.183),(.241,.197,.039),accent,head)
        oval(group,"Wide coral visor bill",(0,-.233,.154),(.218,.121,.025),mat(design,"visor coral","D87D86"),head)
    return None


def uniform(group, design, pelvis):
    accent=mat(design,"accent",design.accent)
    cream,ink=paint("cream"),paint("ink")
    if design.name=="Juno":
        shorts = mat(design,"trousers",design.pants)
        for side in (-1,1):
            oval(group,"Loose skate shorts", (side*.102,.004,-.059),(.124,.132,.177),shorts,pelvis)
        oval(group,"Jersey chest panel",(0,-.131,.248),(.163,.037,.129),accent,pelvis)
        lettering(group,"27",(0,-.174,.253),.175,ink,parent=pelvis)
        stroke(group,"Jersey collar trim",[(-.118,-.101,.448),(0,-.138,.407),(.118,-.101,.448)],.019,ink,pelvis)
    elif design.name=="Hana":
        for side in (-1,1):
            stroke(group,"Tech vest lapel",[(side*.127,-.105,.440),(side*.096,-.160,.345),
                   (side*.021,-.157,.163)],.019,accent,pelvis)
        box(group,"Name badge",(.111,-.149,.291),(.116,.043,.069),cream,.012,pelvis)
        lettering(group,"HANA",(.111,-.174,.292),.041,ink,parent=pelvis)
        box(group,"Repair multitool clip",(-.131,-.139,.095),(.065,.048,.105),accent,.011,pelvis)
    elif design.name=="Rami":
        box(group,"Canvas bib",(0,-.133,.159),(.373,.105,.357),accent,.062,pelvis)
        for side in (-1,1):
            stroke(group,"Overall shoulder strap",[(side*.153,.072,.455),(side*.156,-.084,.423),
                   (side*.127,-.155,.235)],.033,accent,pelvis)
            oval(group,"Brass suspender clasp",(side*.124,-.181,.235),(.025,.019,.025),cream,pelvis)
        box(group,"Patch pocket",(0,-.194,.109),(.211,.038,.124),mat(design,"pocket","A26359"),.019,pelvis)
        stroke(group,"Pocket seam",[(-.073,-.218,.150),(.077,-.218,.150)],.008,cream,pelvis)
    else:
        stroke(group,"Windbreaker zipper",[(0,-.128,.084),(0,-.170,.282),(0,-.121,.440)],.014,cream,pelvis)
        for side in (-1,1):
            stroke(group,"Reflective chevron",[(side*.208,-.072,.334),(side*.135,-.157,.284),(0,-.176,.270)],
                   .024,accent,pelvis)
        box(group,"Pool staff patch",(-.123,-.140,.211),(.089,.037,.049),paint("teal"),.013,pelvis)


def wardrobe_details(group, parts):
    design=parts["design"]
    for _, lower, shoe in parts["legs"]:
        if design.name=="Juno":
            oval(group,"Graphite knee pad",(0,.0,-.73),(.91,1.05,.34),paint("ink"),lower)
            box(group,"Skate sneaker tongue",(0,-.059,.060),(.112,.042,.063),paint("cream"),.017,shoe)
        elif design.name=="Rami":
            box(group,"Boot toe cap",(0,-.084,-.007),(.135,.110,.070),paint("ink"),.019,shoe)
        elif design.name=="Marisol":
            box(group,"Deck shoe strap",(0,-.046,.037),(.129,.055,.043),paint("cream"),.011,shoe)


def endpoints(segment, height):
    center=segment.location*height
    offset=segment.rotation_euler.to_matrix()@Vector((0,0,segment.scale.z*height/1.24))
    return center-offset,center+offset


def face_controls(rig, parts):
    for name, low, high, detail in (("Blink",0,1,"Zero is open. One closes both eyes."),
                                   ("Mouth Open",0,1,"Switch between the smile and the open mouth."),
                                   ("Eye Direction",-1,1,"Shift both pupils horizontally.")):
        rig[name]=0.0
        rig.id_properties_ui(name).update(min=low,max=high,soft_min=low,soft_max=high,description=detail)

    def driver(obj, property_name, index, control, expression):
        fcurve=obj.driver_add(property_name,index) if index is not None else obj.driver_add(property_name)
        var=fcurve.driver.variables.new()
        var.name="value"
        var.targets[0].id=rig
        var.targets[0].data_path=f'["{control}"]'
        fcurve.driver.expression=expression

    for eye,pupil,_,rest in parts["eyes"]:
        driver(eye,"scale",2,"Blink","1.0 - 0.91 * value")
        driver(pupil,"location",0,"Eye Direction",f"{rest} + 0.019 * value")
    for prop in ("hide_viewport","hide_render"):
        driver(parts["mouth"],prop,None,"Mouth Open","value < 0.5")
        driver(parts["grin"],prop,None,"Mouth Open","value >= 0.5")


def build_character(collection, design):
    kwargs = {"decorate_hair":style_hair,"decorate_wardrobe":uniform} if design.name in NEW_CAST else {}
    parts=make_character(collection,design,**kwargs)
    pose(parts,"idle",0)
    wardrobe_details(collection,parts)
    root,pelvis,head=(parts[k] for k in ("root","pelvis","head"))
    h=design.height
    data=bpy.data.armatures.new(f"{design.name} FK Skeleton")
    rig=bpy.data.objects.new(f"RIG | {design.name}",data)
    collection.objects.link(rig)
    rig.show_in_front=True
    data.display_type="OCTAHEDRAL"

    # Edit mode requires a linked collection and an active armature in the current view layer.
    holder=bpy.context.scene.collection
    holder.children.link(collection)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name,start,end,parent=None,connect=False):
        part=data.edit_bones.new(name)
        part.head,part.tail=start,end
        if parent:
            part.parent=data.edit_bones[parent]
            part.use_connect=connect
        return part

    bone("Root",(0,0,0),(0,0,.42*h))
    bone("Hips",(0,0,.70*h),(0,0,.86*h),"Root")
    bone("Spine",(0,0,.86*h),(0,0,1.35*h),"Hips",True)
    bone("Head",(0,0,1.35*h),(0,0,1.75*h),"Spine",True)
    assignments=[(pelvis,"Spine"),(head,"Head")]
    for side,segments in zip(("R","L"),parts["arms"]):
        upper,forearm,hand=segments
        start,elbow=endpoints(upper,h)
        wrist=hand.location*h
        bone("UpperArm."+side,start,elbow,"Spine")
        bone("Forearm."+side,elbow,wrist,"UpperArm."+side,True)
        bone("Hand."+side,wrist,wrist+Vector((0,-.092,-.04))*h,"Forearm."+side,True)
        assignments.extend(zip(segments,("UpperArm."+side,"Forearm."+side,"Hand."+side)))
    for side,segments in zip(("R","L"),parts["legs"]):
        thigh,shin,shoe=segments
        hip,knee=endpoints(thigh,h)
        _,ankle=endpoints(shin,h)
        bone("Thigh."+side,hip,knee,"Hips")
        bone("Shin."+side,knee,ankle,"Thigh."+side,True)
        bone("Foot."+side,ankle,ankle+Vector((0,-.178,-.063))*h,"Shin."+side,True)
        assignments.extend(zip(segments,("Thigh."+side,"Shin."+side,"Foot."+side)))
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    rest={obj:obj.matrix_world.copy() for obj,_ in assignments}
    for obj,target in assignments:
        obj.parent=rig
        obj.parent_type="BONE"
        obj.parent_bone=target
        obj.matrix_world=rest[obj]
    bpy.context.view_layer.update()
    error=max((obj.matrix_world.translation-stored.translation).length for obj,stored in rest.items())
    if error>.0002:
        raise RuntimeError(f"{design.name} lost {error:.4f} m while parenting to bones")
    face_controls(rig,parts)
    bpy.data.objects.remove(root,do_unlink=True)
    rig.select_set(False)
    holder.children.unlink(collection)
    rig["Kit use"]="Pose the armature in Pose Mode. Facial controls are on the armature object."
    return rig
