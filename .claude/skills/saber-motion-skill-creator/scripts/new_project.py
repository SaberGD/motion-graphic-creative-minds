#!/usr/bin/env python3
"""Start a project folder (outside the skill) with the stage folders, the code kit and the direction file.

Usage: python3 new_project.py PROJECT_DIR [--title "اسم المشروع"]
"""
import argparse
import shutil
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
STAGES = ["00-reference", "01-analysis", "02-story", "03-characters", "04-scenes", "05-voice", "06-renders"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    p = Path(a.project).resolve()
    if SKILL in p.parents or p == SKILL:
        raise SystemExit("Make the project OUTSIDE the skill folder.")
    p.mkdir(parents=True, exist_ok=True)
    for s in STAGES:
        (p / s).mkdir(exist_ok=True)
    build = p / "build"
    if not build.exists():
        shutil.copytree(SKILL / "templates", build)
    d = p / "DIRECTION.md"
    if not d.exists():
        t = (SKILL / "references" / "direction-report.md").read_text(encoding="utf-8")
        d.write_text(t.replace("{{TITLE}}", a.title or p.name).replace("{{DATE}}", date.today().isoformat()), encoding="utf-8")
    print(f"Project ready: {p}")
    for s in STAGES + ["build", "DIRECTION.md"]:
        print("  ", s)


if __name__ == "__main__":
    main()
