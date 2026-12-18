"""Build a five-second coastal city look test with no external assets."""

import argparse
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_style import box, color, lettering, mesh, oval, paint, palm, pivot, stroke, tube


FPS = 30
LAST_FRAME = 5 * FPS


def layer(scene, name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def sunset(scene, group):
    world = bpy.data.worlds.new("Lilac dusk")
    scene.world = world
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    background = nodes.get("Background")
    direction = nodes.new("ShaderNodeTexCoord")
    separate = nodes.new("ShaderNodeSeparateXYZ")
    height = nodes.new("ShaderNodeMath")
    height.operation = "MULTIPLY_ADD"
    height.inputs[1].default_value = -1.35
    height.inputs[2].default_value = 0.09
    gradient = nodes.new("ShaderNodeValToRGB")
    gradient.color_ramp.elements.remove(gradient.color_ramp.elements[1])
    gradient.color_ramp.elements[0].color = (*color("FFD19D"), 1)
    for position, tone in ((0.23, "F4A1A1"), (0.49, "BB85BD"), (1, "766CB0")):
        gradient.color_ramp.elements.new(position).color = (*color(tone), 1)
    links.new(direction.outputs["Normal"], separate.inputs[0])
    links.new(separate.outputs["Z"], height.inputs[0])
    links.new(height.outputs[0], gradient.inputs[0])
    links.new(gradient.outputs[0], background.inputs["Color"])

    # The disc and brush-shaped clouds are world-space forms, so camera parallax is natural.
    sun_center = (2.4, 100, 13.8)
    for radius, tone in ((7.6, "F9AE9C"), (6.2, "FFC3A1"), (4.6, "FFE0A7")):
        points = [(sun_center[0] + radius * math.cos(t * math.tau / 64),
                   sun_center[1] - (7.6 - radius) * 0.15,
                   sun_center[2] + radius * math.sin(t * math.tau / 64)) for t in range(64)]
        mesh(group, "Setting sun", points, [tuple(range(64))], [paint("sun_" + tone, tone, 1)])

    cloud_shapes = [
        (-28, 83, 18, 13, 1.15), (-12, 84, 21, 12, 1.25), (12, 84, 23, 21, 1.9),
        (-23, 90, 33, 24, 2.1), (10, 92, 38, 34, 2.5), (-31, 93, 9.7, 14, 0.55),
        (2, 81, 16, 10, 0.7), (-42, 84, 27, 14, 1.4), (36, 92, 29, 18, 1.6),
    ]
    for x, y, z, width, rise in cloud_shapes:
        outline = [(-1, 0), (-0.78, 0.10), (-0.63, 0.41), (-0.39, 0.43),
                   (-0.19, 0.83), (0.08, 0.72), (0.28, 0.93), (0.54, 0.52),
                   (0.76, 0.5), (1, 0.06), (0.68, -0.18), (0.17, -0.3), (-0.51, -0.19)]
        vertices = [(x + h * width / 2, y, z + v * rise) for h, v in outline]
        mesh(group, "Painted cloud", vertices, [tuple(range(len(vertices)))],
             [paint("cloud", "DC9DB4", 1)])
        edge = [(-1, 0), (-0.62, -0.02), (-0.17, -0.14), (0.29, -0.12),
                (0.75, -0.045), (1, 0.06), (0.68, -0.18), (0.17, -0.3), (-0.51, -0.19)]
        vertices = [(x + h * width / 2, y - 0.02, z + v * rise) for h, v in edge]
        mesh(group, "Sunlit cloud edge", vertices, [tuple(range(len(vertices)))],
             [paint("cloud_edge", "F8B8AC", 1)])

    sun_data = bpy.data.lights.new("Warm side light", "SUN")
    sun_data.energy = 2.55
    sun_data.angle = math.radians(6)
    light = bpy.data.objects.new(sun_data.name, sun_data)
    group.objects.link(light)
    light.location = (-9, -12, 12)
    aim(light, (0, 4, 0))


def neon_bloom(scene):
    tree = bpy.data.node_groups.new("Soft glow on practical lights", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    render = tree.nodes.new("CompositorNodeRLayers")
    glow = tree.nodes.new("CompositorNodeGlare")
    glow.inputs["Type"].default_value = "Fog Glow"
    glow.inputs["Threshold"].default_value = 0.88
    glow.inputs["Strength"].default_value = 0.24
    glow.inputs["Size"].default_value = 0.23
    output = tree.nodes.new("NodeGroupOutput")
    render.location, glow.location, output.location = (0, 0), (290, 0), (560, 0)
    tree.links.new(render.outputs["Image"], glow.inputs["Image"])
    tree.links.new(glow.outputs["Image"], output.inputs["Image"])


def gulls(group, frame_end):
    for index, (x, y, z) in enumerate(((-16, 56, 14.6), (-11, 61, 15.3), (-13, 64, 13.7))):
        bird = pivot(group, "Gliding gull", (x, y, z))
        ink = paint("distant_bird", "765F8E", 1)
        wings = []
        for side in (-1, 1):
            wing = pivot(group, "Gull wing", (0, 0, 0), bird)
            crest = [(0, 0, 0), (side * 0.34, 0, 0.19), (side * 0.65, 0, 0.23),
                     (side * 0.94, 0, 0.11), (side * 0.64, 0, 0.13), (side * 0.32, 0, 0.07)]
            mesh(group, "Ink wing silhouette", crest, [tuple(range(len(crest)))], [ink], parent=wing)
            wings.append((wing, side))
        for frame in range(1, frame_end + 1):
            t = (frame - 1) / (frame_end - 1)
            bird.location = (x + 9.1 * t, y + 3 * t, z + 0.38 * math.sin(5 * t + index))
            bird.keyframe_insert("location", frame=frame)
            for wing, side in wings:
                wing.rotation_euler.y = side * 0.36 * math.sin(20 * t + index * 1.9)
                wing.keyframe_insert("rotation_euler", index=1, frame=frame)


def waterfront(group, rng):
    box(group, "Coastal boulevard", (0, 15, -0.18), (9.0, 110, 0.36), paint("asphalt"))
    box(group, "Hotel sidewalk", (5.70, 15, -0.08), (2.4, 110, 0.45), paint("concrete"))
    box(group, "Ocean walk", (-6.08, 15, -0.08), (3.15, 110, 0.45), paint("concrete"))
    box(group, "Sea wall", (-7.8, 15, -0.47), (0.5, 110, 1.2), paint("lavender"))
    box(group, "Turquoise bay", (-63, 28, -0.83), (112, 156, 0.3), paint("bay", "528CA2", 1))
    box(group, "Hotel lots", (20, 15, -0.24), (27, 110, 0.46), paint("asphalt"))

    for x in (-4.48, 4.48, -7.42):
        box(group, "Pale curb", (x, 15, 0.14), (0.13, 110, 0.17), paint("cream"))
    for x in (-0.1, 0.1):
        box(group, "Double amber line", (x, 12, 0.007), (0.07, 100, 0.012), paint("marigold"))
    for y in range(-28, 61, 7):
        for x in (-3.47, 3.47):
            box(group, "Road dash", (x, y, 0.008), (0.045, 2.55, 0.014), paint("cream"))
    for y in range(-26, 63, 2):
        for x, width in ((-6.05, 2.94), (5.65, 2.17)):
            box(group, "Pavement seam", (x, y, 0.148), (width, 0.016, 0.009), paint("sidewalk_seam", "AD8490"))
    for i in range(14):
        box(group, "Crossing stripe", (-4.07 + i * 0.61, 18.8, 0.009), (0.31, 2.0, 0.015), paint("cream"))

    for y in range(-22, 61, 3):
        tube(group, "Seafront railing post", (-7.44, y, 0.21), (-7.44, y, 1.15), 0.038, 0.038, paint("ink"))
    for z in (0.61, 1.1):
        tube(group, "Seafront railing", (-7.44, -23, z), (-7.44, 63, z), 0.042, 0.042, paint("teal"))
    for _ in range(135):
        x, y = rng.uniform(-53, -8.2), rng.uniform(-14, 101)
        width = rng.uniform(0.2, 2.4)
        stroke(group, "Water glint", [(x - width, y, -0.674), (x, y, -0.671),
                                    (x + width * 0.65, y + 0.14, -0.674)],
               rng.uniform(0.011, 0.047), paint("water_light", "9DC8CA", 1))
    for y in (-0.9, 6.8, 14.2, 24.8, 35.6, 45.2):
        x = rng.uniform(-3.0, 3.1)
        stroke(group, "Pavement crack", [(x, y, 0.009), (x + 0.11, y + 0.33, 0.009),
                                         (x + 0.06, y + 0.60, 0.009), (x + 0.18, y + 0.97, 0.009)],
               0.011, paint("crack", "4A4259"))

    # Break up the promenade silhouette with a small timber fishing pier.
    pier = paint("pier", "AC777F")
    box(group, "Fishing pier", (-11.32, 23.0, -0.15), (7.55, 2.08, 0.22), pier, 0.045)
    box(group, "Pier T deck", (-14.74, 23.0, -0.15), (1.64, 4.16, 0.22), pier, 0.045)
    for x in (-9.1, -11.2, -13.25, -15.04):
        for y in (22.16, 23.84):
            tube(group, "Pier timber pile", (x, y, -0.89), (x, y, 0.48), 0.105, 0.105, paint("bark"))
    for y in (22.16, 23.84):
        tube(group, "Wood pier rail", (-14.88, y, 0.43), (-8.0, y, 0.43), 0.041, 0.041, paint("cream"))


def facade(group, name, x, y, width, depth, height, wall, trim, sign=None):
    """Build a corner hotel with wraparound Deco trim and individually colored panes."""
    center_x, center_y = x + width / 2, y + depth / 2
    shell = paint(name + "_wall", wall)
    band = paint(name + "_trim", trim)
    box(group, name, (center_x, center_y, height / 2), (width, depth, height), shell, 0.22)
    for z, thickness in ((0.32, 0.29), (2.4, 0.21), (2.71, 0.09),
                         (height - 0.39, 0.11), (height - 0.15, 0.18), (height + 0.10, 0.19)):
        box(group, name + " wraparound band", (center_x, center_y, z),
            (width + 0.22, depth + 0.23, thickness), band, 0.065)
    for level in range(3):
        box(group, name + " roof step", (center_x + 0.24, center_y + 0.1, height + 0.26 + level * 0.16),
            (width - 0.48 - 0.52 * level, depth - 0.55 - 0.73 * level, 0.29), band, 0.075)

    window_colors = [paint("glass"), paint("glass_rose", "A77E9C"), paint("glass_cool", "629CAE"),
                     paint("glass_lit", "F3B87F", 1), paint("glass_cool", "629CAE")]
    floors = [3.51 + 1.45 * floor for floor in range(int((height - 3.0) / 1.45) + 1)
              if 3.51 + 1.45 * floor < height - 0.65]
    for floor, z in enumerate(floors):
        for index in range(int(depth / 1.65)):
            wy = y + 0.93 + index * 1.68
            box(group, "Hotel window frame", (x - 0.055, wy, z), (0.15, 1.13, 0.94), paint("ink"), 0.045)
            box(group, "Hotel window", (x - 0.14, wy, z), (0.029, 1.0, 0.80),
                window_colors[(index * 2 + floor + len(name)) % len(window_colors)], 0.026)
            box(group, "Window sill", (x - 0.11, wy, z - 0.48), (0.19, 1.25, 0.09), band, 0.02)
            box(group, "Window divider", (x - 0.161, wy, z), (0.019, 0.035, 0.8), paint("ink"))
        for index in range(int(width / 1.77)):
            wx = x + 1.01 + 1.7 * index
            box(group, "Corner window frame", (wx, y - 0.06, z), (1.13, 0.15, 0.94), paint("ink"), 0.04)
            box(group, "Corner window", (wx, y - 0.15, z), (1.0, 0.027, 0.8),
                window_colors[(index + 2 * floor) % len(window_colors)], 0.026)
    for index in range(int(depth / 2.26)):
        wy = y + 1.14 + 2.26 * index
        box(group, "Ground floor picture window", (x - 0.03, wy, 1.34), (0.21, 1.86, 1.66), paint("ink"), 0.1)
        box(group, "Ground floor glass", (x - 0.149, wy, 1.34), (0.024, 1.64, 1.43),
            paint("storefront", "545B77"), 0.075)
        box(group, "Transom", (x - 0.17, wy, 1.70), (0.023, 1.68, 0.041), band)
        box(group, "Lobby light", (x - 0.18, wy - 0.5, 1.92), (0.023, 0.21, 0.055), paint("sign", glow=1.6))

    if sign:
        for i in range(3):
            box(group, "Corner fin", (x + 0.36 + i * 0.32, y - 0.18, height - 2.33),
                (0.15, 0.37, 4.96 - 0.35 * i), band, 0.055)
        sign_x = x + 0.30
        box(group, "Motor lodge blade sign", (sign_x, y - 0.50, height - 2.05),
            (1.33, 0.20, 3.59), paint("ink"), 0.12)
        for side in (-1, 1):
            box(group, "Blade sign neon", (sign_x + side * 0.54, y - 0.617, height - 2.05),
                (0.025, 0.024, 3.15), paint("sign_cool", glow=1.65))
        for i, letter in enumerate(sign):
            lettering(group, letter, (sign_x, y - 0.625, height - 0.79 - i * 0.61),
                      0.55, paint("sign", glow=1.9))
        box(group, "Rounded entrance canopy", (x - 0.26, y + 1.78, 2.45), (2.0, 3.52, 0.27), band, 0.12)
        box(group, "Canopy neon", (x - 1.28, y + 1.78, 2.45), (0.045, 3.07, 0.065),
            paint("sign_cool", glow=1.8), 0.014)
        lettering(group, "MOTOR LODGE", (x - 1.31, y + 1.78, 2.61), 0.23, paint("cream", glow=1.2),
                  rotation=(math.pi / 2, 0, -math.pi / 2))
        for offset in (-0.35, 0.35):
            box(group, "Neon corner accent", (x + 1.79, y - 0.181, 2.32 + offset),
                (2.0, 0.045, 0.032), paint("sign_cool", glow=1.45), 0.012)
        lettering(group, "MOTOR LODGE", (x + 1.81, y - 0.20, 2.31),
                  0.205, paint("cream", glow=1.18))
        for offset in (3.25, 5.03, 6.80):
            wx = x + offset
            box(group, "Lido Coffee window frame", (wx, y - 0.057, 1.28), (1.48, 0.14, 1.49),
                paint("ink"), 0.075)
            box(group, "Lido Coffee window reflection", (wx, y - 0.142, 1.30), (1.34, 0.035, 1.32),
                paint("storefront", "545B77"), 0.063)
            box(group, "Lido Coffee window divider", (wx, y - 0.17, 1.30), (0.044, 0.033, 1.32), band)
            box(group, "Lit diner counter", (wx, y - 0.165, 0.99), (1.14, 0.022, 0.055),
                paint("sign", glow=1.28))
        box(group, "Coffee awning", (x + 5.03, y - 0.53, 2.33), (5.22, 1.17, 0.21),
            paint("mint"), 0.079)
        lettering(group, "LIDO COFFEE", (x + 5.03, y - 1.135, 2.33), 0.17, paint("ink"))


def skyline(group, rng):
    tones = ("857BA7", "967EA4", "7C83A8", "AA85A6")
    for i in range(21):
        x = -27 + i * 3.2
        y = rng.uniform(63, 78)
        width, depth, height = rng.uniform(1.9, 4), rng.uniform(2, 4.8), rng.uniform(2.0, 9.8)
        tone = tones[i % len(tones)]
        box(group, "Distant tower", (x, y, height / 2), (width, depth, height), paint("tower_" + tone, tone, 1))
        box(group, "Penthouse", (x + width * 0.15, y + 0.35, height + 0.45),
            (width * 0.54, depth * 0.56, 0.9), paint("tower_" + tone, tone, 1))
        for row in range(1, int(height * 0.88)):
            for col in (-0.3, 0, 0.3):
                if rng.random() > 0.35:
                    box(group, "Distant lit pane", (x + width * col, y - depth / 2 - 0.02, row * 1.07),
                        (0.32, 0.022, 0.13), paint("tower_window", "D3A9AD", 1))


def lamp(group, x, y):
    pole = [(x, y, 0.17), (x, y, 4.04), (x + 0.08, y, 4.33), (x + 0.35, y, 4.55), (x + 0.97, y, 4.55)]
    stroke(group, "Bent street light", pole, 0.056, paint("ink"))
    box(group, "Lamp housing", (x + 0.98, y, 4.51), (0.53, 0.20, 0.16), paint("ink"), 0.06)
    box(group, "Lamp diffuser", (x + 0.98, y, 4.423), (0.39, 0.13, 0.032), paint("cream", glow=1.8), 0.013)


def driver(group, parent):
    """An original inked cartoon driver built from editable 3D parts."""
    root = pivot(group, "Driver body", (-0.47, 0.55, 0.76), parent)
    shirt = paint("driver_shirt", "388C8A")
    skin = paint("skin")
    hair = paint("ink")
    oval(group, "Driver jacket", (0, 0, 0.26), (0.287, 0.175, 0.29), shirt, root)
    oval(group, "Open shirt collar", (0, -0.127, 0.45), (0.135, 0.065, 0.11), paint("cream"), root)
    tube(group, "Neck", (0, 0, 0.41), (0, 0, 0.60), 0.095, 0.09, skin, root)
    for side in (-1, 1):
        shoulder = (side * 0.22, -0.04, 0.34)
        elbow = (side * 0.25, -0.25, 0.20)
        hand = (side * 0.15, -0.45, 0.34)
        stroke(group, "Rolled sleeve", [shoulder, elbow], 0.104, shirt, root)
        stroke(group, "Forearm", [elbow, hand], 0.064, skin, root)
        oval(group, "Hand on wheel", hand, (0.071, 0.065, 0.072), skin, root)
    wheel = [(0.172 * math.cos(i * math.tau / 48), -0.449 - 0.051 * math.sin(i * math.tau / 48),
              0.32 + 0.157 * math.sin(i * math.tau / 48)) for i in range(49)]
    stroke(group, "Steering wheel", wheel, 0.023, hair, root)

    head = pivot(group, "Driver head turn", (0, 0, 0.69), root)
    oval(group, "Swept hair silhouette", (0, 0.033, 0.051), (0.223, 0.208, 0.255), hair, head)
    oval(group, "Face", (0, -0.063, -0.007), (0.194, 0.174, 0.219), skin, head)
    oval(group, "Nose", (0, -0.235, -0.014), (0.052, 0.065, 0.056), skin, head)
    for side in (-1, 1):
        oval(group, "Ear", (side * 0.186, -0.055, -0.023), (0.052, 0.055, 0.079), skin, head)
        oval(group, "Sunglasses frame", (side * 0.093, -0.215, 0.049), (0.088, 0.036, 0.060),
             paint("cream"), head)
        oval(group, "Sunglasses lens", (side * 0.093, -0.243, 0.049), (0.073, 0.016, 0.045),
             paint("ink"), head)
        stroke(group, "Lens reflection", [(side * 0.093 - 0.030, -0.257, 0.045),
                                          (side * 0.093 + 0.003, -0.257, 0.070)], 0.007,
               paint("chrome"), head)
    stroke(group, "Glasses bridge", [(-0.039, -0.245, 0.049), (0.039, -0.245, 0.049)], 0.014,
           paint("cream"), head)
    stroke(group, "Side smile", [(-0.065, -0.214, -0.102), (0.003, -0.223, -0.119),
                                 (0.077, -0.207, -0.093)], 0.012, hair, head)
    oval(group, "Driver cap", (0, 0.002, 0.158), (0.208, 0.192, 0.123), paint("marigold"), head)
    oval(group, "Cap bill", (0, -0.174, 0.132), (0.181, 0.165, 0.03), paint("marigold"), head)
    return head


def roadster(group):
    car = pivot(group, "Coral roadster", (0, 0, 0))
    coral = paint("car")
    ink = paint("ink")
    stripe = paint("cream")
    chrome = paint("chrome")
    car_shadow(group, car)
    # The arches run through the whole rocker panel so the wheels stay readable in profile.
    lower = [(-2.11, 0.30), (-1.76, 0.30), (-1.72, 0.46), (-1.54, 0.68),
             (-1.30, 0.76), (-1.08, 0.68), (-0.90, 0.46), (-0.86, 0.30),
             (0.84, 0.30), (0.89, 0.46), (1.06, 0.69), (1.30, 0.76),
             (1.54, 0.68), (1.72, 0.46), (1.78, 0.30), (2.11, 0.30)]
    profile = lower + [(2.10, 0.70), (1.86, 0.94), (1.07, 0.97), (0.55, 0.91),
                       (-0.55, 0.91), (-0.97, 0.88), (-1.76, 0.82), (-2.15, 0.70)]
    count = len(profile)
    for side in (-1, 1):
        outer = [(side * (0.98 - 0.13 * max(0, abs(y) - 1.65)), y, z) for y, z in profile]
        inner = [(x - 0.15 * side, y, z) for x, y, z in outer]
        faces = [tuple(range(count)), tuple(reversed(range(count, 2 * count)))]
        faces.extend((i, i + count, (i + 1) % count + count, (i + 1) % count) for i in range(count))
        if side < 0:
            faces = [tuple(reversed(face)) for face in faces]
        panel = mesh(group, "Roadster sculpted quarter panel", outer + inner, faces, [coral], parent=car)
        bevel = panel.modifiers.new("Panel highlights", "BEVEL")
        bevel.width, bevel.segments = 0.045, 2
        stroke(group, "Ivory speed stripe", [(side * 0.955, -2.0, 0.70), (side * 0.996, -1.65, 0.757),
                                             (side * 0.996, 1.60, 0.834), (side * 0.955, 2.0, 0.763)],
               0.027, stripe, car)
        box(group, "Door pull", (side * 0.99, 0.51, 0.858), (0.031, 0.17, 0.032), chrome, 0.012, car)
        box(group, "Side mirror", (side * 1.05, -0.53, 0.965), (0.23, 0.15, 0.105), coral, 0.041, car)

    box(group, "Undercarriage", (0, 0, 0.40), (1.55, 3.96, 0.26), ink, 0.1, car)
    box(group, "Cockpit floor", (0, 0.22, 0.62), (1.58, 1.44, 0.22), ink, 0.12, car)
    hood = box(group, "Long curved bonnet", (0, -1.36, 0.708), (1.77, 1.69, 0.24), coral, 0.105, car)
    hood.rotation_euler.x = 0.081
    box(group, "Rear deck", (0, 1.62, 0.765), (1.75, 1.01, 0.34), coral, 0.11, car)
    box(group, "Dark front grille", (0, -2.125, 0.517), (1.73, 0.16, 0.27), ink, 0.066, car)
    box(group, "Chrome front bumper", (0, -2.158, 0.348), (1.86, 0.17, 0.095), chrome, 0.039, car)
    box(group, "Plate", (0, -2.218, 0.46), (0.33, 0.044, 0.12), stripe, 0.018, car)
    lettering(group, "BR-05", (0, -2.244, 0.463), 0.081, ink, parent=car)
    for side in (-1, 1):
        box(group, "Headlight rim", (side * 0.653, -2.203, 0.559), (0.366, 0.040, 0.155), chrome, 0.035, car)
        box(group, "Amber headlight", (side * 0.653, -2.23, 0.559), (0.31, 0.026, 0.107),
            paint("headlight", "FFE3B7", 1.65), 0.022, car)
        box(group, "Rear light", (side * 0.65, 2.145, 0.62), (0.42, 0.046, 0.12),
            paint("rear_light", "E94454", 1.35), 0.029, car)
        seat = box(group, "Cream bucket seat", (side * 0.46, 0.84, 0.94), (0.48, 0.28, 0.58),
                   stripe, 0.10, car)
        seat.rotation_euler.x = -0.17
        box(group, "Headrest", (side * 0.46, 0.894, 1.25), (0.29, 0.20, 0.17), stripe, 0.072, car)

    frame = [(-0.83, -0.59, 0.842), (-0.77, -0.33, 1.325), (0.77, -0.33, 1.325), (0.83, -0.59, 0.842)]
    stroke(group, "Wraparound windscreen trim", frame, 0.031, chrome, car)
    stroke(group, "Windscreen bottom trim", [frame[0], frame[-1]], 0.023, ink, car)
    mesh(group, "Windscreen edge glint", [(-0.774, -0.349, 1.31), (-0.60, -0.349, 1.31),
                                         (-0.81, -0.579, 0.88)], [(0, 1, 2)],
         [paint("glass_cool", "629CAE")], parent=car)

    wheels = []
    for side in (-1, 1):
        for y in (-1.3, 1.3):
            wheel = pivot(group, "Spinning wheel", (side * 0.88, y, 0.371), car)
            wheels.append(wheel)
            tube(group, "Tyre", (-0.132, 0, 0), (0.132, 0, 0), 0.367, 0.367,
                 paint("tyre", "262439"), wheel, sides=32)
            for radius, depth, material in ((0.299, 0.137, chrome), (0.264, 0.14, ink), (0.08, 0.153, chrome)):
                tube(group, "Wheel hub", (side * (depth - 0.008), 0, 0), (side * (depth + 0.008), 0, 0),
                     radius, radius, material, wheel, sides=28)
            for i in range(5):
                angle = i * math.tau / 5
                spoke = box(group, "Alloy spoke", (side * 0.153, -0.163 * math.sin(angle), 0.163 * math.cos(angle)),
                            (0.028, 0.058, 0.225), chrome, 0.009, wheel)
                spoke.rotation_euler.x = angle
    return car, wheels, driver(group, car)


def car_shadow(group, car):
    """Paint a feathered contact shadow under the car's hand-inked silhouette."""
    # Keep the shadow on the roadway while the suspension bobs along the same path.
    shadow = pivot(group, "Road contact shadow", (0, 0, 0))
    follow = shadow.constraints.new("COPY_LOCATION")
    follow.target = car
    follow.use_z = False
    material = bpy.data.materials.new("Roadster contact shadow")
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    coordinates = nodes.new("ShaderNodeTexCoord")
    planar = nodes.new("ShaderNodeVectorMath")
    planar.operation = "MULTIPLY"
    planar.inputs[1].default_value = (1, 1, 0)
    distance = nodes.new("ShaderNodeVectorMath")
    distance.operation = "DISTANCE"
    distance.inputs[1].default_value = (0.5, 0.5, 0)
    falloff = nodes.new("ShaderNodeMapRange")
    falloff.interpolation_type = "SMOOTHERSTEP"
    falloff.inputs["From Min"].default_value = 0.28
    falloff.inputs["From Max"].default_value = 0.49
    falloff.inputs["To Min"].default_value = 0.66
    falloff.inputs["To Max"].default_value = 0.0
    dark = nodes.new("ShaderNodeEmission")
    dark.inputs["Color"].default_value = (*color("28243C"), 1)
    mix = nodes.new("ShaderNodeMixShader")
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    output = nodes.new("ShaderNodeOutputMaterial")
    links.new(coordinates.outputs["Generated"], planar.inputs[0])
    links.new(planar.outputs[0], distance.inputs[0])
    links.new(distance.outputs["Value"], falloff.inputs[0])
    links.new(falloff.outputs[0], mix.inputs[0])
    links.new(transparent.outputs[0], mix.inputs[1])
    links.new(dark.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs["Surface"])
    points = [(-1.48, -2.62, 0.019), (1.58, -2.62, 0.019), (1.58, 2.58, 0.019), (-1.48, 2.58, 0.019)]
    mesh(group, "Feathered shadow", points, [(0, 1, 2, 3)], [material], parent=shadow)


def camera_for(scene, name, lens, start):
    camera_data = bpy.data.cameras.new(name)
    camera_data.lens = lens
    camera_data.sensor_fit = "VERTICAL"
    camera_data.sensor_height = 29
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.timeline_markers.new(name, frame=start).camera = camera
    return camera


def animate(scene, car, wheels, head, crowns):
    cut = 62
    wide = camera_for(scene, "01 Waterfront reveal", 21.0, 1)
    close = camera_for(scene, "02 Roadster tracking shot", 24.0, cut)
    scene.camera = wide

    for frame in range(1, LAST_FRAME + 1):
        t = (frame - 1) / (LAST_FRAME - 1)
        ease = t * t * (3 - 2 * t)
        car.location = (1.63 - 0.26 * ease, 10.2 - 13.6 * t, 0.005 + 0.009 * math.sin(t * 62))
        car.rotation_euler = (0, 0.013 * math.sin(t * 9), -0.08 * math.sin(math.pi * t))
        car.keyframe_insert("location", frame=frame)
        car.keyframe_insert("rotation_euler", frame=frame)
        for wheel in wheels:
            wheel.rotation_euler.x = 13.6 * t / 0.367
            wheel.keyframe_insert("rotation_euler", index=0, frame=frame)
        head.rotation_euler.z = -0.26 * math.sin(math.pi * t) - 0.14 * ease
        head.rotation_euler.y = 0.036 * math.sin(t * 14)
        head.keyframe_insert("rotation_euler", frame=frame)
        for index, crown in enumerate(crowns):
            crown.rotation_euler.x = 0.042 * math.sin(index * 0.81 + t * 7.7)
            crown.rotation_euler.y = 0.054 * math.sin(index * 0.66 + t * 6.1)
            crown.keyframe_insert("rotation_euler", frame=frame)

        if frame < cut:
            phase = (frame - 1) / (cut - 2)
            wide.location = (-9.80 + 1.70 * phase, -11.9 + 2.08 * phase, 4.38 - 0.70 * phase)
            aim(wide, (-2.15 + 2.55 * phase, 16.3, 3.55 - 0.23 * phase))
            wide.data.lens = 21 - 1.8 * phase
            wide.data.keyframe_insert("lens", frame=frame)
            camera = wide
        else:
            phase = (frame - cut) / (LAST_FRAME - cut)
            close.location = (-1.85 + 0.89 * phase, car.location.y - 10.5 + 3.4 * phase, 2.61 - 0.72 * phase)
            aim(close, (car.location.x + 0.35, car.location.y - 0.53, 2.14 - 0.33 * phase))
            camera = close
        camera.keyframe_insert("location", frame=frame)
        camera.keyframe_insert("rotation_euler", frame=frame)


def build_city(title, frame_end, render_prefix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = title
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, frame_end
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = f"//frames/{render_prefix}_"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"

    rng = random.Random(71)
    sky = layer(scene, "01 Sunset and light")
    sunset(scene, sky)
    gulls(sky, frame_end)
    neon_bloom(scene)
    waterfront(layer(scene, "02 Road and seafront"), rng)
    city = layer(scene, "03 Art Deco blocks")
    facade(city, "Lido Motor Lodge", 6.67, 8.8, 8.4, 11.5, 7.72, "DB817E", "FFD3AF", "LIDO")
    facade(city, "Mint Court", 6.86, 21.0, 8.74, 10.7, 8.85, "77B7B4", "B9DFC8")
    facade(city, "Dune House", 7.0, 33.0, 8.0, 11.2, 6.45, "A993C2", "F4BDAD")
    facade(city, "Bayside Arcade", 6.84, 46.7, 7.8, 10.5, 9.3, "C99F88", "F2CEAB")
    skyline(layer(scene, "04 Distant skyline"), rng)
    plants = layer(scene, "05 Palms and street furniture")
    crowns = [palm(plants, (x, y, 0.16), h, lean, phase) for x, y, h, lean, phase in (
        (-6.18, -0.6, 7.15, 0.78, 0.19), (-6.1, 10.8, 6.15, 0.58, 0.48),
        (-6.37, 20.8, 7.05, 0.87, 0.43), (-6.23, 32, 6.45, 0.50, 0.24),
        (-6.31, 44, 7.85, 0.61, 0.82), (5.51, 18.95, 6.35, -0.56, 0.56),
        (5.63, 31.7, 6.8, -0.62, 0.26), (5.64, 43.2, 6.42, -0.49, 0.56),
    )]
    for x, y in ((-5.12, 4.0), (-5.08, 16.0), (-5.11, 27), (-5.09, 38), (-5.11, 51), (5.19, 8.0)):
        lamp(plants, x, y)
    for y in (3.0, 14.3, 26.2, 38.4):
        box(plants, "Public bench seat", (-6.95, y, 0.63), (0.39, 1.48, 0.085), paint("cream"), 0.039)
        box(plants, "Public bench back", (-7.13, y, 0.85), (0.095, 1.48, 0.29), paint("mint"), 0.032)
        for offset in (-0.54, 0.54):
            box(plants, "Public bench leg", (-6.96, y + offset, 0.38), (0.16, 0.10, 0.47), paint("ink"), 0.027)
    car, wheels, head = roadster(layer(scene, "06 Roadster and driver"))
    return scene, car, wheels, head, crowns


def prepare_viewport(scene):
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"


def build_scene():
    scene, car, wheels, head, crowns = build_city("Coastal City | Sundown Drive", LAST_FRAME, "coastal")
    animate(scene, car, wheels, head, crowns)
    prepare_viewport(scene)
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Path for the editable .blend scene")
    parser.add_argument("--previews", nargs="*", type=int, default=[], help="Render selected frames at 50%%")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.output.suffix.lower() != ".blend":
        parser.error("output must be a .blend file")
    if any(frame not in range(1, LAST_FRAME + 1) for frame in args.previews):
        parser.error(f"preview frames must be between 1 and {LAST_FRAME}")
    args.output = args.output.resolve()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    scene = build_scene()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output))
    scene.render.resolution_percentage = 50
    scene.eevee.taa_render_samples = 8
    for frame in args.previews:
        scene.frame_set(frame)
        scene.render.filepath = str(args.output.parent / f"preview-{frame:03}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
