#!/usr/bin/env python3
"""Saber Group voice: one script, three engines, the same output for every video skill.

  python3.12 saber_voice.py script.txt OUT_DIR --engine eleven --voice VOICE_ID [--model eleven_v4]
  python3.12 saber_voice.py script.txt OUT_DIR --engine edge   [--edge-voice ar-EG-ShakirNeural --rate +0%]
  python3.12 saber_voice.py script.txt OUT_DIR --engine file   --input my-recording.m4a
  python3.12 saber_voice.py --list-voices [--search egyptian]          (ElevenLabs, needs the key)

script.txt: one line per sentence. For ElevenLabs v4 you may start a line with audio tags like [excited].
Tags are spoken by nobody and are removed from words.json.

Writes in OUT_DIR:
  vo.wav       48 kHz mono, silence trimmed, optional --tempo (ffmpeg atempo; v4 ignores the API speed)
  vo.mp3       the same audio as mp3 (some skills want mp3)
  words.json   [{"w": word, "start": s, "end": s}]  (ElevenLabs/edge give real times; "file" gives none:
               use the target skill's own aligner, e.g. timestamps.py / voice.py record)

Engines
  eleven  paid. Key from ELEVENLABS_API_KEY or a .env file (--env). Never printed. Ask the client before
          spending credits and give an estimate (about 1 credit per character on v4).
  edge    free, online (Microsoft Edge TTS). Needs `pip install edge-tts` (ask first). Egyptian voices:
          ar-EG-ShakirNeural (male), ar-EG-SalmaNeural (female).
  file    the client's own recording or a take made in the ElevenLabs website.
Standard library only, plus ffmpeg on PATH (and edge-tts for --engine edge).
"""
import argparse, asyncio, base64, json, os, re, subprocess, sys, urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io/v1"
TAG = re.compile(r"\[[^\]]*\]")


def env_key(env_file):
    k = os.environ.get("ELEVENLABS_API_KEY")
    for f in [env_file, ".env"]:
        if k or not f or not Path(f).exists():
            continue
        for line in Path(f).read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("ELEVENLABS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not k:
        sys.exit("No ElevenLabs key. Put ELEVENLABS_API_KEY=... in the project's .env (never in chat), or use --engine edge / file.")
    return k


def api(path, key, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, method="POST" if body else "GET",
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def words_from_chars(chars, starts, ends, offset=0.0):
    out, cur, in_tag = [], None, False
    for ch, a, b in zip(chars, starts, ends):
        if ch == "[": in_tag = True
        if in_tag:
            if ch == "]": in_tag = False
            continue
        if ch.isspace():
            if cur: out.append(cur); cur = None
            continue
        if cur is None: cur = {"w": ch, "start": a + offset, "end": b + offset}
        else: cur["w"] += ch; cur["end"] = b + offset
    if cur: out.append(cur)
    return out


def eleven(lines, out, a):
    key = env_key(a.env)
    words, parts, t = [], [], 0.0
    vs = {"stability": a.stability, "similarity_boost": a.similarity, "style": a.style}
    for i, line in enumerate(lines):          # one request per line keeps retakes cheap
        body = {"text": line, "model_id": a.model, "voice_settings": vs}
        if a.language: body["language_code"] = a.language
        res = api(f"/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_192", key, body)
        p = out / f"_line{i:03d}.mp3"; p.write_bytes(base64.b64decode(res["audio_base64"]))
        al = res.get("normalized_alignment") or res["alignment"]
        words += words_from_chars(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"], t)
        t += dur(p) + a.gap; parts.append(p)
        print(f"line {i+1}/{len(lines)} ok", flush=True)
    return concat(parts, out, a.gap), words


def edge(lines, out, a):
    try:
        import edge_tts
    except ImportError:
        sys.exit("edge-tts is not installed. Ask the user, then: python3.12 -m pip install edge-tts")
    words, parts, t = [], [], 0.0

    async def one(text, p):
        com = edge_tts.Communicate(text, a.edge_voice, rate=a.rate, boundary="WordBoundary")
        marks = []
        with open(p, "wb") as f:
            async for c in com.stream():
                if c["type"] == "audio": f.write(c["data"])
                elif c["type"] == "WordBoundary":
                    marks.append({"w": c["text"], "start": c["offset"] / 1e7, "end": (c["offset"] + c["duration"]) / 1e7})
        return marks
    for i, line in enumerate(lines):
        p = out / f"_line{i:03d}.mp3"
        for m in asyncio.run(one(TAG.sub("", line).strip(), p)):
            m["start"] += t; m["end"] += t; words.append(m)
        t += dur(p) + a.gap; parts.append(p)
    return concat(parts, out, a.gap), words


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def concat(parts, out, gap):
    lst = out / "_list.txt"; sil = out / "_gap.wav"
    ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(max(gap, 0.01)), str(sil))
    with open(lst, "w") as f:
        for i, p in enumerate(parts):
            w = out / f"_l{i:03d}.wav"; ff("-i", str(p), "-ar", "48000", "-ac", "1", str(w))
            f.write(f"file '{w.name}'\n")
            if i < len(parts) - 1: f.write(f"file '{sil.name}'\n")
    raw = out / "_raw.wav"; ff("-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(raw))
    return raw


def finish(raw, out, words, tempo):
    filt = "silenceremove=start_periods=1:start_threshold=-50dB"
    lead = 0.0
    if words:                                 # keep word times in step with the trimmed start
        lead = max(0.0, words[0]["start"] - 0.05); filt = f"atrim=start={lead},asetpts=PTS-STARTPTS"
    if tempo and abs(tempo - 1) > 1e-3: filt += f",atempo={tempo}"
    ff("-i", str(raw), "-af", filt, "-ar", "48000", "-ac", "1", str(out / "vo.wav"))
    ff("-i", str(out / "vo.wav"), "-b:a", "192k", str(out / "vo.mp3"))
    for w in words:
        w["start"] = round((w["start"] - lead) / tempo, 3); w["end"] = round((w["end"] - lead) / tempo, 3)
        w["w"] = TAG.sub("", w["w"]).strip()
    words = [w for w in words if w["w"]]
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
    for p in out.glob("_*"): p.unlink()
    print(f"vo.wav {dur(out / 'vo.wav'):.2f}s, {len(words)} words -> {out}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("script", nargs="?"); a.add_argument("out", nargs="?")
    a.add_argument("--engine", choices=["eleven", "edge", "file"], default="edge")
    a.add_argument("--voice", help="ElevenLabs voice_id (only from --list-voices or the client)")
    a.add_argument("--model", default="eleven_v4"); a.add_argument("--language", default=None, help="e.g. ar")
    a.add_argument("--stability", type=float, default=0.45); a.add_argument("--similarity", type=float, default=0.8)
    a.add_argument("--style", type=float, default=0.1)
    a.add_argument("--edge-voice", default="ar-EG-ShakirNeural"); a.add_argument("--rate", default="+0%")
    a.add_argument("--input", help="recording for --engine file"); a.add_argument("--gap", type=float, default=0.25)
    a.add_argument("--tempo", type=float, default=1.0, help="ffmpeg atempo, e.g. 1.15 for a faster read")
    a.add_argument("--env", default=None, help="path to the project's .env")
    a.add_argument("--list-voices", action="store_true"); a.add_argument("--search", default="")
    a = a.parse_args()
    if a.list_voices:
        for v in api("/voices", env_key(a.env))["voices"]:
            lab = " ".join(f"{k}={x}" for k, x in (v.get("labels") or {}).items())
            if a.search.lower() in (v["name"] + lab).lower(): print(v["voice_id"], "|", v["name"], "|", lab)
        return
    if not a.script or not a.out: sys.exit("usage: saber_voice.py script.txt OUT_DIR --engine eleven|edge|file")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    lines = [l.strip() for l in Path(a.script).read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.engine == "eleven":
        if not a.voice: sys.exit("--voice VOICE_ID is required (get it from --list-voices or the client)")
        raw, words = eleven(lines, out, a)
    elif a.engine == "edge":
        raw, words = edge(lines, out, a)
    else:
        if not a.input: sys.exit("--input FILE is required for --engine file")
        raw, words = Path(a.input), []
    finish(raw, out, words, a.tempo)


if __name__ == "__main__":
    main()
