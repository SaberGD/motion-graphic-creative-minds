"""Animate The One-Dollar Lid in the reusable Coastal City set."""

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
from build_demo import aim, build_city, camera_for, facade, lamp, layer, prepare_viewport
from city_style import box, lettering, mesh, oval, paint, palm, pivot, stroke, tube

TIMELINE = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
FPS = TIMELINE["fps"]
FRAMES = TIMELINE["seconds"] * FPS
IMPACT = TIMELINE["events"]["impact"]
SEPARATE = TIMELINE["events"]["separate"]
SEAT = TIMELINE["events"]["seat"]
SPLASH = TIMELINE["events"]["splash"]
HOLDER = Vector((0.12, 0.13, 0.872))
V = Vector


def fraction(t, start, end):
    return min(1.0, max(0.0, (t - start) / (end - start)))


def smooth(t):
    return t * t * (3 - 2 * t)


def blend(start, end, amount):
    return V(start).lerp(V(end), amount)


def y_at(t):
    if t < 3.3:
        return 6.50 - 0.52 * (t - 1.4)
    if t < IMPACT:
        d = t - 3.3
        return 5.512 - 0.52 * d - 0.87 * d * d
    d = t - IMPACT
    return (y_at(IMPACT - 1e-6) - 2.30 * d - 1.24 * (1 - math.exp(-3.0 * d))
            - 1.12 * max(0, t - 12.9) ** 2)


BUMP_Y = y_at(IMPACT) - 1.3


def street_props(group):
    base = paint("sign_board", "386C78")
    lettering_color = paint("cream", glow=1.08)
    x, y = 4.85, 5.18
    box(group, "Lido Coffee sidewalk menu", (x, y, 0.84), (0.98, 0.108, 1.09), base, 0.075)
    box(group, "Menu feet", (x, y + 0.16, 0.18), (1.07, 0.56, 0.065), paint("ink"), 0.027)
    lettering(group, "LIDO COFFEE", (x, y - 0.062, 1.19), 0.13, lettering_color)
    lettering(group, "$1", (x, y - 0.067, 0.93), 0.38, lettering_color)
    lettering(group, "LIDS", (x, y - 0.062, 0.59), 0.21, lettering_color)

    # The hazard stripes and curbside sign make the obstacle readable in the moving shots.
    dark = paint("bump_rubber", "38334B")
    yellow = paint("bump_yellow", "F1AC55")
    for stripe in range(14):
        x1 = -4.36 + 0.623 * stripe
        vertices = []
        for step in range(11):
            u = step / 10
            y = BUMP_Y + (u - 0.5) * 0.80
            z = 0.021 + 0.143 * math.sin(math.pi * u) ** 1.3
            vertices.extend(((x1, y, z), (x1 + 0.6225, y, z)))
        quads = [(i, i + 1, i + 3, i + 2) for i in range(0, 20, 2)]
        mesh(group, "Speed bump strip", vertices, quads, [yellow if stripe % 2 else dark])
    sign_y = BUMP_Y - 2.1
    tube(group, "Traffic sign post", (4.77, sign_y, 0.12), (4.77, sign_y, 2.22), 0.036, 0.03, paint("ink"))
    diamond = box(group, "Amber warning diamond", (4.77, sign_y, 1.94),
                  (0.75, 0.075, 0.75), yellow, 0.047)
    diamond.rotation_euler.y = math.pi / 4
    stroke(group, "Bump road pictogram", [(4.49, sign_y - 0.042, 1.88), (4.61, sign_y - 0.042, 1.88),
           (4.70, sign_y - 0.042, 2.00), (4.84, sign_y - 0.042, 2.00), (4.92, sign_y - 0.042, 1.88),
           (5.05, sign_y - 0.042, 1.88)], 0.029, paint("ink"))
    extra = palm(group, (-6.24, -15.9, 0.16), 6.68, 0.79, 0.37)
    lamp(group, -5.10, -23.3)
    lamp(group, -5.10, -12.2)
    facade(group, "Marina House", 8.1, -20.8, 7.3, 7.6, 5.78, "78B6B0", "F4DAB4")
    facade(group, "Coral Arcade", 8.6, -32.6, 6.9, 7.25, 5.35, "DA937C", "F6CCAB")
    return extra


def make_coffee(group, car, head):
    cup = pivot(group, "Flying paper cup", HOLDER, car)
    cream, teal = paint("cream"), paint("cup_sleeve", "55A6A0")
    coffee = paint("coffee", "82442D")
    ring_specs = [(0.110, 0), (0.124, 0.052), (0.149, 0.286), (0.155, 0.312),
                  (0.136, 0.312), (0.104, 0.026)]
    sides = 40
    vertices = [(r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
                for r, z in ring_specs for i in range(sides)]
    faces = [tuple(reversed(range(sides)))]
    for ring in range(len(ring_specs) - 1):
        for i in range(sides):
            a, b = ring * sides + i, ring * sides + (i + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(range((len(ring_specs) - 1) * sides, len(vertices))))
    mug = mesh(group, "Open paper walls and inner lining", vertices, faces, [cream], parent=cup)
    for polygon in mug.data.polygons:
        polygon.use_smooth = True
    sleeve = [(r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
              for r, z in ((0.133, 0.073), (0.146, 0.22)) for i in range(sides)]
    sleeve_faces = [(i, (i + 1) % sides, (i + 1) % sides + sides, i + sides) for i in range(sides)]
    mesh(group, "Open seafoam paper sleeve", sleeve, sleeve_faces, [teal], parent=cup)
    badge = oval(group, "Lido cup badge", (0, -0.137, 0.152), (0.072, 0.012, 0.049), cream, cup)
    badge.rotation_euler.y = -0.08
    stroke(group, "Lido wave printed on cup", [(-0.040, -0.149, 0.142), (-0.021, -0.151, 0.156),
           (0.004, -0.152, 0.149), (0.026, -0.150, 0.163), (0.043, -0.148, 0.156)], 0.007, teal, cup)
    surface = oval(group, "Coffee inside the rim", (0, 0, 0.238), (0.129, 0.129, 0.024), coffee, cup)
    tube(group, "Center console cupholder", (HOLDER.x, HOLDER.y, 0.749), (HOLDER.x, HOLDER.y, 0.867),
         0.19, 0.174, paint("ink"), car, sides=32)
    rim = [(HOLDER.x + 0.142 * math.cos(i * math.tau / 48), HOLDER.y + 0.142 * math.sin(i * math.tau / 48),
            0.87) for i in range(49)]
    stroke(group, "Pale cupholder rim", rim, 0.018, paint("chrome"), car)

    puddle = oval(group, "Leading coffee glob", (0, 0, 0), (0.135, 0.095, 0.120), coffee, car)
    rng = random.Random(52)
    droplets = []
    for index in range(24):
        direction = V((rng.uniform(-1, 1), rng.uniform(-0.75, 0.30), rng.uniform(-0.30, 1.1)))
        size = rng.uniform(0.017, 0.053)
        droplet = oval(group, "Coffee droplet", (0, 0, 0), (size, size * 0.86, size * 1.34),
                       coffee if index % 4 else paint("coffee_glint", "C77846"), car)
        droplets.append((droplet, direction, droplet.scale.copy()))
    marks = [oval(group, "Coffee on sunglasses", point, size, coffee, head) for point, size in (
        ((-0.12, -0.260, 0.047), (0.061, 0.016, 0.034)),
        ((-0.077, -0.245, -0.062), (0.026, 0.014, 0.051)),
        ((0.117, -0.267, 0.073), (0.024, 0.014, 0.018)),
    )]
    mouth = oval(group, "Surprised mouth", (0.015, -0.220, -0.126), (0.049, 0.031, 0.047),
                 paint("ink"), head)
    smile = next(obj for obj in head.children if obj.name == "Side smile")
    return cup, surface, puddle, droplets, marks, mouth, smile


def segment(t, points):
    for (start, point_a), (end, point_b) in zip(points, points[1:]):
        if t <= end:
            return blend(point_a, point_b, smooth(fraction(t, start, end)))
    return V(points[-1][1])


def cup_position(t):
    return segment(t, ((IMPACT, HOLDER), (6.92, (0.47, -0.01, 1.48)), (7.66, (0.27, -0.27, 1.86)),
                       (8.42, (-0.04, -0.10, 1.73)), (9.26, (0.05, 0.14, 1.42)),
                       (SEAT, HOLDER), (10.57, (0.12, 0.13, 0.94)), (10.75, HOLDER)))


def coffee_position(t):
    return segment(t, ((SEPARATE, (0.06, -0.20, 2.04)), (9.41, (-0.07, -0.27, 2.19)),
                       (11.42, (-0.20, -0.34, 1.98)), (SPLASH, (-0.47, 0.28, 1.48))))


def key(obj, f, *paths):
    for path in paths:
        obj.keyframe_insert(path, frame=f)


def key_visibility(obj, visible, frame):
    obj.hide_render = not visible
    obj.hide_viewport = not visible
    key(obj, frame, "hide_render", "hide_viewport")


def animate_coffee(rig, story, frame):
    cup, surface, puddle, droplets, stains, mouth, smile = rig
    cup.location = cup_position(story)
    spin = smooth(fraction(story, IMPACT, SEAT))
    cup.rotation_euler = (0.38 * math.sin(spin * math.tau), math.tau * spin, -0.49 * math.sin(spin * math.pi))
    key(cup, frame, "location", "rotation_euler")
    key_visibility(surface, story < SEPARATE, frame)
    key_visibility(puddle, SEPARATE <= story < SPLASH, frame)
    center = coffee_position(story)
    puddle.location = center
    puddle.rotation_euler.y = story * 1.9
    key(puddle, frame, "location", "rotation_euler")
    after = max(0.0, story - SPLASH)
    split = story - SEPARATE
    for i, (drop, direction, size) in enumerate(droplets):
        # Early beads cling close to the liquid. The later fan reads as a single splash.
        show = (0.02 * (i % 6) <= split and after < 0.44 and (i < 9 or after > 0))
        scatter = 0.06 + min(0.17, split * 0.05) + after * (1.9 + i % 4 * 0.28)
        drop.location = center + direction * scatter + V((0, 0, -1.6 * after * after))
        drop.scale = size * (1 - 0.83 * fraction(after, 0.10, 0.45))
        key(drop, frame, "location", "scale")
        key_visibility(drop, show, frame)
    for stain in stains:
        key_visibility(stain, story >= SPLASH + 0.065, frame)
    surprised = 6.53 <= story < 13.43
    key_visibility(mouth, surprised, frame)
    key_visibility(smile, not surprised, frame)


def authored_camera(shot, u, story, car_pos, vehicle_rotation):
    travel = smooth(u)
    local_cup = cup_position(story)
    cup = car_pos + vehicle_rotation @ (local_cup + V((0, 0, 0.14)))
    tar = car_pos + V((0, -0.26, 1.10))
    roll = 0.0
    zoom = 0.0
    if shot == "hook":
        loc = cup + blend((0.68, -1.58, 0.68), (0.30, -1.08, 0.41), travel)
        tar = cup + V((0.015, -0.03, -0.035))
        roll = math.radians(-6 + 9 * travel)
    elif shot == "shop":
        loc = blend((2.05, 0.40, 2.49), (2.62, 2.22, 1.92), travel)
        tar = blend((4.13, 5.95, 1.30), (4.40, 5.56, 1.08), travel)
    elif shot == "rush":
        loc = car_pos + blend((-3.68, -7.85, 2.03), (-1.05, -4.19, 0.90), travel)
        tar.x += 0.18 + 0.10 * travel
        tar.z += 0.28 * (1 - travel)
        roll = math.radians(5 * math.sin(u * math.pi))
    elif shot == "wheel":
        tire = car_pos + vehicle_rotation @ V((-0.89, -1.30, 0.35))
        loc = tire + blend((-1.45, -1.98, 0.28), (-1.11, -0.89, 0.12), travel)
        tar = tire + V((-0.025, -0.16, -0.03))
        kick = max(0, story - IMPACT)
        if story >= IMPACT:
            loc.z += 0.12 * math.sin(38 * kick) * math.exp(-9 * kick)
            roll = 0.12 * math.sin(45 * kick) * math.exp(-10 * kick)
    elif shot == "orbit":
        angle = -2.24 + 1.62 * travel + 0.09 * u
        radius = 1.76 - 0.30 * math.sin(u * math.pi)
        loc = cup + V((radius * math.cos(angle), radius * math.sin(angle), 0.47 - 0.18 * travel))
        tar = cup + V((-0.13, 0.02, 0.07))
        roll = math.radians(6.5 * math.sin(u * math.pi))
    elif shot == "catch":
        loc = car_pos + blend((0.56, -1.35, 2.73), (0.51, -0.62, 2.19), travel)
        tar = cup.lerp(car_pos + vehicle_rotation @ (HOLDER + V((0, 0, 0.16))), 0.52)
        zoom = 3 * travel
    elif shot == "splash":
        punch = smooth(fraction(story, SPLASH - 0.15, SPLASH + 0.12))
        loc = car_pos + blend((-1.18, -2.05, 2.13), (-0.92, -1.45, 1.86), travel)
        tar = car_pos + vehicle_rotation @ V((-0.34 - 0.12 * punch, 0.24, 1.47))
        zoom = 8.0 * punch
        after = max(0, story - SPLASH)
        roll = 0.065 * math.sin(35 * after) * math.exp(-8 * after)
    else:
        loc = car_pos + blend((-1.74, -4.21, 1.73), (-6.85, -10.50, 4.12), travel)
        tar = car_pos + blend((0.0, -0.50, 1.08), (0.28, 2.70, 3.28), travel)
    return loc, tar, roll, zoom


def animate(scene, car, wheels, head, crowns, props):
    shots = TIMELINE["shots"]
    cameras = [camera_for(scene, shot["name"], shot["lens"], 1 + round(shot["start"] * FPS)) for shot in shots]
    scene.camera = cameras[0]
    index = 0
    for frame in range(1, FRAMES + 1):
        t = (frame - 1) / FPS
        if index + 1 < len(shots) and frame >= 1 + round(shots[index + 1]["start"] * FPS):
            index += 1
        shot = shots[index]
        end = shots[index + 1]["start"] if index + 1 < len(shots) else TIMELINE["seconds"]
        u = fraction(t, shot["start"], end)
        # The first shot is a flash-forward to the airborne cup, then the story plays in order.
        story = 7.12 + 1.08 * u if index == 0 else t
        arrive = smooth(fraction(story, 2.20, 4.94))
        kick = max(0.0, story - IMPACT)
        rear = max(0.0, story - IMPACT - 0.37)
        front_pulse = math.sin(15.5 * kick) * math.exp(-5.8 * kick)
        rear_pulse = math.sin(17 * rear) * math.exp(-7.4 * rear)
        car.location = (1.54 + 1.63 * (1 - arrive), y_at(story), 0.010 + 0.17 * front_pulse + 0.075 * rear_pulse)
        car.rotation_euler = (-0.13 * front_pulse + 0.07 * rear_pulse, 0.012 * math.sin(story * 5),
                              -0.18 * math.sin(math.pi * arrive))
        key(car, frame, "location", "rotation_euler")
        for wheel in wheels:
            axle = wheel.location.y
            bump = max(0, 1 - abs(car.location.y + axle - BUMP_Y) / 0.48)
            wheel.location.z = 0.371 + 0.09 * bump
            wheel.rotation_euler.x = (6.5 - car.location.y) / 0.367
            key(wheel, frame, "location", "rotation_euler")
        attention = smooth(fraction(story, 6.52, 7.13)) - smooth(fraction(story, 10.75, 11.65))
        recoil = math.sin(20 * max(0, story - SPLASH)) * math.exp(-7 * max(0, story - SPLASH))
        head.rotation_euler = (0.11 * front_pulse - 0.23 * recoil, 0.04 * math.sin(story * 4) + 0.11 * recoil,
                               0.52 * attention - 0.19 * recoil)
        key(head, frame, "rotation_euler")
        for j, crown in enumerate(crowns):
            crown.rotation_euler.x = 0.055 * math.sin(j * 0.81 + story * 1.65)
            crown.rotation_euler.y = 0.061 * math.sin(j * 0.66 + story * 1.50)
            key(crown, frame, "rotation_euler")
        animate_coffee(props, story, frame)
        camera = cameras[index]
        loc, target, roll, zoom = authored_camera(shot["id"], u, story, car.location.copy(), car.rotation_euler.to_matrix())
        camera.location = loc
        aim(camera, target)
        orientation = camera.rotation_euler.to_matrix() @ Euler((0, 0, roll)).to_matrix()
        camera.rotation_euler = orientation.to_euler("XYZ", camera.rotation_euler)
        camera.data.lens = shot["lens"] + zoom
        key(camera.data, frame, "lens")
        key(camera, frame, "location", "rotation_euler")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--previews", type=int, nargs="*", default=[])
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.output.suffix.lower() != ".blend" or any(f not in range(1, FRAMES + 1) for f in args.previews):
        parser.error(f"use a .blend destination and preview frames between 1 and {FRAMES}")
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    scene, car, wheels, head, crowns = build_city("Coastal City | The One-Dollar Lid", FRAMES, "coffee")
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.25
    street = layer(scene, "07 Story props")
    crowns.append(street_props(street))
    props = make_coffee(layer(scene, "08 Cup and coffee animation"), car, head)
    animate(scene, car, wheels, head, crowns, props)
    prepare_viewport(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    scene.render.resolution_percentage = 38
    scene.eevee.taa_render_samples = 8
    for frame in args.previews:
        scene.frame_set(frame)
        scene.render.filepath = str(output.parent / f"preview-{frame:03}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
