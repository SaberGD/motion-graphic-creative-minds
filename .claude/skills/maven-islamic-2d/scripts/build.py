"""Maven Islamic 2D build pipeline, by Maven (@maven.iqq).

  py -3.12 build.py <project> voice tts|record FILE|estimate   narration -> voice/voice.wav + web/voice.js (voice.py)
  py -3.12 build.py <project> stills [t1,t2,...]   key stills -> out/check/sheet.jpg (default: two per shot)
  py -3.12 build.py <project> render [--workers N] picture -> out/picture.mp4 (+ out/timeline.json)
  py -3.12 build.py <project> sound [--critique]   narration + cues.json: real SFX ducked under the voice, -14 LUFS
  py -3.12 build.py <project> export               Premiere-style MP4 + SFX WAV + cover.jpg + loudness report
  py -3.12 build.py <project> all                  render -> sound -> export -> check sheet
  py -3.12 build.py <project> check                2-per-second contact sheet of the final film

Paths (override with env vars):
  MAVEN_REAL_SFX  real-sfx skill folder  (default ~/.claude/skills/real-sfx)
  MAVEN_SFX_LIB   shared SFX library for LIB: cues (default D:/reels/assets-shared/sfx)
  MAVEN_SFX_PY    Python that runs real-sfx (default: py -3.12 on Windows, else python3)
Needs ffmpeg/ffprobe and node on PATH, Pillow in this Python.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
SOUNDS = KIT / 'sounds'
REAL_SFX = Path(os.environ.get('MAVEN_REAL_SFX', Path.home() / '.claude' / 'skills' / 'real-sfx'))
LIB = Path(os.environ.get('MAVEN_SFX_LIB', 'D:/reels/assets-shared/sfx'))
SFX_PY = os.environ.get('MAVEN_SFX_PY', 'py -3.12' if os.name == 'nt' else 'python3').split()

args = sys.argv[1:]
if len(args) < 2: sys.exit(__doc__)
proj, step, rest = Path(args[0]).resolve(), args[1], args[2:]
OUT = proj / 'out'; CHECK = OUT / 'check'; SFX = OUT / 'sfx'
for d in (OUT, CHECK): d.mkdir(parents=True, exist_ok=True)
P = json.loads((proj / 'project.json').read_text(encoding='utf-8')) if (proj / 'project.json').exists() else {}
TITLE = P.get('title') or proj.name
SAFE = re.sub(r'[<>:"/\\|?*]', '-', TITLE)
SLUG = re.sub(r'[^a-z0-9]+', '_', proj.name.lower()).strip('_') or 'film'


def run(cmd, **kw):
    print('>', ' '.join(str(c) for c in cmd)[:220])
    r = subprocess.run([str(c) for c in cmd], **kw)
    if r.returncode: sys.exit(f'failed: {cmd[0]} ({r.returncode})')
    return r


def opt(name, default=None):
    return rest[rest.index(name) + 1] if name in rest else default


def render_args():
    a = ['node', KIT / 'scripts' / 'render.mjs', proj]
    if opt('--workers'): a += ['--workers', opt('--workers')]
    return a


def timeline():
    f = OUT / 'timeline.json'
    if not f.exists(): run(['node', KIT / 'scripts' / 'render.mjs', proj, '--timeline'])
    return json.loads(f.read_text(encoding='utf-8'))


def sheet(pngs, out, cols=3, label=True):
    from PIL import Image, ImageDraw
    ims = [Image.open(p).convert('RGB') for p in pngs]
    w, h = 360, 640
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * (h + (22 if label else 0))), (8, 12, 20))
    d = ImageDraw.Draw(S)
    for i, (im, p) in enumerate(zip(ims, pngs)):
        x, y = (i % cols) * w, (i // cols) * (h + (22 if label else 0))
        S.paste(im.resize((w, h)), (x, y))
        if label: d.text((x + 6, y + h + 4), Path(p).stem.replace('still-', 't='), fill=(220, 210, 180))
    S.save(out, quality=88)
    print('sheet ->', out)


def beat_times(T):
    sh = sorted(v for k, v in T.items() if re.fullmatch(r'S\d+', k))
    ends = sh[1:] + [T.get('card', T['dur'])]
    ts = []
    for a, b in zip(sh, ends): ts += [a + 0.25 * (b - a), a + 0.75 * (b - a)]
    ts += [T[k] + 0.9 for k in T if re.fullmatch(r'Q\d+', k)]
    if 'card' in T: ts.append(T['card'] + 1.8)
    return sorted({round(min(t, T['dur'] - 0.05), 2) for t in ts})


def at(v, T):
    if isinstance(v, (int, float)): return float(v)
    m = re.match(r'^\s*([A-Za-z_][\w]*)?\s*([+\-]\s*[\d.]+)?\s*$', str(v))
    if not m or not (m.group(1) or m.group(2)):
        try: return float(v)
        except ValueError: sys.exit(f'cue time {v!r}: use a number or a timeline mark like "equal+0.02"')
    base = 0.0
    if m.group(1):
        if m.group(1) not in T: sys.exit(f'cue time {v!r}: no mark {m.group(1)!r} in out/timeline.json ({", ".join(T)})')
        base = float(T[m.group(1)])
    return round(base + float((m.group(2) or '0').replace(' ', '')), 3)


def path(f):
    if f.startswith('KIT:'): p = SOUNDS / f[4:]
    elif f.startswith('LIB:'): p = LIB / f[4:]
    else: p = Path(f) if os.path.isabs(f) else proj / f
    if not p.exists(): sys.exit(f'sound not found: {f} -> {p}')
    return str(p).replace('\\', '/')


def sound():
    pic = OUT / 'picture.mp4'
    if not pic.exists(): sys.exit('render the picture first (build.py <project> render)')
    if not (REAL_SFX / 'scripts' / 'mix.py').exists(): sys.exit(f'real-sfx not found at {REAL_SFX}; set MAVEN_REAL_SFX')
    T = timeline(); C = json.loads((proj / 'cues.json').read_text(encoding='utf-8'))
    dur = float(T['dur'])
    cues = []
    for c in C.get('cues', []):
        c = dict(c); t = at(c.pop('at', c.get('t', 0)), T); c['t'] = t
        c['file'] = path(c['file']); cues.append(c)
    b = C.get('bed')
    if b:
        cues.append({'t': 0.0, 'label': 'bed', 'file': path(b['file']), 'role': 'ambience', 'anchor': 'start',
                     'max_dur': dur + 0.2, 'fade_in': b.get('fade_in', 0.8), 'fade_out': b.get('fade_out', 1.2), 'fade_curve': 'qsin',
                     'gain_db': 0.0, 'bed': True, 'same_source': True, 'level_dbfs': b.get('level_dbfs', -54), 'highpass': b.get('highpass', 30)})
    cues.sort(key=lambda c: c['t'])
    SFX.mkdir(exist_ok=True)
    sheetf = SFX / 'cues.resolved.json'
    voice = proj / 'voice' / 'voice.wav'
    sh = {'video': str(pic).replace('\\', '/'), 'keep_audio': 'no', 'cues': cues}
    if voice.exists(): sh.update(keep_audio='yes', base_audio=[{'file': str(voice).replace('\\', '/'), 'keep_level': True}])
    else: print('WARN no voice/voice.wav: mixing the SFX alone (run voice.py <project> tts or record)')
    sheetf.write_text(json.dumps(sh, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f'{len(cues)} cues -> {sheetf}')
    out = SFX / f'{SLUG}_sfx.mp4'
    run(SFX_PY + [REAL_SFX / 'scripts' / 'mix.py', sheetf, '--out', out, '--target-lufs', P.get('lufs', -14), '--ceiling-db', P.get('ceiling_db', -1.8)]
        + (['--voice-safe'] if voice.exists() else []), cwd=REAL_SFX)
    if '--critique' in rest:
        run(SFX_PY + [REAL_SFX / 'scripts' / 'critique.py', SFX / f'{SLUG}_sfx_resolved_cues.json', SFX / f'{SLUG}_sfx_sfx_track.wav'], cwd=REAL_SFX)


def loudness(f):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', o); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)
    return (float(I[-1]) if I else None), (float(tp[-1]) if tp else None)


def export():
    mixed = SFX / f'{SLUG}_sfx.mp4'
    if not mixed.exists(): sys.exit('run the sound step first')
    final = proj / f'{SAFE}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', mixed, '-c', 'copy', '-movflags', '+faststart', final])  # Saber Group copy: plain export, no fake Premiere metadata
    shutil.copy(SFX / f'{SLUG}_sfx_sfx_track.wav', proj / f'{SAFE} - sfx track.wav')
    ct = P.get('cover_t', float(timeline().get('Q1', 1.0)) + 1.0)
    run(['ffmpeg', '-v', 'error', '-y', '-ss', ct, '-i', final, '-frames:v', '1', '-q:v', '2', proj / 'cover.jpg'])
    I, tp = loudness(final)
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(final)], capture_output=True, text=True).stdout)
    v = next(s for s in pr['streams'] if s['codec_type'] == 'video')
    rep = {'file': str(final), 'size': f"{v['width']}x{v['height']}", 'fps': v['r_frame_rate'], 'duration': round(float(pr['format']['duration']), 2),
           'lufs': I, 'true_peak_dbtp': tp, 'target': f"{P.get('lufs', -14)} LUFS / {P.get('ceiling_db', -1.8)} dBTP", 'cover': str(proj / 'cover.jpg')}
    (OUT / 'report.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    if I is not None and abs(I - P.get('lufs', -14)) > 0.7: print('WARN loudness is off target')
    if tp is not None and tp > -1.0: print('WARN true peak above -1 dBTP')


def check():
    final = proj / f'{SAFE}.mp4'
    src = final if final.exists() else OUT / 'picture.mp4'
    d = CHECK / 'final'; shutil.rmtree(d, ignore_errors=True); d.mkdir()
    dur = float(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_format', '-of', 'json', str(src)], capture_output=True, text=True).stdout)['format']['duration'])
    pngs = []
    t = 0.5
    while t < dur:
        p = d / f'still-{t:05.2f}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t}', '-i', str(src), '-frames:v', '1', str(p)]); pngs.append(p); t += 1.0
    sheet(pngs, CHECK / 'final.jpg', cols=5)


def need_voice():
    if not (proj / 'web' / 'voice.js').exists():
        print('no web/voice.js yet: estimating line times from the text (run voice.py tts or record for the real ones)')
        run([sys.executable, KIT / 'scripts' / 'voice.py', proj, 'estimate'])


if step == 'voice': run([sys.executable, KIT / 'scripts' / 'voice.py', proj] + rest)
elif step == 'stills':
    need_voice()
    ts = rest[0] if rest and not rest[0].startswith('--') else ','.join(str(t) for t in beat_times(timeline()))
    for f in CHECK.glob('still-*.png'): f.unlink()
    run(['node', KIT / 'scripts' / 'render.mjs', proj, '--stills', ts])
    sheet(sorted(CHECK.glob('still-*.png'), key=lambda p: float(p.stem[6:])), CHECK / 'sheet.jpg')
elif step == 'render': need_voice(); run(render_args())
elif step == 'sound': sound()
elif step == 'export': export()
elif step == 'check': check()
elif step == 'all':
    need_voice(); run(render_args()); sound(); export(); check()
    print(f'\ndone: {proj / (SAFE + ".mp4")}\nlook at out/check/final.jpg, then listen on headphones and a phone speaker')
else: sys.exit(__doc__)
