"""Coastal City engine: one import for a new short.

    import sys; sys.path.insert(0, r"C:/Users/Orbit/.claude/skills/maven-gta/city")
    import engine as E
    TL = E.use_timeline("timeline.json")      # sets the frame budget and events for every helper below

What it gives (all from the finished shorts, see references/engine.md for signatures):
  scene     E.setup_scene(name, prefix), E.append(sets=[...], cast=[...], props=[...]), E.sky()
  places    E.L(x, y, z)  arcade machine-local point (machine at the arcade front, front faces local -Y)
            E.Mw(x, y, z) marina-set point (the marina is appended at world x + 40)
            E.Pw(x, y, z) pool-set point (the pool is appended at world x - 40)
  machine   E.hero_machine(cols) -> root, flap, group ; E.bill_slot(group, root) ; E.animate_machine(root, flap)
  rigs      E.Rig(scene, "Juno", ctl) with IK feet/hands, .place .key_all .face .bone_rot ; E.blink(rig, frames)
            E.walk(rig, E.Path2(points), f0, f1, step=9) distance-driven, planted feet
  props     E.wrench, E.dollar, E.fruit_cart, E.can_meshes, E.new_can
  can fx    E.can_gush (62 cans out of the hatch), E.can_stream (cans rolling along a ground path),
            E.can_pile (heap around a point), E.show_between(objs, fa, fb)
  cameras   E.cameras_from(scene, tl) builds one camera per shot from tl["cams"] and binds them to markers
  render    E.save_and_preview(scene, blend_path, frames)
"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

CITY = Path(__file__).resolve().parent
sys.path[:0] = [str(CITY / "soda_demo"), str(CITY / "soda_full"), str(CITY)]
import build_soda as bs  # noqa: E402
import build_full as bf  # noqa: E402
from build_demo import aim, neon_bloom, sunset  # noqa: E402
from city_style import box, mesh, oval, paint, pivot, stroke, tube  # noqa: E402

KIT = bs.KIT
L, Ldir, Mw = bs.L, bs.Ldir, bf.Mw
Rig, Path2, walk, blink, track, ease = bs.Rig, bs.Path2, bs.walk, bs.blink, bs.track, bs.ease
heading_of, empty, key_loc, key_rot, new_collection = bs.heading_of, bs.empty, bs.key_loc, bs.key_rot, bs.new_collection
wrench, can_meshes, new_can = bs.wrench, bs.can_meshes, bs.new_can
hero_machine, animate_machine, animate_doors = bs.hero_machine, bs.animate_machine, bs.animate_doors
can_stream, can_pile, show_between = bf.can_stream, bf.can_pile, bf.show_between
dollar, bill_slot, fruit_cart = bf.dollar, bf.bill_slot, bf.fruit_cart
FACE_MACHINE, G = bs.FACE_MACHINE, bs.G
JUNO_SPOT, HANA_SPOT = bs.JUNO_SPOT, bs.HANA_SPOT

POOL = Vector((-40.0, 0.0, 0.0))
SETS = {"arcade": "SET | Pelican Boardwalk Arcade", "marina": "SET | Blue Current Marina Workshop",
        "pool": "SET | Vista Motel Pool Deck"}
OFFSETS = {"arcade": Vector((0, 0, 0)), "marina": bf.MARINA, "pool": POOL}
TL = None


def Pw(x, y, z=0.0):
    return POOL + Vector((x, y, z))


def use_timeline(path):
    """Load a short's timeline.json and point every engine module at its frames and events."""
    global TL
    TL = json.loads(Path(path).read_text(encoding="utf-8"))
    for m in (bs, bf):
        m.TL, m.EV, m.END, m.FPS = TL, TL["events"], TL["frames"], TL["fps"]
    return TL


def can_gush(scene, group, settle_frames=170):
    """62 cans burst from the hero machine's hatch at events.gate; simulated only until they settle."""
    end = bs.END
    bs.END = min(end, bs.EV["gate"] + settle_frames)
    n = bs.can_gush(scene, group)
    bs.END = end
    return n


def setup_scene(name, prefix="shot_"):
    scene = bs.setup_scene(None)
    scene.name = name
    scene.render.filepath = f"//frames/{prefix}"
    return scene


def append(scene, sets=("arcade",), cast=(), props=()):
    """Append kit collections. The soda machine prop is always loaded (unlinked) for hero_machine()."""
    wanted = [SETS[s] for s in sets] + [f"CHAR | {c}" for c in cast] + [f"PROP | {p}" for p in props]
    wanted.append("PROP | Tide Soda Vending Machine")
    with bpy.data.libraries.load(str(KIT), link=False) as (src, dst):
        dst.collections = [n for n in src.collections if n in wanted]
    cols = {c.name: c for c in dst.collections}
    for n, c in cols.items():
        if n != "PROP | Tide Soda Vending Machine" or "Tide Soda Vending Machine" in props:
            scene.collection.children.link(c)
    bpy.context.view_layer.update()
    for s in sets:
        off = OFFSETS[s]
        if off.length:
            for o in cols[SETS[s]].all_objects:
                if o.parent is None:
                    o.location += off
    return cols


def sky(scene):
    sunset(scene, new_collection(scene, "SHOT | Dusk and light"))
    neon_bloom(scene)


def point(space, p):
    """A timeline camera point: space 'machine' (L), 'marina' (Mw), 'pool' (Pw) or 'world'."""
    return {"machine": L, "marina": Mw, "pool": Pw}.get(space, lambda *a: Vector(a))(*p)


def cameras_from(scene, tl, group=None, extra=None):
    """tl["cams"][shot] = {"lens": 24, "space": "machine", "pos": [[x,y,z],[x,y,z]], "look": [[..],[..]],
    "shake": [frame_offset, amplitude] (optional)}. extra[shot] = fn(cam, f0, f1) to animate a camera yourself."""
    group = group or new_collection(scene, "SHOT | Cameras")
    shots = tl["shots"]
    end = tl["frames"]
    starts = [s[0] for s in shots] + [end + 1]
    cams = {}
    for i, (f0, name) in enumerate(shots):
        f1 = starts[i + 1] - 1
        spec = tl["cams"].get(name, {})
        data = bpy.data.cameras.new(name)
        data.lens, data.sensor_fit, data.clip_start = spec.get("lens", 24), "AUTO", 0.05
        cam = bpy.data.objects.new(f"CAM | {name}", data)
        group.objects.link(cam)
        cams[name] = cam
        if extra and name in extra:
            extra[name](cam, f0, f1)
            continue
        sp = spec.get("space", "machine")
        pos = [point(sp, p) for p in spec["pos"]]
        look = [point(sp, p) for p in spec["look"]]
        shake = spec.get("shake")
        for f in range(f0, f1 + 1):
            u = ease((f - f0) / max(1, f1 - f0))
            cam.location = pos[0].lerp(pos[-1], u)
            if shake and f >= f0 + shake[0]:
                k = math.exp(-(f - f0 - shake[0]) / 3.0) * shake[1]
                cam.location += Vector((math.sin(f * 2.7), 0, math.cos(f * 3.9))) * k
            aim(cam, look[0].lerp(look[-1], u))
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
    for (fr, name) in shots:
        m = scene.timeline_markers.new(name, frame=fr)
        m.camera = cams[name]
    scene.camera = cams[shots[0][1]]
    return cams


def save_and_preview(scene, blend, frames=()):
    blend = Path(blend).resolve()
    blend.parent.mkdir(parents=True, exist_ok=True)
    scene.frame_end = TL["frames"] if TL else scene.frame_end
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    print(f"[saved] {blend}")
    if frames:
        prev = blend.parent / "preview"
        prev.mkdir(exist_ok=True)
        for f in frames:
            scene.frame_set(f)
            cam = None
            for m in sorted(scene.timeline_markers, key=lambda m: m.frame):
                if m.frame <= f:
                    cam = m.camera
            scene.camera = cam
            scene.render.filepath = str(prev / f"p-{f:04}.jpg")
            bpy.ops.render.render(write_still=True)
        print(f"[previews] {len(frames)} -> {prev}")
