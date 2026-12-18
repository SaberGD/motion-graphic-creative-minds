"""Narration for a Maven Islamic 2D reel, by Maven (@maven.iqq).

  py -3.12 voice.py <project> estimate            line times from the text alone (no audio): for early stills
  py -3.12 voice.py <project> tts [--voice NAME]  draft narration with edge-tts (Microsoft neural voices, online)
  py -3.12 voice.py <project> record FILE         your own recording: whisper word times -> line times
  py -3.12 voice.py <project> show                print the line times

Reads <project>/script.json:
  {"voice": {"engine": "edge", "name": "ar-SA-HamedNeural", "rate": "-6%", "pitch": "-4Hz"},
   "lead": 0.5, "gap": 0.32,
   "lines": [{"id": "L1", "say": "what is spoken", "cap": "caption one|caption two", "pause": 0.4}]}
Writes <project>/voice/voice.wav (48 kHz mono, for tts and record), voice/timing.json and web/voice.js
(window.VOICE = {dur, lines: [{id, t0, t1, cap, chunks: [{t0, t1, text}]}]}), which the story reads.

record: the recording must follow the script's order. Whisper (WHISPER_CLI / WHISPER_MODEL, default the
whisper.cpp large-v3-turbo build in D:/reels/tools/whisper-cpp) gives word times; each line starts at the word
where its share of the script's letters begins. Check the stills after it, and nudge a line with
"shift": 0.1 in script.json if a caption is early or late.
"""
import array, asyncio, json, os, re, shutil, subprocess, sys, tempfile, wave
from pathlib import Path

WHISPER = os.environ.get('WHISPER_CLI', 'D:/reels/tools/whisper-cpp/Release/whisper-cli.exe')
WMODEL = os.environ.get('WHISPER_MODEL', 'D:/reels/tools/whisper-cpp/models/ggml-large-v3-turbo.bin')
SR = 48000

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
args = sys.argv[1:]
if len(args) < 2: sys.exit(__doc__)
proj, mode, rest = Path(args[0]).resolve(), args[1], args[2:]
S = json.loads((proj / 'script.json').read_text(encoding='utf-8'))
LINES = S['lines']
VDIR = proj / 'voice'; VDIR.mkdir(exist_ok=True)
LEAD, GAP = float(S.get('lead', 0.5)), float(S.get('gap', 0.32))


def opt(name, default=None):
    return rest[rest.index(name) + 1] if name in rest else default


def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)                 # tashkeel, dagger alef, tatweel
    s = re.sub('[إأآٱ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    return re.sub(r'[^\u0621-\u064A0-9a-zA-Z]', '', s)


def chunks(line, t0, t1, words=None):
    """Split the caption 'a|b|c' over [t0, t1] by letters; snap each boundary to the nearest word start."""
    parts = (line.get('cap') or '').split('|')
    if parts == ['']: return []
    n = [max(1, len(norm(p))) for p in parts]; tot = sum(n)
    bounds, acc = [t0], 0
    for k in n[:-1]:
        acc += k; b = t0 + (t1 - t0) * acc / tot
        if words:
            ws = [w[0] for w in words if t0 + 0.3 < w[0] < t1 - 0.3]
            if ws: b = min(ws, key=lambda x: abs(x - b))
        bounds.append(b)
    bounds.append(t1)
    return [{'t0': round(bounds[i], 3), 't1': round(bounds[i + 1], 3), 'text': p.strip()} for i, p in enumerate(parts)]


def write(timed, dur, src):
    out = {'source': src, 'dur': round(dur, 3), 'lines': timed}
    (VDIR / 'timing.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    (proj / 'web').mkdir(exist_ok=True)
    (proj / 'web' / 'voice.js').write_text('// written by voice.py; do not edit (edit script.json and run voice.py again)\n'
                                          'window.VOICE = ' + json.dumps(out, ensure_ascii=False) + ';\n', encoding='utf-8')
    show(out)


def show(out=None):
    out = out or json.loads((VDIR / 'timing.json').read_text(encoding='utf-8'))
    print(f"voice ({out['source']}): {out['dur']:.2f} s")
    for L in out['lines']:
        print(f"  {L['id']:>4} {L['t0']:6.2f}-{L['t1']:6.2f}  " + ' | '.join(f"{c['t0']:.2f} {c['text']}" for c in L['chunks']))


def estimate():
    t, timed = LEAD, []
    for L in LINES:
        d = max(1.0, len(norm(L['say'])) / 13.5 + 0.25 * L['say'].count('،'))
        t0 = t + float(L.get('shift', 0)); t1 = t0 + d
        timed.append({'id': L['id'], 't0': round(t0, 3), 't1': round(t1, 3), 'cap': L.get('cap', ''), 'chunks': chunks(L, t0, t1)})
        t = t1 + GAP + float(L.get('pause', 0))
    write(timed, t, 'estimate')


def pcm(f):
    """Any audio -> list of int16 samples at 48 kHz mono, silence trimmed at both ends (-45 dB)."""
    tmp = Path(tempfile.mkdtemp()) / 'x.wav'
    trim = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,' \
           'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(f), '-af', trim, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', str(tmp)], check=True)
    with wave.open(str(tmp)) as w: a = array.array('h', w.readframes(w.getnframes()))
    shutil.rmtree(tmp.parent, ignore_errors=True)
    return a


def save(a, f):
    with wave.open(str(f), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


async def edge_line(text, f, v):
    import edge_tts
    c = edge_tts.Communicate(text, opt('--voice', v.get('name', 'ar-SA-HamedNeural')), rate=v.get('rate', '+0%'),
                             pitch=v.get('pitch', '+0Hz'), boundary='WordBoundary')
    words = []
    with open(f, 'wb') as fh:
        async for ch in c.stream():
            if ch['type'] == 'audio': fh.write(ch['data'])
            elif ch['type'] == 'WordBoundary': words.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    return words


def tts():
    try: import edge_tts  # noqa: F401
    except ImportError: sys.exit(f'edge-tts missing: {sys.executable} -m pip install edge-tts')
    v = S.get('voice', {})
    ld = VDIR / 'lines'; ld.mkdir(exist_ok=True)
    only = opt('--only')
    full, t, timed = array.array('h', [0] * int(LEAD * SR)), LEAD, []
    for L in LINES:
        f = ld / f"{L['id']}.mp3"; wf = ld / f"{L['id']}.words.json"
        if not f.exists() or not wf.exists() or only in (None, L['id']):
            print('tts', L['id'], L['say'][:60])
            words = asyncio.run(edge_line(L['say'], f, v)); wf.write_text(json.dumps(words, ensure_ascii=False), encoding='utf-8')
        words = json.loads(wf.read_text(encoding='utf-8'))
        a = pcm(f); d = len(a) / SR
        t0 = t + float(L.get('shift', 0))
        lead_in = words[0][0] if words else 0.0                       # edge-tts word times include its own lead-in
        ws = [(t0 + w[0] - lead_in, t0 + w[1] - lead_in) for w in words]
        timed.append({'id': L['id'], 't0': round(t0, 3), 't1': round(t0 + d, 3), 'cap': L.get('cap', ''), 'chunks': chunks(L, t0, t0 + d, ws)})
        pad = int((t0 - t) * SR)
        if pad > 0: full.extend([0] * pad)
        full.extend(a)
        t = t0 + d
        gap = GAP + float(L.get('pause', 0)); full.extend([0] * int(gap * SR)); t += gap
    save(full, VDIR / 'voice.wav')
    print(f"voice -> {VDIR / 'voice.wav'} (draft voice: {v.get('name')}; replace it with a real narrator before posting)")
    write(timed, t, 'tts ' + str(v.get('name')))


def record(src):
    src = Path(src).resolve()
    if not Path(WHISPER).exists(): sys.exit(f'whisper-cli not found ({WHISPER}); set WHISPER_CLI and WHISPER_MODEL')
    a = pcm(src); save(a, VDIR / 'voice.wav')
    w16 = VDIR / '_16k.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(VDIR / 'voice.wav'), '-ac', '1', '-ar', '16000', str(w16)], check=True)
    subprocess.run([WHISPER, '-m', WMODEL, '-l', 'ar', '-f', str(w16), '-ml', '1', '-sow', '-oj', '-of', str(VDIR / '_words')], check=True,
                   capture_output=True)
    J = json.loads((VDIR / '_words.json').read_text(encoding='utf-8'))
    words = [(x['offsets']['from'] / 1000, x['offsets']['to'] / 1000, x['text'].strip()) for x in J['transcription'] if norm(x['text'])]
    if not words: sys.exit('whisper heard no words')
    wl = [len(norm(w[2])) for w in words]; wtot = sum(wl)
    sl = [len(norm(L['say'])) for L in LINES]; stot = sum(sl)
    cum, starts = 0, []
    for k in sl:                                                       # line i starts at the word nearest its letter share
        share = cum / stot; acc, best = 0, 0
        for j, n in enumerate(wl):
            if acc / wtot >= share - 1e-9: best = j; break
            acc += n
        starts.append(best); cum += k
    timed = []
    for i, L in enumerate(LINES):
        j0 = starts[i]; j1 = (starts[i + 1] - 1) if i + 1 < len(LINES) else len(words) - 1
        j1 = max(j0, j1)
        t0 = words[j0][0] + float(L.get('shift', 0)); t1 = words[j1][1]
        timed.append({'id': L['id'], 't0': round(t0, 3), 't1': round(t1, 3), 'cap': L.get('cap', ''),
                      'chunks': chunks(L, t0, t1, [w[:2] for w in words[j0:j1 + 1]])})
    for f in (w16, VDIR / '_words.json'): f.unlink(missing_ok=True)
    write(timed, len(a) / SR + 0.3, 'record ' + src.name)


if mode == 'estimate': estimate()
elif mode == 'tts': tts()
elif mode == 'record' and rest: record(rest[0])
elif mode == 'show': show()
else: sys.exit(__doc__)
