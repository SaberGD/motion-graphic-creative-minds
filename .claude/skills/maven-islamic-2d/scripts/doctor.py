"""Check that this PC can run Maven Islamic 2D. By Maven (@maven.iqq).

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


print('Maven Islamic 2D: setup check')
check('ffmpeg + ffprobe on PATH', shutil.which('ffmpeg') and shutil.which('ffprobe'), 'install ffmpeg (winget install Gyan.FFmpeg) and reopen the shell')
check('node on PATH', shutil.which('node'), 'install Node.js 20+')
check('playwright in the skill folder', (KIT / 'node_modules' / 'playwright').exists(), f'cd "{KIT}"; npm ci; npx playwright install chromium')
try:
    import PIL  # noqa: F401
    check('Pillow in this Python', True)
except ImportError:
    check('Pillow in this Python', False, f'{sys.executable} -m pip install pillow')
for f in ('Cairo-Bold.ttf', 'Cairo-Black.ttf', 'Amiri-Bold.ttf', 'Amiri.ttf'):
    check(f'font {f}', (KIT / 'fonts' / f).exists(), 'see fonts/FONTS.md (all OFL, re-download from Google Fonts)')
missing = [s for s in ('bed_desert_wind', 'dog_panting', 'water_drop_cave') if not (KIT / 'sounds' / f'{s}.wav').exists()]
check('kit sounds', not missing, 'download the Mixkit IDs in sounds/sounds.json into sounds/ under those names')
check(f'real-sfx skill ({REAL_SFX})', (REAL_SFX / 'scripts' / 'mix.py').exists(), 'install the real-sfx skill or set MAVEN_REAL_SFX')
py = os.environ.get('MAVEN_SFX_PY', 'py -3.12' if os.name == 'nt' else 'python3').split()
try:
    r = subprocess.run(py + ['scripts/mix.py', '--help'], capture_output=True, cwd=REAL_SFX)
    check(f'real-sfx runs with {" ".join(py)}', r.returncode == 0, f'run `{" ".join(py)} scripts/setup.py check` in {REAL_SFX}, or set MAVEN_SFX_PY')
except FileNotFoundError:
    check(f'real-sfx Python ({" ".join(py)})', False, 'set MAVEN_SFX_PY to the Python real-sfx uses')
try:
    import edge_tts  # noqa: F401
    print('  ok  edge-tts (draft voices: voice.py tts)')
except ImportError:
    print(f'  --  edge-tts missing - optional, only for draft voices: {sys.executable} -m pip install edge-tts')
W = Path(os.environ.get('WHISPER_CLI', 'D:/reels/tools/whisper-cpp/Release/whisper-cli.exe'))
print(f"  {'ok ' if W.exists() else '-- '} whisper-cli for your own recordings ({W}) - optional, set WHISPER_CLI / WHISPER_MODEL")
print(f"  {'ok ' if LIB.exists() else '-- '} shared SFX library for LIB: cues ({LIB}) - optional, KIT: sounds need none")
print('ready' if ok else 'fix the NO lines, then run this again')
sys.exit(0 if ok else 1)
