"""Three modular Coastal City sets. Fronts face -Y, and floors start at Z=0."""

import math
import random
from dataclasses import dataclass

from city_style import box, lettering, mesh, oval, paint, palm, pivot, stroke, tube


@dataclass(frozen=True)
class Location:
    key: str
    name: str
    description: str
    build: object
    camera: tuple
    target: tuple
    lens: int


def instance(group, asset, name, where, turn=0):
    placement=pivot(group,name,where)
    placement.instance_type="COLLECTION"
    placement.instance_collection=asset
    placement.rotation_euler.z=turn
    return placement


def shop_lettering(group,name,loc,span,base):
    x,y,z=loc
    paint_white=paint("practical sign pale","FFE8B6",1.17)
    box(group,f"{name} sign case",loc,(span,.25,.74),base,.105)
    for dz in (-.279,.279):
        stroke(group,"Marquee edge neon",[(x-span*.449,y-.136,z+dz),(x+span*.449,y-.136,z+dz)],.026,
               paint("sign_cool",glow=1.45))
    lettering(group,name,(x,y-.15,z-.005),.44,paint_white)


def water(group,center,size,seed):
    surface=paint("canal azure","578A9E",1.0)
    pale=paint("painted wake line","A3C7C5",1.0)
    box(group,"Shaded water plane",center,size,surface)
    rng=random.Random(seed)
    x,y,z=center
    for i in range(58):
        cx=x+rng.uniform(-size[0]*.44,size[0]*.44)
        cy=y+rng.uniform(-size[1]*.44,size[1]*.44)
        length=rng.uniform(.19,.77)
        top=z+size[2]/2+.005
        stroke(group,"Broken water glint",[(cx-length,cy,top),(cx,cy+.028,top),(cx+.62*length,cy+.017,top)],
               rng.uniform(.009,.025),pale)


def turn_hinge(group,name,hinge,width,height,side):
    gold,teal=paint("chrome"),paint("teal")
    root=pivot(group,f"CONTROL | {name}",hinge)
    x=width*.5*side
    box(group,"Door handle rail",(x,0,height*.52),(width,.075,.076),teal,.026,root)
    for ox in (.04*side,(width-.04)*side):
        box(group,"Door upright",(ox,0,height/2),(.059,.085,height),teal,.014,root)
    for z in (.043,height-.043):
        box(group,"Door transom",(x,0,z),(width,.085,.077),teal,.017,root)
    tube(group,"Pull handle",((width-.18)*side,-.044,.92),((width-.18)*side,-.044,1.20),
         .020,.020,gold,root,sides=10)
    root.rotation_euler.z=-1.02*side
    return root


def arcade_set(group,props):
    cream,teal,ink=paint("cream"),paint("teal"),paint("ink")
    shell=paint("arcade apricot plaster","DA918B")
    floor=paint("arcade plum floor","686184")
    stone=paint("boardwalk concrete","CCA59D")
    box(group,"Boardwalk arcade base",(0,2.52,-.19),(18.3,15.2,.38),stone,.11)
    # The front opening leads into a real room, with clear interior floor and ceiling clearance.
    box(group,"Arcade interior subfloor",(0,4.30,.01),(10.98,7.25,.045),floor)
    for side in (-1,1):
        box(group,"Arcade outer side wall",(side*5.49,4.36,1.91),(.25,7.38,3.82),shell,.058)
        box(group,"Corner deco tower",(side*5.20,.618,2.13),(.58,.46,4.26),teal,.09)
        for i in range(5):
            box(group,"Corner deco pinstripe",(side*(5.02+.087*i),.376,2.235),(.024,.032,3.10),cream,.006)
        box(group,"Front display wall",(side*3.79,.648,1.08),(2.79,.22,2.16),shell,.058)
        box(group,"Rounded shop window trim",(side*3.73,.518,1.56),(2.48,.13,1.31),teal,.084)
        box(group,"Violet frontage glass",(side*3.73,.447,1.56),(2.28,.032,1.14),paint("arcade glass","718AA6"),.053)
        for j in range(3):
            x=side*3.73+(j-1)*.72
            tube(group,"Cream window mullion",(x,.429,1.016),(x,.429,2.103),.019,.019,cream,sides=8)
        for j in range(2):
            x=side*3.73-.74+.72*j
            stroke(group,"Glass reflected sky",[(x,.425,1.18),(x+.48,.425,1.93)],.022,paint("arcade glass reflection","9EA8C0"))
        box(group,"Art Deco plaster spandrel",(side*3.78,.660,2.56),(2.83,.23,.81),shell,.055)
        box(group,"Back wall arcade casing",(side*3.78,7.95,1.94),(3.39,.22,3.73),shell,.035)
        for j in range(11):
            y=.95+j*.61
            box(group,"Interior tile strip",(side*1.99,y,.041),(.106,.59,.014),cream if j%2 else teal)
        for j in range(4):
            instance(group,props["arcade"],f"Arcade cabinet row {side}:{j+1}",(side*(3.0+.63*(j%2)),2.22+j*1.22,.034),
                     side*(-math.pi/2+.12*(j%2)))
    box(group,"Arcade back wall center",(0,7.95,1.94),(4.10,.26,3.85),paint("arcade back wall","897991"),.038)
    box(group,"Arcade roof block",(0,4.30,3.96),(11.25,7.58,.32),shell,.055)
    for z,span in ((3.68,11.43),(4.19,11.33),(4.38,10.98)):
        box(group,"Stacked roof cornice",(0,4.26,z),(span,7.77,.15),cream,.037)
    box(group,"Main entrance lintel",(0,.625,2.75),(4.30,.35,.55),teal,.05)
    for x in (-2.22,2.22):
        box(group,"Door portal jamb",(x,.631,1.34),(.197,.37,2.69),teal,.034)
    turn_hinge(group,"Left arcade door",(-2.103,.608,.039),1.09,2.02,1)
    turn_hinge(group,"Right arcade door",(2.103,.608,.039),1.09,2.02,-1)
    shop_lettering(group,"PELICAN ARCADE",(0,.266,3.371),6.75,ink)
    for i in range(6):
        box(group,"Marquee bracket spotlight",(-2.91+i*1.17,.435,2.894),(.159,.154,.087),paint("sign",glow=1.36),.02)
    for j in range(5):
        y=1.45+j*1.34
        box(group,"Warm hanging fluorescent",(0,y,3.732),(3.50,.16,.045),paint("arcade room light","F4CF9E",1.7),.014)
    for row in range(9):
        for i in range(7):
            if (row+i)%2==0:
                box(group,"Checked entry tile",(-1.40+.47*i,.82+row*.526,.042),(.453,.509,.012),paint("arcade entry tile","9685A7"))
    for i,x in enumerate((-5.63,4.39)):
        instance(group,props["vending"],f"Boardwalk soda {i+1}",(x,-.133,0),(-.14 if i else .08))
    for x in (-7.20,6.54):
        box(group,"Corner terrazzo planter",(x,-2.51,.28),(1.49,1.31,.55),teal,.075)
        palm(group,(x,-2.51,.56),4.64,.48 if x<0 else -.53,.61)
    for y in (-1.48,-2.41,-3.09):
        stroke(group,"Inlaid art deco apron stripe",[(-4.98,y,.008),(4.98,y,.008)],.023,cream)
    for x in (-1.13,1.13):
        tube(group,"Entry brass bollard",(x,-.705,.02),(x,-.705,.74),.049,.042,cream,sides=12)


def marina_set(group,props):
    ink,cream,teal=paint("ink"),paint("cream"),paint("teal")
    wood=paint("sun bleached dock planks","AB828B")
    water(group,(-5.54,2.0,-.55),(11.80,20,.22),32)
    box(group,"Marina workshop concrete apron",(5.35,3.14,-.19),(10.24,15.1,.38),paint("concrete"),.051)
    for j in range(33):
        y=-5.37+j*.488
        box(group,"Overwater planked jetty",(-.945,y,-.090),(2.28,.478,.18),wood,.017)
        for x in (-2.017,.103):
            oval(group,"Dock plank nail",(x,y,.006),(.019,.019,.006),teal)
    for y in (-4.79,-1.61,1.18,4.14,7.06,9.75):
        tube(group,"Dock bollard",(-2.16,y,-.74),(-2.16,y,.76),.134,.127,wood,sides=14)
        tube(group,"Painted bollard cap",(-2.16,y,.69),(-2.16,y,.78),.142,.136,cream,sides=14)
        oval(group,"Dock fender",(-2.242,y+.48,-.18),(.102,.16,.20),ink)
    building=paint("marina stucco","6EA6A8")
    box(group,"Workshop left pillar",(1.13,2.86,1.50),(.67,.95,3.0),building,.069)
    box(group,"Workshop right service bay",(7.05,4.98,1.63),(3.86,5.25,3.23),building,.081)
    box(group,"Workshop left wall",(.920,5.07,1.47),(.23,4.86,2.93),building,.048)
    box(group,"Workshop rear wall",(3.16,7.55,1.54),(4.66,.25,3.08),building,.056)
    box(group,"Open garage rear counter",(3.25,7.00,.59),(3.69,.64,1.18),paint("marina worktop","815C71"),.055)
    box(group,"Workshop roof",(4.82,5.10,3.25),(8.15,5.43,.37),cream,.098)
    box(group,"Garage beam",(3.22,2.62,2.87),(4.36,.31,.39),teal,.048)
    for i in range(5):
        box(group,"Rolled shutter slat",(3.12,2.90,2.65-.063*i),(4.07,.076,.032),cream,.010)
    shop_lettering(group,"BLUE CURRENT",(4.80,2.24,3.277),5.47,ink)
    box(group,"Workshop department sign",(7.05,2.212,2.513),(3.11,.151,.37),teal,.041)
    lettering(group,"MARINA WORKSHOP",(7.05,2.128,2.514),.208,cream)
    for x in (5.87,8.34):
        box(group,"Workshop tinted window",(x,2.304,1.492),(1.00,.081,.94),paint("glass"),.051)
        box(group,"Window warm visor",(x,2.24,2.031),(1.16,.27,.107),cream,.027)
    for j in range(4):
        y=3.25+1.03*j
        box(group,"Garage overhead light bar",(3.32,y,3.043),(2.78,.14,.035),paint("marina practical","FFD5AA",1.50),.012)
    box(group,"Service bay pegboard",(4.22,7.378,1.79),(1.88,.075,.78),paint("marina pegboard","BC9B91"),.032)
    for x in (3.66,3.98,4.34,4.64,4.86):
        stroke(group,"Pegboard spanner",[(x,7.326,2.02),(x+.093,7.326,1.96),(x+.032,7.326,1.86),
                                        (x-.045,7.326,1.63)],.026,ink)
    hose=[(5.19+.24*math.cos(i*math.tau/38),2.251,.77+.26*math.sin(i*math.tau/38)) for i in range(39)]
    stroke(group,"Coil of dock hose",hose,.036,paint("rubber hose","3D4F69"))
    for i in range(6):
        x=1.67+i*.58
        box(group,"Yard floor warning dash",(x,1.971,.012),(.35,.105,.020),paint("marigold"))
    for i,(x,y) in enumerate(((.68,6.99),(1.31,6.02),(6.26,5.17),(8.30,1.13))):
        crate=paint("marina crate",("AD7F79","B89172","786D8D")[i%3])
        box(group,"Raised storage crate",(x,y,.25),(.69,.55,.49),crate,.048)
        for stripe in (-.223,.223):
            box(group,"Corner crate slat",(x+stripe,y-.284,.26),(.086,.044,.42),cream,.01)
    crane=pivot(group,"CONTROL | Dock crane slew",(-.135,6.16,.0))
    tube(group,"Dock crane mast",(0,0,.18),(0,0,3.07),.118,.107,teal,crane,sides=14)
    stroke(group,"Crane jib",[(0,0,2.98),(-1.03,0,3.16),(-2.50,0,3.16)],.065,paint("marigold"),crane)
    tube(group,"Crane brace",(0,0,2.15),(-1.641,0,3.139),.044,.040,cream,crane,sides=9)
    line=pivot(group,"CONTROL | Dock crane hook",(-2.49,0,3.16),crane)
    tube(group,"Hoist cable",(0,0,0),(0,0,-1.31),.017,.017,ink,line,sides=9)
    stroke(group,"Curved painted hook",[(0,0,-1.27),(-.097,0,-1.38),(-.110,0,-1.51),(0,0,-1.58),(.092,0,-1.51)],
           .033,cream,line)
    box(group,"Crane deck foot",(-.136,6.16,.123),(.57,.57,.244),ink,.058)
    instance(group,props["scooter"],"Parked mint dock scooter",(3.07,-1.48,0),-.23)
    instance(group,props["cart"],"Parked workshop tool cart",(2.14,3.18,0),math.pi-.25)
    instance(group,props["vending"],"Dockside drink machine",(8.40,1.94,0),.085)
    palm(group,(9.58,8.21,0),5.53,.62,.65)


def pool_outline(z):
    result=[]
    for i in range(64):
        angle=i*math.tau/64
        # The offset halfway along the pool gives it the characteristic kidney bend.
        x=3.00*math.cos(angle)
        y=1.62*math.sin(angle)-.57+.53*math.cos(angle)**2
        result.append((x,y,z))
    return result


def pool_set(group,props):
    cream,teal,ink=paint("cream"),paint("teal"),paint("ink")
    tile=paint("pool terrazzo","C1A09D")
    pool=paint("vista pool water","66B1B8",1.0)
    gap=pool_outline(.020)
    # Connect the inner pool rim to an outer rectangular walk. The pool stays below it.
    boundary=[]
    for x,y,_ in gap:
        v=y+.57
        gain=1/max(abs(x)/7.0,abs(v)/4.67)
        boundary.append((x*gain,v*gain-.57,.020))
    deck=mesh(group,"Continuous pool deck with true opening",gap+boundary,
              [(i,i+64,(i+1)%64+64,(i+1)%64) for i in range(64)],[tile])
    thickness=deck.modifiers.new("Pool deck slab thickness","SOLIDIFY")
    thickness.thickness=.165
    mesh(group,"Inset pool water",pool_outline(-.11),[tuple(range(64))],[pool])
    wall=pool_outline(-.17)
    mesh(group,"Tiled pool inner wall",gap+wall,
         [(i,(i+1)%64,(i+1)%64+64,i+64) for i in range(64)],[paint("pool tile edge","6D9CB1")])
    stroke(group,"Rounded ivory pool coping",gap+[gap[0]],.085,cream)
    for x,y in ((-1.54,.24),(-.78,-.49),(.14,-1.29),(.91,.24),(1.49,-.15),(2.13,-.36)):
        stroke(group,"Water ripple caustic",[(x-.38,y,-.100),(x,y+.06,-.100),(x+.41,y-.079,-.100)],.018,
               paint("pool ripple","A8D2CF",1.0))
    for x in (-.76,-.39):
        stroke(group,"Pool ladder chrome rail",[(x,-2.65,.01),(x,-2.57,.72),(x,-2.34,.78),(x,-2.15,.19),(x,-2.08,-.25)],.030,
               paint("chrome"))
    for z in (-.03,-.17):
        tube(group,"Pool ladder tread",(-.77,-2.105,z),(-.38,-2.105,z),.028,.028,cream,sides=12)
    exterior=paint("motel coral stucco","D38B91")
    box(group,"Courtyard rear promenade",(0,5.46,-.095),(14.18,3.33,.23),tile,.071)
    box(group,"Motel rear block",(0,7.62,3.19),(13.84,3.83,6.38),exterior,.14)
    for floor in (0,1):
        for i in range(5):
            x=-5.46+i*2.25
            z=.04+floor*2.91
            box(group,"Motel unit teal door frame",(x,5.653,z+1.16),(.89,.15,2.25),teal,.052)
            box(group,"Motel unit painted door",(x,5.555,z+1.132),(.73,.056,2.10),paint("motel turquoise door","548F9B"),.042)
            box(group,"Motel brushed door handle",(x+.24,5.514,z+1.061),(.029,.027,.184),cream,.013)
            lettering(group,str(103+floor*100+i),(x,5.520,z+1.74),.141,cream)
            box(group,"Motel broad window surround",(x+1.11,5.62,z+1.39),(1.13,.18,1.03),cream,.061)
            box(group,"Motel dusk window",(x+1.11,5.514,z+1.39),(.989,.036,.88),paint("motel window","8DA0BA"),.044)
            stroke(group,"Window blind trim",[(x+.67,5.49,z+1.66),(x+1.55,5.49,z+1.66)],.015,teal)
    box(group,"Full length balcony floor",(0,4.989,2.90),(13.90,1.48,.21),teal,.055)
    box(group,"Bright balcony edge",(0,4.224,2.935),(14.01,.11,.145),cream,.031)
    for x in (-6.7,-5.55,-4.4,-3.25,-2.10,-.95,.2,1.35,2.50,3.65,4.8):
        tube(group,"Balcony railing post",(x,4.28,3.00),(x,4.28,3.98),.034,.034,teal,sides=10)
    for z in (3.33,3.70,3.98):
        tube(group,"Long balcony handrail",(-6.84,4.278,z),(5.21,4.278,z),.034,.034,teal,sides=10)
    for i in range(15):
        y=-.55+i*.325
        z=.105+i*.193
        box(group,"Outdoor access stair tread",(6.18,y,z),(1.21,.39,.160),teal,.023)
        if i%3==0:
            tube(group,"Stair rail stanchion",(6.80,y,z),(6.80,y,z+.9),.032,.032,cream,sides=9)
    stroke(group,"Continuous stair rail",[(6.80,-.64,.99),(6.80,3.996,3.82),(6.80,4.387,3.94)],.039,cream)
    for z,depth in ((6.35,4.08),(6.52,4.22),(6.68,3.68)):
        box(group,"Motel painted roof bands",(0,7.53,z),(14.03,depth,.144),cream,.033)
    shop_lettering(group,"VISTA MOTEL",(0,5.40,5.88),5.11,teal)
    for x,y,heading in ((-4.74,-2.04,.19),(-4.38,-.51,.57),(4.49,-2.59,-.26),(4.13,-.971,-.17)):
        instance(group,props["lounger"],"Canvas pool lounger",(x,y,.027),heading)
    instance(group,props["umbrella"],"West striped parasol",(-5.13,.91,.027))
    instance(group,props["umbrella"],"East striped parasol",(4.91,.49,.027),.14)
    instance(group,props["vending"],"Poolside drink machine",(-5.98,4.02,.024),.13)
    for x,y,h in ((-6.52,2.91,5.51),(5.82,-3.85,3.56),(-5.98,-4.31,4.92)):
        palm(group,(x,y,.02),h,-.51 if x>0 else .61,.43)
    safety=pivot(group,"CONTROL | Pool rescue ring",(3.52,3.77,1.18))
    ring=[(.26*math.cos(i*math.tau/56),0,.26*math.sin(i*math.tau/56)) for i in range(57)]
    stroke(group,"Pool ring body",ring,.068,paint("car"),safety)
    for seat in range(4):
        a=seat*math.tau/4
        stripe=[(.257*math.cos(a+t*.051),-.005,.257*math.sin(a+t*.051)) for t in range(-3,4)]
        stroke(group,"Cream lifering band",stripe,.071,cream,safety)
    tube(group,"Lifering stand upright",(3.52,3.817,0),(3.52,3.817,1.47),.043,.043,teal,sides=10)


LOCATIONS=(
    Location("arcade","Pelican Boardwalk Arcade","Art Deco arcade front, open door pivots and furnished game room.",
             arcade_set,(11.9,-15.1,7.03),(0,2.03,2.07),39),
    Location("marina","Blue Current Marina Workshop","Open service bay, wheeled props, planked dock and swivel crane.",
             marina_set,(-10.11,-13.30,8.15),(2.74,2.52,1.42),42),
    Location("pool","Vista Motel Pool Deck","Kidney-shaped pool, balconies, stairs, loungers and movable pool props.",
             pool_set,(10.86,-13.47,9.77),(0,2.52,2.68),38),
)
