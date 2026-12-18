"""Use the local Kokoro cache and save native word timing with each take."""

import argparse
import json
import os
from pathlib import Path

import soundfile as sf

os.environ.setdefault("HF_HUB_OFFLINE", "1")
from kokoro import KPipeline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--script", type=Path, default=Path(__file__).with_name("narration.json"))
    parser.add_argument("--voice", help="Use this Kokoro voice for every line")
    parser.add_argument("--speed", type=float)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    timings = {}
    for line in json.loads(args.script.read_text(encoding="utf-8")):
        dialogue = line["id"] in {"again", "record"}
        voice, speed = ("af_sky", 1.29) if dialogue else ("af_bella", 1.30)
        result, = pipe(line["text"], voice=args.voice or voice, speed=args.speed or speed)
        sf.write(args.output / f"{line['id']}.wav", result.audio.numpy(), 24000)
        timings[line["id"]] = [(token.text + (token.whitespace or ""), token.start_ts, token.end_ts)
                                for token in result.tokens]
    (args.output / "tokens.json").write_text(json.dumps(timings, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
