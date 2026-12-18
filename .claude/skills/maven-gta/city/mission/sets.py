"""Reusable utility truck, storm route and relay equipment for Signal Run."""

import math
import random

from mathutils import Vector

from build_demo import facade, lamp, layer
from city_style import box, lettering, mesh, oval, paint, palm, pivot, stroke, tube
from route import AXLE, TIRE_RADIUS, TRACK, road_height

GATE_Y = 1.0
SLOT = Vector((9.04, -41.43, 6.70))
RELAY_BEACON = Vector((10.57, -43.6, 14.62))


def cross_section(route, s, offset=0, lift=0):
    point = Vector(route.sample(s))
    old, new = Vector(route.sample(s-.20)), Vector(route.sample(s+.20))
    tangent = (new-old).normalized()
    return point + offset * Vector((-tangent.y,tangent.x,0)).normalized() + Vector((0,0,lift))


def road_ribbon(group, name, route, first, last, width, elevation, mat):
    steps = max(2, round((last-first)/.30))
    points = []
    for step in range(steps+1):
        distance = first + (last-first)*step/steps
        points.extend((cross_section(route,distance,-width/2,elevation), cross_section(route,distance,width/2,elevation)))
    faces = [(2*i,2*i+2,2*i+3,2*i+1) for i in range(steps)]
    return mesh(group,name,points,faces,[mat])


def coastal_blocks(group):
    rng = random.Random(464)
    districts = [
        paint("signal_windows_warm", "FDC69B", 1.0),
        paint("signal_windows_cool", "91D4D0", 1.0),
        paint("signal_windows_rose", "F2A6B4", 1.0),
    ]
    for i in range(23):
        x = -30 + 3.33*i
        y = rng.uniform(35, 56)
        h = rng.uniform(3,9) + (i%5==0)*2.7
        w = rng.uniform(2.2,3.2)
        wall = paint("city_block", ("807EAA","A582A6","7C93AF","A286B1")[i%4], .83)
        box(group, "Waterfront service block", (x,y,h/2), (w,3.2,h), wall,.06)
        box(group, "Art Deco roof cap", (x,y,h+.05), (w+.16,3.31,.28), paint("cream"),.025)
        for level in range(1,round(h)):
            for col in (-.26,0,.26):
                if rng.random()>.14:
                    px = x+col*w
                    box(group,"Powered facade window",(px,y-1.614,level*.88),(.30,.025,.21),districts[(i+level)%3],.014)
    for i,(x,y,label,tone) in enumerate(((11.4,18.0,"MOTOR POOL","E88A74"),(10.8,32.1,"COSTA ARCADE","81B5B5"),
                                        (-9.3,26.0,"BAY RADIO","A894C2"))):
        facade(group,label,x,y,7.8,9.6,6.5+i*.49,tone,"EAC9AB")
        box(group,label+" power board",(x+1.92,y-.20,2.31),(3.20,.16,.54),paint("ink"),.046)
        lettering(group,label,(x+1.92,y-.292,2.315),.29,districts[i])
    districts.append(paint("glass_lit", "F3B87F", 1))
    return [mat.node_tree.nodes.get("Emission").inputs["Strength"] for mat in districts]


def depot(scene, route):
    land = layer(scene,"01 | Bay City, tram depot and blackout blocks")
    sea = paint("signal_ocean","4D8096",1)
    box(land,"Harbor ocean",(-22,9,-.64),(130,162,.20),sea)
    box(land,"City land mass",(11,17,-.28),(40,88,.54),paint("asphalt"))
    box(land,"Depot wide parking apron",(1.70,19.0,.002),(14.9,21.6,.045),paint("concrete"))
    box(land,"Hilltop platform",(7.49,-43.52,5.52),(10,13.7,.42),paint("asphalt"),.088)
    for x,y,h,lean in ((-5.44,17.2,6.9,.7),(-5.77,5,6.7,.72),(-6.0,-10,6.2,.64),
                       (11.5,-7.0,5.8,-.49),(10.2,5.6,6.4,-.45),(-5.4,28.0,7.5,.61)):
        palm(land,(x,y,.03),h,lean,.26+.15*abs(x))
    for y in (26.40,15.44,7.16,-5.2):
        lamp(land,-4.78,y)
    currents = coastal_blocks(land)

    house = layer(scene,"02 | Terminal 08 depot and flood gate")
    cream, ink = paint("cream"), paint("ink")
    wall, teal = paint("depot_apricot","DEA38D"),paint("depot_trim","6AA5A4")
    box(house,"Terminal workshop block",(4.97,24.55,2.35),(8.82,5.7,4.70),wall,.14)
    box(house,"Depot roof cap",(4.97,24.55,4.69),(9.04,5.92,.26),cream,.045)
    box(house,"Shop opening surround",(2.75,21.69,1.55),(3.30,.24,2.74),ink,.087)
    for j in range(9):
        box(house,"Roller door slat",(2.75,21.545, .30+j*.275),(3.05,.075,.13),teal,.025)
    box(house,"Terminal fascia",(4.28,21.53,3.73),(6.64,.18,.69),teal,.09)
    lettering(house,"BAY TRAM DEPOT",(4.28,21.43,3.73),.435, paint("depot_letters","FFD9AA",1.17))
    for x in (5.34,6.1,6.86,7.62):
        box(house,"Depot glass panel",(x,21.62,1.81),(.57,.13,1.35),paint("glass"),.03)
        box(house,"Honey window streak",(x-.08,21.544,1.84),(.039,.024,1.11),cream)
    for x,y in ((-3.45,GATE_Y),(2.03,GATE_Y),(5.78,-9.0),(8.67,-9.0)):
        box(house,"Guard post",(x,y,.96),(.26,.26,1.92),teal,.035)
        box(house,"Guard post reflector",(x,y+.14,1.31),(.25,.024,.13),cream,.009)
    for x in (6.04,8.42):
        box(house,"Tram throat clearance standard",(x,-6.55,.99),(.10,.14,1.98),teal,.022)
        for j in range(5):
            box(house,"Tram throat warning band",(x,-6.55,1.16+.13*j),(.108,.148,.047),paint("marigold"),.007)
    gate = pivot(house,"Bascule depot barrier",(-3.42,GATE_Y,1.06))
    for i in range(15):
        box(house,"Striped security beam",(.169+.346*i,0,0),(.345,.15,.17),paint("car") if i%2 else cream,.013,gate)
    oval(house,"Red gate lamp",(1.74,GATE_Y+.17,1.66),(.126,.078,.115),paint("blocked_red","FF674F",1.67))
    box(house,"Road closure plate",(-2.18,GATE_Y+.22,.67),(1.64,.11,.43),ink,.045)
    lettering(house,"COAST ROAD",(-2.18,GATE_Y+.285,.67),.18,cream,(math.pi/2,0,math.pi))
    # Route and ramp use the same path and elevation as the wheel contact calculation.
    track = layer(scene,"03 | Tram junction, maintenance ramp and tunnel")
    road_ribbon(track,"Continuous tram lane",route,0,route.lengths[-1],3.60,.025,paint("asphalt"))
    first,last=route.at_y(5),route.at_y(-35.7)
    for side in (-1,1):
        offsets=[cross_section(route,first+(last-first)*i/140,.705*side,.063) for i in range(141)]
        stroke(track,"Polished tram rail",offsets,.025,paint("rail_teal","A0B4BB"))
    for i in range(round((last-first)/.98)):
        s=first+i*.98
        point=cross_section(route,s,0,.042)
        a,b=route.sample(s-.25),route.sample(s+.25)
        tie=box(track,"Tram sleeper",point,(1.65,.097,.032),paint("tie_paint","75606F"))
        tie.rotation_euler.z=math.atan2(b[0]-a[0],a[1]-b[1])
    # Elevated slab and piers under the approach show where the vehicle is supported.
    riser=route.at_y(-11.2)
    roof=route.at_y(-36.5)
    for side in (-1,1):
        top=[cross_section(route,riser+(roof-riser)*i/90,side*1.80,.019) for i in range(91)]
        vertices=[v+Vector((0,0,z)) for v in top for z in (0,-.34)]
        mesh(track,"Ramp edge fascia",vertices,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(90)],[teal])
        points=[cross_section(route,riser+(roof-riser)*i/90,side*1.77,.83) for i in range(91)]
        stroke(track,"Ramp handrail",points,.041,teal)
        for i in range(11):
            s=riser+(roof-riser)*i/10
            a,b=(cross_section(route,s,side*1.77,lift) for lift in (.05,.84))
            tube(track,"Ramp guardrail stanchion",a,b,.043,.043,teal,sides=8)
    for y in (-17.3,-22.6,-27.8,-33.4):
        grade=road_height(y)
        box(track,"Concrete ramp pier",(7.23,y,grade*.5-.19),(1.46,1.34,grade+.32),paint("concrete"),.07)
        box(track,"Ramp pier cap",(7.23,y,grade-.26),(3.48,1.58,.34),teal,.07)
    tunnel(track)
    return gate,currents


def tunnel(group):
    concrete=paint("tunnel_shell","7D7795")
    trim=paint("tunnel_cell","8CB5B7")
    light=paint("tunnel_light","FFE0AC",1.75)
    for y in (-16.7,-18.2,-19.7,-21.2,-22.7,-24.2,-25.7,-27.2,-28.7):
        g=road_height(y)
        angle=-math.atan((road_height(y-.2)-road_height(y+.2))/.4)
        roof=box(group,"Tunnel roof panel",(7.23,y,g+3.16),(3.99,1.59,.26),concrete,.055)
        roof.rotation_euler.x=angle
        for x in (5.42,9.04):
            side=box(group,"Tunnel wall panel",(x,y,g+1.60),(.29,1.60,3.24),concrete,.045)
            side.rotation_euler.x=angle
            box(group,"Tunnel wall route stripe",(x+(.156 if x<7 else -.156),y,g+1.23),(.040,1.43,.118),trim,.015).rotation_euler.x=angle
        box(group,"Amber tunnel practical",(7.23,y,g+2.998),(1.18,.106,.044),light,.011)
    y=-15.85
    g=road_height(y)
    for x in (5.31,9.15):
        box(group,"Tunnel portal post",(x,y,g+1.48),(.48,.53,3.05),trim,.05)
    box(group,"Portal lintel",(7.23,y,g+3.19),(4.23,.54,.50),trim,.055)
    lettering(group,"SERVICE TUNNEL",(7.23,y+.282,g+3.19),.25,paint("ink"),(math.pi/2,0,math.pi))


def flood(scene):
    group=layer(scene,"04 | Flooded coast road and drift foam")
    fill=paint("flood_shadow","57869E",1)
    foamy=paint("flood_glint","A1C5C7",1)
    grout=paint("concrete")
    box(group,"Flooded coast street",(-1.95,-15.9,.10),(7.15,31.7,.215),fill,.084)
    box(group,"Right flood curb",(1.72,-16.9,.103),(.25,29.45,.20),grout,.036)
    box(group,"Left flood curb",(-5.68,-16.9,.103),(.25,29.45,.20),grout,.036)
    warning=paint("flood_lamp","FFAA64",1.4)
    for j in range(7):
        y=-2.2-j*3.0
        for x in (-5.36,1.35):
            tube(group,"Traffic bollard",(x,y,.13),(x,y,1.18),.065,.047,paint("teal"),sides=9)
            oval(group,"Flood alert bollard bulb",(x,y,1.20),(.071,.075,.084),warning)
    rng=random.Random(83)
    streaks=[]
    for i in range(74):
        x,y=rng.uniform(-5.15,1.28),rng.uniform(-31,-.3)
        length=rng.uniform(.16,.94)
        ripple=stroke(group,"River surface foam",[(-.18,0,0),(0,-length*.21,0),(.122,-length*.73,0),(.15,-length,0)],
                      rng.uniform(.009,.028),foamy)
        ripple.location=(x,y,.217+(i%4)*.00055)
        streaks.append((ripple,x,y))
    return streaks


def relay(scene):
    group=layer(scene,"05 | Hilltop relay and plug-in cabinet")
    teal,cream,ink=paint("teal"),paint("cream"),paint("ink")
    box(group,"Relay operations hut",(10.58,-44.1,7.18),(3.88,3.86,2.86),paint("relay_coral","C98086"),.15)
    box(group,"Relay roof",(10.58,-44.10,8.64),(4.13,4.06,.24),cream,.062)
    box(group,"Relay sign strip",(10.58,-42.15,8.22),(3.60,.18,.47),teal,.054)
    lettering(group,"HILLTOP RELAY",(10.58,-42.041,8.23),.32,cream,(math.pi/2,0,math.pi))
    for x in (9.67,11.49):
        box(group,"Hut smoked glass",(x,-42.145,7.39),(.75,.18,.81),paint("glass"),.042)
    x,y,z=SLOT
    box(group,"Battery terminal stand",(x,y-.26,6.18),(.88,.61,.87),teal,.09)
    # The slot is open geometry, with guides left and right. It has no opaque face.
    for side in (-1,1):
        box(group,"Battery slot guide",(x+side*.333,y-.19,z+.156),(.091,.63,.37),cream,.023)
    box(group,"Battery cabinet backplate",(x,y-.53,z+.17),(.77,.11,.43),ink,.049)
    box(group,"Battery tray shelf",(x,y-.14,z-.029),(.72,.72,.058),teal,.016)
    box(group,"Terminal status panel",(x,y-.23,z+.414),(.86,.31,.13),teal,.021)
    signal=paint("terminal_go","A9E6B0",1.25)
    oval(group,"Powered cabinet indicator",(x+.24,y-.067,z+.417),(.045,.022,.041),signal)
    box(group,"Countdown inset",(x-.11,y-.045,z+.420),(.28,.03,.109),ink,.012)
    lettering(group,"01",(x-.11,y-.023,z+.419),.102,signal,(math.pi/2,0,math.pi))
    for postx,posty in ((9.73,-44.16),(11.39,-44.16),(10.56,-43.0)):
        top=(10.57+(postx-10.57)*.16,-43.6+(posty+43.6)*.16,14.54)
        tube(group,"Mast lattice upright",(postx,posty,8.67),top,.049,.038,teal)
    for k in range(7):
        h=8.75+k*.79
        size=1-(h-8.67)/6.86
        top=.16+size*.84
        a=(10.57-.83*top,-44.16,h)
        b=(10.57+.82*top,-44.16,h+.74)
        tube(group,"Antenna cross brace",a,b,.033,.030,teal,sides=8)
        tube(group,"Antenna cross brace",(a[0],a[1],h+.74),(b[0],b[1],h),.033,.030,teal,sides=8)
    for angle in (.15,2.23,4.26):
        x,y,z=RELAY_BEACON
        end=(x+.72*math.cos(angle),y+.72*math.sin(angle),z-.43)
        tube(group,"Radio dipole",(x,y,z-.46),end,.024,.018,cream)
    beacon=paint("red_beacon","FF8B70",1.60)
    oval(group,"Blinking relay beacon",RELAY_BEACON,(.165,.162,.147),beacon)
    return beacon.node_tree.nodes.get("Emission").inputs["Strength"],signal.node_tree.nodes.get("Emission").inputs["Strength"]


def utility_truck(scene):
    group=layer(scene,"06 | Bay Utility 08 pickup and wheel rig")
    body=pivot(group,"Bay Utility Eight",(0,0,0))
    gold=paint("utility_amber","D99555")
    highlight=paint("utility_flare","F2BA75")
    dark=paint("ink")
    cream,chrome,teal=paint("cream"),paint("chrome"),paint("teal")

    profile=[(-2.17,.39),(-1.74,.39),(-1.66,.54),(-1.50,.74),(-1.27,.80),(-1.04,.74),
             (-.88,.56),(-.80,.39),(.80,.39),(.88,.55),(1.04,.74),(1.27,.80),(1.50,.74),
             (1.66,.54),(1.74,.39),(2.06,.39),(2.08,.91),(1.83,1.01),(-1.89,1.01),(-2.19,.90)]
    count=len(profile)
    for side in (1,-1):
        outer=[(side*(.925-.14*max(0,abs(y)-1.6)),y,z) for y,z in profile]
        inner=[(x-side*.14,y,z) for x,y,z in outer]
        faces=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
        faces.extend((j,j+count,(j+1)%count+count,(j+1)%count) for j in range(count))
        panel=mesh(group,"Arched quarter panel",outer+inner,
                   faces if side>0 else [tuple(reversed(face)) for face in faces],[gold],parent=body)
        bevel=panel.modifiers.new("Rounded cab stamping","BEVEL")
        bevel.width,bevel.segments=.042,2
        box(group,"Inset door",(side*.909,-.23,1.06),(.105,1.30,.54),gold,.063,body)
        box(group,"Utility door stripe",(side*.967,-.21,1.07),(.030,1.21,.155),teal,.019,body)
        box(group,"Door handle",(side*.966,.28,1.24),(.037,.16,.037),dark,.012,body)
        lettering(group,"08",(side*.989,-.23,1.06),.16,cream,
                  (math.pi/2,0,side*math.pi/2),body)
        # Cab rails leave an open line of sight to the driver and steering wheel.
        stroke(group,"A-pillar",[(side*.86,-.88,1.13),(side*.78,-.55,2.00)],.047,dark,body)
        stroke(group,"B-pillar",[(side*.88,.45,1.13),(side*.79,.47,2.01)],.059,gold,body)
        stroke(group,"Side roof rain gutter",[(side*.828,-.60,2.025),(side*.834,.52,2.025)],.036,highlight,body)
        stroke(group,"Mirror stalk",[(side*.893,-.64,1.28),(side*1.027,-.72,1.318)],.028,dark,body)
        box(group,"Rounded rear-view mirror",(side*1.064,-.73,1.34),(.117,.158,.104),dark,.034,body)
        box(group,"Mirror glass",(side*1.065,-.639,1.34),(.085,.022,.074),chrome,.023,body)
        for yy in (.83,1.74):
            box(group,"Pickup bed cargo rail",(side*.707,yy,1.01),(.073,.058,.32),dark,.02,body)
        tube(group,"Pickup bed rail",(side*.707,.72,1.15),(side*.707,1.91,1.15),.035,.035,teal,body)
        box(group,"Rear tail lamp",(side*.682,2.109,.78),(.242,.053,.128),paint("tail_light","F78D68",1.06),.022,body)
        box(group,"Headlight housings",(side*.662,-2.199,.812),(.325,.063,.177),dark,.033,body)
        box(group,"Ivory projector headlamp",(side*.662,-2.241,.816),(.278,.039,.121),paint("utility_headlamp","FFE7BD",1.26),.027,body)
        box(group,"Work seat back",(side*.438,.392,1.26),(.448,.21,.603),teal,.083,body)

    box(group,"Underbody",(0,0,.49),(1.55,3.96,.214),dark,.084,body)
    box(group,"Light utility hood",(0,-1.48,.97),(1.66,1.22,.208),highlight,.079,body)
    box(group,"Hood inset",(0,-1.53,1.08),(.88,.63,.044),gold,.034,body)
    box(group,"Cab floor",(0,-.13,.75),(1.67,1.21,.14),dark,.084,body)
    box(group,"Cab roof",(0,-.067,2.059),(1.70,1.21,.139),highlight,.057,body)
    box(group,"Cab dashboard",(0,-.741,1.19),(1.61,.212,.208),dark,.063,body)
    stroke(group,"Windscreen lip",[(-.86,-.82,1.15),(.86,-.82,1.15)],.040,chrome,body)
    stroke(group,"Windshield header",[(-.80,-.58,2.009),(.80,-.58,2.009)],.038,chrome,body)
    box(group,"Pickup cargo bay full floor",(0,1.30,.765),(1.60,1.43,.157),teal,.051,body)
    box(group,"Tailgate",(0,2.022,.868),(1.70,.158,.366),gold,.057,body)
    box(group,"Tailgate paint stripe",(0,2.108,.923),(1.32,.025,.109),teal,.017,body)
    box(group,"Rear bumper",(0,2.137,.475),(1.86,.17,.14),dark,.039,body)
    box(group,"Front bumper",(0,-2.227,.492),(1.85,.16,.14),dark,.039,body)
    box(group,"Grille",(0,-2.191,.774),(.89,.059,.161),dark,.031,body)
    for slot in (-.268,-.13,0,.13,.268):
        box(group,"Grille slot",(slot,-2.226,.774),(.073,.029,.087),chrome,.011,body)
    box(group,"Plate surround",(0,-2.32,.516),(.36,.023,.097),cream,.012,body)
    lettering(group,"BAY-08",(0,-2.337,.515),.074,dark,parent=body)
    wloc=(-.445,-.524,1.319)
    wheel=pivot(group,"Steering wheel rim control",wloc,body)
    ring=[(.166*math.cos(i*math.tau/44),0,.165*math.sin(i*math.tau/44)) for i in range(45)]
    stroke(group,"Steering wheel rim",ring,.025,dark,wheel)
    for yy in (-.028,.028):
        box(group,"Steering hub spoke",(0,yy,0),(.267,.029,.033),chrome,.012,wheel)
    box(group,"Radio body",(.18,-.636,1.231),(.31,.13,.103),teal,.025,body)
    radio=paint("radio_dial","ABDEB3",1.14)
    box(group,"Radio channel display",(.173,-.563,1.241),(.166,.023,.043),radio,.009,body)
    wheels=[]
    for y in (-AXLE,AXLE):
        for side in (-1,1):
            steering=pivot(group,"Wheel steering pivot",(side*TRACK,y,TIRE_RADIUS),body)
            tire=pivot(group,"Distance-driven wheel spin",(0,0,0),steering)
            wheels.append((steering,tire,side,y<0))
            tube(group,"Rounded tire shoulder",(-.145,0,0),(.145,0,0),TIRE_RADIUS,TIRE_RADIUS,
                 paint("mission_tread","29283B"),tire,sides=32)
            tube(group,"Sidewall raised lip",(side*.140,0,0),(side*.156,0,0),.328,.321,dark,tire,sides=32)
            tube(group,"Pressed steel rim",(side*.149,0,0),(side*.163,0,0),.272,.265,chrome,tire,sides=30)
            tube(group,"Steely inset rim",(side*.163,0,0),(side*.169,0,0),.220,.212,teal,tire,sides=26)
            for i in range(6):
                theta=i*math.tau/6
                spoke=box(group,"Wheel stamped spoke",(side*.176,-.122*math.sin(theta),.122*math.cos(theta)),
                          (.021,.062,.163),cream,.011,tire)
                spoke.rotation_euler.x=theta
            tube(group,"Chrome center cap",(side*.169,0,0),(side*.185,0,0),.068,.062,chrome,tire,sides=18)
    return body,wheels,wheel,radio.node_tree.nodes.get("Emission").inputs["Strength"]


def battery_prop(scene):
    group=layer(scene,"07 | Relay battery and terminals")
    root=pivot(group,"Cell B08 transferable battery",(0,0,0))
    teal=paint("battery_body","5CAEB2")
    light=paint("battery_lamp","BDEAE0",1.50)
    grip=paint("ink")
    box(group,"Battery case",(0,0,.149),(.548,.334,.298),teal,.052,root)
    box(group,"Rugged battery cap",(0,0,.281),(.569,.353,.068),grip,.023,root)
    for x in (-.174,.174):
        box(group,"Copper quick connector",(x,-.190,.153),(.104,.091,.116),paint("marigold"),.017,root)
        box(group,"Battery rubber foot",(x,0,.005),(.098,.36,.071),grip,.025,root)
    tube(group,"Handle grip left",(-.098,.009,.308),(-.098,.009,.397),.021,.021,grip,root)
    tube(group,"Handle grip right",(.098,.009,.308),(.098,.009,.397),.021,.021,grip,root)
    tube(group,"Battery carry grip",(-.102,.009,.397),(.102,.009,.397),.029,.029,grip,root)
    box(group,"Battery indicator strip",(0,.180,.181),(.304,.025,.063),light,.014,root)
    lettering(group,"B08",(0,.191,.087),.093,paint("cream"),(math.pi/2,0,math.pi),root)
    return root
