"""Voice + word timing for a short.

  voice.py <project> [--timing-only]

config.json "voice":
  {"engine": "file"}                                   your recording / ElevenLabs take at vo/voice.(wav|mp3|m4a)
  {"engine": "kokoro", "kokoro_voice": "am_onyx", "speed": 1.1, "gap": 0.18}   English only, local
  {"engine": "edge", "edge_voice": "ar-IQ-BasselNeural", "rate": "+6%"}       Arabic or English, needs internet
The voice lines are the fenced block under "## Voiceover" in script.md, one line each. [tags] are ElevenLabs
delivery tags: kept for you to paste into ElevenLabs, stripped for Kokoro and Edge.

Writes vo/voice.wav (48 kHz) and vo/words.json (whisper word timings, in the script's language), and prints every
word with its frame, so timeline.json events can be keyed to words.
"""
import argparse
import difflib
import re
import subprocess
import sys
from pathlib import Path

from common import HF_HOME, KOKORO_PY, KOKORO_SAY, WHISPER, WHISPER_MODEL, ffmpeg, ffprobe, frame_of, load, run, save

ap = argparse.ArgumentParser()
ap.add_argument("project", type=Path)
ap.add_argument("--timing-only", action="store_true")
a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8")
p = a.project.resolve()
cfg = load(p / "config.json")
lang, v = cfg["lang"], cfg["voice"]
vo = p / "vo"
vo.mkdir(exist_ok=True)


def voice_lines():
    text = (p / "script.md").read_text(encoding="utf-8")
    m = re.search(r"##\s*Voiceover.*?```[a-z]*\n(.*?)```", text, re.S | re.I)
    if not m:
        raise SystemExit("script.md needs a fenced block under '## Voiceover'")
    lines = [l.strip() for l in m.group(1).splitlines() if l.strip() and not l.strip().startswith("#")]
    return [re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", l)).strip() for l in lines]


if not a.timing_only:
    eng = v.get("engine", "file")
    if eng == "kokoro":
        import json
        lines = voice_lines()
        tmp = vo / "lines"
        tmp.mkdir(exist_ok=True)
        (vo / "lines.json").write_text(json.dumps([{"id": f"l{i:02}", "text": t} for i, t in enumerate(lines)]),
                                       encoding="utf-8")
        env = dict(__import__("os").environ, HF_HOME=HF_HOME, HF_HUB_OFFLINE="1")
        if not Path(KOKORO_PY).exists():
            raise SystemExit("Kokoro is not set up here (GTA_KOKORO_PY / GTA_KOKORO_SAY): use \"engine\": \"edge\" or a recording")
        run([KOKORO_PY, KOKORO_SAY, vo / "lines.json", tmp, v.get("kokoro_voice", "am_onyx"), v.get("speed", 1.1)], env=env)
        gap = v.get("gap", 0.18)
        parts = []
        for i in range(len(lines)):
            parts += ["-i", tmp / f"l{i:02}.wav"]
        n = len(lines)
        trims = "".join(f"[{i}:a]silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                        f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur={gap}[a{i}];"
                        for i in range(n))
        run([ffmpeg(), "-v", "error", "-y", *parts, "-filter_complex",
             trims + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,adelay=100,aresample=48000[o]",
             "-map", "[o]", "-ac", "2", "-c:a", "pcm_s24le", vo / "voice.wav"])
    elif eng == "edge":
        text = " ".join(voice_lines())
        run([sys.executable, "-m", "edge_tts", "--voice", v.get("edge_voice", "en-US-GuyNeural"), f"--rate={v.get('rate', '+0%')}",
             "--text", text, "--write-media", vo / "edge.mp3"])
        run([ffmpeg(), "-v", "error", "-y", "-i", vo / "edge.mp3", "-af", "adelay=100|100,aresample=48000", "-ac", "2",
             "-c:a", "pcm_s24le", vo / "voice.wav"])
    else:
        src = next((vo / f"voice.{e}" for e in ("wav", "mp3", "m4a", "flac") if (vo / f"voice.{e}").exists()), None)
        if src is None:
            raise SystemExit(f"put the recording at {vo}/voice.wav|mp3|m4a")
        if src.suffix != ".wav":
            run([ffmpeg(), "-v", "error", "-y", "-i", src, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", vo / "voice.wav"])

# whisper word timings
run([ffmpeg(), "-v", "error", "-y", "-i", vo / "voice.wav", "-ar", "16000", "-ac", "1", vo / "voice16.wav"])
if Path(WHISPER).exists() and Path(WHISPER_MODEL).exists():
    run([WHISPER, "-m", WHISPER_MODEL, "-l", lang, "-f", vo / "voice16.wav", "-ml", "1", "-sow", "-oj", "-of", vo / "words"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    raw = load(vo / "words.json")
    words = [(s["text"].strip(), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000) for s in raw["transcription"]
             if s["text"].strip()]
else:  # no whisper.cpp here: faster-whisper (pip install faster-whisper) gives the same word times
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("word timing needs whisper.cpp (set GTA_WHISPER and GTA_WHISPER_MODEL) or: pip install faster-whisper")
    import wave
    import numpy as np
    with wave.open(str(vo / "voice16.wav")) as wf:   # 16 kHz mono s16 from the ffmpeg line above; no av decoding needed
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    def fw_words(device):
        model = WhisperModel(__import__("os").environ.get("GTA_FW_MODEL", "large-v3-turbo"), device=device, compute_type="int8")
        segs, _ = model.transcribe(pcm, language=lang, word_timestamps=True)
        return [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words if w.word.strip()]

    try:
        words = fw_words("auto")
    except RuntimeError as e:   # a GPU without the CUDA libraries: the CPU is slower but always works
        print("faster-whisper on the GPU failed (" + str(e)[:80] + "), using the CPU")
        words = fw_words("cpu")
dur = float(subprocess.run([ffprobe(), "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(vo / "voice.wav")], capture_output=True, text=True).stdout or 0)
fps = cfg.get("fps", 30)

# Captions use the script's own words (exact spelling and punctuation); whisper only supplies the timing.
TASHKEEL = re.compile(r"[ً-ْٰـ]")


def norm(w):
    return re.sub(r"[^\w]", "", TASHKEEL.sub("", w.lower())).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")


script_words = " ".join(voice_lines()).split()
sw = [norm(w) for w in script_words]
ww = [norm(w) for w, _, _ in words]
mapped = [None] * len(script_words)
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sw, ww, autojunk=False).get_opcodes():
    if tag in ("equal", "replace") and i2 - i1 == j2 - j1:
        for k in range(i2 - i1):
            mapped[i1 + k] = (words[j1 + k][1], words[j1 + k][2])
    elif j2 > j1:                                     # uneven: spread the script words over the whisper span
        t0, t1 = words[j1][1], words[j2 - 1][2]
        n = i2 - i1
        for k in range(n):
            mapped[i1 + k] = (t0 + (t1 - t0) * k / max(n, 1), t0 + (t1 - t0) * (k + 1) / max(n, 1))
for k in range(len(mapped)):                          # words whisper missed entirely: borrow the neighbours
    if mapped[k] is None:
        prev = next((mapped[j] for j in range(k - 1, -1, -1) if mapped[j]), (0.0, 0.0))
        mapped[k] = (prev[1], prev[1] + 0.25)
hits = sum(1 for t, *_ in difflib.SequenceMatcher(None, sw, ww, autojunk=False).get_opcodes() if t == "equal")
print(f"script words {len(script_words)}, whisper words {len(words)}; caption text taken from the script")
words = [(w, t0, t1) for w, (t0, t1) in zip(script_words, mapped)]
save(vo / "timing.json", {"duration": dur, "fps": fps, "suggested_frames": frame_of(dur + 1.4, fps),
                          "words": [{"i": i, "w": w, "t0": round(a_, 3), "t1": round(b, 3), "f": frame_of(a_, fps)}
                                    for i, (w, a_, b) in enumerate(words)]})
print(f"voice {dur:.2f} s, {len(words)} words, {len(words) / max(dur, 0.1):.2f} words/s; "
      f"timeline frames ~{frame_of(dur + 1.4, fps)} (voice + 1.4 s tail)")
for i, (w, a_, b) in enumerate(words):
    print(f"{i:3} f{frame_of(a_, fps):4}  {a_:6.2f}  {w}")
