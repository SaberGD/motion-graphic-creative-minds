#!/usr/bin/env python3
"""Generate a voiceover with ElevenLabs (paid, needs the user's key) and save word timings.

The key is read from the ELEVENLABS_API_KEY environment variable or from a `.env` file in the
project folder (line: ELEVENLABS_API_KEY=...). It is never printed. Standard library only.

Usage:
  python3 voice_elevenlabs.py script.txt out.mp3 --voice VOICE_ID [--model eleven_multilingual_v2]
         [--stability 0.45 --similarity 0.8 --style 0.3 --speed 1.0] [--env PROJECT/.env]
  python3 voice_elevenlabs.py --list-voices [--env PROJECT/.env]

Writes out.mp3 and out.words.json ([{w,start,end}] from the character alignment).
Costs credits: confirm with the user before running.
"""
import argparse
import base64
import json
import os
import sys
import urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io/v1"


def key(env_file):
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k and env_file and Path(env_file).exists():
        for line in Path(env_file).read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("ELEVENLABS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not k:
        sys.exit("No ElevenLabs key. Put ELEVENLABS_API_KEY=... in the project's .env (never in chat), or use a free option.")
    return k


def call(path, k, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"xi-api-key": k, "Content-Type": "application/json"},
                                 method="POST" if body else "GET")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs error {e.code}: {e.read().decode(errors='ignore')[:400]}")


def words_from_alignment(al):
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    out, cur = [], None
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur:
                out.append(cur)
                cur = None
            continue
        if cur is None:
            cur = {"w": c, "start": s, "end": e}
        else:
            cur["w"] += c
            cur["end"] = e
    if cur:
        out.append(cur)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--voice")
    ap.add_argument("--model", default="eleven_multilingual_v2")
    ap.add_argument("--stability", type=float, default=0.45)
    ap.add_argument("--similarity", type=float, default=0.8)
    ap.add_argument("--style", type=float, default=0.3)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--env")
    ap.add_argument("--list-voices", action="store_true")
    a = ap.parse_args()
    k = key(a.env)
    if a.list_voices:
        for v in call("/voices", k).get("voices", []):
            print(v["voice_id"], "|", v["name"], "|", v.get("labels", {}))
        return
    if not (a.script and a.out and a.voice):
        sys.exit("Need script.txt out.mp3 --voice VOICE_ID")
    text = Path(a.script).read_text(encoding="utf-8").strip()
    body = {"text": text, "model_id": a.model,
            "voice_settings": {"stability": a.stability, "similarity_boost": a.similarity, "style": a.style,
                               "use_speaker_boost": True, "speed": a.speed}}
    r = call(f"/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_128", k, body)
    Path(a.out).write_bytes(base64.b64decode(r["audio_base64"]))
    al = r.get("normalized_alignment") or r.get("alignment")
    words = words_from_alignment(al) if al else []
    Path(a.out).with_suffix(".words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {a.out} and {Path(a.out).with_suffix('.words.json').name} ({len(words)} words)")


if __name__ == "__main__":
    main()
