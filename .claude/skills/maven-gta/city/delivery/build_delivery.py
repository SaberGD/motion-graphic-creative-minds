"""Build the 38-second Bay Taxi short from the Coastal City cast and locations."""

import argparse
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from build_demo import aim, camera_for, layer, neon_bloom, prepare_viewport, sunset
from cast import ARJUN, LUIS, MAYA, NIA, expression, make_character, pose, span
from city_style import box, lettering, oval, paint, pivot, stroke, tube
from places import HINGE_Y, bakery_set, bay, bridge_set, ferry_set, market_set

SEQ = json.loads((HERE / "sequence.json").read_text(encoding="utf-8"))
EVENTS, SHOTS = SEQ["events"], SEQ["shots"]
FPS, SECONDS = SEQ["fps"], SEQ["seconds"]
FRAMES = FPS * SECONDS
V = Vector


def unit(a, b, t):
    return max(0.0, min(1.0, (t - a) / (b - a)))


def ease(t):
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return V(a).lerp(V(b), t)


def bump(t, trigger, hz, damping):
    delta = max(0.0, t - trigger)
    return math.sin(delta * hz) * math.exp(-delta * damping)


def keyed(obj, frame, *paths):
    for path in paths:
        obj.keyframe_insert(path, frame=frame)


def rotation(theta):
    return Euler((0, 0, theta)).to_matrix()


def positions(t, knots):
    """Interpolate a blocking path with continuous velocity across its waypoints."""
    if t <= knots[0][0]:
        return V(knots[0][1])
    if t >= knots[-1][0]:
        return V(knots[-1][1])
    for i, ((a, x), (b, y)) in enumerate(zip(knots, knots[1:])):
        if t <= b:
            left, right = V(x), V(y)
            p, q = knots[max(0, i - 1)], knots[min(len(knots) - 1, i + 2)]
            sx = (right - V(p[1])) / (b - p[0])
            sy = (V(q[1]) - left) / (q[0] - a)
            u, dt = (t - a) / (b - a), b - a
            return (left * (2*u**3 - 3*u**2 + 1) + sx * dt * (u**3 - 2*u**2 + u)
                    + right * (-2*u**3 + 3*u**2) + sy * dt * (u**3 - u**2))


def timer(group, name, parent, loc, digits):
    clock = pivot(group, name, loc, parent)
    box(group, "Timer casing", (0, 0, 0), (.43, .075, .24), paint("ink"), .044, clock)
    box(group, "Timer bezel", (0, -.043, 0), (.366, .018, .18), paint("teal"), .022, clock)
    lettering(group, digits, (0, -.058, -.006), .155, paint("timer_digits", "B7EBBF", 1.3), parent=clock)
    return clock


def birthday_cake(group):
    cake = pivot(group, "Flying birthday cake and tray", (0, 0, 0))
    frosting = paint("cake_icing", "F4CDB6")
    strawberry = paint("cake_glaze", "D67997")
    raspberry = paint("cake_pearl", "D85B7F")
    plate = paint("cake_box", "74B5AC")
    box(group, "Mint bakery tray", (0, 0, .026), (.71, .64, .055), plate, .038, cake)
    tube(group, "Round iced birthday cake", (0, 0, .049), (0, 0, .302), .287, .282, frosting, cake, sides=40)
    tube(group, "Pink top layer", (0, 0, .272), (0, 0, .312), .289, .276, strawberry, cake, sides=40)
    rim = [(.278 * math.cos(i * math.tau / 44), .278 * math.sin(i * math.tau / 44), .101) for i in range(45)]
    stroke(group, "Buttercream lower lip", rim, .026, strawberry, cake)
    for i in range(24):
        angle = i * math.tau / 24
        r = .251 + .009 * (i % 2)
        oval(group, "Piped icing detail", (r * math.cos(angle), r * math.sin(angle), .305),
             (.048, .045, .030), frosting if i % 2 else raspberry, cake)
        if i % 2 == 0:
            oval(group, "Glaze drip", (.273 * math.cos(angle), .273 * math.sin(angle), .254 - .01 * (i % 3)),
                 (.029, .029, .037 + .011 * (i % 4)), strawberry, cake)
    label = box(group, "Paper delivery label", (0, -.328, .067), (.393, .023, .138), frosting, .017, cake)
    lettering(group, "BAY TAXI", (0, -.343, .072), .092, paint("ink"), parent=cake)
    flames = []
    for i, (x, y) in enumerate(((-.123, -.025), (0, .091), (.125, -.016))):
        tube(group, "Striped birthday candle", (x, y, .307), (x, y, .459), .0205, .018, paint("cream"), cake)
        for z in (.329, .378, .425):
            tube(group, "Candle coral stripe", (x, y, z), (x, y, z + .021), .021, .021, strawberry, cake)
        tube(group, "Candle wick", (x, y, .452), (x, y, .486), .004, .003, paint("ink"), cake, sides=8)
        flame = pivot(group, "Dancing candle flame", (x, y, .475), cake)
        oval(group, "Amber candle light", (0, 0, .039), (.024, .023, .049), paint("amber_flame", "FF9B47", 2.5), flame)
        oval(group, "Candle core", (0, -.012, .024), (.013, .012, .027), paint("flame_core", "FFE7A4", 2.65), flame)
        flames.append(flame)
    return cake, label, flames


def hero_props(scene, maya, nia):
    group = layer(scene, "07 | Cake, timer and phone")
    cake, _, flames = birthday_cake(group)
    early_clock = timer(group, "Twenty-second delivery timer", cake, (.22, .012, .078), "20")
    early_clock.rotation_euler.z = math.pi / 2
    early_clock.scale = (.64,) * 3
    final_clock = timer(group, "One second left", maya["root"], (0, 0, 0), "01")
    final_clock.scale = (.73,) * 3
    phone = pivot(group, "Birthday phone", (0, 0, 0), nia["root"])
    phone_shell = paint("phone_case", "815B99")
    box(group, "Purple phone shell", (0, 0, 0), (.179, .041, .30), phone_shell, .022, phone)
    box(group, "Camera screen", (0, -.027, 0), (.147, .013, .259), paint("phone_screen", "799AAF", 1.11), .015, phone)
    for x in (-.035, .035):
        oval(group, "Phone lens", (x, .024, .106), (.018, .009, .019), paint("ink"), phone)
    oval(group, "Idle record button", (0, -.036, -.069), (.030, .009, .030), paint("cream", glow=1.07), phone)
    fork = pivot(group, "Birthday fork", (0, 0, 0), nia["root"])
    tube(group, "Fork handle", (0, 0, -.065), (0, 0, .118), .009, .008, paint("chrome"), fork)
    box(group, "Fork bowl", (0, 0, .128), (.041, .012, .038), paint("cream"), .009, fork)
    for x in (-.017, 0, .017):
        tube(group, "Fork tine", (x, 0, .138), (x, 0, .177), .0046, .0032, paint("cream"), fork, sides=8)
    return cake, flames, early_clock, final_clock, phone, fork


def ferry_position(t):
    return V((5.20 - .12 * ease(unit(21, 37, t)),
              -34.2 - .42 * max(0, t - 3.7), .008 * math.sin(t * 4.4)))


def angle_of_bridge(t):
    u = ease(unit(EVENTS["gate"] - .22, EVENTS["leap"] + 1.1, t))
    return -0.535 * u


def maya_position(t, boat):
    leap, wrist = EVENTS["leap"], EVENTS["wrist"]
    start = V((2.04, HINGE_Y - 6.72, .195 + 6.72 * -math.tan(angle_of_bridge(leap))))
    end = boat + V((-1.16, 3.64, .27))
    if t < leap:
        loc = positions(t, ((1.2, (1.93, 21.27, .1)), (3.7, (1.53, 18.67, .04)),
                            (7.28, (1.02, 15.1, .02)), (8.64, (.23, 8.15, .02)),
                            (10.22, (-.13, 1.34, .02)), (12.51, (-.35, -6.2, .02)),
                            (13.67, (-.43, -10.7, .018)), (14.83, (-.60, -22.2, .02)),
                            (16.13, (-.12, -29.62, .21)), (leap, start)))
        if loc.y < HINGE_Y:
            loc.z = .195 + (HINGE_Y - loc.y) * -math.tan(angle_of_bridge(t))
        return loc
    if t < wrist:
        u = unit(leap, wrist, t)
        loc = start.lerp(end, u)
        loc.x = start.x + (end.x - start.x) * (1 - (1 - u)**1.48)
        loc.z += 3.78 * math.sin(math.pi * u)
        return loc
    inside = ease(unit(wrist, wrist + .79, t))
    settle = ease(unit(27.8, 33.28, t))
    return boat + mix((-1.16, 3.64, .27), (-.96, 2.86, .27), inside) + V((.01, -3.28 * settle, 0))


def character_pose(rig, loc, yaw, mode, t, mood, look=0.0, strength=1.0):
    rig["root"].location = loc
    rig["root"].rotation_euler.z = yaw
    pose(rig, mode, 14.2 * t, strength)
    expression(rig, t, look, mood)


def hand_target(rig, index, point, intensity):
    upper, lower, hand = rig["arms"][index]
    # Preserve the authored shoulder and elbow and place only the wrist reach.
    elbow = upper.location + upper.rotation_euler.to_matrix() @ V((0, 0, upper.scale.z / 1.24))
    hand.location = hand.location.lerp(V(point), intensity)
    span(lower, elbow, hand.location)


def bake_character(rig, frame):
    keyed(rig["root"], frame, "location", "rotation_euler")
    keyed(rig["pelvis"], frame, "location", "rotation_euler")
    keyed(rig["head"], frame, "rotation_euler")
    for limbs in rig["arms"] + rig["legs"]:
        for limb in limbs:
            keyed(limb, frame, "location", "rotation_euler", "scale")
    for eye, pupil, brow, _ in rig["eyes"]:
        keyed(eye, frame, "scale")
        keyed(pupil, frame, "location")
        keyed(brow, frame, "location")
    keyed(rig["mouth"], frame, "scale", "hide_render")
    keyed(rig["grin"], frame, "hide_render")
    if rig["tail"] is not None:
        keyed(rig["tail"], frame, "rotation_euler")


def cast_state(t, boat, maya, arjun, nia, luis, cart_loc, handle):
    maya_pos = maya_position(t, boat)
    leap, wrist, release = (EVENTS[name] for name in ("leap", "wrist", "release"))
    slide = 12.67 <= t < 13.62
    mode = "slide" if slide else "run" if t < leap else "jump" if t < wrist else "stumble" if t < 20.2 else "hold"
    if t >= 25.7:
        mode = "phone" if 32.20 <= t < 34.54 else "idle"
    maya_yaw = .14 if t < 12.62 else -.11 if t < 17.15 else .44 if t < wrist else .09 if t < 21 or t > 31.9 else -.18
    maya_look = .18 if 8.8 < t < 12.6 else -.14 if 19.3 < t < 27.5 else .06
    character_pose(maya, maya_pos, maya_yaw, mode, t, "surprise" if 16.0 < t < 22.7 else "focused", maya_look)
    bear = .50 if slide else 1.09
    if t < release:
        for i, side in enumerate((-1, 1)):
            if i == 0 or t < leap:
                hand_target(maya, i, (.225 * side, -.42, bear + .016 * math.sin(t * 28)), 1)

    grab = ease(unit(17.9, 18.86, t))
    duck = ease(unit(EVENTS["duck"] - .12, EVENTS["duck"] + .18, t)) * (1 - ease(unit(22.40, 22.94, t)))
    captain_pos = boat + mix((.69, 2.21, .27), (-.90, 2.73, .27), grab) + V((0, 0, -.32 * duck))
    captain_yaw = math.pi * grab - .42 * ease(unit(19.6, 21.55, t))
    character_pose(arjun, captain_pos, captain_yaw, "grab" if 18.40 < t < 19.88 or duck > .1 else "hold" if t < 18.4 else "idle",
                   t + .41, "surprise" if 18.28 < t < 23.11 else "focused", -.24 * float(19.8 < t < 23.28), .73)
    reach = ease(unit(wrist - .36, wrist - .08, t)) * (1 - ease(unit(wrist + .35, wrist + .78, t)))
    if reach:
        world_hand = maya_pos + rotation(maya_yaw) @ maya["arms"][1][2].location
        hand_target(arjun, 0, rotation(captain_yaw).transposed() @ (world_hand - captain_pos) / ARJUN.height, reach)

    blow = math.sin(math.pi * unit(30.03, 31.13, t))
    pick = 22.53 <= t < 24.4
    nia_pos = boat + V((.17, -1.48 - .34 * blow, .27))
    talk = 34.76 < t < 36.85
    nia_mode = "blow" if blow > .03 else "phone" if pick or t > 31.27 else "idle"
    character_pose(nia, nia_pos, -.045, nia_mode, t, "talk" if talk else "blow" if blow > .18
                   else "surprise" if 25.35 < t < 29.95 else "happy", .19 * float(22.2 < t < 25.2), .88 * blow)

    fall = math.sin(math.pi * unit(EVENTS["handle_break"], 12.66, t))
    vendor = V((cart_loc.x + .35 + .56 * fall, cart_loc.y + .74 + .27 * fall, 0))
    if t > EVENTS["handle_break"]:
        vendor.x = -.25 + .66 * fall
        vendor.y = -5.26 + .31 * fall
    character_pose(luis, vendor, -.23, "stumble" if fall > 0 else "grab" if 9.78 <= t < 11.83 else "idle",
                   t + .83, "surprise" if 10.41 < t < 13.98 else "focused", -.15, .61)
    grip = ease(unit(10.38, 10.9, t)) * (1 - ease(unit(11.95, 12.43, t)))
    if grip:
        for i, side in enumerate((-1, 1)):
            destination = handle + V((side * .22, .115, .124))
            hand_target(luis, i, rotation(-.23).transposed() @ (destination - vendor) / LUIS.height, grip)
    return maya_pos, maya_yaw, bear, captain_pos, nia_pos, vendor


def frame_cake(t, frame, props, boat, cast, maya, nia):
    cake, flames, clock, watch, phone, fork = props
    maya_pos, maya_yaw, z, _, _, _ = cast
    release, canopy, land = (EVENTS[name] for name in ("release", "canopy", "land"))
    if t < release:
        cake.location = maya_pos + rotation(maya_yaw) @ V((0, -.42, z + .065))
        cake.rotation_euler = (.025 * math.sin(26*t), .035 * math.sin(10*t), maya_yaw)
    else:
        cake.location = boat + positions(t, ((release, (-.90, 3.19, 1.49)), (20.68, (-.69, 2.36, 2.66)),
                  (22.87, (-.33, 1.71, 3.04)), (canopy, (-.25, 1.03, 2.53)),
                  (25.53, (.12, -.17, 3.36)), (26.45, (.37, -1.79, 2.72)),
                  (land, (.33, -2.54, 1.194)), (land + .24, (.33, -2.54, 1.213)), (land + .46, (.33, -2.54, 1.194))))
        flip = math.tau * ease(unit(canopy, land - .08, t))
        cake.rotation_euler = (flip + .22 * bump(t, release, 3.9, .39) + .05 * bump(t, land, 26, 10),
                               .16 * math.sin(math.pi * unit(release, land, t)),
                               -.23 * math.sin(math.pi * unit(release, land, t)))
    keyed(cake, frame, "location", "rotation_euler")
    clock.scale = (.64,) * 3 if 2.64 < t < 3.75 else (0.001,) * 3
    keyed(clock, frame, "scale")
    for i, flame in enumerate(flames):
        kill = 1 - ease(unit(EVENTS["blow"] + .037 * i, EVENTS["blow"] + .11 + .037 * i, t))
        pulse = .93 + .14 * math.sin(t * 37 + i * 1.7)
        flame.scale = (max(.001, kill), max(.001, kill), max(.001, kill * pulse))
        flame.rotation_euler.y = .18 * math.sin(t * 24 + i) + .80 * (1 - kill)
        keyed(flame, frame, "scale", "rotation_euler")
    wrist = maya["arms"][1][2].location
    watch.location = wrist + V((.005, -.056, .042))
    watch.rotation_euler = (.02,-.17,.17)
    watch.scale = (.73,) * 3 if 32.20 <= t < 34.52 else (.001,) * 3
    phone.location = nia["arms"][1][2].location + V((.023, -.03, .046))
    phone.rotation_euler = (-.11, -.205, .21)
    phone.scale = (1, 1, 1) if t >= 31.35 else (.001,) * 3
    fork.location = nia["arms"][1][2].location + V((.009, -.018, .08))
    fork.rotation_euler.y = .37
    fork.scale = (1, 1, 1) if 22.64 <= t < 24.42 else (.001,) * 3
    for prop in (watch, phone, fork):
        keyed(prop, frame, "location", "rotation_euler", "scale")


def frame_cart(t, frame, props, offsets):
    cart, wheels, handle, fruit = props
    roll = ease(unit(EVENTS["cart_roll"] - .10, 12.66, t))
    cart.location = (2.84 - 3.55 * roll, -5.94 - .06 * roll, .021)
    cart.rotation_euler.z = -1.06
    keyed(cart, frame, "location", "rotation_euler")
    for wheel in wheels:
        wheel.rotation_euler.x = -3.55 * roll / .295
        keyed(wheel, frame, "rotation_euler")
    det = unit(EVENTS["handle_break"], EVENTS["handle_break"] + .47, t)
    handle.location = cart.location + V((.0, .61 + .23 * det, .65 + .56 * det))
    handle.rotation_euler = (.09 + .62 * det, -.38 * det, -.06 - .45 * det)
    keyed(handle, frame, "location", "rotation_euler")
    for i, (orange, offset) in enumerate(zip(fruit, offsets)):
        delta = t - EVENTS["fruit"] - .022 * (i % 6)
        ran = max(0, delta)
        vx, vy, height = offset
        orange.location = (-.38 + vx * ran * 2.61, -7.54 + vy * ran * 4.46,
                           .13 + height * abs(math.sin(4.56 * ran + .54)) * math.exp(-1.58 * ran))
        orange.rotation_euler = (ran * 9, ran * (3.1 + i * .19), ran * 4)
        orange.hide_render = not 0 <= delta <= 2.15
        keyed(orange, frame, "location", "rotation_euler", "hide_render")
    return cart.location.copy(), handle.location.copy()


# Start and end positions are relative to the moving subject named in each shot.
# Perspective changes happen within the shots as well as at the camera markers.
FRAMING = {
    "hook": ("cake", (.84,-1.55,.79), (.32,-1.32,.56), -.135,.08),
    "bakery": ("runner_wide", (-3.15,-6.18,1.74), (-1.01,-3.82,.65), -.07,.022),
    "label": ("parcel", (1.54,-1.09,.59), (1.23,-.60,.39), .085,-.025),
    "taxi": ("boat", (-8.2,-8.3,4.15), (-5.36,-6.65,1.84), -.047,.021),
    "horn": ("captain", (-.73,-2.63,.33), (-.50,-1.61,.24), .029,-.048),
    "taxi_exit": ("boat", (-4.24,4.08,.83), (-2.64,6.82,2.86), .095,-.055),
    "market": ("runner_wide", (-1.35,-6.75,2.1), (.93,-4.39,.27), -.08,.072),
    "cart": ("cart", (-2.89,1.75,.68), (-2.06,1.36,.31), .107,-.03),
    "path": ("runner", (2.2,-4.57,1.61), (.69,-3.17,.33), .06,-.079),
    "luis": ("vendor", (-1.01,-2.77,.34), (-.47,-1.71,.17), -.076,.035),
    "handle": ("handle", (-1.67,.89,.55), (-1.19,.90,.31), .055,-.09),
    "slide": ("slider", (-1.84,-3.25,.36), (1.02,-2.44,.05), -.13,.06),
    "oranges": ("fruit", (-1.38,-3.73,.89), (1.12,-2.53,.36), .15,-.032),
    "bridge": ("bridge", (-5.96,6.83,4.18), (-5.32,4.60,3.16), -.07,.07),
    "rise": ("bridge_rise", (-9.15,-5.19,5.46), (-7.93,-4.81,4.09), .075,-.098),
    "jump": ("jump", (-8.15,-2.71,4.54), (-6.61,-3.04,3.32), -.09,.127),
    "grab": ("wrist", (2.41,.21,.88), (1.91,.11,.68), -.103,.012),
    "fly": ("cake", (-1.59,-1.84,.91), (-.42,-1.86,.33), -.12,.11),
    "duck": ("captain_cake", (2.45,.63,.80), (1.69,1.01,.46), -.074,.07),
    "fork": ("nia", (-.47,-1.72,.23), (.29,-1.31,.11), -.04,.026),
    "bounce": ("cake", (-2.64,1.5,.50), (-2.13,.20,.46), .04,-.15),
    "flip": ("cake", (-2.49,-.83,.63), (-1.18,-2.04,.46), -.14,.085),
    "land": ("cake", (-.83,-1.57,.75), (-.41,-1.75,.56), .032,-.043),
    "flame": ("candles", (-.38,-1.22,.23), (.45,-1.00,.24), .069,-.044),
    "freeze": ("party", (-4.08,-2.93,2.04), (-3.51,-2.51,1.64), -.032,.02),
    "blow": ("party_close", (-.64,-1.81,.82), (-.44,-1.55,.55), .047,-.016),
    "phone": ("nia", (.92,-1.49,.39), (.50,-1.22,.26), -.067,.073),
    "timer": ("timer", (.35,-.83,.47), (.04,-.62,.35), .094,-.018),
    "relief": ("maya_deck", (-1.46,-2.41,.45), (-1.04,-1.73,.32), -.045,.057),
    "line": ("nia", (-.74,-2.05,.33), (-.36,-1.58,.26), -.026,.025),
    "outro": ("boat", (-3.98,-6.01,2.9), (-8.22,-12.9,5.80), .074,-.084),
}


def frame_camera(camera, shot, phase, story, boat, cast, cart, handle, props, maya, frame):
    maya_pos, maya_yaw, _, captain_pos, nia_pos, vendor_pos = cast
    cake = props[0].location.copy()
    head_level = 1.43
    maya_wrist = maya_pos + rotation(maya_yaw) @ maya["arms"][1][2].location
    target = {
        "cake": cake + V((0, 0, .21)),
        "runner_wide": maya_pos + V((.27,.19,1.51)),
        "parcel": cake + V((.13, -.001, .163)),
        "boat": boat + V((0,-.15,1.10)),
        "captain": captain_pos + V((0,-.10,1.45)),
        "cart": cart + V((0,0,.60)),
        "runner": maya_pos + V((0,-.08,1.19)),
        "vendor": vendor_pos + V((-.11,-.30,1.22)),
        "handle": handle + V((-.012,.14,.18)),
        "slider": maya_pos + V((0,-.41,.63)),
        "fruit": V((-.49,-8.68,.56)) + V((0,-1.6 * phase,0)),
        "bridge": maya_pos + V((.1,-3.85,1.16)),
        "bridge_rise": maya_pos.lerp(boat, .28) + V((.02, -.79, 1.36)),
        "jump": maya_pos.lerp(boat + V((-.93,2.9,.87)), .22 + .28*phase) + V((0, -.09, 1.0)),
        "wrist": maya_wrist.lerp(captain_pos + V((0,.29,1.31)), .24),
        "captain_cake": (captain_pos + V((0,.04,1.40))).lerp(cake + V((0,0,.08)), .27),
        "nia": nia_pos + V((.03,-.10,head_level)),
        "candles": cake + V((0,-.035,.39)),
        "party": boat + V((.03,-1.18,1.34)),
        "party_close": cake.lerp(nia_pos + V((0,-.16,1.49)), .56) + V((0,0,.18)),
        "timer": maya_wrist + V((0,-.072,.065)),
        "maya_deck": maya_pos + V((.02,-.10,head_level)),
    }[FRAMING[shot[1]][0]]
    _, start, end, start_roll, end_roll = FRAMING[shot[1]]
    u = .28 * phase + .72 * ease(phase)
    event = {"cart":"cart_roll", "handle":"handle_break", "slide":"slide", "bridge":"gate",
             "grab":"wrist", "bounce":"canopy", "land":"land", "blow":"blow"}.get(shot[1])
    impulse = .09 * bump(story, EVENTS[event], 38, 10) if event else 0
    camera.location = target + mix(start, end, u) + V((0, 0, impulse))
    aim(camera, target)
    roll = start_roll + (end_roll - start_roll) * u + .66 * impulse
    direction = camera.rotation_euler.to_matrix() @ Euler((0,0,roll)).to_matrix()
    camera.rotation_euler = direction.to_euler("XYZ", camera.rotation_euler)
    camera.data.lens = shot[2] + (7 * ease(unit(35.6, 36.70, story)) if shot[1] == "line" else 0)
    keyed(camera, frame, "location", "rotation_euler")
    keyed(camera.data, frame, "lens")


def make_scene(preview_frames=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Coastal City | The Last-Second Cake"
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 12
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, FRAMES
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 96
    scene.render.filepath = "//frames/delivery_"
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = .24
    scene.view_settings.view_transform = "Standard"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sunset(scene, layer(scene, "00 | Lilac dusk and warm key"))
    neon_bloom(scene)
    crowns = bay(scene)
    bakery_set(scene)
    market = market_set(scene)
    leaf, gate = bridge_set(scene)
    ferry, roof, wake, _ = ferry_set(scene)
    maya, arjun, nia, luis = (make_character(layer(scene, f"06 | {design.name} costume and rig"), design)
                              for design in (MAYA, ARJUN, NIA, LUIS))
    props = hero_props(scene, maya, nia)
    cameras = [camera_for(scene, f"{i+1:02} | {shot.replace('_', ' ').title()}", lens, round(start * FPS) + 1)
               for i, (start, shot, lens) in enumerate(SHOTS)]
    cut_neighbors = {round(start * FPS) + offset for start, _, _ in SHOTS for offset in (0, 1)}
    scene.camera = cameras[0]
    rng = random.Random(127)
    oranges = [(rng.uniform(-.91,.91), rng.uniform(-1.02,-.41), rng.uniform(.26,.93)) for _ in market[3]]
    camera_index = 0
    for frame in preview_frames or range(1, FRAMES + 1):
        time = (frame - 1) / FPS
        while camera_index + 1 < len(SHOTS) and frame >= round(SHOTS[camera_index + 1][0] * FPS) + 1:
            camera_index += 1
        shot = SHOTS[camera_index]
        end = SHOTS[camera_index + 1][0] if camera_index < len(SHOTS)-1 else SECONDS
        phase = unit(shot[0], end, time)
        t = 24.94 + 1.07 * phase if camera_index == 0 else time
        boat = ferry_position(t)
        ferry.location = boat
        leaf.rotation_euler.x = angle_of_bridge(t)
        gate.rotation_euler.y = -.82 * (1 - ease(unit(EVENTS["gate"]-.26, EVENTS["gate"]+.27, t)))
        roof.rotation_euler.y = .115 * bump(t, EVENTS["canopy"], 24, 4.7)
        roof.location.z = 2.57 - .079 * bump(t, EVENTS["canopy"], 29, 6.5)
        wake.scale.x = 1 + .06 * math.sin(t * 5.2)
        wake.location.y = .14 * math.sin(t * 6.4)
        keyed(ferry, frame, "location")
        keyed(leaf, frame, "rotation_euler")
        keyed(gate, frame, "rotation_euler")
        keyed(roof, frame, "rotation_euler", "location")
        keyed(wake, frame, "scale", "location")
        for i, crown in enumerate(crowns):
            crown.rotation_euler.x = .078 * math.sin(t*1.8 + i*.67)
            crown.rotation_euler.y = .042 * math.cos(t*1.6 + i*.88)
            keyed(crown, frame, "rotation_euler")
        cart, handle = frame_cart(t, frame, market, oranges)
        cast = cast_state(t, boat, maya, arjun, nia, luis, cart, handle)
        if preview_frames or frame % 2 == 1 or frame in cut_neighbors or frame == FRAMES:
            for rig in (maya, arjun, nia, luis):
                bake_character(rig, frame)
        frame_cake(t, frame, props, boat, cast, maya, nia)
        frame_camera(cameras[camera_index], shot, phase, t, boat, cast, cart, handle, props, maya, frame)
    prepare_viewport(scene)
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("--previews", type=int, nargs="*", default=[])
    parser.add_argument("--previews-only", action="store_true", help="Render stills without baking the full movie")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    output = args.scene.resolve()
    if output.suffix.lower() != ".blend" or any(not 1 <= f <= FRAMES for f in args.previews):
        parser.error(f"use a .blend scene and preview frames from 1 to {FRAMES}")
    if args.previews_only and not args.previews:
        parser.error("--previews-only requires at least one preview frame")
    output.parent.mkdir(parents=True, exist_ok=True)
    scene = make_scene(sorted(set(args.previews)) if args.previews_only else ())
    if args.previews_only:
        scene.render.use_motion_blur = False
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
    scene.render.resolution_percentage = 34
    scene.eevee.taa_render_samples = 6
    for frame in args.previews:
        scene.frame_set(frame)
        scene.render.filepath = str(output.parent / f"preview-{frame:04d}.jpg")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
