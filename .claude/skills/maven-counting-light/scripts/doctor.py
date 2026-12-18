"""Check that this PC can run Maven Counting Light. By Maven (@maven.iqq).

  py -3.12 doctor.py
"""
import os, shutil, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
REAL_SFX = Path(os.environ.get('MAVEN_REAL_SFX', Path.home() / '.claude' / 'skills' / 'real-sfx'))
LIB = Path(os.environ.get('MAVEN_SFX_LIB', 'D:/reels/assets-shared/sfx'))
ok = True


def check(name, good, fix=''):
    global ok
    print(f"  {'ok ' if good else 'NO '} {name}" + ('' if good else f'\n       -> {fix}'))
    ok &= bool(good)


print('Maven Counting Light: setup check')
check('ffmpeg + ffprobe on PATH', shutil.which('ffmpeg') and shutil.which('ffprobe'), 'install ffmpeg (winget install Gyan.FFmpeg) and reopen the shell')
check('node on PATH', shutil.which('node'), 'install Node.js 20+')
check('playwright in the skill folder', (KIT / 'node_modules' / 'playwright').exists(), f'cd "{KIT}"; npm ci; npx playwright install chromium')
try:
    import PIL  # noqa: F401
    check('Pillow in this Python', True)
except ImportError:
    check('Pillow in this Python', False, f'{sys.executable} -m pip install pillow')
for f in ('GARA.TTF', 'GARAIT.TTF'):          # Monotype Garamond is not in git: take it from an Office install
    src = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / f
    if not (KIT / 'fonts' / f).exists() and src.exists():
        shutil.copy(src, KIT / 'fonts' / f); print(f'  ..  copied {f} from {src}')
for f in ('GARA.TTF', 'GARAIT.TTF', 'AmiriQuran.ttf', 'Amiri.ttf'):
    check(f'font {f}', (KIT / 'fonts' / f).exists(), 'see fonts/FONTS.md (EB Garamond can stand in for GARA)')
missing = [s for s in ('magical_light_sweep', 'bell_of_promise', 'bed_sea_waves') if not (KIT / 'sounds' / f'{s}.wav').exists()]
check('kit sounds', not missing, 'download the Mixkit IDs in sounds/sounds.json into sounds/ under those names')
check(f'real-sfx skill ({REAL_SFX})', (REAL_SFX / 'scripts' / 'mix.py').exists(), 'install the real-sfx skill or set MAVEN_REAL_SFX')
py = os.environ.get('MAVEN_SFX_PY', 'py -3.12' if os.name == 'nt' else 'python3').split()
try:
    r = subprocess.run(py + ['scripts/mix.py', '--help'], capture_output=True, cwd=REAL_SFX)
    check(f'real-sfx runs with {" ".join(py)}', r.returncode == 0, f'run `{" ".join(py)} scripts/setup.py check` in {REAL_SFX}, or set MAVEN_SFX_PY')
except FileNotFoundError:
    check(f'real-sfx Python ({" ".join(py)})', False, 'set MAVEN_SFX_PY to the Python real-sfx uses')
print(f"  {'ok ' if LIB.exists() else '-- '} shared SFX library for LIB: cues ({LIB}) - optional, KIT: sounds need none")
print('ready' if ok else 'fix the NO lines, then run this again')
sys.exit(0 if ok else 1)
