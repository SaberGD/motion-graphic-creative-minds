"""Costumed cast and procedural posing for Coastal City scenes."""

import math
from dataclasses import dataclass

from mathutils import Vector

from city_style import box, oval, paint, pivot, stroke, tube


@dataclass(frozen=True)
class CharacterDesign:
    name: str
    height: float
    build: float
    skin: str
    hair: str
    hair_shape: str
    shirt: str
    accent: str
    pants: str
    shoe: str
    wardrobe: str


MAYA = CharacterDesign("Maya", 1.0, 0.89, "BC7D60", "322B43", "braid",
                       "E77A57", "F7CE93", "48677E", "F1DFC6", "courier")
ARJUN = CharacterDesign("Arjun", 1.08, 1.25, "8A523E", "31283B", "beard",
                        "267E82", "E3C094", "36495E", "DBC6A4", "captain")
NIA = CharacterDesign("Nia", 1.02, 0.98, "794653", "2C2238", "puffs",
                      "A873B8", "F1A3A4", "926BB1", "F3BF88", "party")
LUIS = CharacterDesign("Luis", 0.93, 1.19, "C08262", "675568", "swept",
                       "688A7D", "E9AC51", "5B4E70", "AD776A", "vendor")


def mat(design, part, hex_code):
    return paint(f"{design.name.lower()}_{part}", hex_code)


def link_bone(group, name, width, material, root):
    return oval(group, name, (0, 0, 0), (width, width, 0.25), material, root)


def span(obj, a, b):
    a, b = Vector(a), Vector(b)
    direction = b - a
    obj.location = (a + b) * 0.5
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    obj.scale.z = direction.length * 0.62


def make_face(group, design, head, decorate_hair=None):
    skin = mat(design, "skin", design.skin)
    hair = mat(design, "hair", design.hair)
    ink = paint("ink")
    cream = paint("eye_white", "FFF1D5")
    build = design.build
    oval(group, "Hair silhouette", (0, 0.027, 0.034), (0.239 * build ** 0.4, 0.191, 0.253), hair, head)
    oval(group, "Face and jaw", (0, -0.058, -0.014), (0.213 * build ** 0.55, 0.171, 0.227), skin, head)
    oval(group, "Nose", (0, -0.225, -0.039), (0.057 * build, 0.056, 0.052), skin, head)
    eyes = []
    for side in (-1, 1):
        oval(group, "Ear", (side * 0.201 * build ** 0.55, -0.05, -0.033), (0.046, 0.040, 0.063), skin, head)
        eye = pivot(group, "Eye group", (0, 0, 0), head)
        scan = side * 0.094
        oval(group, "Ink eyelid", (scan, -0.205, 0.045), (0.073, 0.027, 0.072), ink, eye)
        oval(group, "Warm eye whites", (scan, -0.224, 0.042), (0.063, 0.025, 0.059), cream, eye)
        pupil = oval(group, "Pupil", (scan + 0.005, -0.246, 0.035), (0.026, 0.012, 0.038), ink, eye)
        oval(group, "Pupil catchlight", (-0.39, -0.71, 0.39), (0.26, 0.62, 0.23), cream, pupil)
        eyebrow = stroke(group, "Brows", [(scan - 0.055, -0.207, 0.128), (scan, -0.220, 0.147),
                         (scan + 0.056, -0.205, 0.133)], 0.016 if design.wardrobe != "captain" else 0.022, hair, head)
        eyes.append((eye, pupil, eyebrow, scan + 0.005))
    mouth = oval(group, "Open mouth", (0, -0.198, -0.118), (0.073, 0.026, 0.052), ink, head)
    grin = stroke(group, "Closed grin", [(-0.067, -0.203, -0.107), (-0.032, -0.219, -0.131),
                 (0.025, -0.219, -0.137), (0.072, -0.199, -0.111)], 0.012, ink, head)
    accents = mat(design, "accessory", design.accent)

    if decorate_hair is not None:
        tail = decorate_hair(group, design, head, hair, accents)
    elif design.hair_shape == "braid":
        for x, z, angle, width in ((-0.090, 0.162, -0.57, 0.144), (0.065, 0.181, 0.50, 0.157)):
            lock = oval(group, "Swept front lock", (x, -0.139, z), (width, 0.098, 0.072), hair, head)
            lock.rotation_euler.y = angle
        tail = pivot(group, "Ponytail swing", (0.13, 0.128, 0.118), head)
        for index in range(5):
            oval(group, "Braid segment", (0.030 + index * 0.018, 0.061 + index * 0.046, -index * 0.055),
                 (0.075 - index * 0.006, 0.077, 0.075), hair, tail)
        oval(group, "Braid tie", (0.116, 0.260, -0.217), (0.047, 0.06, 0.039), accents, tail)
        stroke(group, "Courier hair clip", [(-0.17, -0.218, 0.127), (-0.097, -0.223, 0.150)],
               0.012, accents, head)
    elif design.hair_shape == "puffs":
        tail = None
        for side in (-1, 1):
            center = Vector((side * 0.185, 0.044, 0.229))
            oval(group, "Curly puff", center, (0.136, 0.121, 0.131), hair, head)
            for i in range(8):
                angle = i * math.tau / 8
                oval(group, "Curl edge", center + Vector((0.092 * math.cos(angle), -0.023, 0.095 * math.sin(angle))),
                     (0.062, 0.073, 0.059), hair, head)
            loop = [(side * 0.218 + math.cos(i * math.tau / 26) * 0.045, -0.075,
                     -0.102 + math.sin(i * math.tau / 26) * 0.055) for i in range(27)]
            stroke(group, "Gold hoop", loop, 0.009, paint("marigold"), head)
        oval(group, "Party crown", (0, -0.128, 0.232), (0.115, 0.075, 0.04), accents, head)
        for i in range(3):
            tube(group, "Crown spike", (-0.053 + 0.053 * i, -0.152, 0.244),
                 (-0.059 + 0.059 * i, -0.152, 0.33 + (i == 1) * 0.042), 0.034, 0.002,
                 accents, head, sides=8)
    else:
        tail = None
        if design.hair_shape == "beard":
            oval(group, "Beard jaw", (0, -0.069, -0.144), (0.202, 0.155, 0.116), hair, head)
            oval(group, "Nautical cap", (0, 0.005, 0.203), (0.237, 0.208, 0.109), paint("cream"), head)
            oval(group, "Cap visor", (0, -0.193, 0.151), (0.206, 0.155, 0.034), ink, head)
            oval(group, "Brass cap badge", (0, -0.195, 0.221), (0.049, 0.018, 0.043), accents, head)
            for side in (-1, 1):
                oval(group, "Moustache", (side * 0.046, -0.239, -0.092), (0.055, 0.029, 0.023), hair, head)
            mouth.location.y -= 0.04
            grin.location.y -= 0.036
        else:
            for i in range(4):
                lock = oval(group, "Side-part gray hair", (-0.119 + 0.076 * i, -0.133, 0.159 + i * 0.012),
                            (0.107, 0.091, 0.065), hair, head)
                lock.rotation_euler.y = -0.48
            for side in (-1, 1):
                oval(group, "Vendor moustache", (0.05 * side, -0.233, -0.099), (0.067, 0.020, 0.030), hair, head)
    return eyes, mouth, grin, tail


def make_character(group, design, *, decorate_hair=None, decorate_wardrobe=None):
    root = pivot(group, design.name, (0, 0, 0))
    root.scale = (design.height,) * 3
    pelvis = pivot(group, "Upper body", (0, 0, 0.855), root)
    head = pivot(group, "Head control", (0, -0.001, 0.66), pelvis)
    width = design.build
    shirt = mat(design, "shirt", design.shirt)
    pants = mat(design, "trousers", design.pants)
    shoe = mat(design, "shoes", design.shoe)
    skin = mat(design, "skin", design.skin)
    accent = mat(design, "accent", design.accent)
    oval(group, "Torso", (0, 0.012, 0.24), (0.257 * width, 0.145 * width ** 0.45, 0.305), shirt, pelvis)
    oval(group, "Neck", (0, -0.008, 0.462), (0.083, 0.087, 0.147), skin, pelvis)
    oval(group, "Waist", (0, 0.008, 0.018), (0.20 * width, 0.126, 0.105), pants, pelvis)
    if decorate_wardrobe is not None:
        decorate_wardrobe(group, design, pelvis)
    elif design.wardrobe == "courier":
        box(group, "Courier backpack", (0, 0.163, 0.30), (0.365, 0.186, 0.438),
            paint("courier_bag", "4F8D93"), 0.064, pelvis)
        for side in (-1, 1):
            stroke(group, "Reflective strap", [(0.128 * side, -0.018, 0.465), (0.166 * side, -0.123, 0.380),
                   (0.165 * side, -0.125, 0.093)], 0.024, accent, pelvis)
        stroke(group, "Courier jacket zipper", [(0, -0.15, 0.083), (0, -0.16, 0.345)], 0.010, accent, pelvis)
    elif design.wardrobe == "captain":
        for side in (-1, 1):
            stroke(group, "Captain's gold epaulette", [(side * 0.16, 0, 0.432), (side * 0.25, 0, 0.423)],
                   0.025, accent, pelvis)
        for z in (0.14, 0.22, 0.30):
            oval(group, "Double-breasted button", (0.060, -0.139, z), (0.012, 0.013, 0.012), accent, pelvis)
    elif design.wardrobe == "party":
        tube(group, "Flared party dress", (0, 0.014, -0.28), (0, 0.014, 0.13),
             0.275, 0.156, shirt, pelvis, sides=24)
        tube(group, "Satin party belt", (0, 0.01, 0.092), (0, 0.01, 0.134), 0.172, 0.160, accent, pelvis, sides=24)
        for i in range(5):
            xx = (i - 2) * 0.077
            oval(group, "Dress embroidery", (xx, -0.241 + abs(xx) * 0.35, -0.224 + 0.04 * (i % 2)),
                 (0.020, 0.024, 0.021), accent, pelvis)
    else:
        box(group, "Market apron", (0, -0.134, 0.122), (0.295, 0.060, 0.391), accent, 0.035, pelvis)
        box(group, "Apron pocket", (0.03, -0.172, 0.060), (0.131, 0.038, 0.097),
            paint("vendor_pocket", "9A685A"), 0.018, pelvis)
    arms, legs = [], []
    for side in (-1, 1):
        arm = (link_bone(group, "Sleeve", 0.094 * width, shirt, root),
               link_bone(group, "Forearm", 0.064 * width, skin, root),
               oval(group, "Hand", (0, 0, 0), (0.072, 0.061, 0.073), skin, root))
        leg_material = skin if design.wardrobe in {"party", "shorts"} else pants
        foot = box(group, "Rounded shoe", (0, 0, 0), (0.146, 0.258, 0.12), shoe, 0.05, root)
        box(group, "Light sole", (0, -0.011, -0.042), (0.149, 0.253, 0.038), accent, 0.016, foot)
        leg = (link_bone(group, "Upper leg", 0.098 * width, leg_material, root),
               link_bone(group, "Lower leg", 0.075 * width, leg_material, root), foot)
        arms.append(arm)
        legs.append(leg)
    eyes, mouth, grin, tail = make_face(group, design, head, decorate_hair)
    return {"root": root, "pelvis": pelvis, "head": head, "arms": arms, "legs": legs,
            "eyes": eyes, "mouth": mouth, "grin": grin, "tail": tail, "design": design}


def pose(rig, mode, phase, intensity=1.0):
    """Pose limbs in character space; the caller owns placement and shot timing."""
    torso = rig["pelvis"]
    torso.location = (0, 0, 0.855)
    torso.rotation_euler = (0, 0, 0)
    if mode == "run":
        torso.location.z += 0.057 * math.cos(2 * phase)
        torso.rotation_euler = (0.23, 0.07 * math.sin(phase), 0.035 * math.sin(phase))
    elif mode == "slide":
        torso.location = (0, 0.08, 0.37)
        torso.rotation_euler.x = -0.93
    elif mode in ("jump", "stumble"):
        torso.rotation_euler.x = 0.30 if mode == "jump" else -0.18
    elif mode in ("grab", "blow"):
        torso.rotation_euler.x = 0.32 * intensity
    tilt = torso.rotation_euler.to_matrix()
    design = rig["design"]

    for i, side in enumerate((-1, 1)):
        s = math.sin(phase + i * math.pi)
        c = math.cos(phase + i * math.pi)
        hip = (0.117 * side, 0, torso.location.z)
        knee = (0.128 * side, -0.045, 0.454)
        ankle = (0.127 * side, 0.015, 0.095)
        armend = (0.29 * side, -0.07, 0.83)
        elbow = (0.31 * side, 0.005, 1.04)
        if mode == "run":
            knee = (0.133 * side, -0.16 - 0.31 * c, 0.52 + 0.08 * s)
            ankle = (0.137 * side, -0.43 * c, 0.088 + 0.34 * max(0, s))
            elbow = (side * 0.296, 0.06 + 0.22 * c, 1.01)
            armend = (0.263 * side, -0.20 + 0.16 * c, 1.09 + 0.11 * s)
        elif mode == "slide":
            knee = (0.132 * side, -0.43 - 0.12 * side, 0.31 + 0.12 * (i == 0))
            ankle = (0.135 * side, -0.89 + 0.16 * i, 0.083)
            elbow = (side * 0.288, -0.078, 0.66)
            armend = (side * 0.23, -0.37, 0.64)
        elif mode == "jump":
            knee = (0.154 * side, -0.46 + 0.28 * i, 0.68 - 0.17 * i)
            ankle = (0.143 * side, -0.26 + 0.44 * i, 0.42 - 0.12 * i)
            elbow = (side * 0.26, -0.37, 1.22 + 0.10 * i)
            armend = (side * 0.19, -0.66, 1.38 + 0.17 * i)
        elif mode == "grab":
            elbow = (side * 0.27, -0.36, 1.02)
            armend = (side * 0.19, -0.60, 1.0 + 0.18 * i)
        elif mode == "stumble":
            knee = (0.19 * side, -0.15 - 0.12 * s, 0.46)
            elbow = (side * 0.33, -0.19, 1.04)
            armend = (side * 0.49, -0.25, 1.18 + 0.14 * s)
        elif mode == "phone" and i == 1:
            elbow, armend = (0.33, -0.11, 1.10), (0.28, -0.35, 1.44)
        elif mode == "hold":
            elbow, armend = (0.27 * side, -0.16, 1.03), (0.19 * side, -0.39, 1.08)
        elif mode == "cheer":
            elbow = (side * 0.34, -0.07, 1.37)
            armend = (side * 0.40, -0.18, 1.64 + 0.07 * c)

        upper, lower, boot = rig["legs"][i]
        span(upper, hip, knee)
        span(lower, knee, ankle)
        boot.location = Vector(ankle) + Vector((0, -0.063, -0.028))
        boot.rotation_euler.x = (0.32 * s if mode == "run" else -0.13 * (mode == "slide"))
        shoulder = torso.location + tilt @ Vector((side * 0.219 * design.build, 0, 0.392))
        upper, lower, hand = rig["arms"][i]
        span(upper, shoulder, elbow)
        span(lower, elbow, armend)
        hand.location = armend


def expression(rig, time, yaw=0.0, mood="focused"):
    head = rig["head"]
    head.rotation_euler = (-0.115 if mood == "surprise" else 0.12 if mood == "blow" else -0.017,
                           0.04 * math.sin(time * 9), yaw)
    opened = mood in ("surprise", "blow", "talk")
    rig["mouth"].scale.z = (0.050 if mood == "surprise" else 0.037 if mood == "blow" else
                             0.035 + 0.018 * math.sin(time * 38) if mood == "talk" else 0.001)
    rig["mouth"].hide_render = not opened
    rig["grin"].hide_render = opened
    blink = 1 - 0.91 * max(0.0, 1 - abs((time % 2.93) - 2.69) / 0.075)
    for eye, pupil, brow, default_x in rig["eyes"]:
        eye.scale.z = blink
        pupil.location.x = default_x + 0.014 * math.sin(yaw)
        brow.location.z = 0.032 if mood == "surprise" else -0.010 if mood == "focused" else 0.012
    if rig["tail"] is not None:
        rig["tail"].rotation_euler = (0.10 * math.sin(time * 14), 0.20 * math.sin(time * 15), -0.09 * math.cos(time * 16))
