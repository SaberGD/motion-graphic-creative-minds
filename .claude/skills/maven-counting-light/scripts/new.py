"""Start a Maven Counting Light project, by Maven (@maven.iqq).

  py -3.12 new.py <folder> [--from basmala-114|blank] [--title "114 = 114"]

Copies the engine (index.html, light.js, fonts) into <folder>/web, plus story.js, cues.json and project.json.
--from basmala-114 (default) copies the approved demo to edit; blank gives the commented template.
"""
import json, shutil, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
a = sys.argv[1:]
if not a or a[0].startswith('-'): sys.exit(__doc__)
proj = Path(a[0]).resolve()
src = a[a.index('--from') + 1] if '--from' in a else 'basmala-114'
title = a[a.index('--title') + 1] if '--title' in a else None
if (proj / 'web').exists(): sys.exit(f'{proj} already has a web/ folder; pick a new folder')
proj.mkdir(parents=True, exist_ok=True)
web = proj / 'web'; web.mkdir()
for f in ('index.html', 'light.js'): shutil.copy(KIT / 'engine' / f, web / f)
shutil.copytree(KIT / 'fonts', web / 'fonts', ignore=shutil.ignore_patterns('*.md'))
base = KIT / 'templates' if src == 'blank' else KIT / 'examples' / src
if not base.exists(): sys.exit(f'no example {src!r}; have: blank, ' + ', '.join(p.name for p in (KIT / 'examples').iterdir()))
shutil.copy(base / 'story.js', web / 'story.js')
shutil.copy(base / 'cues.json', proj / 'cues.json')
P = json.loads((base / 'project.json').read_text(encoding='utf-8'))
P['title'] = title or (P.get('title') if src != 'blank' else proj.name)
(proj / 'project.json').write_text(json.dumps(P, indent=1, ensure_ascii=False), encoding='utf-8')
S = KIT / 'scripts'
print(f'''new Maven Counting Light project: {proj}
  1. write the beats + facts    {web / "story.js"}
  2. look at the beats          py -3.12 "{S / "build.py"}" "{proj}" stills
     live preview               open {web / "index.html"}?play   (or ?t=12.5 for one moment)
  3. sound cues                 {proj / "cues.json"}
  4. render + sound + export    py -3.12 "{S / "build.py"}" "{proj}" all''')
