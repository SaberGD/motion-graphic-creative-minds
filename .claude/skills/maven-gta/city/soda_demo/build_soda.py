"""One Kick: a 10 s Coastal City short built only from the asset kit.

blender -b --factory-startup --python-exit-code 1 --python coastal_city/soda_demo/build_soda.py -- coastal_city/soda_demo/out/one-kick.blend [--previews 20 100 ...]
"""

import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
CITY = HERE.parent
sys.path[:0] = [str(CITY)]
from build_demo import aim, neon_bloom, sunset  # noqa: E402
from city_style import box, mesh, paint, tube  # noqa: E402

KIT = CITY / "asset_kit" / "out" / "Coastal-City-Asset-Kit.blend"
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
EV = TL["events"]
FPS, END = TL["fps"], TL["frames"]
G = 9.81

# The hero soda machine replaces the set's "Boardwalk soda 2" instance at the same transform.
MACHINE_AT, MACHINE_TURN = Vector((4.39, -0.133, 0.0)), -0.14
M = Matrix.Translation(MACHINE_AT) @ Matrix.Rotation(MACHINE_TURN, 4, "Z")
FACE_MACHINE = MACHINE_TURN + math.pi  # rigs face -Y at rest; this faces the machine front


def L(x, y, z=0.0):
    """Machine-local point to world."""
    return M @ Vector((x, y, z))


def Ldir(x, y, z=0.0):
    return M.to_3x3() @ Vector((x, y, z))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def track(keys, f):
    """Piecewise eased interpolation of (frame, value) keys. Values are numbers or tuples."""
    vec = not isinstance(keys[0][1], (int, float))
    conv = (lambda v: Vector(v)) if vec else float
    if f <= keys[0][0]:
        return conv(keys[0][1])
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            t = ease((f - f0) / (f1 - f0)) if f1 > f0 else 1
            return conv(v0).lerp(conv(v1), t) if vec else v0 + (v1 - v0) * t
    return conv(keys[-1][1])


def heading_of(d):
    return math.atan2(d.x, -d.y)


def new_collection(scene, name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


def empty(group, name, size=0.06, kind="PLAIN_AXES", parent=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_type, o.empty_display_size = kind, size
    group.objects.link(o)
    if parent:
        o.parent = parent
    return o


def key_loc(o, f, v):
    o.location = v
    o.keyframe_insert("location", frame=f)


def key_rot(o, f, e):
    o.rotation_euler = e
    o.keyframe_insert("rotation_euler", frame=f)


# --------------------------------------------------------------------------- scene

def setup_scene(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Coastal City | One Kick"
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, END
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.render.filepath = "//frames/kick_"
    scene.unit_settings.system = "METRIC"
    bpy.context.preferences.filepaths.save_version = 0
    return scene


def append_kit(scene):
    wanted = ["SET | Pelican Boardwalk Arcade", "CHAR | Juno", "CHAR | Hana", "PROP | Tide Soda Vending Machine"]
    with bpy.data.libraries.load(str(KIT), link=False) as (src, dst):
        dst.collections = [n for n in src.collections if n in wanted]
    cols = {c.name: c for c in dst.collections}
    for n in wanted[:3]:
        scene.collection.children.link(cols[n])
    return cols


def hero_machine(scene, prop):
    """Real copy of the soda prop, so its flap animates without touching the set's other instance."""
    bpy.data.objects["Boardwalk soda 2"].hide_render = True
    bpy.data.objects["Boardwalk soda 2"].hide_viewport = True
    group = new_collection(scene, "SHOT | Hero Tide Soda")
    root = empty(group, "SHOT | Hero soda root", 0.4, "ARROWS")
    root.location, root.rotation_euler.z = MACHINE_AT, MACHINE_TURN
    copies = {}
    for o in prop.all_objects:
        c = o.copy()
        group.objects.link(c)
        copies[o] = c
    for o, c in copies.items():
        if o.parent in copies:
            c.parent = copies[o.parent]
        else:
            c.parent = root
    flap = next(c for o, c in copies.items() if o.name == "CONTROL | Soda dispensing flap")
    flap.name = "CONTROL | Hero soda flap"
    # Dark hatch cavity that shows once the flap swings out.
    box(group, "Hero soda hatch cavity", (0, -0.300, 0.333), (0.46, 0.012, 0.13), paint("ink"), 0.0, root)
    return root, flap, group


# --------------------------------------------------------------------------- rigs

class Rig:
    """IK controls added on top of a kit FK rig: world foot targets (planted feet), rig-local hand targets."""

    def __init__(self, scene, name, group):
        self.name = name
        self.rig = bpy.data.objects[f"RIG | {name}"]
        self.bones = self.rig.data.bones
        self.feet, self.hands, self.rest_rot = {}, {}, {}
        pose = self.rig.pose.bones
        for s in "LR":
            foot = empty(group, f"IK foot.{s} | {name}", 0.08, "CUBE")
            ik = pose["Shin." + s].constraints.new("IK")
            ik.target, ik.chain_count = foot, 2
            knee = self.bones["Shin." + s].head_local
            ik.pole_target = empty(group, f"Pole knee.{s} | {name}", 0.05, parent=self.rig)
            ik.pole_target.location = (knee.x, knee.y - 0.9, knee.z)
            cr = pose["Foot." + s].constraints.new("COPY_ROTATION")
            cr.target = foot
            self.feet[s] = foot
            self.rest_rot[s] = self.bones["Foot." + s].matrix_local.to_3x3()

            hand = empty(group, f"IK hand.{s} | {name}", 0.06, "SPHERE", parent=self.rig)
            hand.location = self.bones["Forearm." + s].tail_local
            ik2 = pose["Forearm." + s].constraints.new("IK")
            ik2.target, ik2.chain_count = hand, 2
            elbow = self.bones["UpperArm." + s].tail_local
            ik2.pole_target = empty(group, f"Pole elbow.{s} | {name}", 0.05, parent=self.rig)
            ik2.pole_target.location = (elbow.x * 2.2, elbow.y + 0.7, elbow.z - 0.1)
            self.hands[s] = hand
        for pb in pose:
            pb.rotation_mode = "XYZ"
        self.place(Vector((0, 0, 0)), 0.0)
        self.set_feet_rest(Vector((0, 0, 0)), 0.0)
        self.calibrate()

    def rest_ankle(self, s):
        return self.bones["Shin." + s].tail_local.copy()

    def rest_wrist(self, s):
        return self.bones["Forearm." + s].tail_local.copy()

    def place(self, where, heading):
        self.rig.location = where
        self.rig.rotation_euler = (0, 0, heading)

    def foot_pose(self, s, ankle_world, heading):
        foot = self.feet[s]
        foot.location = ankle_world
        foot.rotation_euler = (Matrix.Rotation(heading, 3, "Z") @ self.rest_rot[s]).to_euler()

    def set_feet_rest(self, where, heading):
        for s in "LR":
            self.foot_pose(s, where + Matrix.Rotation(heading, 3, "Z") @ self.rest_ankle(s), heading)

    def world_bone(self, bone, tail=False):
        dg = bpy.context.evaluated_depsgraph_get()
        ev = self.rig.evaluated_get(dg)
        pb = ev.pose.bones[bone]
        return ev.matrix_world @ (pb.tail if tail else pb.head)

    def calibrate(self):
        """Pick the pole angle that keeps every knee and elbow where the FK rest pose had it."""
        pose = self.rig.pose.bones
        for chain, mid in (("Shin", "Shin"), ("Forearm", "Forearm")):
            for s in "LR":
                ik = pose[f"{chain}.{s}"].constraints[0]
                rest = self.rig.matrix_world @ self.bones[f"{mid}.{s}"].head_local
                best = None
                for deg in range(-180, 180, 15):
                    ik.pole_angle = math.radians(deg)
                    bpy.context.view_layer.update()
                    err = (self.world_bone(f"{mid}.{s}") - rest).length
                    twist = (self.world_bone(f"{mid}.{s}", True) - (self.rig.matrix_world @ self.bones[f"{mid}.{s}"].tail_local)).length
                    score = err + twist
                    if best is None or score < best[0]:
                        best = (score, deg)
                ik.pole_angle = math.radians(best[1])
                print(f"[calibrate] {self.name} {chain}.{s}: pole {best[1]} deg, error {best[0]*1000:.1f} mm")

    def key_all(self, f):
        self.rig.keyframe_insert("location", frame=f)
        self.rig.keyframe_insert("rotation_euler", frame=f)
        for s in "LR":
            self.feet[s].keyframe_insert("location", frame=f)
            self.feet[s].keyframe_insert("rotation_euler", frame=f)
            self.hands[s].keyframe_insert("location", frame=f)

    def bone_rot(self, bone, f, xyz):
        pb = self.rig.pose.bones[bone]
        pb.rotation_euler = xyz
        pb.keyframe_insert("rotation_euler", frame=f)

    def face(self, f, blink=None, mouth=None, eyes=None):
        for prop, v in (("Blink", blink), ("Mouth Open", mouth), ("Eye Direction", eyes)):
            if v is not None:
                self.rig[prop] = v
                self.rig.keyframe_insert(f'["{prop}"]', frame=f)

    def to_local(self, world):
        return self.rig.matrix_world.inverted() @ Vector(world)


def blink(r, frames, closed=2):
    r.face(1, blink=0.0)
    for f in frames:
        r.face(f - 1, blink=0.0)
        r.face(f + 1, blink=1.0)
        r.face(f + 1 + closed, blink=0.0)


# --------------------------------------------------------------------------- walk

def catmull(points, samples=600):
    P = [Vector(p) for p in points]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(samples // (len(P) - 3)):
            t = k / (samples // (len(P) - 3))
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    acc = [0.0]
    for a, b in zip(out, out[1:]):
        acc.append(acc[-1] + (b - a).length)
    return out, acc


class Path2:
    def __init__(self, points):
        self.pts, self.acc = catmull(points)
        self.length = self.acc[-1]

    def at(self, s):
        s = max(0.0, min(self.length, s))
        for i in range(1, len(self.acc)):
            if self.acc[i] >= s:
                a, b = self.pts[i - 1], self.pts[i]
                seg = self.acc[i] - self.acc[i - 1]
                t = (s - self.acc[i - 1]) / seg if seg else 0
                return a.lerp(b, t), (b - a).normalized()
        return self.pts[-1], (self.pts[-1] - self.pts[-2]).normalized()


def walk(r, path, f0, f1, step=9, swing=7, lift=0.085):
    """Distance-driven walk. Each foot is planted in world space until lift-off, then lands where the hip
    will be at mid-stance, so nothing slides."""
    total = path.length
    n = f1 - f0
    acc_frames = 7

    def s_of(f):
        # trapezoid velocity: ease in and out over acc_frames
        t = max(0, min(n, f - f0))
        vmax = total / (n - acc_frames)
        if t < acc_frames:
            return 0.5 * vmax * t * t / acc_frames
        if t > n - acc_frames:
            u = n - t
            return total - 0.5 * vmax * u * u / acc_frames
        return 0.5 * vmax * acc_frames + vmax * (t - acc_frames)

    def plant(s, side):
        p, d = path.at(s)
        lateral = Vector((-d.y, d.x, 0)) * (0.105 if side == "L" else -0.105)
        # rig-left (+X at rest facing -Y) is to the walker's left: rotate (1,0) by heading
        h = heading_of(d)
        left = Matrix.Rotation(h, 3, "Z") @ Vector((1, 0, 0))
        return p + left * (0.105 if side == "L" else -0.105) + Vector((0, 0, r.rest_ankle(side).z)), h

    feet = {s: plant(0.0, s) for s in "LR"}
    swings = []  # (side, fa, fb, from, to)
    f = f0
    side = "L"
    while f <= f1:
        fa, fb = f, f + swing
        land_s = s_of(fb + (step + swing) * 0.5 - swing * 0.5)
        target = plant(min(land_s, total), side)
        if (target[0] - feet[side][0]).length > 0.03:
            swings.append((side, fa, fb, feet[side], target))
            feet[side] = target
        side = "R" if side == "L" else "L"
        f += step

    def foot_at(side, fr):
        state = None
        for sd, fa, fb, a, b in swings:
            if sd != side:
                continue
            if fr < fa:
                return state or a
            if fr <= fb:
                t = (fr - fa) / (fb - fa)
                e = ease(t)
                p = a[0].lerp(b[0], e) + Vector((0, 0, lift * math.sin(math.pi * t)))
                h = a[1] + (b[1] - a[1]) * e
                return p, h
            state = b
        return state or plant(0.0, side)

    last = None
    end_fr = max([fb for _, _, fb, _, _ in swings] + [f1]) + 1
    for fr in range(f0, end_fr + 1):
        s = s_of(fr)
        p, d = path.at(s)
        h = heading_of(d)
        moving = 0 < fr - f0 < n
        bob = (-0.018 * abs(math.cos(math.pi * (fr - f0) / step)) + 0.009) if moving else 0
        r.place(Vector((p.x, p.y, bob)), h)
        for sd in "LR":
            fp, fh = foot_at(sd, fr)
            r.foot_pose(sd, fp, fh)
        # arms swing against the opposite foot
        bpy.context.view_layer.update()
        local = {sd: r.to_local(r.feet[sd].location) for sd in "LR"}
        for sd in "LR":
            other = "R" if sd == "L" else "L"
            swing_y = 0.55 * (local[other].y - r.rest_ankle(other).y) if moving else 0
            w = r.rest_wrist(sd)
            r.hands[sd].location = (w.x * 1.1, w.y + swing_y, w.z + 0.03 * abs(swing_y) / 0.1)
        r.key_all(fr)
        last = fr
    return last


# --------------------------------------------------------------------------- props

def wrench(group):
    chrome = paint("wrench chrome", "B9C2CC")
    root = empty(group, "PROP | Wrench", 0.05)
    box(group, "Wrench handle", (0, 0, 0), (0.035, 0.26, 0.014), chrome, 0.006, root)
    for x in (-0.034, 0.034):
        box(group, "Wrench jaw", (x, 0.15, 0), (0.024, 0.07, 0.016), chrome, 0.005, root)
    box(group, "Wrench jaw bridge", (0, 0.122, 0), (0.09, 0.025, 0.016), chrome, 0.005, root)
    return root


def can_meshes(group):
    tones = ("F0AF74", "86C4BD", "C899CB", "DD8593")
    cream = paint("can lid", "F3E6D3")
    protos = []
    for tone in tones:
        body = tube(group, "Tide can body", (0, 0, -0.058), (0, 0, 0.058), 0.04, 0.04,
                    paint("can_" + tone, tone), sides=14)
        lid = tube(group, "Tide can lid", (0, 0, 0.058), (0, 0, 0.07), 0.04, 0.034, cream, sides=14)
        base = tube(group, "Tide can base", (0, 0, -0.07), (0, 0, -0.058), 0.034, 0.04, cream, sides=14)
        band = tube(group, "Tide can band", (0, 0, -0.012), (0, 0, 0.016), 0.0405, 0.0405, cream, sides=14)
        # join into one mesh
        objs = [body, lid, base, band]
        with bpy.context.temp_override(active_object=body, selected_editable_objects=objs, object=body):
            bpy.ops.object.join()
        body.name = "Tide can prototype"
        protos.append(body)
    return protos


def new_can(group, proto, name):
    o = proto.copy()
    o.name = name
    group.objects.link(o)
    return o


# --------------------------------------------------------------------------- physics pour

def funnel(group):
    """Invisible chute inside the machine, in machine-local coordinates."""
    v = [
        (-0.38, 0.26, 0.95), (0.38, 0.26, 0.95), (0.22, -0.25, 0.30), (-0.22, -0.25, 0.30),  # floor
        (0.22, -0.48, 0.255), (-0.22, -0.48, 0.255),  # lip
    ]
    faces = [(0, 1, 2, 3), (3, 2, 4, 5)]
    top = 1.78
    walls = []
    # side walls (follow the floor edges up to the top)
    walls += [(-0.38, 0.26, 0.95), (-0.22, -0.25, 0.30), (-0.22, -0.25, top), (-0.38, 0.26, top)]
    walls += [(0.38, 0.26, 0.95), (0.38, 0.26, top), (0.22, -0.25, top), (0.22, -0.25, 0.30)]
    walls += [(-0.38, 0.26, 0.95), (-0.38, 0.26, top), (0.38, 0.26, top), (0.38, 0.26, 0.95)]  # back
    walls += [(-0.22, -0.25, 0.46), (0.22, -0.25, 0.46), (0.22, -0.25, top), (-0.22, -0.25, top)]  # front above hatch
    walls += [(-0.22, -0.25, 0.30), (-0.22, -0.48, 0.255), (-0.22, -0.48, 0.46), (-0.22, -0.25, 0.46)]  # lip cheeks
    walls += [(0.22, -0.25, 0.30), (0.22, -0.25, 0.46), (0.22, -0.48, 0.46), (0.22, -0.48, 0.255)]
    base = len(v)
    for i in range(0, len(walls), 4):
        v += walls[i:i + 4]
        faces.append(tuple(base + i + k for k in range(4)))
    world = [tuple(L(*p)) for p in v]
    o = mesh(group, "PHYS | Soda chute", world, faces, [paint("ink")])
    return o


def can_pour(scene, group, root):
    rb_group = new_collection(scene, "PHYS | Colliders (hidden)")
    chute = funnel(rb_group)
    floor = box(rb_group, "PHYS | Boardwalk floor", (4, -1, -0.1), (20, 14, 0.2), paint("ink"))
    gate = mesh(rb_group, "PHYS | Hatch gate",
                [tuple(L(*p)) for p in ((-0.24, -0.27, 0.27), (0.24, -0.27, 0.27), (0.24, -0.27, 0.46), (-0.24, -0.27, 0.46),
                                        (-0.24, -0.33, 0.27), (0.24, -0.33, 0.27), (0.24, -0.33, 0.46), (-0.24, -0.33, 0.46))],
                [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], [paint("ink")])
    legs = []
    for name, (x, y), w in (("Juno", JUNO_SPOT, 0.42), ("Hana", HANA_SPOT, 0.36)):
        verts = []
        for z in (0.0, 0.42):
            for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                verts.append(tuple(L(x + dx * w / 2, y + dy * 0.09, z)))
        legs.append(mesh(rb_group, f"PHYS | {name} shins", verts,
                         [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], [paint("ink")]))

    protos = can_meshes(group)
    rng = random.Random(7)
    cans = []
    for k in range(8):
        for j in range(4):
            for i in range(6):
                x, y, z = -0.25 + 0.10 * i, -0.17 + 0.105 * j, 0.50 + 0.155 * k
                floor_z = 0.30 + (y + 0.25) / 0.51 * 0.65
                halfw = 0.22 + (y + 0.25) / 0.51 * 0.16
                if z < floor_z + 0.09 or abs(x) > halfw - 0.05 or z > 1.62:
                    continue
                c = new_can(group, rng.choice(protos), f"Tide can {len(cans) + 1:02}")
                c.location = L(x + rng.uniform(-0.006, 0.006), y, z)
                c.rotation_euler = (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, 6.28))
                cans.append(c)
    print(f"[pour] {len(cans)} cans in the machine")

    bpy.ops.rigidbody.world_add()
    world = scene.rigidbody_world
    world.substeps_per_frame = 12
    world.solver_iterations = 30
    world.point_cache.frame_start, world.point_cache.frame_end = 1, END
    for o in [chute, floor, gate] + legs:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.rigidbody.object_add(type="PASSIVE")
        o.rigid_body.collision_shape = "MESH" if o is chute else "BOX"
        if o is floor:
            o.rigid_body.collision_shape = "BOX"
        o.rigid_body.use_margin, o.rigid_body.collision_margin = True, 0.002
        o.rigid_body.friction = 0.6
        o.hide_render = True
    gate.rigid_body.kinematic = True
    gate.keyframe_insert("location", frame=EV["gate"])
    gate.location.z -= 0.6
    gate.keyframe_insert("location", frame=EV["gate"] + 2)
    for c in cans:
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]):
            bpy.ops.rigidbody.object_add(type="ACTIVE")
        rb = c.rigid_body
        rb.collision_shape = "CYLINDER"
        rb.mass, rb.friction, rb.restitution = 0.35, 0.35, 0.3
        rb.use_margin, rb.collision_margin = True, 0.002
        rb.linear_damping, rb.angular_damping = 0.05, 0.12

    # Simulate and bake every can to plain keyframes, visible only once it has left the hatch.
    Minv = M.inverted()
    record = {c.name: [] for c in cans}
    for f in range(1, END + 1):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for c in cans:
            record[c.name].append(c.evaluated_get(dg).matrix_world.copy())
    for c in cans:
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]):
            bpy.ops.rigidbody.object_remove()
    for o in [chute, floor, gate] + legs:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.rigidbody.object_remove()
    bpy.ops.rigidbody.world_remove()
    for o in [chute, floor, gate] + legs:
        o.hide_viewport = True
    rb_group.hide_render = True
    out = 0
    for c in cans:
        mats = record[c.name]
        first = next((i for i, m in enumerate(mats) if (Minv @ m.translation).y < -0.30), None)
        if first is None:
            bpy.data.objects.remove(c, do_unlink=True)
            continue
        out += 1
        c.rotation_mode = "QUATERNION"
        c.hide_render = True
        c.hide_viewport = False
        c.keyframe_insert("hide_render", frame=1)
        c.hide_render = False
        c.keyframe_insert("hide_render", frame=first + 1)
        for i, m in enumerate(mats):
            if i + 1 < first - 1:
                continue
            loc, rot, _ = m.decompose()
            c.location, c.rotation_quaternion = loc, rot
            c.keyframe_insert("location", frame=i + 1)
            c.keyframe_insert("rotation_quaternion", frame=i + 1)
    for p in protos:
        bpy.data.objects.remove(p, do_unlink=True)
    print(f"[pour] {out} cans came out")
    return out


def can_gush(scene, group, n=62, seed=11):
    """Scripted pour: n cans burst out of the hatch, bounce, roll and pile up around the feet.

    The Bullet pour jams in the chute (only a handful of cans reach the hatch), so the gush is
    simulated here in machine-local space: ballistic flight with tumbling, damped bounces, rolling
    on the side, shin collisions and a simple layered pile. Every can is baked to keyframes.
    """
    protos = can_meshes(group)
    rng = random.Random(seed)
    R, H = 0.04, 0.07          # can radius and half length
    sub = 8
    dt = 1.0 / (FPS * sub)
    gate = EV["gate"]
    shins = [(JUNO_SPOT, 0.42), (HANA_SPOT, 0.36)]
    x_axis = Quaternion(Vector((0, 1, 0)), math.pi / 2)   # can axis (local Z) turned to lie along X

    cans = []
    for k in range(n):
        t = (k / (n - 1)) ** 1.7
        f0 = gate + 1 + int(round(t * 50))
        burst = 1.0 - 0.45 * t                             # first cans come out hardest
        st = {
            "f0": f0,
            "p": Vector((rng.uniform(-0.17, 0.17), -0.36, rng.uniform(0.31, 0.42))),
            "v": Vector((rng.uniform(-0.9, 0.9), -rng.uniform(1.2, 2.7) * burst, rng.uniform(0.3, 1.5) * burst)),
            "q": Quaternion(Vector((0, 0, 1)), rng.uniform(-0.5, 0.5)) @ x_axis,
            "w": Vector((rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(-8, 8))),
            "ground": False, "rest_z": R, "keys": {},
        }
        st["obj"] = new_can(group, rng.choice(protos), f"Tide can {k + 1:02}")
        cans.append(st)

    def floor_under(c):
        """Height of the can centre when resting here: on the boardwalk or on a can below."""
        h = R
        for o in cans:
            if o is c or not o["ground"]:
                continue
            d = (Vector((o["p"].x, o["p"].y)) - Vector((c["p"].x, c["p"].y))).length
            if d < 0.075 and o["p"].z < c["p"].z - 0.02:
                h = max(h, o["p"].z + 0.072)
        return h

    def lie(q):
        a = q @ Vector((0, 0, 1))
        a.z = 0
        if a.length < 1e-4:
            a = Vector((1, 0, 0))
        a.normalize()
        return Vector((0, 0, 1)).rotation_difference(a)

    for f in range(gate + 1, END + 1):
        for _ in range(sub):
            for c in cans:
                if f < c["f0"]:
                    continue
                p, v = c["p"], c["v"]
                if not c["ground"]:
                    v.z -= G * dt
                    p += v * dt
                    w = c["w"]
                    if w.length > 1e-6:
                        c["q"] = Quaternion(w.normalized(), w.length * dt) @ c["q"]
                    a = c["q"] @ Vector((0, 0, 1))
                    low = H * abs(a.z) + R * math.sqrt(max(0.0, 1 - a.z * a.z))
                    fl = floor_under(c) - R
                    if p.z - low < fl and v.z < 0:
                        p.z = fl + low
                        if abs(v.z) < 0.45:
                            c["ground"], c["rest_z"] = True, fl + R
                            c["q"] = lie(c["q"])
                            v.z = 0
                        else:
                            v.z = -v.z * 0.32
                            v.x *= 0.75
                            v.y *= 0.75
                            c["w"] *= 0.6
                            c["q"] = c["q"].slerp(lie(c["q"]), 0.45)
                else:
                    axis = c["q"] @ Vector((0, 0, 1))
                    vh = Vector((v.x, v.y, 0))
                    along = axis * vh.dot(axis)
                    roll = vh - along
                    along *= max(0.0, 1 - 5.0 * dt / max(along.length, 1e-4)) if along.length > 1e-4 else 0
                    roll *= max(0.0, 1 - 1.1 * dt / max(roll.length, 1e-4)) if roll.length > 1e-4 else 0
                    v.x, v.y = (along + roll).x, (along + roll).y
                    p += Vector((v.x, v.y, 0)) * dt
                    if roll.length > 1e-4:
                        sgn = 1 if axis.cross(roll).z < 0 else -1
                        c["q"] = Quaternion(axis, sgn * roll.length * dt / R) @ c["q"]
                    p.z += (c["rest_z"] - p.z) * 0.5
                # shins: bounce back off the two pairs of legs
                for (sx, sy), wdt in shins:
                    if p.z < 0.45 and abs(p.x - sx) < wdt / 2 + R and abs(p.y - sy) < 0.09 + R:
                        side = 1 if p.y > sy else -1
                        p.y = sy + side * (0.09 + R)
                        v.y = side * abs(v.y) * 0.4
                        v.x *= 0.7
                # machine front: nothing rolls back inside
                if p.y > -0.34 and p.z < 1.7:
                    p.y, v.y = -0.34, -abs(v.y) * 0.3
            # cans lying on the same layer push each other apart
            gr = [c for c in cans if c["ground"] and f >= c["f0"]]
            for i, a in enumerate(gr):
                for b in gr[i + 1:]:
                    if abs(a["p"].z - b["p"].z) > 0.04:
                        continue
                    d = Vector((b["p"].x - a["p"].x, b["p"].y - a["p"].y, 0))
                    if 1e-6 < d.length < 0.082:
                        push = d.normalized() * (0.082 - d.length) * 0.5
                        a["p"] -= push
                        b["p"] += push
                        a["v"] *= 0.9
                        b["v"] *= 0.9
        for c in cans:
            if f >= c["f0"]:
                c["keys"][f] = (c["p"].copy(), c["q"].copy())

    Mq = M.to_quaternion()
    for c in cans:
        o = c["obj"]
        o.rotation_mode = "QUATERNION"
        o.hide_render = o.hide_viewport = True
        o.keyframe_insert("hide_render", frame=1)
        o.keyframe_insert("hide_viewport", frame=1)
        o.hide_render = o.hide_viewport = False
        o.keyframe_insert("hide_render", frame=c["f0"])
        o.keyframe_insert("hide_viewport", frame=c["f0"])
        for f, (p, q) in c["keys"].items():
            o.location = M @ p
            o.rotation_quaternion = Mq @ q
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
    for p in protos:
        bpy.data.objects.remove(p, do_unlink=True)
    print(f"[gush] {len(cans)} cans, last out at frame {max(c['f0'] for c in cans)}")
    return len(cans)


# --------------------------------------------------------------------------- performance

JUNO_SPOT = (0.30, -0.80)
HANA_SPOT = (-0.24, -0.96)


def animate_machine(root, flap):
    imp = EV["impact"]
    key_rot(root, 1, (0, 0, MACHINE_TURN))
    key_rot(root, imp - 1, (0, 0, MACHINE_TURN))
    for f in range(imp, imp + 28):
        t = (f - imp) / FPS
        a = math.exp(-t * 7) * math.sin(t * 42)
        key_rot(root, f, (math.radians(-1.6) * a, math.radians(0.8) * a, MACHINE_TURN + math.radians(0.9) * a))
    key_rot(root, imp + 28, (0, 0, MACHINE_TURN))
    fl = EV["flap"]
    for f, ang in ((1, 0), (fl, 0), (fl + 3, -88), (fl + 6, -68), (fl + 9, -78), (fl + 12, -74)):
        key_rot(flap, f, (math.radians(ang), 0, 0))


def animate_doors():
    f = EV["doors"]
    for name, side in (("CONTROL | Left arcade door", 1), ("CONTROL | Right arcade door", -1)):
        d = bpy.data.objects[name]
        for fr, a in ((1, 0), (f, 0), (f + 7, -1.12 * side), (f + 11, -0.98 * side), (f + 14, -1.02 * side)):
            key_rot(d, fr, (0, 0, a))


def animate_juno(j, can):
    spot = L(*JUNO_SPOT)
    j.place(spot, FACE_MACHINE)
    j.set_feet_rest(spot, FACE_MACHINE)
    bpy.context.view_layer.update()
    j.key_all(1)
    rw, lw = j.rest_wrist("R"), j.rest_wrist("L")
    tile = L(0.284, -0.36, 1.105)
    near = j.to_local(L(0.284, -0.56, 1.10))
    press = j.to_local(L(0.284, -0.465, 1.105))
    # Right hand: two presses on the selector, flinch at the kick, hands up at the pour, then the catch.
    imp, catch = EV["impact"], EV["catch"]
    catch_pt = CATCH_POINT
    catch_local = j.to_local(catch_pt)
    hold_local = Vector((-0.10, -0.36, 1.45))
    up_r, up_l = Vector((-0.36, -0.10, 1.62)), Vector((0.36, -0.10, 1.62))
    flinch_r, flinch_l = Vector((-0.20, -0.22, 1.28)), Vector((0.20, -0.22, 1.28))
    R = [(1, rw), (6, near), (EV["press1"], press), (16, near), (23, near), (EV["press2"], press + Vector((0, 0.02, 0))),
         (32, near), (42, rw), (imp - 1, rw), (imp + 3, flinch_r), (imp + 12, flinch_r), (imp + 20, up_r),
         (EV["launch"] + 2, up_r), (catch - 8, catch_local + Vector((0, -0.04, 0.05))), (catch, catch_local),
         (catch + 4, catch_local + Vector((0, 0.03, -0.03))), (catch + 18, hold_local), (END, hold_local + Vector((0, 0, 0.02)))]
    Lh = [(1, lw), (imp - 1, lw), (imp + 3, flinch_l), (imp + 12, flinch_l), (imp + 20, up_l),
          (EV["launch"] + 4, up_l), (catch - 2, lw + Vector((0.02, -0.06, 0.08))), (END, lw + Vector((0.02, -0.04, 0.06)))]
    for f in range(1, END + 1):
        j.hands["R"].location = track(R, f)
        j.hands["L"].location = track(Lh, f)
        j.hands["R"].keyframe_insert("location", frame=f)
        j.hands["L"].keyframe_insert("location", frame=f)
    # Head (X = nod, Y = yaw about the neck). Juno looks at the hatch, then at the camera, then at Hana.
    head = [(1, (-8, 0, 0)), (34, (-8, 0, 0)), (44, (-20, 0, 0)), (54, (-20, 0, 0)), (62, (2, -28, 0)), (72, (2, -28, 0)),
            (82, (0, 30, 0)), (150, (0, 22, 0)), (imp - 1, (-6, 10, 0)), (imp + 4, (6, 10, 0)), (imp + 16, (-14, 0, 0)),
            (catch - 6, (-10, -6, 0)), (catch + 16, (-18, -10, 0)), (catch + 24, (2, -20, 0)), (END, (2, -20, 0))]
    spine = [(1, (0, 0, 0)), (imp - 1, (0, 0, 0)), (imp + 4, (6, 0, 0)), (imp + 16, (-4, 0, 0)), (END, (-2, 0, 0))]
    for f in range(1, END + 1, 2):
        j.bone_rot("Head", f, [math.radians(a) for a in track(head, f)])
        j.bone_rot("Spine", f, [math.radians(a) for a in track(spine, f)])
    blink(j, [24, 60, 118, imp + 1, 248, catch + 22, 292])
    j.face(1, mouth=0.0, eyes=0.0)
    for f, m, e in ((58, 0.0, 0.0), (62, 0.0, -0.9), (72, 0.0, -0.9), (80, 0.0, 0.7), (150, 0.0, 0.6),
                    (imp, 0.0, -0.2), (imp + 6, 1.0, -0.2), (catch - 4, 1.0, 0.0), (catch + 2, 0.0, 0.0), (catch + 22, 0.0, -0.9)):
        j.face(f, mouth=m, eyes=e)
    # The can she catches: thrown out of the hatch, then carried by her right hand.
    hand_bone = "Hand.R"
    launch = EV["launch"]
    p0 = L(0.0, -0.50, 0.30)
    t_f = (catch - launch) / FPS
    v0 = (catch_pt - p0 - Vector((0, 0, -0.5 * G * t_f * t_f))) / t_f
    can.rotation_mode = "QUATERNION"
    can.hide_render = True
    can.keyframe_insert("hide_render", frame=1)
    can.hide_render = False
    can.keyframe_insert("hide_render", frame=launch)
    # held orientation: upright in hand, relative to the hand bone at the catch frame
    bpy.context.scene.frame_set(catch)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = j.rig.evaluated_get(dg)
    hand_m = ev.matrix_world @ ev.pose.bones[hand_bone].matrix
    held_world = Matrix.Translation(hand_m @ Vector((0, 0.06, 0))) @ Matrix.Rotation(FACE_MACHINE, 4, "Z")
    offset = hand_m.inverted() @ held_world
    q_end = held_world.to_quaternion()
    for f in range(launch, catch + 1):
        t = (f - launch) / FPS
        pos = p0 + v0 * t + Vector((0, 0, -0.5 * G * t * t))
        spin = Quaternion(Ldir(1, 0, 0).normalized(), (1 - (f - launch) / (catch - launch)) * math.radians(540))
        can.location, can.rotation_quaternion = pos, spin @ q_end
        can.keyframe_insert("location", frame=f)
        can.keyframe_insert("rotation_quaternion", frame=f)
    for f in range(catch + 1, END + 1):
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = j.rig.evaluated_get(dg)
        m = ev.matrix_world @ ev.pose.bones[hand_bone].matrix @ offset
        loc, rot, _ = m.decompose()
        can.location, can.rotation_quaternion = loc, rot
        can.keyframe_insert("location", frame=f)
        can.keyframe_insert("rotation_quaternion", frame=f)


def animate_hana(h, wr):
    spot = L(*HANA_SPOT)
    face_dir = Ldir(0, 1, 0)
    pts = [(1.2, 1.1, 0), (1.6, -0.5, 0), (2.8, -1.45, 0),
           tuple(spot - face_dir * 0.6), tuple(spot)]
    path = Path2(pts)
    print(f"[walk] Hana path {path.length:.2f} m")
    f0, f1 = EV["walk_start"], EV["walk_stop"]
    # stand inside the arcade before the walk
    p, d = path.at(0)
    h.place(Vector((p.x, p.y, 0)), heading_of(d))
    h.set_feet_rest(Vector((p.x, p.y, 0)), heading_of(d))
    h.key_all(1)
    last = walk(h, path, f0, f1)
    # settle to exactly face the machine
    final_h = FACE_MACHINE
    base = h.rig.location.copy()
    hd = h.rig.rotation_euler.z
    for f in range(last + 1, last + 7):
        t = ease((f - last) / 6)
        h.place(base, hd + (final_h - hd) * t)
        h.key_all(f)
    stand_from = last + 7
    base = h.rig.location.copy()
    base.z = 0
    h.place(base, final_h)
    h.key_all(stand_from)
    rest_L = h.feet["L"].location.copy()
    print(f"[walk] Hana stands from frame {stand_from}, {(base - spot).length*1000:.0f} mm from her mark")
    imp = EV["impact"]
    fwd = Matrix.Rotation(final_h, 3, "Z") @ Vector((0, -1, 0))
    toe = Matrix.Rotation(final_h, 3, "Z") @ (h.bones["Foot.L"].tail_local - h.bones["Foot.L"].head_local)
    contact = L(-0.30, -0.335, 0.36) - toe
    wind = rest_L - fwd * 0.26 + Vector((0, 0, 0.30))
    kick = [(imp - 17, rest_L), (imp - 7, wind), (imp, contact), (imp + 3, contact - fwd * 0.03),
            (imp + 10, rest_L + Vector((0, 0, 0.12)) - fwd * 0.05), (imp + 15, rest_L), (END, rest_L)]
    rw, lw = h.rest_wrist("R"), h.rest_wrist("L")
    rw.x *= 1.1
    lw.x *= 1.1
    out_r, out_l = Vector((-0.46, 0.0, 0.98)), Vector((0.46, 0.02, 0.98))
    hip_r, hip_l = Vector((-0.24, 0.02, 0.76)), Vector((0.24, 0.02, 0.76))
    for f in range(stand_from, END + 1):
        h.place(base, final_h)
        h.foot_pose("L", track(kick, f), final_h)
        h.hands["R"].location = track([(stand_from, rw), (imp - 12, rw), (imp - 4, out_r), (imp + 8, out_r),
                                       (imp + 20, hip_r), (END, hip_r)], f)
        h.hands["L"].location = track([(stand_from, lw), (imp - 12, lw), (imp - 4, out_l), (imp + 8, out_l),
                                       (imp + 20, hip_l), (END, hip_l)], f)
        h.key_all(f)
    # Toss: the right hand goes up over the shoulder while she walks, the wrench flies behind her.
    toss = EV["toss"]
    up = Vector((-0.18, 0.12, 1.42))
    for f in range(toss - 9, toss + 7):
        bpy.context.scene.frame_set(f)
        base_loc = h.hands["R"].location.copy()
        w = ease((f - (toss - 9)) / 8) if f <= toss - 1 else 1 - ease((f - toss) / 6)
        h.hands["R"].location = base_loc.lerp(up, w)
        h.hands["R"].keyframe_insert("location", frame=f)
    spine = [(1, (0, 0, 0)), (f0, (0, 0, 0)), (f0 + 6, (5, 0, 0)), (f1, (5, 0, 0)), (f1 + 8, (0, 0, 0)),
             (imp - 8, (-6, 0, 0)), (imp, (-12, 0, 0)), (imp + 12, (0, 0, 0)), (END, (0, 0, 0))]
    head = [(1, (0, 0, 0)), (toss - 6, (0, 0, 0)), (toss, (4, 10, 0)), (toss + 8, (0, 0, 0)), (f1, (-6, 0, 0)),
            (imp - 6, (-10, 0, 0)), (imp + 14, (-4, 0, 0)), (230, (-4, 0, 0)), (244, (0, -26, 0)), (END, (2, -24, 0))]
    for f in range(1, END + 1, 2):
        h.bone_rot("Spine", f, [math.radians(a) for a in track(spine, f)])
        h.bone_rot("Head", f, [math.radians(a) for a in track(head, f)])
    blink(h, [40, 110, toss + 2, imp + 1, 236, 284])
    h.face(1, mouth=0.0, eyes=0.0)
    for f, e in ((150, 0.0), (160, 0.4), (imp + 14, 0.0), (244, 0.0), (250, -0.6)):
        h.face(f, eyes=e)
    # Wrench: carried in the right hand, released on the toss, lands behind her.
    wr.rotation_mode = "QUATERNION"
    scene = bpy.context.scene
    scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = h.rig.evaluated_get(dg)
    hand_m = ev.matrix_world @ ev.pose.bones["Hand.R"].matrix
    held = hand_m @ Matrix.Translation((0, 0.05, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    offset = hand_m.inverted() @ held
    rel = None
    for f in range(1, toss + 1):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = h.rig.evaluated_get(dg)
        m = ev.matrix_world @ ev.pose.bones["Hand.R"].matrix @ offset
        loc, rot, _ = m.decompose()
        wr.location, wr.rotation_quaternion = loc, rot
        wr.keyframe_insert("location", frame=f)
        wr.keyframe_insert("rotation_quaternion", frame=f)
        rel = (loc, rot)
    land = EV["wrench_land"]
    p0, q0 = rel
    back = -(Matrix.Rotation(h.rig.rotation_euler.z, 3, "Z") @ Vector((0, -1, 0)))
    target = Vector((p0.x, p0.y, 0.012)) + back * 1.05 + Vector((-0.25, 0.15, 0))
    tf = (land - toss) / FPS
    v0 = (target - p0 - Vector((0, 0, -0.5 * G * tf * tf))) / tf
    flat = Quaternion((0, 0, 1), 0.7) @ Quaternion((1, 0, 0), 0)
    for f in range(toss + 1, land + 1):
        t = (f - toss) / FPS
        pos = p0 + v0 * t + Vector((0, 0, -0.5 * G * t * t))
        u = (f - toss) / (land - toss)
        spin = Quaternion(back.cross(Vector((0, 0, 1))).normalized(), u * math.radians(720))
        wr.location, wr.rotation_quaternion = pos, (spin @ q0).slerp(flat, ease(u) ** 3)
        wr.keyframe_insert("location", frame=f)
        wr.keyframe_insert("rotation_quaternion", frame=f)
    for f, z in ((land + 3, 0.06), (land + 6, 0.012)):
        wr.location = target + Vector((0.04, 0, z - 0.012)) * (f - land) / 6
        wr.rotation_quaternion = flat
        wr.keyframe_insert("location", frame=f)
        wr.keyframe_insert("rotation_quaternion", frame=f)


CATCH_POINT = None


# --------------------------------------------------------------------------- cameras

def cameras(scene, group, hana, juno):
    imp = EV["impact"]
    cams = {}

    def cam(name, lens):
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.sensor_fit = "AUTO"
        data.clip_start = 0.05
        o = bpy.data.objects.new(f"CAM | {name}", data)
        group.objects.link(o)
        cams[name] = o
        return o

    def keyframes(o, f0, f1, pos_keys, look_keys, shake=None):
        for f in range(f0, f1 + 1):
            o.location = track(pos_keys, f)
            look = track(look_keys, f)
            if shake:
                fa, amp = shake
                if f >= fa:
                    k = math.exp(-(f - fa) / 3.0) * amp
                    o.location += Vector((math.sin(f * 2.7), 0, math.cos(f * 3.9))) * k
            aim(o, look)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    shots = TL["shots"]
    starts = [s[0] for s in shots] + [END + 1]
    span = {name: (starts[i], starts[i + 1] - 1) for i, (_, name) in enumerate(shots)}

    # 1 press: from beside the machine, Juno's face and the selector.
    c = cam("press", 24)
    f0, f1 = span["press"]
    keyframes(c, f0, f1, [(f0, L(1.45, -2.35, 1.62)), (f1, L(1.22, -2.05, 1.55))],
              [(f0, L(0.18, -0.45, 1.12)), (f1, L(0.20, -0.48, 1.15))])
    # 2 doors: wide on the arcade front, Hana comes out.
    c = cam("doors", 24)
    f0, f1 = span["doors"]
    keyframes(c, f0, f1, [(f0, Vector((2.35, -8.4, 1.85))), (f1, Vector((2.55, -7.9, 1.75)))],
              [(f0, Vector((2.2, 0.0, 1.55))), (f1, Vector((2.45, 0.0, 1.45)))])
    # 3 tools: tracking in front of Hana as she marches, toss behind her.
    c = cam("tools", 30)
    f0, f1 = span["tools"]
    pos, look = [], []
    for f in range(f0, f1 + 1, 3):
        scene.frame_set(f)
        r = hana.rig.location.copy()
        pos.append((f, tuple(L(1.05, -2.75, 1.15) + (r - L(0, -1.2)) * 0.18)))
        look.append((f, tuple(r + Vector((0, 0, 0.85)))))
    keyframes(c, f0, f1, pos, look)
    # 4 kick: true profile from Hana's side, her leg hits the machine, both faces in frame.
    c = cam("kick", 24)
    f0, f1 = span["kick"]
    keyframes(c, f0, f1, [(f0, L(-2.0, -1.05, 0.80)), (f1, L(-1.8, -1.00, 0.76))],
              [(f0, L(-0.02, -0.86, 0.76)), (f1, L(-0.02, -0.84, 0.72))], shake=(imp, 0.035))
    # 5 pour: low front three-quarter, the cans flood out of the hatch toward the lens.
    c = cam("pour", 16)
    f0, f1 = span["pour"]
    keyframes(c, f0, f1, [(f0, L(1.25, -0.48, 0.32)), (f1, L(1.38, -0.55, 0.40))],
              [(f0, L(-0.05, -0.72, 0.70)), (f1, L(-0.05, -0.74, 0.80))], shake=(f0, 0.008))
    # 6 one: from beside the machine, Juno's face with the one can, the pile at her feet.
    c = cam("one", 19)
    f0, f1 = span["one"]
    keyframes(c, f0, f1, [(f0, L(1.55, -0.12, 1.05)), (f1, L(1.40, -0.20, 1.12))],
              [(f0, L(0.20, -0.95, 0.95)), (f1, L(0.24, -0.92, 1.08))])
    for (fr, name) in shots:
        m = scene.timeline_markers.new(name, frame=fr)
        m.camera = cams[name]
    scene.camera = cams[shots[0][1]]
    return cams


# --------------------------------------------------------------------------- main

def main():
    global CATCH_POINT
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("blend", type=Path)
    ap.add_argument("--previews", nargs="*", type=int, default=[])
    ap.add_argument("--no-pour", action="store_true")
    ap.add_argument("--physics-pour", action="store_true", help="old Bullet pour (jams: ~9 cans)")
    a = ap.parse_args(argv)
    a.blend.parent.mkdir(parents=True, exist_ok=True)

    scene = setup_scene(a.blend)
    cols = append_kit(scene)
    sky = new_collection(scene, "SHOT | Dusk and light")
    sunset(scene, sky)
    neon_bloom(scene)
    root, flap, soda = hero_machine(scene, cols["PROP | Tide Soda Vending Machine"])
    ctl = new_collection(scene, "SHOT | Rig controls")
    props = new_collection(scene, "SHOT | Props and cans")
    juno = Rig(scene, "Juno", ctl)
    hana = Rig(scene, "Hana", ctl)
    CATCH_POINT = L(JUNO_SPOT[0] + 0.06, JUNO_SPOT[1] + 0.33, 1.15)
    animate_machine(root, flap)
    animate_doors()
    wr = wrench(props)
    animate_hana(hana, wr)
    protos = can_meshes(props)
    hero_can = new_can(props, protos[1], "Tide can | caught")
    for p in protos:
        bpy.data.objects.remove(p, do_unlink=True)
    animate_juno(juno, hero_can)
    cameras(scene, new_collection(scene, "SHOT | Cameras"), hana, juno)
    if a.physics_pour:
        can_pour(scene, props, root)
    elif not a.no_pour:
        can_gush(scene, props)
    ctl.hide_render = True
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(a.blend.resolve()))
    print(f"[saved] {a.blend}")
    if a.previews:
        prev = a.blend.resolve().parent / "preview"
        prev.mkdir(exist_ok=True)
        for f in a.previews:
            scene.frame_set(f)
            # follow the camera markers
            cam = None
            for m in sorted(scene.timeline_markers, key=lambda m: m.frame):
                if m.frame <= f:
                    cam = m.camera
            scene.camera = cam
            scene.render.filepath = str(prev / f"kick-{f:03}.jpg")
            bpy.ops.render.render(write_still=True)
        print("[previews] done")


if __name__ == "__main__":
    main()
