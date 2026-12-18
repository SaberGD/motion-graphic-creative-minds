"""Start a Maven Map v2 project.

  python new.py <folder> [--from rome-en|blank]

Copies the engine (map.js, v2.js, toon.js, cast.js, index.html, fonts, kit) into <folder>/web, plus story.js, script.txt,
config.json (and the example's word timings, so it renders before you voice it).
"""
import json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
if not args: sys.exit(__doc__)
proj = Path(args[0]).resolve(); src = args[args.index('--from') + 1] if '--from' in args else 'blank'
if (proj / 'web' / 'map.js').exists(): sys.exit(f'{proj} already has a project; pick a new folder')
proj.mkdir(parents=True, exist_ok=True)
shutil.copytree(HERE / 'engine', proj / 'web', dirs_exist_ok=True)
s = HERE / ('templates' if src == 'blank' else f'examples/{src}')
shutil.copy(s / 'story.js', proj / 'web' / 'story.js')
if (s / 'timing.json').exists(): shutil.copy(s / 'timing.json', proj / 'web' / 'timing.json')
for f in ('script.txt', 'script_tts.txt', 'SOURCES.md'):
    if (s / f).exists(): shutil.copy(s / f, proj / f)
cfg = json.loads((s / 'config.json').read_text(encoding='utf-8')); cfg['name'] = proj.name
for d in (proj, proj / 'web'): (d / 'config.json').write_text(json.dumps(cfg, indent=1, ensure_ascii=False), encoding='utf-8')
S = HERE / 'scripts'
print(f'''new Maven Map v2 project: {proj}
  1. script (+ script_tts.txt)  {proj / "script.txt"}
  2. voice + word timings       python "{S / "voice.py"}" "{proj}"
  3. story                      {proj / "web" / "story.js"}   (API: references/story-api-v2.md)
  4. imagery                    python "{S / "build.py"}" "{proj}" prep
  5. check                      python "{S / "build.py"}" "{proj}" stills 0.5,2,4
  6. render                     python "{S / "build.py"}" "{proj}" frames 60
  7. sound cues                 python "{S / "cues.py"}" "{proj}"
  8. mix + master               python "{S / "build.py"}" "{proj}" final
  9. Premiere-style export      python "{S / "build.py"}" "{proj}" premiere''')
