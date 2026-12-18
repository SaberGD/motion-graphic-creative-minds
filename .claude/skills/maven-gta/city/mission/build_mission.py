"""Build and verify the original thirty-second Signal Run mission."""

import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent/"delivery")]
from build_demo import aim, camera_for, layer, neon_bloom, prepare_viewport, sunset
from cast import MAYA, expression, make_character, pose, span
from route import AXLE, TIRE_RADIUS, Route, ease, road_height, travel_curve, unit
from sets import GATE_Y, RELAY_BEACON, SLOT, battery_prop, depot, flood, relay, utility_truck

SEQ=json.loads((HERE/"sequence.json").read_text(encoding="utf-8"))
FPS,SECONDS=SEQ["fps"],SEQ["seconds"]
SHOTS,EVENTS=SEQ["shots"],SEQ["events"]
FRAMES=FPS*SECONDS
V=Vector


def key(obj, frame, *properties):
    for path in properties:
        obj.keyframe_insert(path,frame=frame)


def active(rig, visible, frame):
    rig["root"].scale=(1,1,1) if visible else (.001,)*3
    key(rig["root"],frame,"scale")


def pose_keys(rig, frame):
    for team in (rig["arms"],rig["legs"]):
        for limb in team:
            for part in limb:
                key(part,frame,"location","rotation_euler","scale")
    key(rig["pelvis"],frame,"location","rotation_euler")
    key(rig["head"],frame,"rotation_euler")
    for eye,pupil,brow,_ in rig["eyes"]:
        key(eye,frame,"scale")
        key(pupil,frame,"location")
        key(brow,frame,"location")
    if rig["tail"]:
        key(rig["tail"],frame,"rotation_euler")


def ik_arm(rig,index,wrist):
    side=1 if index else -1
    torso=rig["pelvis"]
    shoulder=torso.location+torso.rotation_euler.to_matrix()@V((side*.219*MAYA.build,0,.392))
    vector=V(wrist)-shoulder
    upper_length,lower_length=.348,.355
    separation=vector.length
    if not .04<separation<upper_length+lower_length:
        raise ValueError(f"Shoulder-to-wrist distance {separation:.3f} outside arm range")
    direction=vector.normalized()
    outside=V((side*.42,.11,-.91))
    perpendicular=(outside-direction*outside.dot(direction)).normalized()
    projection=(upper_length**2-lower_length**2+separation**2)/(2*separation)
    elbow=shoulder+direction*projection+perpendicular*math.sqrt(upper_length**2-projection**2)
    upper,lower,hand=rig["arms"][index]
    span(upper,shoulder,elbow)
    span(lower,elbow,wrist)
    hand.location=wrist
    return separation


def driver_pose(rig, wheel, angle, time, frame):
    pose(rig,"idle",0)
    torso=rig["pelvis"]
    torso.location=(0,.018,.637)
    torso.rotation_euler=(.09,0,.013*math.sin(time*6))
    for i, side in enumerate((-1,1)):
        hip=(.117*side,.015,.643)
        knee=(.133*side,-.32,.467)
        ankle=(.131*side,-.43,.24)
        upper,lower,shoe=rig["legs"][i]
        span(upper,hip,knee)
        span(lower,knee,ankle)
        shoe.location=(ankle[0],ankle[1]-.057,ankle[2]-.034)
        wrist_angle=(2.58 if i==0 else .56)-angle
        local_on_rim=V((.163*math.cos(wrist_angle),.024,.163*math.sin(wrist_angle)))
        wrist=wheel.location+local_on_rim-rig["root"].location
        ik_arm(rig,i,wrist)
    expression(rig,time,.23*math.sin(math.pi*unit(6.84,10.15,time)),"focused")
    pose_keys(rig,frame)


def vehicle(route, progress, before, steering_bias, data, frame, time, memory):
    body,wheels,handwheel,_=data
    front,rear=(V(route.sample(progress+i*AXLE)) for i in (1,-1))
    forward=(front-rear).normalized()
    side=V((-forward.y,forward.x,0)).normalized()
    normal=side.cross(-forward).normalized()
    axes=Matrix((side,-forward,normal)).transposed()
    body.location=(front+rear)/2+V((0,0,.026))
    body.rotation_euler=axes.to_euler("XYZ",body.rotation_euler)
    key(body,frame,"location","rotation_euler")
    steer_wave=0.0
    for index,(pivot,spin,_,is_front) in enumerate(wheels):
        station=progress+(AXLE if is_front else -AXLE)
        tangent=V(route.sample(station+.12))-V(route.sample(station-.12))
        angle=math.atan2(tangent.dot(side),tangent.dot(forward)) if is_front else 0
        steer_wave=max(-.52,min(.52,angle)) if is_front else steer_wave
        pivot.rotation_euler.z=steer_wave if is_front else 0
        point=body.location+axes@pivot.location
        prev=memory[index]
        if prev is not None and progress>before:
            spin.rotation_euler.x+= (point-prev).length/TIRE_RADIUS
        memory[index]=point.copy()
        key(pivot,frame,"rotation_euler")
        key(spin,frame,"rotation_euler")
    handwheel.rotation_euler.y=-1.10*steer_wave+steering_bias
    key(handwheel,frame,"rotation_euler")
    return axes,normal,steer_wave


CAMERAS={
    "battery":("bed",(1.38,.86,.72),(.89,.51,.49),-.080,.04),
    "depot_wide":("depot",(-5.21,-7.82,4.28),(-3.52,-5.55,2.46),.07,-.04),
    "city_dark":("skyline",(-12.4,-22.7,7.0),(-7.4,-18.1,5.04),-.04,.033),
    "depot_roll":("vehicle",(-3.41,-6.18,1.55),(-1.95,-4.86,.75),.08,-.03),
    "gate":("barrier",(3.14,4.72,1.43),(2.65,3.87,.94),-.06,.04),
    "driver":("driver",(-1.61,-1.42,.41),(-1.39,-1.10,.32),-.028,.016),
    "flood":("flood",(-3.4,7.16,4.45),(-1.28,5.36,3.36),.05,-.095),
    "turn":("vehicle",(-3.47,-5.42,2.31),(-3.42,-4.45,1.64),-.10,.064),
    "turn_wheel":("front_wheel",(-1.28,-1.60,.655),(-1.11,-1.22,.34),.13,-.065),
    "mirror":("mirror",(-1.09,1.43,.25),(-.86,1.22,.19),-.055,.045),
    "ramp":("vehicle",(-6.78,-3.9,2.49),(-5.41,-4.33,1.37),-.055,.060),
    "tunnel":("vehicle",(.46,4.44,.77),(.20,3.15,.61),.043,-.033),
    "beacon":("beacon",(-8.5,7.06,2.68),(-6.02,5.32,1.73),-.060,.04),
    "radio":("radio",(.63,.79,.63),(.49,.64,.45),.043,-.067),
    "exit":("vehicle",(-2.55,-7.44,2.14),(-1.24,-5.55,1.30),-.085,.03),
    "arrival":("vehicle",(-4.16,-5.18,2.19),(-3.2,-3.87,1.6),.045,-.03),
    "plug":("slot",(1.16,1.96,.67),(.93,1.27,.455),-.046,.021),
    "power":("skyline",(-13.8,-24.1,9.46),(-9.21,-20.5,7.0),.017,-.028),
    "resolve":("actor",(1.80,-1.05,.56),(1.50,-.90,.34),-.033,.023),
    "dispatch":("radio",(-.16,.89,.63),(-.24,.72,.48),.047,-.04),
    "return":("vista",(-1.59,-7.2,2.01),(-9.03,-12.48,10.90),-.02,.088),
}


def frame_camera(camera,slug,phase,frame,truck,axes,battery,actor,time):
    subject,start,end,roll_start,roll_end=CAMERAS[slug]
    truck_pos=truck.location.copy()
    targets={
        "bed":battery.location+V((0,0,.145)),
        "depot":truck_pos+V((.72,1.02,1.69)),
        "skyline":V((-3.6,44.2,5.20)),
        "vehicle":truck_pos+axes@V((0,-.04,1.05)),
        "barrier":V((-3.42+2.06*math.cos(gate_angle(time)),GATE_Y,1.26-1.62*math.sin(gate_angle(time)))),
        "driver":truck_pos+axes@V((-.43,-.02,1.77)),
        "flood":V((-2.07,-7.78,.15)),
        "front_wheel":truck_pos+axes@V((-.915,-1.25,.42)),
        "mirror":truck_pos+axes@V((-1.04,-.72,1.38)),
        "beacon":RELAY_BEACON+V((0,0,-2.27)),
        "radio":truck_pos+axes@V((.171,-.563,1.244)),
        "slot":SLOT+V((.015,.035,.258)),
        "actor":actor["root"].location+V((.07,0,1.34)),
        "vista":V((5.5,-12.7,5.03)).lerp(V((-2.07,-9.7,2.66)),phase*.86),
    }
    target=targets[subject]
    u=.28*phase+.72*ease(phase)
    offset=V(start).lerp(V(end),u)
    if subject in {"driver","front_wheel","mirror","radio","vehicle"}:
        offset=axes@offset
    if slug=="tunnel":
        # Keep this following camera inside both the sloped ceiling and the lane.
        offset.z-=.28
    if slug=="return":
        camera.location=V((5.0,-47.2,9.8)).lerp(V((-7.83,-55.6,21.7)),u)
    else:
        camera.location=target+offset
    aim(camera,target)
    roll=roll_start+(roll_end-roll_start)*u
    if slug in {"gate","turn_wheel","exit"}:
        tick={"gate":EVENTS["gate"],"turn_wheel":12.0,"exit":19.52}[slug]
        d=max(0,time-tick)
        roll+=.027*math.sin(d*45)*math.exp(-10*d)
    matrix=camera.rotation_euler.to_matrix()@Euler((0,0,roll)).to_matrix()
    camera.rotation_euler=matrix.to_euler("XYZ",camera.rotation_euler)
    key(camera,frame,"location","rotation_euler")


def build(previews=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name="Coastal City | Signal Run"
    scene.render.engine="BLENDER_EEVEE"
    scene.eevee.taa_render_samples=12
    scene.render.resolution_x,scene.render.resolution_y=1080,1920
    scene.render.fps,scene.frame_start,scene.frame_end=FPS,1,FRAMES
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=96
    scene.render.filepath="//frames/signal_"
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=.105
    scene.view_settings.view_transform="Standard"
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
    sunset(scene,layer(scene,"00 | Permanent Coastal City dusk palette"))
    neon_bloom(scene)
    route=Route()
    distance=travel_curve(route,EVENTS["arrival"])
    gate,lights=depot(scene,route)
    drift=flood(scene)
    beacon,led=relay(scene)
    data=utility_truck(scene)
    truck,wheels,wheel,radio=data
    battery=battery_prop(scene)
    rig_group=layer(scene,"08 | Maya seated driver and relay hand rig")
    seated=make_character(rig_group,MAYA)
    seated["root"].parent=truck
    seated["root"].location=(-.445,.018,.429)
    standing=make_character(rig_group,MAYA)
    standing["root"].location=(SLOT.x-.214,SLOT.y+.57,5.776)
    # Maya exits the cab between the arrival shot and the stationary plug insert.
    start_insert=21.40
    contact=EVENTS["plug"]
    relay_frame=round(next(start for start,slug,_ in SHOTS if slug=="plug")*FPS)+1
    reach_end_frame=math.ceil((contact+.57)*FPS)+1
    cameras=[camera_for(scene,f"{i+1:02} | {slug.replace('_',' ').title()}",lens,round(start*FPS)+1)
             for i,(start,slug,lens) in enumerate(SHOTS)]
    scene.camera=cameras[0]
    cut_neighbors={round(start*FPS)+offset for start,_,_ in SHOTS for offset in (0,1)}
    frames=previews or range(1,FRAMES+1)
    index,previous,memory=0,0.0,[None]*4
    evidence={"frames":len(frames),"max_tire_contact_error_m":0.0,"minimum_gate_clearance_m":None,
              "max_steering_hand_error_m":0.0,"max_battery_hand_error_m":0.0,"max_reach_m":0.0}
    for frame in frames:
        t=(frame-1)/FPS
        s=distance(t)
        axes,normal,_=vehicle(route,s,previous,0,data,frame,t,memory)
        previous=s
        gate.rotation_euler.y=gate_angle(t)
        key(gate,frame,"rotation_euler")
        radio.default_value=1.14 if t<EVENTS["radio"] else .021 if t<25.8 else .71
        key(radio,frame,"default_value")
        beacon.default_value=.79+.73*(.5+.5*math.sin(t*math.tau*2.1))
        key(beacon,frame,"default_value")
        led.default_value=.096+1.31*ease(unit(contact,contact+.18,t))
        key(led,frame,"default_value")
        for i, strength in enumerate(lights):
            disabled=ease(unit(EVENTS["blackout"]+.06*i,EVENTS["blackout"]+.12+.06*i,t))
            restored=ease(unit(EVENTS["power"]+.13*i,EVENTS["power"]+.27+.13*i,t))
            strength.default_value=1.32-1.26*disabled+1.49*restored
            key(strength,frame,"default_value")
        for i,(foam,x,y) in enumerate(drift):
            foam.location=(x+.08*math.sin(1.87*t+i),y-((.38*t+.11*i)%1.6),.217+.00055*(i%4))
            key(foam,frame,"location")

        # Use the same integer frame for the camera cut and the transfer between rigs.
        at_relay=frame>=relay_frame
        if not at_relay:
            battery.location=truck.location+axes@V((.070,1.295,.842))
            battery.rotation_euler=axes.to_euler("XYZ",battery.rotation_euler)
        else:
            insertion=ease(unit(start_insert,contact,t))
            battery.location=SLOT+V((0,.365*(1-insertion),.048*(1-insertion)))
            battery.rotation_euler=(0,0,0)
        key(battery,frame,"location","rotation_euler")

        active(seated,not at_relay,frame)
        active(standing,at_relay,frame)
        if previews or frame%2 or frame in cut_neighbors or frame==FRAMES or relay_frame<=frame<=reach_end_frame:
            driver_pose(seated,wheel,wheel.rotation_euler.y,t,frame)
            current_error=0.0
            for _,_,hand in seated["arms"]:
                point=hand.location+seated["root"].location-wheel.location
                current_error=max(current_error,abs(math.hypot(point.x,point.z)-.163))
            evidence["max_steering_hand_error_m"]=max(evidence["max_steering_hand_error_m"],current_error)
            pose(standing,"idle",0)
            standing["pelvis"].rotation_euler.x=.11*ease(unit(21.28,contact,t))*(1-ease(unit(contact+.30,23.4,t)))
            expression(standing,t,-.29*ease(unit(24.2,26.0,t)),"focused")
            if at_relay:
                grab=battery.location+V((.052,.016,.397))
                neutral=standing["arms"][1][2].location.copy()
                intensity=1-ease(unit(contact+.14,contact+.57,t))
                target=neutral.lerp(grab-standing["root"].location,intensity)
                reach=ik_arm(standing,1,target)
                evidence["max_reach_m"]=max(evidence["max_reach_m"],reach)
                if intensity==1:
                    hand=standing["root"].location+standing["arms"][1][2].location
                    evidence["max_battery_hand_error_m"]=max(evidence["max_battery_hand_error_m"],(hand-grab).length)
            pose_keys(standing,frame)

        for pivot,_,_,_ in wheels:
            touch=truck.location+axes@pivot.location-normal*TIRE_RADIUS
            error=abs(touch.z-road_height(touch.y)-.025)
            evidence["max_tire_contact_error_m"]=max(evidence["max_tire_contact_error_m"],error)
        if t>=6.64:
            corners=[truck.location+axes@V((x,y,0)) for x,y in ((-1.13,-2.31),(1.13,-2.31),(1.13,2.26),(-1.13,2.26))]
            for a,b in zip(corners,corners[1:]+corners[:1]):
                if min(a.y,b.y)<=GATE_Y<=max(a.y,b.y) and a.y!=b.y:
                    at_x=a.x+(b.x-a.x)*(GATE_Y-a.y)/(b.y-a.y)
                    clearance=at_x-2.16
                    prior=evidence["minimum_gate_clearance_m"]
                    evidence["minimum_gate_clearance_m"]=clearance if prior is None else min(clearance,prior)
        while index+1<len(SHOTS) and frame>=round(SHOTS[index+1][0]*FPS)+1:
            index+=1
        start,slug,_=SHOTS[index]
        end=SHOTS[index+1][0] if index+1<len(SHOTS) else SECONDS
        frame_camera(cameras[index],slug,unit(start,end,t),frame,truck,axes,battery,standing,t)

    if not previews:
        if evidence["max_tire_contact_error_m"]>.024 or evidence["minimum_gate_clearance_m"] is None or evidence["minimum_gate_clearance_m"]<.04:
            raise ValueError(f"Contact validation failed: {evidence}")
        if evidence["max_steering_hand_error_m"]>.004 or evidence["max_battery_hand_error_m"]>.004:
            raise ValueError(f"Hand constraints failed: {evidence}")
    prepare_viewport(scene)
    return scene,evidence


def gate_angle(t):
    return -1.31*(1-ease(unit(6.10,6.64,t)))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene",type=Path)
    parser.add_argument("--previews",type=int,nargs="*",default=[])
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    path=args.scene.resolve()
    if path.suffix.lower()!=".blend" or any(not 1<=f<=FRAMES for f in args.previews):
        parser.error(f"use a .blend path and frames between 1 and {FRAMES}")
    path.parent.mkdir(parents=True,exist_ok=True)
    scene,checks=build(sorted(set(args.previews)))
    print(json.dumps(checks),flush=True)
    if not args.previews:
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        path.with_name("motion-report.json").write_text(json.dumps(checks,indent=2)+"\n",encoding="utf-8")
    else:
        scene.render.resolution_percentage=38
        scene.render.use_motion_blur=False
        scene.eevee.taa_render_samples=6
        for frame in args.previews:
            scene.frame_set(frame)
            scene.render.filepath=str(path.parent/f"shot-{frame:04}.jpg")
            bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main()
