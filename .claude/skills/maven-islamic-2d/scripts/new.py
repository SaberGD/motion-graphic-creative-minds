"""Start a Maven Islamic 2D project, by Maven (@maven.iqq).

  py -3.12 new.py <folder> [--from thirsty-dog|blank] [--title "رجل سقى كلبا"]

Copies the engine (index.html, islamic2d.js, fonts) into <folder>/web, plus story.js, script.json, cues.json and
project.json, then writes estimated line times (web/voice.js) so the stills work before any voice exists.
--from thirsty-dog (default) copies the approved demo to edit; blank gives the commented template.
"""
import json, shutil, subprocess, sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
KIT = Path(__file__).resolve().parent.parent
a = sys.argv[1:]
if not a or a[0].startswith('-'): sys.exit(__doc__)
proj = Path(a[0]).resolve()
src = a[a.index('--from') + 1] if '--from' in a else 'thirsty-dog'
title = a[a.index('--title') + 1] if '--title' in a else None
if (proj / 'web').exists(): sys.exit(f'{proj} already has a web/ folder; pick a new folder')
base = KIT / 'templates' if src == 'blank' else KIT / 'examples' / src
if not base.exists(): sys.exit(f'no example {src!r}; have: blank, ' + ', '.join(p.name for p in (KIT / 'examples').iterdir()))
proj.mkdir(parents=True, exist_ok=True)
web = proj / 'web'; web.mkdir()
for f in ('index.html', 'islamic2d.js'): shutil.copy(KIT / 'engine' / f, web / f)
shutil.copytree(KIT / 'fonts', web / 'fonts', ignore=shutil.ignore_patterns('*.md', '*.txt'))
shutil.copy(base / 'story.js', web / 'story.js')
for f in ('script.json', 'cues.json'): shutil.copy(base / f, proj / f)
P = json.loads((base / 'project.json').read_text(encoding='utf-8'))
P['title'] = title or (P.get('title') if src != 'blank' else proj.name)
(proj / 'project.json').write_text(json.dumps(P, indent=1, ensure_ascii=False), encoding='utf-8')
S = KIT / 'scripts'
subprocess.run([sys.executable, S / 'voice.py', proj, 'estimate'], stdout=subprocess.DEVNULL)
print(f'''new Maven Islamic 2D project: {proj}
  1. the narration, line by line      {proj / "script.json"}
  2. the shots, quotes and title card {web / "story.js"}
  3. look at it                       py -3.12 "{S / "build.py"}" "{proj}" stills
     live preview                     open {web / "index.html"}?play   (or ?t=12.5 for one moment)
  4. the voice                        py -3.12 "{S / "build.py"}" "{proj}" voice record my-voice.wav
                                      (or: voice tts   for a draft voice to time against)
  5. sound cues                       {proj / "cues.json"}
  6. render + sound + export          py -3.12 "{S / "build.py"}" "{proj}" all''')
