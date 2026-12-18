"""Word-chunk captions from the whisper word timings of the ElevenLabs take -> out/sound/captions.ass."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
words = [(s["text"].strip(), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000)
         for s in json.loads((HERE / "vo" / "words.json").read_text(encoding="utf-8"))["transcription"] if s["text"].strip()]
head = (HERE.parent / "caption_style.ass").read_text(encoding="utf-8")
def ts(t):
    cs = int(round(t * 100)); return f"0:{cs // 6000:02}:{cs // 100 % 60:02}.{cs % 100:02}"
chunks, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or w[0][-1] in ".,?!":
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
merged = []
for ch in chunks:   # a lone short word joins the chunk before it when that one is short too
    if merged and len(ch) == 1 and len(merged[-1]) == 1 and merged[-1][-1][0][-1] not in ".?!":
        merged[-1] += ch
    else:
        merged.append(ch)
lines = []
for i, ch in enumerate(merged):
    a = ch[0][1]
    nxt = merged[i + 1][0][1] if i + 1 < len(merged) else ch[-1][2] + 0.6
    b = min(max(ch[-1][2] + 0.15, a + 0.4), nxt)
    lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Voice,,0,0,0,," + " ".join(w for w, _, _ in ch))
(HERE / "out" / "sound" / "captions.ass").write_text(head + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
