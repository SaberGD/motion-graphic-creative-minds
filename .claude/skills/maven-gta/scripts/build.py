"""Build, preview and render a short.

  build.py <project> scene                 bake out/<slug>.blend (no stills)
  build.py <project> previews [f f ...]    bake + one still per frame (default: middle of every shot) -> check/previews.jpg
  build.py <project> render [--from F]     render every frame to out/frames (resume with --from)
"""
import argparse
import subprocess
import sys
from pathlib import Path

from common import BLENDER, ffmpeg, load, run

ap = argparse.ArgumentParser()
ap.add_argument("project", type=Path)
ap.add_argument("what", choices=["scene", "previews", "render"])
ap.add_argument("frames", nargs="*", type=int)
ap.add_argument("--from", dest="start", type=int, default=None)
a = ap.parse_args()
p = a.project.resolve()
tl = load(p / "timeline.json")
blend = p / "out" / f"{p.name}.blend"
log = p / "out" / "build.log"
(p / "out").mkdir(exist_ok=True)

if a.what in ("scene", "previews"):
    frames = a.frames
    if a.what == "previews" and not frames:
        starts = [s[0] for s in tl["shots"]] + [tl["frames"] + 1]
        frames = [(starts[i] + starts[i + 1]) // 2 for i in range(len(tl["shots"]))]
    cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", p / "build.py", "--", blend]
    if a.what == "previews":
        cmd += ["--previews", *frames]
    with open(log, "w", encoding="utf-8") as fh:
        r = subprocess.run([str(c) for c in cmd], stdout=fh, stderr=subprocess.STDOUT)
    tail = log.read_text(encoding="utf-8", errors="ignore").splitlines()
    for line in tail:
        if line.startswith(("[", "Traceback", "  File", "Error")) or "Error" in line:
            print(line)
    if r.returncode:
        raise SystemExit(f"blender failed, see {log}")
    if a.what == "previews":
        prev = p / "out" / "preview"
        (p / "check").mkdir(exist_ok=True)
        imgs = [prev / f"p-{f:04}.jpg" for f in frames]
        rows = [imgs[k:k + 7] for k in range(0, len(imgs), 7)]
        tmp = []
        for r_i, row in enumerate(rows):
            t = p / "check" / f"_row{r_i}.jpg"
            run(["magick", *row, "-resize", "x640", "+append", t])
            tmp.append(t)
        run(["magick", *tmp, "-gravity", "west", "-background", "black", "-append", p / "check" / "previews.jpg"])
        for t in tmp:
            t.unlink()
        print(f"look at {p / 'check' / 'previews.jpg'} (frames {frames})")
else:
    if not blend.exists():
        raise SystemExit("run 'scene' or 'previews' first")
    cmd = [BLENDER, "-b", blend]
    if a.start:
        cmd += ["-s", a.start, "-e", tl["frames"]]
    cmd += ["-a"]
    with open(p / "out" / "render.log", "a", encoding="utf-8") as fh:
        r = subprocess.run([str(c) for c in cmd], stdout=fh, stderr=subprocess.STDOUT)
    n = len(list((p / "out" / "frames").glob("*.jpg")))
    print(f"render exit {r.returncode}, {n}/{tl['frames']} frames in out/frames")
    if n < tl["frames"]:
        print(f"resume with: build.py {p} render --from {n + 1}")
