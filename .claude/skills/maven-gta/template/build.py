"""A Coastal City short. Edit perform() and timeline.json; run through the skill's build.py.

blender -b --factory-startup --python-exit-code 1 --python build.py -- out/<slug>.blend [--previews f f ...]

The template is a working 4.7 s short: Juno walks up to the Tide Soda machine on the arcade boardwalk, presses a
button and gets nothing. Replace it shot by shot. Every helper is listed in references/engine.md; the finished
One Kick shorts in city/soda_demo and city/soda_full show each one in use.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, r"{{CITY}}")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import engine as E  # noqa: E402

HERE = Path(__file__).resolve().parent
TL = E.use_timeline(HERE / "timeline.json")
EV, END = TL["events"], TL["frames"]

SETS = ["arcade"]                 # arcade | marina | pool
CAST = ["Juno"]                   # Juno Hana Rami Marisol Maya Arjun Nia Luis
PROPS = []                        # Tide Runner Cabinet, Mint Dock Scooter, Marina Service Cart, Striped Pool Lounger, Pool Umbrella


def perform(scene, cols):
    ctl = E.new_collection(scene, "SHOT | Rig controls")
    props = E.new_collection(scene, "SHOT | Props")
    root, flap, soda = E.hero_machine(scene, cols["PROP | Tide Soda Vending Machine"])

    # Juno walks in from the left of the boardwalk and stops at her mark facing the machine
    juno = E.Rig(scene, "Juno", ctl)
    spot = E.L(*E.JUNO_SPOT)
    face = Vector((0, 1, 0))
    path = E.Path2([E.L(-1.5, -1.9), E.L(-0.5, -1.5), E.L(0.25, -1.2), spot])
    p0, d0 = path.at(0)
    juno.place(Vector((p0.x, p0.y, 0)), E.heading_of(d0))
    juno.set_feet_rest(Vector((p0.x, p0.y, 0)), E.heading_of(d0))
    juno.key_all(1)
    last = E.walk(juno, path, EV["walk_start"], EV["walk_stop"])
    base, hd = juno.rig.location.copy(), juno.rig.rotation_euler.z
    for f in range(last + 1, last + 7):                      # turn to square up with the machine
        juno.place(base, hd + (E.FACE_MACHINE - hd) * E.ease((f - last) / 6))
        juno.key_all(f)
    stand = last + 7
    base.z = 0
    juno.place(base, E.FACE_MACHINE)
    juno.set_feet_rest(base, E.FACE_MACHINE)
    bpy.context.view_layer.update()
    juno.key_all(stand)

    # right hand: up to the selector, press, back down (hand targets are rig-local)
    rw = juno.rest_wrist("R")
    near = juno.to_local(E.L(0.284, -0.56, 1.10))
    press = juno.to_local(E.L(0.284, -0.465, 1.105))
    keys = [(stand, rw), (EV["press"] - 8, near), (EV["press"], press), (EV["press"] + 6, near),
            (EV["press"] + 18, rw), (END, rw)]
    for f in range(stand, END + 1):
        juno.place(base, E.FACE_MACHINE)
        juno.hands["R"].location = E.track(keys, f)
        juno.key_all(f)
    head = [(1, (0, 0, 0)), (EV["press"] - 10, (-6, 0, 0)), (EV["press"] + 14, (-6, 0, 0)),
            (EV["press"] + 26, (2, -28, 0)), (END, (2, -28, 0))]          # nothing comes out: she looks at us
    import math
    for f in range(1, END + 1, 2):
        juno.bone_rot("Head", f, [math.radians(a) for a in E.track(head, f)])
    E.blink(juno, [40, EV["press"] + 20, END - 20])
    juno.face(1, mouth=0.0, eyes=0.0)
    juno.face(EV["press"] + 24, eyes=-0.9)
    return ctl


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("blend", type=Path)
    ap.add_argument("--previews", nargs="*", type=int, default=[])
    a = ap.parse_args(argv)
    scene = E.setup_scene(f"Coastal City | {HERE.name}", prefix="f_")
    cols = E.append(scene, sets=SETS, cast=CAST, props=PROPS)
    E.sky(scene)
    ctl = perform(scene, cols)
    E.cameras_from(scene, TL)
    ctl.hide_render = True
    E.save_and_preview(scene, a.blend, a.previews)


if __name__ == "__main__":
    main()
