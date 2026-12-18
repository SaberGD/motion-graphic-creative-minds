"""Start a Coastal City short from the template.

  new.py D:/reels/<slug> [--lang en|ar] [--title "..."]

Writes build.py (imports the skill engine), timeline.json (2 example shots), script.md (fill it in),
config.json (language + voice engine) and cues.json (empty sound sheet).
"""
import argparse
import shutil
from pathlib import Path

from common import SKILL, load, save

ap = argparse.ArgumentParser()
ap.add_argument("project", type=Path)
ap.add_argument("--lang", choices=["en", "ar"], default="en")
ap.add_argument("--title", default=None)
a = ap.parse_args()
p = a.project.resolve()
if p.exists() and any(p.iterdir()):
    raise SystemExit(f"{p} is not empty")
p.mkdir(parents=True, exist_ok=True)
tpl = SKILL / "template"
for f in ("build.py", "timeline.json", "cues.json"):
    shutil.copy(tpl / f, p / f)
shutil.copy(tpl / f"script-{a.lang}.md", p / "script.md")
build = (p / "build.py").read_text(encoding="utf-8").replace("{{CITY}}", str((SKILL / "city").as_posix()))
(p / "build.py").write_text(build, encoding="utf-8")
cfg = load(tpl / "config.json")
cfg["lang"] = a.lang
cfg["title"] = a.title or p.name
if a.lang == "ar":
    cfg["voice"] = {"engine": "edge", "edge_voice": "ar-SA-HamedNeural", "rate": "+6%"}
save(p / "config.json", cfg)
(p / "vo").mkdir(exist_ok=True)
print(f"new short: {p}\n  1 write script.md (references/scripts.md)\n  2 voice.py {p}\n"
      f"  3 edit timeline.json + build.py, build.py {p} previews\n  4 build.py {p} render\n  5 cues.json, finish.py {p}")
