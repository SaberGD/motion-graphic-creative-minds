"""Voice + word timings for a Maven Map v2 project (English, Kokoro, offline).

  python voice.py <project>

Reads script.txt (what the captions show) and script_tts.txt if present (what Kokoro reads: numbers spelled out, names
spelled the way they should sound; same lines, same order). config.json: voice (am_adam), speed (1.1), gap (0.2).
Writes vo/raw.wav, vo/voice.wav (cleaned, -16 LUFS, 48 kHz) and web/timing.json (script words with whisper times).
For a recorded or ElevenLabs voice: put it at vo/raw.wav and run with --file.
"""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
proj = Path(sys.argv[1]).resolve(); cfg = json.loads((proj / 'config.json').read_text(encoding='utf-8'))
tts = proj / 'script_tts.txt'
if not tts.exists(): tts.write_text((proj / 'script.txt').read_text(encoding='utf-8'), encoding='utf-8')
(proj / 'vo').mkdir(exist_ok=True)
if '--file' not in sys.argv:
    subprocess.run([sys.executable, '-X', 'utf8', str(HERE / 'say.py'), str(tts), str(proj / 'vo'), cfg.get('voice', 'am_adam'), str(cfg.get('speed', 1.1)), str(cfg.get('gap', .2))], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(proj / 'vo' / 'raw.wav'), '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80,loudnorm=I=-16:TP=-1.5', '-ar', '48000', str(proj / 'vo' / 'voice.wav')], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(HERE / 'align.py'), str(proj)], check=True, stdout=subprocess.DEVNULL)
t = json.loads((proj / 'web' / 'timing.json').read_text(encoding='utf-8'))
print(f"voice {t['dur']} s, {len(t['words'])} words -> web/timing.json (check names in it before keying the story)")
