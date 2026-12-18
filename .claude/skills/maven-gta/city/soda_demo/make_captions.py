"""Word-chunk captions (Signal Run style) from Kokoro token timing, fitted to the trimmed lines -> out/sound/captions.ass."""
import json
from pathlib import Path
import soundfile as sf
HERE = Path(__file__).resolve().parent
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
V = TL["voice"]; vdir = HERE / "out" / "voice" / V["name"]
tok = json.loads((vdir / "tokens.json").read_text(encoding="utf-8"))
def ts(t):
    cs = int(round(t * 100)); return f"0:{cs // 6000:02}:{cs // 100 % 60:02}.{cs % 100:02}"
head = (HERE.parent / "caption_style.ass").read_text(encoding="utf-8")
ev = []
for line, start in V["starts"].items():
    words = [(w.strip(), a, b) for w, a, b in tok[line] if w.strip() not in ("", ".", ",", "?", "!")]
    # punctuation tokens attach to the previous word
    full = [w for w, _, _ in tok[line]]
    dur = sf.info(vdir / "trim" / f"{line}.wav").duration
    a0, a1 = words[0][1], words[-1][2]
    k = dur / (a1 - a0)
    place = lambda t: start + (t - a0) * k
    # chunks of up to 3 words, break after punctuation
    chunk, chunks = [], []
    for i, (w, a, b) in enumerate(tok[line]):
        w = w.strip()
        if not w: continue
        if w in ".,?!" and chunk:
            chunk[-1] = (chunk[-1][0] + w, chunk[-1][1], b); continue
        chunk.append((w, a, b))
        if len(chunk) == 3:
            chunks.append(chunk); chunk = []
    if chunk: chunks.append(chunk)
    if len(chunks) > 1 and len(chunks[-1]) == 1:
        last = chunks.pop(); chunks[-1] += last
    for c in chunks:
        ev.append((place(c[0][1]), place(c[-1][2]), " ".join(w for w, _, _ in c).replace(" .", ".").replace(" ,", ",")))
out = [head, "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for i, (a, b, t) in enumerate(ev):
    nxt = ev[i + 1][0] if i + 1 < len(ev) else b + 0.3
    out.append(f"Dialogue: 0,{ts(a)},{ts(min(max(b, a + 0.35), nxt))},Voice,,0,0,0,,{t}")
(HERE / "out" / "sound" / "captions.ass").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out[-len(ev):]))
