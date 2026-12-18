"""Place the trimmed Kokoro lines at timeline.json starts -> out/sound/voice.wav (48 kHz stereo, 10 s)."""
import json
from math import gcd
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
HERE = Path(__file__).resolve().parent
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
V = TL["voice"]; RATE = 48000
n = int(RATE * TL["frames"] / TL["fps"])
out = np.zeros((n, 2))
src = HERE / "out" / "voice" / V["name"] / "trim"
prev_end = 0
for line, t in V["starts"].items():
    x, r = sf.read(src / f"{line}.wav", always_2d=True)
    if r != RATE:
        g = gcd(r, RATE); x = signal.resample_poly(x, RATE // g, r // g, axis=0)
    x = x.mean(1)
    a = int(t * RATE); b = min(n, a + len(x))
    out[a:b] += x[: b - a, None]
    print(f"{line:6s} {t:5.2f}-{t + len(x) / RATE:5.2f}s" + ("  OVERLAP" if t < prev_end else ""))
    prev_end = t + len(x) / RATE
sf.write(HERE / "out" / "sound" / "voice.wav", out, RATE, subtype="PCM_24")
