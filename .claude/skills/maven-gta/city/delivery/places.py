"""Original waterfront district, night market, drawbridge and water taxi sets."""

import math
import random

from build_demo import facade, lamp, layer, skyline
from city_style import box, lettering, mesh, oval, paint, palm, pivot, stroke, tube


HINGE_Y = -27.6
DECK_WIDTH = 5.85
DECK_LENGTH = 13.3


def bay(scene):
    group = layer(scene, "01 | Waterfront district")
    teal = paint("canal_water", "4C859E", 1)
    water_glint = paint("canal_glint", "86B8C2", 1)
    cream = paint("cream")
    concrete = paint("pavement", "AE8C98")
    tarmac = paint("asphalt")
    box(group, "Bay water plane", (-8, -10, -0.83), (210, 207, 0.26), teal)
    box(group, "Island street bed", (13.2, 21.2, -0.39), (45.5, 97.6, 0.78), tarmac)
    box(group, "West promenade", (-6.13, 20.9, -0.10), (3.5, 96.9, 0.47), concrete)
    box(group, "East sidewalk", (5.80, 20.9, -0.10), (2.55, 96.9, 0.47), concrete)
    box(group, "Industrial far bank", (12.5, -69.8, -0.43), (45.5, 24.2, 0.86), tarmac)
    box(group, "Far bank wall", (8.7, -57.76, -0.48), (39.5, 0.52, 0.9), paint("lavender"))
    box(group, "Canal coping", (0, HINGE_Y + 0.025, 0.05), (21, 0.273, 0.15), cream)
    for x in (-4.42, 4.50, -7.81):
        box(group, "Pale boardwalk curb", (x, 20.9, 0.14), (0.115, 96.9, 0.13), cream)
    for y in range(-25, 67, 4):
        tube(group, "Promenade rail post", (-7.75, y, 0.17), (-7.75, y, 1.12), 0.042, 0.042, paint("ink"))
        for x in (-3.35, 3.35):
            box(group, "Along-road paint", (x, y, 0.006), (0.063, 1.44, 0.012), cream)
    for z in (0.61, 1.04):
        tube(group, "Promenade rail", (-7.75, -27.35, z), (-7.75, 68, z), 0.045, 0.045, paint("teal"))
    for y in (-25, -14, -3, 8, 20, 34, 48, 61):
        lamp(group, -5.0, y)
    trees = [palm(group, (x, y, .14), height, lean, phase) for x, y, height, lean, phase in (
        (-6.4, -22.0, 6.3, .83, .4), (-6.3, -10.5, 6.7, .71, .0), (-6.2, 1, 7.2, .76, .7),
        (-6.3, 14, 6.7, .94, .2), (-6.6, 26.1, 6.9, .62, .8), (-6.8, 39, 7.1, .83, .5),
        (5.7, 29.2, 5.6, -.52, .9), (5.6, -23.9, 5.4, -.31, .6),
    )]
    for y, name, wall, trim in ((20.7, "Bay Bakery Block", "DC9283", "F5D1A7"),
                                (33.4, "Esplanade Hotel", "83BABB", "D2E2C7"),
                                (47.3, "Pier Arcade", "AA91BC", "EAC3A7"),
                                (-9.9, "Palm Hall", "D48C84", "F7D9A6"),
                                (-23.9, "Cruz Marina", "85B9AB", "D8E6C4")):
        facade(group, name, 7.04, y, 8.5, 8.3, 6.3 + (y > 0) * 1.6, wall, trim)
    rng = random.Random(102)
    skyline(group, rng)
    for i, x in enumerate(range(-19, 26, 4)):
        y = -62 - rng.uniform(0, 10)
        height = 4.5 + (i % 5) * 1.22
        wall = paint(f"marina_{i % 3}", ("988EB5", "C68E9D", "80A4BC")[i % 3], 1)
        box(group, "Marina far-bank apartment", (x, y, height / 2), (3.5, 4.0, height), wall, 0.08)
        box(group, "Far-bank parapet", (x, y, height + .05), (3.6, 4.2, .22), paint("cream"), 0.03)
        for level in range(1, round(height)):
            for step in (-1, 0, 1):
                box(group, "Harbor lit window", (x + step * .85, y + 2.014, level * .93),
                    (.44, .03, .31), paint("warm_harbor_window", "F3BB91", 1.12))
    for _ in range(180):
        x = rng.uniform(-47, 21)
        y = rng.uniform(-56, -28) if x > -8 else rng.uniform(-57, 62)
        span = rng.uniform(.21, 1.75)
        stroke(group, "Hand-painted water glint", [(x - span, y, -.694), (x, y + .02, -.695),
               (x + span * .56, y + .07, -.694)], rng.uniform(.008, .029), water_glint)
    return trees


def bakery_set(scene):
    group = layer(scene, "02 | Bay Bakery")
    mint, cream, ink = paint("mint"), paint("cream"), paint("ink")
    coral = paint("bakery_red", "BB6E78")
    # A shop doorway and window can be dressed independently of the street frontage.
    box(group, "Bakery pavilion", (3.20, 23.68, 1.79), (6.60, 3.10, 3.58), paint("bakery_wall", "E3A689"), .16)
    box(group, "Pavilion parapet", (3.20, 23.63, 3.58), (6.92, 3.46, .29), cream, .075)
    box(group, "Bakery glass surround", (3.20, 22.12, 1.29), (5.38, .17, 1.44), ink, .09)
    for i, x in enumerate((1.20, 2.54, 3.88, 5.22)):
        box(group, "Honey-lit shop glass", (x, 22.02, 1.28), (1.15, .036, 1.25),
            paint("warm_bakery", ("E7AD86", "C686A5", "ADC2B0")[i % 3], 1.0), .051)
        box(group, "Bakery case trim", (x, 21.994, .94), (1.18, .025, .063), cream)
    box(group, "Bay Bakery fascia", (3.20, 21.98, 2.63), (4.70, .20, .56), coral, .06)
    lettering(group, "BAY BAKERY", (3.20, 21.86, 2.64), .44, paint("bakery_sign", "FFF0C8", 1.36))
    for i in range(17):
        strip = box(group, "Bakery striped awning", (.12 + .382 * i, 21.40, 2.17),
                    (.38, 1.19, .10), mint if i % 2 else cream, .027)
        strip.rotation_euler.x = .10
    for x in (.44, 6.05):
        box(group, "Bakery planter", (x, 21.64, .37), (.50, .57, .47), coral, .041)
        for i in range(5):
            oval(group, "Window planter leaf", (x - .16 + .08 * i, 21.59, .65 + .08 * (i % 2)),
                 (.14, .13, .13), mint)
    return group


def stall(group, name, x, y, fill, shade, height=2.65):
    cream = paint("cream")
    pole = paint("stall_wood", "795767")
    box(group, name + " counter", (x, y, .59), (1.82, 2.6, 1.00), fill, .09)
    box(group, name + " counter top", (x, y, 1.13), (2.0, 2.71, .20), cream, .05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube(group, "Canopy upright", (x + sx * .82, y + sy * 1.24, .80),
                 (x + sx * .82, y + sy * 1.24, height), .048, .048, pole)
    for i in range(11):
        box(group, "Striped market canopy", (x, y - 1.37 + .274 * i, height),
            (2.36, .274, .10), shade if i % 2 else cream, .029)
    for j in range(3):
        yy = y - .73 + j * .73
        box(group, "Slatted produce crate", (x, yy, 1.276), (1.31, .68, .18), pole, .035)
        for k in range(7):
            fruit = paint("market_orange", "ED9A4C") if (k + j) % 3 else paint("market_pear", "A4AB65")
            oval(group, "Produce display", (x + (k % 4 - 1.5) * .24, yy + (k // 4 - .5) * .21, 1.41),
                 (.105, .098, .101), fruit)


def market_set(scene):
    group = layer(scene, "03 | Palm Market and fruit cart")
    stalls = [(-3.07, 13.5, "Mint Stand", "699E9D", "6DAEA1"),
              (3.1, 8.7, "Cafe Stand", "C08188", "DF8875"),
              (-3.15, 2.2, "Produce Stand", "C78979", "E7B56C"),
              (3.13, -6.8, "Palm Fruit", "C98A65", "DB8B83"),
              (-3.03, -13.6, "Flower Stand", "867AB2", "A791C4"),
              (3.12, -20.0, "Snack Stand", "6A9F9E", "70B2AD")]
    for x, y, name, fill, shade in stalls:
        stall(group, name, x, y, paint(name + " counter", fill), paint(name + " shade", shade))
    for y in (11.2, -0.7, -11, -18.7):
        tube(group, "Market arch upright", (-4.14, y, .05), (-4.14, y, 4.56), .065, .065, paint("teal"))
        tube(group, "Market arch upright", (4.13, y, .05), (4.13, y, 4.56), .065, .065, paint("teal"))
        points = [(x, y, 4.36 + .012 * x * x) for x in [-4.1, -2, 0, 2, 4.1]]
        stroke(group, "String light wire", points, .019, paint("ink"))
        for i in range(16):
            x = -3.88 + .52 * i
            z = 4.35 + .012 * x * x
            oval(group, "Market festoon bulb", (x, y, z - .06), (.051, .056, .084),
                 paint("festoon", "FFCA8C", 1.8))
            if i % 2:
                verts = [(x-.19,y, z-.14),(x+.16,y,z-.14),(x+.02,y,z-.50)]
                mesh(group, "Paper market flag", verts, [(0, 1, 2)],
                     [paint("market_flag", ("DE818A", "E5B76F", "78B9AE")[i % 3], 1)])
    box(group, "Market gate sign", (0, 11.21, 4.27), (3.71, .15, .53), paint("ink"), .07)
    for sign_y, rotation in ((11.105, (math.pi / 2, 0, 0)), (11.315, (math.pi / 2, 0, math.pi))):
        lettering(group, "PALM NIGHT MARKET", (0, sign_y, 4.277), .243, paint("sign_cool", glow=1.69), rotation)
    # A low canvas overhang with a clear gap gives the slide a visible ceiling.
    for i in range(13):
        panel = box(group, "Low canvas crossing", (-1.68 + i * .28, -8.06, 1.18),
                    (.279, 1.67, .072), paint("awning_slide", "D0808D") if i % 2 else paint("cream"), .015)
        panel.rotation_euler.x = -.077
    for x in (-2.04, 2.04):
        for y in (-8.76, -7.44):
            tube(group, "Canvas support", (x, y, 0), (x, y, 1.33), .044, .041, paint("teal"))

    cart = pivot(group, "Rolling orange fruit cart", (2.78, -5.95, 0))
    material = paint("fruit_cart", "81AD98")
    box(group, "Fruit box", (0, 0, .72), (1.02, 1.38, .40), material, .064, cart)
    for x in (-.49, .49):
        box(group, "Cart cream stripe", (x, 0, .74), (.095, 1.38, .12), paint("cream"), .026, cart)
    for index in range(7):
        for j in range(2):
            oval(group, "Cart orange", (-.33 + .22 * (index % 4), -.46 + .29 * (index // 4) + .43 * j, .98),
                 (.128, .121, .124), paint("market_orange", "ED9A4C"), cart)
    wheels = []
    for x in (-.54, .54):
        wheel = pivot(group, "Cart wheel", (x, .03, .32), cart)
        tube(group, "Cart tire", (-.059, 0, 0), (.059, 0, 0), .295, .295, paint("ink"), wheel, sides=24)
        tube(group, "Cart hubcap", (-.066, 0, 0), (.066, 0, 0), .207, .207, paint("cream"), wheel, sides=20)
        for j in range(4):
            theta = j * math.tau / 4
            tube(group, "Wheel painted spoke", (0.068, 0, 0), (.068, math.sin(theta)*.20, math.cos(theta)*.20),
                 .025, .025, paint("teal"), wheel)
        wheels.append(wheel)
    handle = pivot(group, "Detachable cart handle", (0, 0, 0))
    stroke(group, "Wood handle", [(-.43, 0, 0), (-.47, .39, .14), (.47, .39, .14), (.43, 0, 0)],
           .037, paint("bark"), handle)
    fruit = [oval(group, "Tumbling orange", (0, 0, -5), (.119, .125, .117),
                  paint("orange_skin", ("EE9B47", "F2AE56", "D77E47")[i % 3])) for i in range(18)]
    return cart, wheels, handle, fruit


def bridge_set(scene):
    group = layer(scene, "04 | Working bascule bridge")
    leaf = pivot(group, "Rising bridge leaf", (0, HINGE_Y, .022))
    teal = paint("teal")
    box(group, "Bridge driving surface", (0, -DECK_LENGTH / 2, 0),
        (DECK_WIDTH, DECK_LENGTH, .31), paint("asphalt"), .074, leaf)
    for x in (-2.99, 2.99):
        for i in range(9):
            y = -.30 - i * 1.53
            tube(group, "Drawbridge baluster", (x, y, .12), (x, y, 1.12), .049, .049, teal, leaf)
        for z in (.28, .68, 1.09):
            tube(group, "Drawbridge guardrail", (x, -.19, z), (x, -13.05, z), .049, .049, teal, leaf)
    for x in (-.1, .1):
        box(group, "Bridge center paint", (x, -DECK_LENGTH / 2, .164), (.055, 12.85, .018), paint("marigold"), parent=leaf)
    for j in range(11):
        x = -2.68 + .535 * j
        box(group, "Raised leaf warning stripe", (x, -12.99, .18), (.51, .47, .03),
            paint("cream") if j % 2 else paint("ink"), parent=leaf)
    for x in (-3.11, 3.11):
        box(group, "Bridge machinery tower", (x, HINGE_Y + 1.03, 1.51), (.56, 1.11, 3.04), teal, .07)
        box(group, "Tower cap", (x, HINGE_Y + 1.03, 3.09), (.71, 1.24, .20), paint("cream"), .043)
        for z in (2.66, 2.34):
            oval(group, "Crossing amber light", (x, HINGE_Y + 1.63, z), (.118, .061, .12),
                 paint("bridge_lamp", "FF995C", 1.6))
    bar = pivot(group, "Crossing arm", (-2.92, HINGE_Y + 1.62, .99))
    for i in range(11):
        box(group, "Gate warning bar", (.256 * i, 0, 0), (.252, .081, .127),
            paint("cream") if i % 2 else paint("car"), .012, bar)
    box(group, "Harbor Bridge road sign", (3.16, HINGE_Y + 2.08, 1.75), (1.57, .099, .49), teal, .062)
    lettering(group, "HARBOR BRIDGE", (3.16, HINGE_Y + 2.14, 1.77), .136, paint("cream", glow=1),
              rotation=(math.pi / 2, 0, math.pi))
    box(group, "Marina pier deck", (9, -40.3, -.084), (4.65, 25.1, .48), paint("bark"), .06)
    for j in range(10):
        y = -28.65 - 2.44 * j
        tube(group, "Pier pylon", (6.74, y, -.98), (6.74, y, .98), .142, .126, paint("bark"))
        tube(group, "White pylon top", (6.74, y, .82), (6.74, y, .99), .131, .127, paint("cream"))
    return leaf, bar


def ferry_set(scene):
    group = layer(scene, "05 | Bay water taxi and birthday deck")
    ferry = pivot(group, "Bay Taxi", (3, -37, 0))
    ink, cream, teal = paint("ink"), paint("cream"), paint("ferry_teal", "49979D")
    outline = [(-.12, -4.70), (.12, -4.70), (1.15, -3.56), (1.52, -2.28), (1.55, 3.56),
               (1.20, 4.29), (-1.20, 4.29), (-1.55, 3.56), (-1.52, -2.28), (-1.15, -3.56)]
    vertices = [(x * size, y * size, z) for size, z in ((.74, -.85), (.92, -.38), (1.0, .16), (1.0, .26))
                for x, y in outline]
    count = len(outline)
    sections, slots = [tuple(reversed(range(count)))], [0]
    for ring in range(3):
        for i in range(count):
            a, b = ring * count + i, ring * count + (i + 1) % count
            sections.append((a, b, b + count, a + count))
            slots.append((0, 1, 2)[ring])
    sections.append(tuple(range(3 * count, 4 * count)))
    slots.append(3)
    mesh(group, "Water taxi hull and deck", vertices, sections,
         [ink, teal, cream, paint("ferry_wood", "BD8D80")], slots, ferry)
    for x in (-1.45, 1.45):
        for y in (-2.56, -1.35, -.08, 1.16, 2.42, 3.69):
            tube(group, "Deck rail post", (x, y, .27), (x, y, 1.10), .043, .043, paint("chrome"), ferry)
        for z in (.64, 1.09):
            tube(group, "Deck rail", (x, -2.59, z), (x, 3.74, z), .041, .041, cream, ferry)
        for y in (-2.12, 1.12, 3.14):
            oval(group, "Hanging rubber fender", (x * 1.05, y, .10), (.128, .147, .28), ink, ferry)
    lettering(group, "BAY TAXI", (-1.565, .18, -.088), .29, cream, (math.pi / 2, 0, -math.pi / 2), ferry)
    lettering(group, "BAY TAXI", (1.565, -.18, -.088), .29, cream, (math.pi / 2, 0, math.pi / 2), ferry)
    box(group, "Captain's instrument panel", (.70, 1.49, .74), (.69, .37, .85), cream, .093, ferry)
    box(group, "Console instruments", (.70, 1.41, 1.18), (.54, .25, .05), ink, .03, ferry)
    helm = [(0.70 + math.cos(i * math.tau / 36) * .23, 1.61,
             1.26 + math.sin(i * math.tau / 36) * .23) for i in range(37)]
    stroke(group, "Captain's helm", helm, .026, ink, ferry)
    roof = pivot(group, "Flexible ferry canopy", (0, -.2, 2.57), ferry)
    for x in (-1.19, 1.19):
        for y in (-1.31, 1.08):
            tube(group, "Canopy upright", (x, y, .28), (x, y, 2.61), .040, .040, paint("chrome"), ferry)
    for i in range(11):
        x = -1.32 + .264 * i
        bar = box(group, "Striped fabric roof", (x, .09, -.14 * abs(x) ** 1.45),
                  (.27, 2.76, .075), paint("party_rose", "DB8A9D") if i % 2 else cream, .022, roof)
        bar.rotation_euler.y = .138 * x
    table = (0.33, -2.54)
    tube(group, "Party table pedestal", (*table, .28), (*table, 1.14), .141, .104, teal, ferry)
    tube(group, "Round party table", (*table, 1.12), (*table, 1.19), .64, .64, cream, ferry, sides=40)
    box(group, "Wrapped birthday present", (0.77, -2.61, 1.33), (.27, .29, .28), paint("lavender"), .03, ferry)
    box(group, "Present ribbon", (0.77, -2.61, 1.487), (.045, .30, .025), paint("marigold"), .009, ferry)
    for x, y in ((-.89, -4.03), (.71, -4.22), (1.12, 2.72)):
        for j, color in enumerate(("D5839D", "9D93C6", "E8AD69")):
            loc = (x + (j - 1) * .17, y + (j % 2) * .15, 1.82 + .17 * (j % 2))
            oval(group, "Satin balloon", loc, (.155, .14, .194), paint("party_balloon", color), ferry)
            stroke(group, "Balloon ribbon", [(x, y, 1.08), (loc[0]-.06, loc[1]+.043, 1.42),
                   (loc[0], loc[1], loc[2]-.18)], .009, cream, ferry)
    for i in range(11):
        x = -1.12 + .223 * i
        verts = [(x-.10, -1.37,2.48), (x+.11,-1.37,2.48), (x,-1.37,2.26)]
        mesh(group, "Birthday bunting", verts, [(0, 1, 2)],
             [paint("birthday_bunting", ("D5839D", "9D93C6", "E8AD69")[i % 3], 1)], parent=ferry)
    wake = pivot(group, "Seafoam wake", (0, 0, 0), ferry)
    for j in range(14):
        s = 1 if j % 2 else -1
        y = 3.9 + .36 * j
        x = s * (.62 + .105 * j)
        stroke(group, "Painted split wake", [(x, y, -.66), (x + s*.13, y+.18, -.66),
               (x + s*.36, y+.39, -.66)], .025 + .008 * (j % 4), paint("wake", "A5CADA", 1), wake)
    return ferry, roof, wake, group
