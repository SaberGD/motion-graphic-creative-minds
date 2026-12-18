"""Kokoro voice-over: one script line per take, joined with short gaps.
usage: python say.py script.txt out_dir [voice] [speed] [gap_s]
"""
import os, sys, json, pathlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

K = pathlib.Path(os.environ.get("MAVEN_KOKORO_DIR", pathlib.Path(__file__).resolve().parent.parent / "models"))
script, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
voice = sys.argv[3] if len(sys.argv) > 3 else "am_adam"
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.1
gap = float(sys.argv[5]) if len(sys.argv) > 5 else 0.22
out.mkdir(parents=True, exist_ok=True)

k = Kokoro(str(K / "kokoro-v1.0.onnx"), str(K / "voices-v1.0.bin"))
lines = [l.strip() for l in script.read_text(encoding="utf8").splitlines() if l.strip()]
parts, sr, t, log = [], 24000, 0.0, []
for i, line in enumerate(lines):
    a, sr = k.create(line, voice=voice, speed=speed, lang="en-us")
    a = np.asarray(a, dtype=np.float32)
    # trim leading/trailing silence
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.06 * sr)]
    sf.write(out / f"line_{i:02d}.wav", a, sr)
    log.append({"i": i, "text": line, "start": round(t, 3), "dur": round(len(a) / sr, 3)})
    parts.append(a)
    t += len(a) / sr
    if i < len(lines) - 1:
        parts.append(np.zeros(int(gap * sr), np.float32)); t += gap
full = np.concatenate(parts)
sf.write(out / "raw.wav", full, sr)
(out / "lines.json").write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf8")
words = sum(len(l.split()) for l in lines)
print(f"{voice} x{speed}: {len(full)/sr:.1f}s, {words} words, {words/(len(full)/sr):.2f} w/s")
