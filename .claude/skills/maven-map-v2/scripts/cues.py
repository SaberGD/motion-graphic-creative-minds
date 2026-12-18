"""Sound cues for a Maven Map v2 project: every picture event that asks for a sound (pins, pops, stamps, slam years, scene
whooshes, and story cue() calls) gets a real recorded sample, picked in turn from a pool so nothing repeats back to back.

  python cues.py <project>          -> <project>/cues.json   (then build.py <project> final mixes it)

Needs <project>/shots.json (written by render.mjs frames/stills). Pools come from config.json "sfx" (kind -> list of files
or folders) or the optional defaults below when MAVEN_SFX_LIB points to a sound library. Music: config.json "music" (mix.py format);
none by default. Do not use Sneaky Pete in long videos (copyright claims).
"""
import json, sys, itertools, os
from pathlib import Path
proj = Path(sys.argv[1]).resolve()
cfg = json.loads((proj / 'config.json').read_text(encoding='utf-8')) if (proj / 'config.json').exists() else {}
LIB = Path(os.environ.get('MAVEN_SFX_LIB', proj / 'sfx'))
DEFAULT = {
    'whoosh': [LIB / 'اصوات الـ وشش Whoosh' / f'{n}.mp3' for n in (9, 56, 21, 29, 6, 14, 3)],
    'pop': [LIB / 'اصوات البوب pop' / f'{n}.mp3' for n in (4, 5, 1, 2, 3)],
    'hit': [LIB / 'Hits اصوات انتقالات الضرب' / f'{n}.mp3' for n in (8, 2, 4, 11)],
    'punch': [LIB / 'اصوات ضرب' / f'{n}.mp3' for n in (4, 35, 21, 30, 46)],
    'swish': [LIB / 'اصوات الـ وشش Whoosh' / f'{n}.mp3' for n in (3, 6, 56)],
    'boing': [LIB / 'اصوات مضحكة تستخدم للميمز ومقاطع الانستا' / f'{n}.mp3' for n in (37, 34)],
}
def files(v):
    out = []
    for x in v:
        x = proj / x; out += sorted(p for p in x.rglob('*') if p.suffix.lower() in ('.wav', '.mp3', '.ogg', '.flac', '.m4a')) if x.is_dir() else [x]
    return [f for f in out if f.exists()]
POOLS = {k: files(cfg.get('sfx', {}).get(k, v)) for k, v in {**DEFAULT, **cfg.get('sfx', {})}.items()}
for k, v in POOLS.items():
    if not v: print(f'warning: no sound files for "{k}" (set config.json "sfx")')
CYC = {k: itertools.cycle(v) for k, v in POOLS.items() if v}
# kind -> (pool, gain dB, offset s, max length s, extra)
RULE = {'pop': ('pop', -16, .05, .5, {}), 'pin': ('pop', -18, .05, .5, {}), 'stamp': ('hit', -15, .12, .7, {'fade': .3}), 'slam': ('hit', -15, .3, .7, {'fade': .3}),
        'hit': ('hit', -15, 0, .7, {'fade': .3}), 'whoosh': ('whoosh', -15, 0, .7, {'align': 'peak'}), 'punch': ('punch', -16, 0, .6, {}),
        'swish': ('swish', -21, .05, .3, {}), 'boing': ('boing', -19, 0, .8, {})}
ev = json.loads((proj / 'shots.json').read_text())['events']
cues, last = [], -9
for e in sorted(ev, key=lambda e: e['t']):
    s, t = e.get('sfx'), e['t']
    if not s: continue
    pool, gain, off, mx, extra = RULE.get(s, (s, -16, 0, .6, {}))
    if pool not in CYC: continue
    if pool == 'pop':
        if t - last < .3: continue
        last = t
    cues.append({'t': round(t + off, 3), 'file': str(next(CYC[pool])), 'gain': e.get('gain') or gain, 'max': mx, 'note': f"{s} {e['kind']}", **extra})
json.dump({'duck_db': -10, 'sfx_gain_db': 0, 'music': cfg.get('music'), 'cues': cues}, open(proj / 'cues.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(cues), 'cues ->', proj / 'cues.json')
