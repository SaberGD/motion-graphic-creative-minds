"""One Kick, full version (29 s) on the ElevenLabs take. Built on soda_demo/build_soda.py.

blender -b --factory-startup --python-exit-code 1 --python coastal_city/soda_full/build_full.py -- coastal_city/soda_full/out/one-kick-full.blend [--previews 20 100 ...]

Beats (timeline.json): the dollar goes in, two presses and a palm on the glass, Hana walks out and throws the
wrench away, one kick, the gush, cans stream down the boardwalk past Luis's fruit cart, down the marina jetty into
Rami's workshop, Rami at his scooter, Rami buried in cans, the two looks, the machine spits out the dollar, Juno
catches the one can.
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
sys.path[:0] = [str(CITY / "soda_demo"), str(CITY)]
import build_soda as bs  # noqa: E402
from build_soda import (L, Ldir, Path2, Rig, blink, can_meshes, ease, empty, heading_of, key_loc, key_rot,  # noqa: E402
                        new_can, new_collection, track, walk, wrench, FACE_MACHINE, G)
from build_demo import aim, neon_bloom, sunset  # noqa: E402
from city_style import box, oval, paint, pivot, stroke, tube  # noqa: E402

TL = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
EV = TL["events"]
FPS, END = TL["fps"], TL["frames"]
# the demo module reads these globals at call time
bs.TL, bs.EV, bs.END, bs.FPS = TL, EV, END, FPS

MARINA = Vector((40.0, 0.0, 0.0))     # the marina set sits far off to the side; no shot sees both


def Mw(x, y, z=0.0):
    """Marina-set point to world."""
    return MARINA + Vector((x, y, z))


SCOOTER_AT = (3.25, 4.45)
RAMI_AT = (2.52, 4.45)
CART_AT = (1.75, -3.20)        # machine-local, on the boardwalk beside the stream
LUIS_AT = (0.98, -3.80)


# --------------------------------------------------------------------------- scene

def append_kit(scene):
    wanted = ["SET | Pelican Boardwalk Arcade", "SET | Blue Current Marina Workshop", "CHAR | Juno", "CHAR | Hana",
              "CHAR | Rami", "CHAR | Luis", "PROP | Tide Soda Vending Machine", "PROP | Mint Dock Scooter"]
    with bpy.data.libraries.load(str(bs.KIT), link=False) as (src, dst):
        dst.collections = [n for n in src.collections if n in wanted]
    cols = {c.name: c for c in dst.collections}
    for n in ("SET | Pelican Boardwalk Arcade", "SET | Blue Current Marina Workshop", "CHAR | Juno", "CHAR | Hana",
              "CHAR | Rami", "CHAR | Luis", "PROP | Mint Dock Scooter"):
        scene.collection.children.link(cols[n])
    bpy.context.view_layer.update()
    # move the marina: every top-level object of the set
    for o in cols["SET | Blue Current Marina Workshop"].all_objects:
        if o.parent is None:
            o.location += MARINA
    for n in ("Parked mint dock scooter", "Parked workshop tool cart"):
        o = bpy.data.objects.get(n)
        if o:
            o.hide_render = o.hide_viewport = True
    # the hero scooter in the garage, side-on to Rami
    sc = cols["PROP | Mint Dock Scooter"]
    for o in sc.objects:
        if o.parent is None:
            o.location += Mw(*SCOOTER_AT)
            o.rotation_euler.z += 0.0
    return cols


def fruit_cart(group):
    cart = pivot(group, "Luis fruit cart", tuple(L(*CART_AT)))
    cart.rotation_euler.z = bs.MACHINE_TURN
    material = paint("fruit_cart", "81AD98")
    box(group, "Fruit box", (0, 0, .72), (1.02, 1.38, .40), material, .064, cart)
    for x in (-.49, .49):
        box(group, "Cart cream stripe", (x, 0, .74), (.095, 1.38, .12), paint("cream"), .026, cart)
    rng = random.Random(4)
    fruit = []
    for index in range(8):
        for j in range(2):
            fruit.append(oval(group, "Cart orange", (-.33 + .22 * (index % 4), -.46 + .29 * (index // 4) + .43 * j,
                                                    .98 + rng.uniform(-.01, .01)),
                              (.128, .121, .124), paint("market_orange", "ED9A4C"), cart))
    for x in (-.54, .54):
        wheel = pivot(group, "Cart wheel", (x, .03, .32), cart)
        tube(group, "Cart tire", (-.059, 0, 0), (.059, 0, 0), .295, .295, paint("ink"), wheel, sides=24)
        tube(group, "Cart hubcap", (-.066, 0, 0), (.066, 0, 0), .207, .207, paint("cream"), wheel, sides=20)
    stroke(group, "Wood handle", [(.5, -.43, .8), (.92, -.47, .95), (.92, .47, .95), (.5, .43, .8)],
           .037, paint("bark"), cart)
    return cart, fruit


def bill_slot(group, root):
    """Bill slot and bezel under the selector (the kit machine has none)."""
    box(group, "Bill slot bezel", (0.284, -0.322, 0.905), (0.20, 0.014, 0.055), paint("cream"), 0.004, root)
    box(group, "Bill slot", (0.284, -0.330, 0.905), (0.165, 0.004, 0.011), paint("ink"), 0.0, root)


def dollar(group):
    green = paint("dollar green", "9CC79A")
    o = box(group, "Dollar bill", (0, 0, 0), (0.155, 0.066, 0.002), green, 0.0)
    box(group, "Dollar bill seal", (0, 0, 0.0012), (0.05, 0.036, 0.0005), paint("dollar seal", "6E9C72"), 0.0, o)
    o.rotation_mode = "QUATERNION"
    return o


# --------------------------------------------------------------------------- arcade performances

def animate_juno(j, can, bill):
    spot = L(*bs.JUNO_SPOT)
    j.place(spot, FACE_MACHINE)
    j.set_feet_rest(spot, FACE_MACHINE)
    bpy.context.view_layer.update()
    j.key_all(1)
    rw, lw = j.rest_wrist("R"), j.rest_wrist("L")
    near = j.to_local(L(0.284, -0.56, 1.10))
    press = j.to_local(L(0.284, -0.465, 1.105))
    slot_far = j.to_local(L(0.284, -0.62, 0.91))
    slot_in = j.to_local(L(0.284, -0.52, 0.905))
    palm_near = j.to_local(L(-0.02, -0.58, 1.18))
    palm = j.to_local(L(-0.02, -0.47, 1.18))
    imp, catch, launch = EV["impact"], EV["catch"], EV["launch"]
    catch_pt = bs.CATCH_POINT
    catch_local = j.to_local(catch_pt)
    hold_local = Vector((-0.10, -0.36, 1.45))
    up_r, up_l = Vector((-0.36, -0.10, 1.62)), Vector((0.36, -0.10, 1.62))
    flinch_r, flinch_l = Vector((-0.20, -0.22, 1.28)), Vector((0.20, -0.22, 1.28))
    R = [(1, slot_far), (EV["feed"], slot_in), (EV["eaten"] + 2, slot_in), (40, slot_far), (52, rw),
         (68, near), (EV["press1"], press), (82, near), (93, near), (EV["press2"], press + Vector((0, 0.02, 0))),
         (106, near), (112, palm_near), (EV["palm"], palm), (126, palm), (136, rw),
         (imp - 1, rw), (imp + 3, flinch_r), (imp + 12, flinch_r), (imp + 20, up_r), (imp + 50, up_r), (imp + 70, rw),
         (launch - 4, rw), (launch + 2, up_r), (catch - 8, catch_local + Vector((0, -0.04, 0.05))), (catch, catch_local),
         (catch + 4, catch_local + Vector((0, 0.03, -0.03))), (catch + 18, hold_local), (END, hold_local + Vector((0, 0, 0.02)))]
    Lh = [(1, lw), (EV["palm"] - 6, lw), (EV["palm"], lw + Vector((0.03, -0.05, 0.10))), (136, lw),
          (imp - 1, lw), (imp + 3, flinch_l), (imp + 12, flinch_l), (imp + 20, up_l), (imp + 50, up_l), (imp + 70, lw),
          (launch + 4, lw), (catch - 2, lw + Vector((0.02, -0.06, 0.08))), (END, lw + Vector((0.02, -0.04, 0.06)))]
    for f in range(1, END + 1):
        j.hands["R"].location = track(R, f)
        j.hands["L"].location = track(Lh, f)
        j.hands["R"].keyframe_insert("location", frame=f)
        j.hands["L"].keyframe_insert("location", frame=f)
    # Head (X = nod, Y = yaw). Slot, selector, glare at us, the doors, the kick, the cans, the hatch, the can.
    head = [(1, (-14, 0, 0)), (44, (-14, 0, 0)), (60, (-6, 0, 0)), (EV["palm"], (-2, 0, 0)), (124, (2, -28, 0)),
            (140, (2, -28, 0)), (152, (0, 30, 0)), (262, (0, 22, 0)), (imp - 1, (-6, 10, 0)), (imp + 4, (6, 10, 0)),
            (imp + 16, (-14, 0, 0)), (imp + 60, (-20, -8, 0)), (launch - 20, (-20, -8, 0)), (launch, (-10, -2, 0)),
            (catch - 6, (-10, -6, 0)), (catch + 16, (-18, -10, 0)), (catch + 26, (2, -20, 0)), (END, (2, -20, 0))]
    spine = [(1, (0, 0, 0)), (imp - 1, (0, 0, 0)), (imp + 4, (6, 0, 0)), (imp + 16, (-4, 0, 0)), (END, (-2, 0, 0))]
    for f in range(1, END + 1, 2):
        j.bone_rot("Head", f, [math.radians(a) for a in track(head, f)])
        j.bone_rot("Spine", f, [math.radians(a) for a in track(spine, f)])
    blink(j, [48, 128, 200, imp + 1, 420, 520, 700, catch + 24, 850])
    j.face(1, mouth=0.0, eyes=0.0)
    for f, m, e in ((120, 0.0, 0.0), (124, 0.0, -0.9), (140, 0.0, -0.9), (152, 0.0, 0.7), (262, 0.0, 0.6),
                    (imp, 0.0, -0.2), (imp + 6, 1.0, -0.2), (imp + 50, 0.4, 0.0), (launch - 6, 0.2, 0.0),
                    (catch - 4, 1.0, 0.0), (catch + 2, 0.0, 0.0), (catch + 26, 0.0, -0.9)):
        j.face(f, mouth=m, eyes=e)
    # The dollar: in her fingers, into the slot, swallowed; later it comes back out and flutters down.
    bill.hide_render = bill.hide_viewport = False
    flat = Quaternion((0, 0, 1), bs.MACHINE_TURN)
    for f in range(1, EV["eaten"] + 2):
        bpy.context.scene.frame_set(f)
        wrist = j.rig.matrix_world @ j.hands["R"].location
        if f <= EV["feed"]:
            p = Vector((wrist.x, wrist.y, 0.905)) + Ldir(0, 0.115, 0)
        else:
            u = ease((f - EV["feed"]) / (EV["eaten"] - EV["feed"]))
            p = L(0.284, -0.40 + 0.10 * u, 0.905)
        bill.location, bill.rotation_quaternion = p, flat
        bill.keyframe_insert("location", frame=f)
        bill.keyframe_insert("rotation_quaternion", frame=f)
    for f, hide in ((1, False), (EV["eaten"] + 1, True), (EV["dollar_out"] - 1, False)):
        bill.hide_render = bill.hide_viewport = hide
        bill.keyframe_insert("hide_render", frame=f)
        bill.keyframe_insert("hide_viewport", frame=f)
    out = EV["dollar_out"]
    for f in range(out - 1, END + 1):
        if f <= out + 6:
            u = ease((f - out + 1) / 7)
            p = L(0.284, -0.30 - 0.11 * u, 0.905)
            q = flat
        else:
            t = (f - out - 6) / FPS
            fall = min(0.905 - 0.03, 0.42 * t * 1.0 + 0.5 * 1.4 * t * t)
            sway = math.sin(t * 9.0) * 0.06 * min(1, t * 3)
            p = L(0.284 + sway, -0.41 - 0.18 * min(t, 1.0), 0.905 - fall)
            q = flat @ Quaternion((1, 0, 0), 0.5 * math.sin(t * 9.0 + 0.5)) @ Quaternion((0, 1, 0), 0.3 * math.sin(t * 6))
            if fall >= 0.905 - 0.03:
                q = flat @ Quaternion((0, 0, 1), 0.4)
        bill.location, bill.rotation_quaternion = p, q
        bill.keyframe_insert("location", frame=f)
        bill.keyframe_insert("rotation_quaternion", frame=f)
    # The one can: out of the hatch, into her right hand, held to the end.
    hand_bone = "Hand.R"
    p0 = L(0.0, -0.50, 0.30)
    t_f = (catch - launch) / FPS
    v0 = (catch_pt - p0 - Vector((0, 0, -0.5 * G * t_f * t_f))) / t_f
    can.rotation_mode = "QUATERNION"
    can.hide_render = True
    can.keyframe_insert("hide_render", frame=1)
    can.hide_render = False
    can.keyframe_insert("hide_render", frame=launch)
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
    spot = L(*bs.HANA_SPOT)
    face_dir = Ldir(0, 1, 0)
    pts = [(1.2, 1.1, 0), (1.6, -0.5, 0), (2.8, -1.45, 0), tuple(spot - face_dir * 0.6), tuple(spot)]
    path = Path2(pts)
    f0, f1 = EV["walk_start"], EV["walk_stop"]
    p, d = path.at(0)
    h.place(Vector((p.x, p.y, 0)), heading_of(d))
    h.set_feet_rest(Vector((p.x, p.y, 0)), heading_of(d))
    h.key_all(1)
    last = walk(h, path, f0, f1, step=10, swing=8)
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
    toss = EV["toss"]
    up = Vector((-0.18, 0.12, 1.42))
    for f in range(toss - 9, toss + 7):
        bpy.context.scene.frame_set(f)
        base_loc = h.hands["R"].location.copy()
        w = ease((f - (toss - 9)) / 8) if f <= toss - 1 else 1 - ease((f - toss) / 6)
        h.hands["R"].location = base_loc.lerp(up, w)
        h.hands["R"].keyframe_insert("location", frame=f)
    turn = EV["hana_turn"]
    spine = [(1, (0, 0, 0)), (f0, (0, 0, 0)), (f0 + 6, (5, 0, 0)), (f1, (5, 0, 0)), (f1 + 8, (0, 0, 0)),
             (imp - 8, (-6, 0, 0)), (imp, (-12, 0, 0)), (imp + 12, (0, 0, 0)), (END, (0, 0, 0))]
    # after the pour she looks off where the cans went (toward us), then turns, slowly, to the machine
    head = [(1, (0, 0, 0)), (toss - 6, (0, 0, 0)), (toss, (4, 10, 0)), (toss + 8, (0, 0, 0)), (f1, (-6, 0, 0)),
            (imp - 6, (-10, 0, 0)), (imp + 14, (-4, 0, 0)), (imp + 40, (-4, 0, 0)), (imp + 52, (2, -30, 0)),
            (turn - 2, (2, -30, 0)), (turn + 22, (-6, 2, 0)), (turn + 30, (-8, 0, 0)), (END, (-8, 0, 0))]
    for f in range(1, END + 1, 2):
        h.bone_rot("Spine", f, [math.radians(a) for a in track(spine, f)])
        h.bone_rot("Head", f, [math.radians(a) for a in track(head, f)])
    blink(h, [60, 140, toss + 2, imp + 1, 400, 560, turn - 8, turn + 34, 820])
    h.face(1, mouth=0.0, eyes=0.0)
    for f, e in ((f1 - 10, 0.0), (f1, 0.4), (imp + 14, 0.0), (imp + 52, -0.7), (turn, -0.7), (turn + 20, 0.0)):
        h.face(f, eyes=e)
    # wrench: carried, thrown over her shoulder, lands behind her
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
    flat = Quaternion((0, 0, 1), 0.7)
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


# --------------------------------------------------------------------------- streams of cans

def can_stream(group, protos, name, points, f0, f1, n, speed, seed, spread=0.35, fall_off=False, settle=None,
               visible=None):
    """n cans rolling along a ground path, released between f0 and f1, each on its side, rolling about its own
    axis, with small hops. fall_off: they leave the path end ballistically and drop out of sight. settle: a list of
    world points where the last ones stop instead. visible: (fa, fb) frames the stream may be seen in."""
    rng = random.Random(seed)
    path = Path2(points)
    cans = []
    R = 0.04
    for k in range(n):
        o = new_can(group, rng.choice(protos), f"{name} {k + 1:02}")
        o.rotation_mode = "QUATERNION"
        start = f0 + int((f1 - f0) * (k / max(1, n - 1)) ** 0.9) + rng.randint(0, 2)
        v = speed * rng.uniform(0.8, 1.2)
        lat = rng.uniform(-spread, spread)
        phase = rng.uniform(0, 6.28)
        hop = rng.uniform(0.0, 0.05)
        stop = settle[k] if settle and k < len(settle) and settle[k] is not None else None
        fa, fb = visible or (1, END)
        o.hide_render = o.hide_viewport = True
        o.keyframe_insert("hide_render", frame=1)
        o.keyframe_insert("hide_viewport", frame=1)
        o.hide_render = o.hide_viewport = False
        o.keyframe_insert("hide_render", frame=max(fa, start))
        o.keyframe_insert("hide_viewport", frame=max(fa, start))
        s_end = path.length
        if stop is not None:
            s_end = path.length
        roll = 0.0
        last_p, last_d = None, None
        f = start
        gone = None
        while f <= min(END, fb + 1):
            t = (f - start) / FPS
            s = v * t
            if s <= s_end:
                p, d = path.at(s)
                side = Vector((-d.y, d.x, 0))
                pos = p + side * lat * min(1, 0.3 + s / 2.0) + Vector((0, 0, R + abs(math.sin(phase + s * 3.1)) * hop))
                roll = s / R
                q = Quaternion((0, 0, 1), math.atan2(d.y, d.x)) @ Quaternion((1, 0, 0), roll) @ \
                    Quaternion((0, 1, 0), math.pi / 2) @ Quaternion((1, 0, 0), 0)
                # the can's axis (local Z) must lie across the direction of travel
                axis_q = Quaternion((0, 0, 1), math.atan2(d.y, d.x) + math.pi / 2) @ Quaternion((0, 1, 0), math.pi / 2)
                q = Quaternion(Vector((-d.y, d.x, 0)), roll) @ axis_q
                last_p, last_d = pos, d
            elif stop is not None:
                u = min(1.0, (s - s_end) / 0.6)
                pos = last_p.lerp(Vector((stop.x, stop.y, R)), ease(u))
                q = Quaternion(Vector((-last_d.y, last_d.x, 0)), roll + u * 3) @ \
                    Quaternion((0, 0, 1), math.atan2(last_d.y, last_d.x) + math.pi / 2) @ Quaternion((0, 1, 0), math.pi / 2)
                if u >= 1:
                    o.location, o.rotation_quaternion = pos, q
                    o.keyframe_insert("location", frame=f)
                    o.keyframe_insert("rotation_quaternion", frame=f)
                    break
            elif fall_off:
                tt = (s - s_end) / v
                pos = last_p + last_d * v * tt + Vector((0, 0, 0.6 * tt - 0.5 * G * tt * tt))
                q = Quaternion(Vector((-last_d.y, last_d.x, 0)), roll + tt * 25) @ \
                    Quaternion((0, 0, 1), math.atan2(last_d.y, last_d.x) + math.pi / 2) @ Quaternion((0, 1, 0), math.pi / 2)
                if pos.z < -2.5:
                    gone = f
                    break
            else:
                gone = f
                break
            o.location, o.rotation_quaternion = pos, q
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
            f += 1
        end_hide = gone if gone is not None else (fb + 1 if visible and stop is None else None)
        if end_hide is not None:
            o.hide_render = o.hide_viewport = True
            o.keyframe_insert("hide_render", frame=end_hide)
            o.keyframe_insert("hide_viewport", frame=end_hide)
        cans.append(o)
    return cans


def can_pile(group, protos, center, n_max, radius, height, seed, keep_out=0.26, name="Pile can"):
    """A static heap of cans around a point (Rami), highest at the middle."""
    rng = random.Random(seed)
    out = []
    z = 0.04
    layer = 0
    while z < height and len(out) < n_max:
        r_top = radius * (1 - (z / height) ** 1.3)
        # only the outer shell (0.3 m) is ever seen
        r_in = max(0.0, r_top - 0.30)
        count = int(math.pi * (r_top * r_top - r_in * r_in) / (0.085 * 0.15))
        for _ in range(count):
            a = rng.uniform(0, math.tau)
            r = math.sqrt(rng.uniform(r_in * r_in, r_top * r_top)) if r_top > 0 else 0
            if r < keep_out and z < height * 0.95:
                r = keep_out + rng.uniform(0, 0.05)
            p = center + Vector((math.cos(a) * r, math.sin(a) * r, z + rng.uniform(-0.01, 0.01)))
            o = new_can(group, rng.choice(protos), f"{name} {len(out) + 1:03}")
            o.rotation_mode = "QUATERNION"
            o.location = p
            o.rotation_quaternion = Quaternion((0, 0, 1), rng.uniform(0, math.tau)) @ \
                Quaternion((0, 1, 0), math.pi / 2 + rng.uniform(-0.35, 0.35)) @ Quaternion((0, 0, 1), rng.uniform(0, 6.3))
            out.append(o)
            if len(out) >= n_max:
                break
        z += 0.075
        layer += 1
    return out


def show_between(objs, fa, fb):
    for o in objs:
        for f, hide in ((1, True), (fa, False), (fb + 1, True)):
            o.hide_render = o.hide_viewport = hide
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)


# --------------------------------------------------------------------------- boardwalk: Luis

def animate_luis(lu, cart):
    spot = L(*LUIS_AT)
    face = bs.MACHINE_TURN                         # faces down the boardwalk, toward the lens; the stream is on his right
    lu.place(spot, face)
    lu.set_feet_rest(spot, face)
    bpy.context.view_layer.update()
    lu.key_all(1)
    rw, lw = lu.rest_wrist("R"), lu.rest_wrist("L")
    on_r, on_l = Vector((-0.24, -0.36, 0.95)), Vector((0.24, -0.36, 0.95))
    up_r, up_l = Vector((-0.40, -0.12, 1.55)), Vector((0.40, -0.12, 1.55))
    a = EV["stream_a"]
    for f in range(1, END + 1, 1):
        lu.hands["R"].location = track([(1, on_r), (a + 18, on_r), (a + 26, up_r), (a + 70, up_r), (END, up_r)], f)
        lu.hands["L"].location = track([(1, on_l), (a + 18, on_l), (a + 26, up_l), (a + 70, up_l), (END, up_l)], f)
        lu.hands["R"].keyframe_insert("location", frame=f)
        lu.hands["L"].keyframe_insert("location", frame=f)
    # he looks up the boardwalk at the noise, then down as they pour past, then follows them away
    head = [(1, (0, 0, 0)), (a + 6, (0, 0, 0)), (a + 14, (-6, -40, 0)), (a + 30, (-26, -30, 0)), (a + 60, (-18, -12, 0)),
            (a + 80, (-14, -8, 0)), (END, (-14, -8, 0))]
    for f in range(1, END + 1, 2):
        lu.bone_rot("Head", f, [math.radians(x) for x in track(head, f)])
        lu.bone_rot("Spine", f, [math.radians(x) for x in track([(1, (0, 0, 0)), (a + 24, (0, 0, 0)), (a + 32, (-8, 0, 0)),
                                                                   (END, (-6, 0, 0))], f)])
    blink(lu, [40, a + 8, a + 50, 700])
    for f, m, e in ((1, 0.0, 0.0), (a + 12, 0.0, 0.6), (a + 24, 1.0, 0.0), (a + 60, 0.7, -0.7), (END, 0.6, -0.7)):
        lu.face(f, mouth=m, eyes=e)
    # the cart rocks as cans clip its wheels
    for f in range(a + 20, a + 72, 2):
        u = (f - a - 20) / 52
        key_rot(cart, f, (math.radians(2.5 * math.sin(f * 1.7) * (1 - u)), 0, bs.MACHINE_TURN))
    key_rot(cart, 1, (0, 0, bs.MACHINE_TURN))
    key_rot(cart, a + 74, (0, 0, bs.MACHINE_TURN))


# --------------------------------------------------------------------------- marina: Rami

def animate_rami(ra, spanner):
    spot = Mw(*RAMI_AT)
    face = heading_of(Vector((1, 0, 0)))          # toward the scooter on +X
    swim = EV["head_can"] - 10
    crouch = spot + Vector((0, 0, -0.42))
    ra.place(crouch, face)
    ra.set_feet_rest(Vector((spot.x - 0.05, spot.y, 0)), face)
    bpy.context.view_layer.update()
    ra.key_all(1)
    work_r = Vector((-0.10, -0.62, 0.78))
    work_l = Vector((0.26, -0.48, 0.70))
    for f in range(1, swim):
        k = math.sin(f * 0.55) * 0.035
        ra.place(crouch, face)
        ra.hands["R"].location = work_r + Vector((k, 0, abs(k) * 0.6))
        ra.hands["L"].location = work_l
        ra.key_all(f)
    # buried: standing in the pile, arms out on top of it like a swimmer
    ra.place(spot, face)
    ra.set_feet_rest(spot, face)
    for f in range(swim, END + 1):
        bob = math.sin((f - swim) * 0.18) * 0.012
        ra.place(spot + Vector((0, 0, bob)), face)
        ra.hands["R"].location = Vector((-0.55, -0.25, 1.18 + bob))
        ra.hands["L"].location = Vector((0.55, -0.25, 1.18 - bob))
        ra.key_all(f)
    turn = EV["rami_turn"]
    head = [(1, (-26, 0, 0)), (swim - 1, (-26, 0, 0)), (swim, (-4, 0, 0)), (turn - 2, (-4, 0, 0)),
            (turn + 16, (2, -42, 0)), (END, (2, -42, 0))]
    for f in range(1, END + 1, 2):
        ra.bone_rot("Head", f, [math.radians(x) for x in track(head, f)])
    blink(ra, [60, 300, 540, swim + 6, turn - 6, turn + 24, 760])
    for f, m, e in ((1, 0.0, 0.0), (swim, 0.0, 0.0), (swim + 8, 0.3, 0.0), (turn - 2, 0.0, 0.0), (turn + 10, 0.0, -0.8),
                    (END, 0.0, -0.8)):
        ra.face(f, mouth=m, eyes=e)
    # spanner in his right hand while he works, gone once he's buried
    spanner.rotation_mode = "QUATERNION"
    scene = bpy.context.scene
    scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ra.rig.evaluated_get(dg)
    hand_m = ev.matrix_world @ ev.pose.bones["Hand.R"].matrix
    held = hand_m @ Matrix.Translation((0, 0.05, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    offset = hand_m.inverted() @ held
    for f in range(1, swim, 2):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ra.rig.evaluated_get(dg)
        m = ev.matrix_world @ ev.pose.bones["Hand.R"].matrix @ offset
        loc, rot, _ = m.decompose()
        spanner.location, spanner.rotation_quaternion = loc, rot
        spanner.keyframe_insert("location", frame=f)
        spanner.keyframe_insert("rotation_quaternion", frame=f)
    show_between(spanner.children_recursive + [spanner], 1, swim - 1)


def head_can(group, protos, ra):
    """One can drops onto Rami's head at the start of the buried shot and stays there."""
    hc = EV["head_can"]
    scene = bpy.context.scene
    scene.frame_set(hc + 8)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ra.rig.evaluated_get(dg)
    top = ev.matrix_world @ ev.pose.bones["Head"].tail
    rest = top + Vector((0.02, 0.0, 0.02))
    o = new_can(group, protos[0], "Can on Rami's head")
    o.rotation_mode = "QUATERNION"
    upright = Quaternion((0, 0, 1), 0.4)
    for f in range(hc - 6, END + 1):
        if f <= hc:
            t = (hc - f) / FPS
            p = rest + Vector((-0.6 * t, 0, 0.5 * G * t * t + 0.0))
            q = Quaternion((0, 1, 0), (hc - f) * 0.35) @ upright
        elif f <= hc + 4:
            p = rest + Vector((0, 0, 0.05 * math.sin(math.pi * (f - hc) / 4)))
            q = Quaternion((0, 1, 0), 0.15 * (hc + 4 - f) / 4) @ upright
        else:
            p, q = rest, upright
        o.location, o.rotation_quaternion = p, q
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
    show_between([o], hc - 6, END)


# --------------------------------------------------------------------------- cameras

def cameras(scene, group, hana, juno, rami):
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

    def shot(name, lens, pos, look, shake=None):
        f0, f1 = span[name]
        keyframes(cam(name, lens), f0, f1, [(f0, pos[0]), (f1, pos[1])], [(f0, look[0]), (f1, look[1])], shake)

    shot("slot", 30, (L(0.80, -0.55, 1.25), L(0.76, -0.53, 1.22)), (L(0.24, -0.38, 0.92), L(0.24, -0.38, 0.92)))
    shot("press", 22, (L(1.25, -0.12, 1.28), L(1.15, -0.18, 1.30)), (L(0.25, -0.70, 1.22), L(0.25, -0.72, 1.25)))
    shot("doors", 24, (Vector((2.35, -8.4, 1.85)), Vector((2.55, -7.9, 1.75))),
         (Vector((2.2, 0.0, 1.55)), Vector((2.45, 0.0, 1.45))))
    c = cam("tools", 30)
    f0, f1 = span["tools"]
    pos, look = [], []
    for f in range(f0, f1 + 1, 3):
        scene.frame_set(f)
        r = hana.rig.location.copy()
        pos.append((f, tuple(L(1.05, -2.75, 1.15) + (r - L(0, -1.2)) * 0.18)))
        look.append((f, tuple(r + Vector((0, 0, 0.85)))))
    keyframes(c, f0, f1, pos, look)
    shot("kick", 24, (L(-2.0, -1.05, 0.80), L(-1.8, -1.00, 0.76)), (L(-0.02, -0.86, 0.76), L(-0.02, -0.84, 0.72)),
         shake=(imp, 0.035))
    shot("pour", 16, (L(1.25, -0.48, 0.32), L(1.38, -0.55, 0.40)), (L(-0.05, -0.72, 0.70), L(-0.05, -0.74, 0.80)),
         shake=(span["pour"][0], 0.008))
    # boardwalk: low, across the stream, Luis and his cart in frame, the cans run past toward the edge
    shot("boardwalk", 20, (L(-0.80, -5.90, 0.50), L(-0.85, -6.05, 0.52)), (L(0.90, -2.60, 0.55), L(0.90, -2.90, 0.50)))
    # jetty: from the far end of the planks, the cans come past the lens and away into the garage
    shot("jetty", 22, (Mw(-0.55, -6.6, 0.55), Mw(-0.55, -5.4, 0.62)), (Mw(0.6, 3.0, 0.45), Mw(1.1, 3.2, 0.5)))
    shot("scooter", 30, (Mw(3.75, 1.45, 1.05), Mw(3.65, 1.60, 1.00)), (Mw(2.80, 4.45, 0.62), Mw(2.80, 4.45, 0.62)))
    shot("swim", 26, (Mw(3.55, 1.20, 1.55), Mw(3.45, 1.45, 1.50)), (Mw(2.52, 4.45, 1.10), Mw(2.52, 4.45, 1.15)))
    shot("rami_look", 50, (Mw(3.30, 2.55, 1.60), Mw(3.26, 2.62, 1.60)), (Mw(2.52, 4.45, 1.55), Mw(2.52, 4.45, 1.55)))
    shot("hana_look", 30, (L(-1.15, -0.05, 1.35), L(-1.05, -0.12, 1.35)), (L(-0.24, -0.96, 1.30), L(-0.24, -0.96, 1.30)))
    shot("dollar", 32, (L(0.95, -0.70, 1.05), L(0.92, -0.68, 1.00)), (L(0.25, -0.40, 0.86), L(0.24, -0.48, 0.58)))
    shot("one", 19, (L(1.55, -0.12, 1.05), L(1.40, -0.20, 1.12)), (L(0.20, -0.95, 0.95), L(0.24, -0.92, 1.08)))
    for (fr, name) in shots:
        m = scene.timeline_markers.new(name, frame=fr)
        m.camera = cams[name]
    scene.camera = cams[shots[0][1]]
    return cams


# --------------------------------------------------------------------------- main

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("blend", type=Path)
    ap.add_argument("--previews", nargs="*", type=int, default=[])
    a = ap.parse_args(argv)
    a.blend.parent.mkdir(parents=True, exist_ok=True)

    scene = bs.setup_scene(a.blend)
    scene.name = "Coastal City | One Kick (full)"
    scene.render.filepath = "//frames/full_"
    cols = append_kit(scene)
    sky = new_collection(scene, "SHOT | Dusk and light")
    sunset(scene, sky)
    neon_bloom(scene)
    root, flap, soda = bs.hero_machine(scene, cols["PROP | Tide Soda Vending Machine"])
    ctl = new_collection(scene, "SHOT | Rig controls")
    props = new_collection(scene, "SHOT | Props and cans")
    bill_slot(soda, root)
    juno = Rig(scene, "Juno", ctl)
    hana = Rig(scene, "Hana", ctl)
    luis = Rig(scene, "Luis", ctl)
    rami = Rig(scene, "Rami", ctl)
    bs.CATCH_POINT = L(bs.JUNO_SPOT[0] + 0.06, bs.JUNO_SPOT[1] + 0.33, 1.15)
    bs.animate_machine(root, flap)
    # the hatch spits the one can late in the film: open the flap again for it
    for f, ang in ((EV["launch"] - 3, -74), (EV["launch"] - 1, -88), (EV["launch"] + 8, -76)):
        key_rot(flap, f, (math.radians(ang), 0, 0))
    bs.animate_doors()
    wr = wrench(props)
    animate_hana(hana, wr)
    protos = can_meshes(props)
    hero_can = new_can(props, protos[1], "Tide can | caught")
    bill = dollar(props)
    animate_juno(juno, hero_can, bill)
    cart, _ = fruit_cart(props)
    animate_luis(luis, cart)
    spanner = wrench(props)
    spanner.name = "PROP | Rami spanner"
    animate_rami(rami, spanner)

    # streams: down the boardwalk past the cart and off the edge; down the jetty into the garage
    a_ = EV["stream_a"]
    board = [L(0.05, -1.4, 0), L(0.15, -3.0, 0), L(0.25, -4.6, 0), L(0.22, -5.6, 0), L(0.20, -6.45, 0)]
    can_stream(props, protos, "Boardwalk can", board, a_, a_ + 52, 46, 3.2, 21, spread=0.45, fall_off=True,
               visible=(a_, EV["stream_b"] + 6))
    b_ = EV["stream_b"]
    jetty = [Mw(-0.95, -9.5, 0), Mw(-0.95, -4.0, 0), Mw(-0.90, 0.6, 0), Mw(0.8, 1.6, 0), Mw(2.0, 2.2, 0),
             Mw(2.3, 3.2, 0), Mw(2.2, 4.0, 0)]
    can_stream(props, protos, "Jetty can", jetty, b_, b_ + 62, 52, 3.6, 33, spread=0.55, visible=(b_, 522))
    # the first cans roll into the garage around Rami while he works
    gin = EV["garage_in"]
    rng = random.Random(5)
    rest = [Mw(RAMI_AT[0] - 0.4 + rng.uniform(-0.25, 0.35), RAMI_AT[1] + rng.uniform(-0.6, 0.6), 0) for _ in range(9)]
    garage = [Mw(1.6, 1.8, 0), Mw(2.1, 2.8, 0), Mw(2.2, 3.8, 0)]
    can_stream(props, protos, "Garage can", garage, gin, gin + 16, 9, 3.4, 44, spread=0.3, settle=rest,
               visible=(gin, EV["head_can"] - 11))
    pile = can_pile(props, protos, Mw(RAMI_AT[0] + 0.15, RAMI_AT[1]), 1400, 1.25, 1.22, 9)
    show_between(pile, EV["head_can"] - 10, END)
    head_can(props, protos, rami)

    bs.END = EV["gate"] + 170        # the gush settles long before the end; no need to simulate further
    bs.can_gush(scene, props)
    bs.END = END

    for p in protos:
        bpy.data.objects.remove(p, do_unlink=True)
    cameras(scene, new_collection(scene, "SHOT | Cameras"), hana, juno, rami)
    ctl.hide_render = True
    scene.frame_end = END
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(a.blend.resolve()))
    print(f"[saved] {a.blend}")
    if a.previews:
        prev = a.blend.resolve().parent / "preview"
        prev.mkdir(exist_ok=True)
        for f in a.previews:
            scene.frame_set(f)
            cam = None
            for m in sorted(scene.timeline_markers, key=lambda m: m.frame):
                if m.frame <= f:
                    cam = m.camera
            scene.camera = cam
            scene.render.filepath = str(prev / f"full-{f:03}.jpg")
            bpy.ops.render.render(write_still=True)
        print("[previews] done")


if __name__ == "__main__":
    main()
