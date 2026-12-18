"""Hand-built, individually appendable Coastal City props."""

import math
from dataclasses import dataclass

from city_style import box, lettering, mesh, oval, paint, pivot, stroke, tube


@dataclass(frozen=True)
class Prop:
    key: str
    name: str
    description: str
    build: object


def arcade(group):
    teal=paint("sea arcade shell","5A8D9B")
    cream,ink=paint("cream"),paint("ink")
    glow=paint("arcade display","88D9CD",1.3)
    # A side profile gives the control lip, slanted display and marquee distinct planes.
    profile=[(-.29,0),(.245,0),(.248,1.66),(-.165,1.66),(-.258,1.48),
             (-.238,1.31),(-.368,1.073),(-.445,.985),(-.341,.887),(-.289,.887)]
    n=len(profile)
    verts=[(side*.339,y,z) for side in (-1,1) for y,z in profile]
    edges=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    edges.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    cabinet=mesh(group,"Beveled arcade cabinet",verts,edges,[teal])
    rounder=cabinet.modifiers.new("Rounded cabinet edges","BEVEL")
    rounder.width,rounder.segments=.025,2
    box(group,"Marquee back plate",(0,-.208,1.542),(.605,.052,.156),ink,.026)
    lettering(group,"TIDE RUNNER",(0,-.240,1.55),.075,cream)
    for side in (-1,1):
        stroke(group,"Coral marquee trim",[(side*.292,-.257,1.477),(side*.292,-.257,1.614)],.012,
               paint("arcade accent","E5878C",1.45))
        stroke(group,"Side decal seam",[(side*.347,.19,.45),(side*.347,-.15,.84),(side*.347,-.10,1.29)],.025,cream)
    screen=box(group,"Angled screen bezel",(0,-.287,1.248),(.565,.046,.337),ink,.028)
    screen.rotation_euler.x=.405
    display=box(group,"Mint screen",(0,-.316,1.260),(.489,.014,.250),glow,.026)
    display.rotation_euler.x=.405
    for x,z,w in ((-.171,1.20,.076),(-.088,1.232,.091),(.009,1.271,.117),(.13,1.292,.074)):
        box(group,"Screen stair-step platform",(x,-.331+(z-1.26)*.37,z),(w,.010,.017),ink,.001)
    for x,z in ((-.086,1.268),(-.049,1.268),(-.050,1.298)):
        box(group,"Screen pilot pixel",(x,-.342+(z-1.26)*.37,z),(.032,.012,.030),cream)
    box(group,"Control panel",(0,-.347,1.032),(.638,.211,.073),cream,.018)
    stick=pivot(group,"CONTROL | Arcade joystick",(-.175,-.368,1.075))
    tube(group,"Joystick stem",(0,0,0),(0,0,.064),.010,.010,ink,stick,sides=9)
    oval(group,"Joystick ball",(0,0,.065),(.023,.025,.023),paint("car"),stick)
    for i,x in enumerate((.092,.156,.220)):
        button=pivot(group,f"CONTROL | Arcade button {i+1}",(x,-.387,1.073))
        tube(group,"Arcade button cap",(0,0,0),(0,0,.017),.022,.021,
             paint("arcade_button",("F2A27D","87C8BB","B2A0D1")[i]),button,sides=16)
    box(group,"Coin mechanism",(.130,-.305,.667),(.125,.034,.139),ink,.014)
    box(group,"Coin slot",(.125,-.324,.696),(.063,.013,.016),cream,.004)
    box(group,"Angled prize access panel",(-.020,-.306,.385),(.326,.043,.304),paint("teal"),.017)


def vending(group):
    pink=paint("soda coral","C67485")
    cream,ink=paint("cream"),paint("ink")
    box(group,"Chilled soda case",(0,.015,.922),(.90,.62,1.84),pink,.07)
    box(group,"Lower machine kick plate",(0,-.299,.158),(.83,.061,.166),ink,.024)
    box(group,"Soda sign",(0,-.314,1.590),(.790,.060,.319),cream,.033)
    lettering(group,"TIDE SODA",(0,-.352,1.586),.127,ink)
    box(group,"Product window recess",(-.105,-.303,1.131),(.546,.070,.501),ink,.03)
    for i in range(4):
        x=-.306+i*.126
        for j in range(2):
            tone=("F0AF74","86C4BD","C899CB","DD8593")[(i+j)%4]
            center=(x,-.351,1.019+.206*j)
            tube(group,"Displayed soda bottle",center,(x,-.351,center[2]+.111),.041,.040,
                 paint("soda_bottle",tone),sides=12)
            tube(group,"Bottle cap",(x,-.351,center[2]+.110),(x,-.351,center[2]+.126),.032,.030,cream,sides=12)
    for i in range(4):
        box(group,"Selector tile",(.284,-.326,1.183-.078*i),(.100,.036,.038),paint("sign_cool",glow=1.26),.006)
    door=pivot(group,"CONTROL | Soda dispensing flap",(0,-.330,.397))
    box(group,"Recessed dispenser",(0,.0,-.066),(.480,.047,.132),ink,.020,door)
    box(group,"Dispensing handle",(0,-.029,-.051),(.277,.027,.018),cream,.005,door)


def scooter(group):
    ink,cream=paint("ink"),paint("cream")
    green=paint("scooter mint enamel","72B7B1")
    chrome=paint("chrome")
    oval(group,"Rear scooter cowling",(0,.419,.648),(.276,.545,.277),green)
    oval(group,"Curved front apron",(0,-.412,.575),(.264,.154,.428),green)
    box(group,"Scooter deck",(0,-.022,.291),(.416,.871,.094),green,.039)
    for x in (-.142,0,.142):
        stroke(group,"Deck grip tape",[(x,.226,.343),(x,-.241,.343)],.016,ink)
    seat=pivot(group,"CONTROL | Scooter seat hinge",(0,.100,.842))
    oval(group,"Scooter quilted seat",(0,.257,.051),(.234,.398,.089),ink,seat)
    for i in range(4):
        point=.15+i*.128
        stroke(group,"Saddle piping",[(-.165,point,.102),(-.07,point,.137),(.07,point,.137),(.165,point,.102)],.009,
               paint("saddle_seam","74677E"),seat)
    fork=pivot(group,"CONTROL | Scooter steering",(0,-.616,.257))
    tube(group,"Steering column",(0,0,0),(0,.151,.810),.044,.041,chrome,fork)
    for x in (-.099,.099):
        tube(group,"Front fork stay",(x,.009,.026),(x,.042,.334),.033,.025,ink,fork)
    grip=[(-.31,.143,.780),(-.19,.139,.800),(0,.152,.806),(.19,.139,.800),(.31,.143,.780)]
    stroke(group,"Scooter handlebars",grip,.029,chrome,fork)
    for x in (-.265,.265):
        tube(group,"Rubber grip",(x-.051,.143,.780),(x+.049,.140,.790),.040,.040,ink,fork)
    oval(group,"Chrome headlight surround",(0,.084,.725),(.133,.088,.118),chrome,fork)
    oval(group,"Warm headlight lens",(0,.016,.719),(.103,.025,.079),paint("scooter headlight","FFE0AB",1.45),fork)
    stroke(group,"Scooter mirror stem",[(-.252,.140,.803),(-.320,.155,.925)],.013,chrome,fork)
    oval(group,"Scooter mirror",(-.333,.154,.944),(.078,.021,.042),chrome,fork)
    oval(group,"Red scooter tail light",(0,.927,.652),(.112,.032,.055),paint("scooter tail lamp","E58383",1.25))
    for name,loc,parent in (("Front",(0,0,-.010),fork),("Rear",(0,.642,.247),None)):
        wheel=pivot(group,f"CONTROL | Scooter {name} wheel",loc,parent)
        tube(group,"Scooter tire",(-.075,0,0),(.075,0,0),.247,.247,ink,wheel,sides=36)
        for side in (-1,1):
            tube(group,"Scooter rim",(side*.076,0,0),(side*.084,0,0),.173,.170,chrome,wheel,sides=28)
            for i in range(5):
                a=i*math.tau/5
                tube(group,"Scooter hub spoke",(side*.087,0,0),(side*.087,.161*math.cos(a),.161*math.sin(a)),
                     .018,.015,green,wheel,sides=8)
    tube(group,"Scooter kickstand",(0,.145,.29),(.244,.221,.024),.020,.020,ink,sides=9)


def cart(group):
    teal,ink,cream=paint("teal"),paint("ink"),paint("cream")
    for z in (.310,.694):
        box(group,"Pressed cart shelf",(0,0,z),(.744,.523,.084),teal,.029)
        for x in (-.333,.333):
            box(group,"Shelf lip",(x,0,z+.052),(.054,.509,.066),teal,.015)
    for x in (-.306,.306):
        for y in (-.205,.205):
            tube(group,"Service cart upright",(x,y,.132),(x,y,.741),.025,.025,ink,sides=10)
            wheel=pivot(group,"CONTROL | Cart caster",(x,y,.074))
            tube(group,"Service cart tire",(-.029,0,0),(.029,0,0),.074,.074,ink,wheel,sides=20)
            tube(group,"Caster cap",(-.032,0,0),(.032,0,0),.032,.032,cream,wheel,sides=12)
    stroke(group,"Trolley grab bar",[(-.304,.238,.723),(-.301,.383,.791),(.301,.383,.791),(.304,.238,.723)],.027,cream)
    box(group,"Coral tool chest",(.067,-.009,.809),(.498,.319,.186),paint("tool chest","C77977"),.029)
    lid=pivot(group,"CONTROL | Toolbox lid hinge",(.067,.146,.911))
    box(group,"Hinged tool chest lid",(0,-.151,.010),(.506,.324,.055),paint("tool chest lid","E89783"),.021,lid)
    box(group,"Carry handle",(0,-.158,.051),(.179,.048,.051),ink,.021,lid)
    for x in (-.057,.188):
        box(group,"Toolbox latch",(x,-.168,.869),(.046,.034,.060),cream,.009)


def lounger(group):
    cream,teal=paint("cream"),paint("teal")
    for x in (-.307,.307):
        stroke(group,"Bowed aluminum deck-chair rail",[(x,-.95,.386),(x,-.82,.370),(x,.79,.369)],.025,cream)
        for y in (-.69,.55):
            tube(group,"Lounger leg",(x,y,.018),(x,y-.027,.366),.025,.025,cream,sides=9)
    for i in range(9):
        box(group,"Striped lounger fabric",(-.259+.064*i,-.385,.390),(.065,1.034,.031),teal if i%2 else cream,.008)
    back=pivot(group,"CONTROL | Lounger backrest",(0,.121,.385))
    back.rotation_euler.x=.56
    for x in (-.307,.307):
        tube(group,"Backrest rail",(x,0,.009),(x,.802,.017),.025,.025,cream,sides=9,parent=back)
    for i in range(9):
        box(group,"Striped backrest fabric",(-.259+.064*i,.408,.023),(.066,.789,.028),teal if i%2 else cream,.007,back)


def umbrella(group):
    cream=paint("cream")
    tube(group,"Pool umbrella pole",(0,0,.10),(0,0,2.20),.033,.029,cream)
    tube(group,"Umbrella ballast",(0,0,0),(0,0,.114),.259,.224,paint("teal"),sides=28)
    canopy=pivot(group,"CONTROL | Umbrella canopy",(0,0,2.15))
    colors=[paint("parasol coral","D88591"),cream]
    for sector in range(10):
        a,b=(i*math.tau/10 for i in (sector,sector+1))
        points=[(0,0,.225)]
        for i in range(7):
            theta=a+(b-a)*i/6
            points.append((1.044*math.cos(theta),1.044*math.sin(theta),-.078-.025*math.sin(i*math.pi/6)))
        mesh(group,"Sewn parasol gore",points,[(0,i,i+1) for i in range(1,7)],[colors[sector%2]],parent=canopy)
        tube(group,"Umbrella rib",(0,0,.204),(1.044*math.cos(a),1.044*math.sin(a),-.081),.011,.011,cream,
             parent=canopy,sides=8)
    oval(group,"Umbrella crown knob",(0,0,.23),(.048,.048,.056),cream,canopy)


PROPS=(
    Prop("arcade","Tide Runner Cabinet","Playable cabinet with joystick and three button pivots.",arcade),
    Prop("vending","Tide Soda Vending Machine","Original soda vending prop with a hinged dispenser.",vending),
    Prop("scooter","Mint Dock Scooter","Vintage scooter with steering, wheels, and a seat hinge.",scooter),
    Prop("cart","Marina Service Cart","Two-level cart with caster pivots and hinged toolbox.",cart),
    Prop("lounger","Striped Pool Lounger","Low aluminum lounger with an adjustable backrest.",lounger),
    Prop("umbrella","Pool Umbrella","Ten-panel fabric shade with a separate canopy pivot.",umbrella),
)
