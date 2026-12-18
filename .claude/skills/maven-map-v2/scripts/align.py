"""Word timing for a Kokoro voice-over: whisper words -> TTS script words -> display script words (numbers etc.).
usage: python align.py <project>   (needs script.txt, script_tts.txt, vo/voice.wav) -> web/timing.json"""
import sys, json, re, difflib
from pathlib import Path
from faster_whisper import WhisperModel
proj = Path(sys.argv[1])
nz = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
disp = [l.split() for l in (proj / 'script.txt').read_text(encoding='utf8').splitlines() if l.strip()]
tts = [l.split() for l in (proj / 'script_tts.txt').read_text(encoding='utf8').splitlines() if l.strip()]
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
import subprocess, numpy as np
subprocess.run(['ffmpeg','-v','error','-y','-i',str(proj/'vo'/'voice.wav'),'-ac','1','-ar','16000',str(proj/'vo'/'a16.wav')],check=True)
import soundfile as _sf
aud=_sf.read(str(proj/'vo'/'a16.wav'),dtype='float32')[0]
segs, _ = m.transcribe(aud, language='en', word_timestamps=True, initial_prompt=' '.join(sum(tts, [])))
hw = [(nz(w.word), w.start, w.end) for s in segs for w in s.words if w.end - w.start > .01 and nz(w.word)]
# split hyphenated tts words so they match whisper tokens
flat = [(li, wi, p) for li, l in enumerate(tts) for wi, w in enumerate(l) for p in re.split(r'[-]', w) if nz(p)]
sm = difflib.SequenceMatcher(a=[nz(f[2]) for f in flat], b=[h[0] for h in hw], autojunk=False)
tm = [None] * len(flat)
for a, b, n in sm.get_matching_blocks():
    for k in range(n): tm[a + k] = hw[b + k][1:]
# fill gaps by interpolation between known neighbours
for i in range(len(flat)):
    if tm[i] is None:
        j = i - 1; k = i + 1
        while k < len(flat) and tm[k] is None: k += 1
        t0 = tm[j][1] if j >= 0 and tm[j] else 0; t1 = tm[k][0] if k < len(flat) else t0 + .4
        span = k - j - 1; idx = i - j - 1; d = (t1 - t0) / max(1, span)
        tm[i] = (t0 + d * idx, t0 + d * (idx + 1))
tw = {}   # (line, tts word) -> (start, end)
for (li, wi, _), (s, e) in zip(flat, tm):
    a = tw.get((li, wi)); tw[(li, wi)] = (min(a[0], s), max(a[1], e)) if a else (s, e)
words = []
for li, (d, t) in enumerate(zip(disp, tts)):
    s2 = difflib.SequenceMatcher(a=[nz(x) for x in d], b=[nz(x) for x in t], autojunk=False)
    for op, a0, a1, b0, b1 in s2.get_opcodes():
        if op == 'equal':
            for k in range(a1 - a0): words.append([d[a0 + k], *[round(v, 3) for v in tw[(li, b0 + k)]]])
        else:
            ts = [tw[(li, b)] for b in range(b0, b1)] or [tw[(li, max(0, b0 - 1))]]
            s, e = ts[0][0], ts[-1][1]; n = a1 - a0
            for k in range(n): words.append([d[a0 + k], round(s + (e - s) * k / n, 3), round(s + (e - s) * (k + 1) / n, 3)])
import soundfile as sf
dur = sf.info(str(proj / 'vo' / 'voice.wav')).duration
(proj / 'web' / 'timing.json').write_text(json.dumps({'lang': 'en', 'words': [[w[0], float(w[1]), float(w[2])] for w in words], 'dur': round(dur, 3)}, ensure_ascii=False), encoding='utf8')
print(len(words), 'words', round(dur, 2), 's')
for w in words: print(w[0], w[1], w[2])
