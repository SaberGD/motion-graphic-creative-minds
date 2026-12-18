"""Print where things are in a set, in the coordinates the engine uses (L for the arcade machine, Mw, Pw).

  probe.py arcade|marina|pool [--min-area 1.5] [--near X Y R]

Appends the set into an empty scene exactly as engine.append() does, then lists every large mesh, every
collection instance (props placed in the set) and every CONTROL empty with its bounds in set-local coordinates.
Use it before placing cameras or paths: cameras inside walls render as a flat colour.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from common import BLENDER, CITY

ap = argparse.ArgumentParser()
ap.add_argument("set", choices=["arcade", "marina", "pool"])
ap.add_argument("--min-area", type=float, default=1.5)
ap.add_argument("--near", type=float, nargs=3, default=None, help="only things within R m of set-local X Y")
a = ap.parse_args()
code = f'''
import sys; sys.path.insert(0, r"{CITY.as_posix()}")
import bpy, engine as E
from mathutils import Vector
scene = E.setup_scene("probe")
E.append(scene, sets=["{a.set}"])
bpy.context.view_layer.update()
off = E.OFFSETS["{a.set}"]
to_local = (lambda w: E.bs.M.inverted() @ w) if "{a.set}" == "arcade" else (lambda w: w - off)
near = {a.near!r}
dg = bpy.context.evaluated_depsgraph_get()
seen = set()
rows = []
for inst in dg.object_instances:
    o = inst.object
    if o.type != "MESH":
        continue
    pts = [to_local(inst.matrix_world @ Vector(v)) for v in o.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
    area = (hi[0] - lo[0]) * (hi[1] - lo[1])
    if area < {a.min_area} and hi[2] - lo[2] < 2.2:
        continue
    if abs(lo[0]) > 60 or abs(lo[1]) > 60:
        continue
    if near and (abs((lo[0] + hi[0]) / 2 - near[0]) > near[2] or abs((lo[1] + hi[1]) / 2 - near[1]) > near[2]):
        continue
    key = (o.name.split(".")[0], round(lo[0], 1), round(lo[1], 1))
    if key in seen:
        continue
    seen.add(key)
    rows.append(f"MESH {{o.name[:34]:34}} x[{{lo[0]:6.2f}},{{hi[0]:6.2f}}] y[{{lo[1]:6.2f}},{{hi[1]:6.2f}}] z[{{lo[2]:5.2f}},{{hi[2]:5.2f}}]")
for o in bpy.data.objects:
    if o.type == "EMPTY" and (o.instance_type == "COLLECTION" or o.name.startswith("CONTROL")):
        p = to_local(o.matrix_world.translation)
        rows.append(f"EMPT {{o.name[:34]:34}} at ({{p.x:6.2f}}, {{p.y:6.2f}}, {{p.z:5.2f}})  {{o.instance_collection.name if o.instance_collection else ''}}")
print("\\n".join("PROBE " + r for r in rows))
'''
with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
    f.write(code)
out = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", f.name], capture_output=True, text=True).stdout
Path(f.name).unlink()
print(f"{a.set}: coordinates in {'machine-local L()' if a.set == 'arcade' else ('Mw()' if a.set == 'marina' else 'Pw()')}")
print("\n".join(l[6:] for l in out.splitlines() if l.startswith("PROBE ")))
