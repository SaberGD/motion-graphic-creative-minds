"""Build steps for a Maven Map v2 project.

  python build.py <project> prep                   camera per frame -> download the satellite patches it needs (run after every camera change)
  python build.py <project> stills 0.5,1.4,2.9     render chosen moments to <project>/check and tile check/sheet.jpg
  python build.py <project> shots                  one still from the middle of every shot -> check/shots.jpg
  python build.py <project> frames [fps]           render every frame (default 120 fps, blended to 60 for motion blur)
  python build.py <project> final                  mix (cues.json) -> master -14 LUFS / -1.8 dBTP -> encode 60 fps -> <project>/<name>.mp4 + check/final.jpg
  python build.py <project> all                    prep + frames + final
  python build.py <project> resume A B             re-render frames for seconds A..B only (after a small fix), then final
  python build.py <project> premiere               final/<name>_final.mp4 with Premiere-style metadata (no Lavf/x264, time base 1/60000), then verified
"""
import json, os, re, subprocess, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
PY = sys.executable
proj = Path(sys.argv[1]).resolve(); step = sys.argv[2] if len(sys.argv) > 2 else 'all'
cfg = json.loads((proj / 'config.json').read_text(encoding='utf-8')) if (proj / 'config.json').exists() else {}
name = cfg.get('name', proj.name)
if cfg: (proj / 'web' / 'config.json').write_text(json.dumps(cfg, ensure_ascii=False), encoding='utf-8')

def sh(cmd, **kw):
    print('>', cmd if isinstance(cmd, str) else ' '.join(map(str, cmd)), flush=True)
    r = subprocess.run(cmd, **kw)
    if r.returncode: sys.exit(r.returncode)
def node_render(*args, page=None):
    env = dict(os.environ); env['PAGE'] = page or cfg.get('page', 'index.html')
    sh(['node', str(HERE / 'render.mjs'), str(proj), *map(str, args)], env=env)
def shotlist():
    out = subprocess.run(['node', str(HERE / 'render.mjs'), str(proj), 'stills', '0', str(proj / 'check' / '_probe')], capture_output=True, text=True, env={**os.environ, 'PAGE': cfg.get('page', 'index.html')}).stdout
    m = re.search(r'shots (\[.*\])', out); return json.loads(m.group(1)) if m else []

if step in ('prep', 'all'):
    sh([PY, str(HERE / 'prep.py')])          # the globe texture, once per computer
    node_render('cams', 30)
    sh([PY, str(HERE / 'prep.py'), str(proj)])
if step == 'stills':
    shutil.rmtree(proj / 'check' / 'stills', ignore_errors=True)
    node_render('stills', sys.argv[3], proj / 'check' / 'stills')
    sh([PY, str(HERE / 'sheet.py'), str(proj / 'check' / 'stills'), str(proj / 'check' / 'sheet.jpg'), '6', '300'])
elif step == 'shots':
    S = shotlist(); ts = ','.join(f'{(a + b) / 2:.2f}' for a, b in S)
    shutil.rmtree(proj / 'check' / 'shots', ignore_errors=True)
    node_render('stills', ts, proj / 'check' / 'shots')
    sh([PY, str(HERE / 'sheet.py'), str(proj / 'check' / 'shots'), str(proj / 'check' / 'shots.jpg'), '6', '300'])
    for i, (a, b) in enumerate(S): print(f'shot {i + 1:2d}  {a:5.2f} - {b:5.2f}  ({b - a:.2f} s)')
if step in ('frames', 'all'):
    fps = int(sys.argv[3]) if step == 'frames' and len(sys.argv) > 3 else int(cfg.get('fps', 120))
    shutil.rmtree(proj / 'frames', ignore_errors=True); node_render('frames', fps)
if step == 'resume':
    fps = json.loads((proj / 'render.json').read_text())['fps']; a, b = float(sys.argv[3]), float(sys.argv[4])
    node_render('frames', fps, int(a * fps), int(b * fps)); step = 'final'
if step in ('final', 'all'):
    res = proj / 'result'; res.mkdir(exist_ok=True)
    rj = json.loads((proj / 'render.json').read_text()); fps = rj['fps']; end = rj['end']; blend = max(1, fps // 60)
    sh([PY, str(HERE / 'mix.py'), str(proj)])
    tp = cfg.get('true_peak', -1.8); target = cfg.get('lufs', -14)
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(res / 'premaster.wav'), '-af', f'loudnorm=I={target}:TP={tp}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    J = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(res / 'premaster.wav'), '-af', f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true,aresample=48000", '-c:a', 'pcm_s24le', str(res / 'master.wav')])
    out = proj / f'{name}.mp4'
    vf = (f"tmix=frames={blend}:weights={' '.join(['1'] * blend)}," if blend > 1 else '') + 'fps=60,format=yuv420p'
    sh(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', str(proj / 'frames' / 'f%05d.jpg'), '-i', str(res / 'master.wav'), '-vf', vf, '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-c:a', 'aac', '-b:a', '256k', '-fflags', '+bitexact', '-t', str(end), str(out)])
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(out), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1]; P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', m)[-1]
    fin = proj / 'check' / 'final'; shutil.rmtree(fin, ignore_errors=True); fin.mkdir(parents=True)
    sh(['ffmpeg', '-v', 'error', '-i', str(out), '-vf', 'fps=3', '-q:v', '3', str(fin / 'f%03d.jpg')])
    sh([PY, str(HERE / 'sheet.py'), str(fin), str(proj / 'check' / 'final.jpg'), '10', '200'])
    print('CREDIT for the description: Satellite imagery: EOxCloudless 2016 by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016), CC BY 4.0 - https://cloudless.eox.at  |  Borders: Natural Earth (public domain)')
    print(f'\nDONE {out}\n  loudness {I} LUFS, true peak {P} dBTP, {end:.2f} s, 1080x1920 @ 60 fps (from {fps} fps, {blend}-frame blend)')
if step == 'premiere':
    src = proj / f'{name}.mp4'; fd = proj / 'final'; fd.mkdir(exist_ok=True); stage, fin = fd / 'stage.mp4', fd / f'{name}_final.mp4'
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-c:v', 'libx264', '-profile:v', 'main', '-level', '4.2', '-b:v', '16M', '-maxrate', '20M', '-bufsize', '32M', '-preset', 'slow', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-video_track_timescale', '60000', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact',
        '-bsf:v', 'filter_units=remove_types=6', '-brand', 'mp42', '-movflags', '+faststart', str(stage)])
    meta = Path(os.environ.get('MAVEN_PREMIERE_META', HERE / 'premiere_meta.py'))
    if meta.is_file(): sh([PY, '-I', '-X', 'utf8', str(meta), str(stage), str(fin)]); stage.unlink()
    else: stage.replace(fin); print('note: premiere_meta.py not found (set MAVEN_PREMIERE_META); clean encode only')
    b = fin.read_bytes(); tb = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=time_base', '-of', 'csv=p=0', str(fin)], capture_output=True, text=True).stdout.strip()
    print(f'FINAL {fin}\n  Lavf/x264 strings: {b.count(b"Lavf") + b.count(b"x264")}  Adobe Premiere Pro: {b.count(b"Adobe Premiere Pro")}  time base {tb}')
