#!/usr/bin/env python3
"""Transcribe a voice track and measure its delivery, so the dialect, tone and storytelling can be inferred.

Uses whisper.cpp (`whisper-cli` + a ggml model) if present, else faster-whisper if installed.
If neither exists it still measures loudness and pauses and says what to install.

Usage:
  python3 analyze_audio.py INPUT(.mp4|.wav|.mp3) OUTDIR [--lang auto|ar|en] [--model /path/ggml-*.bin]

Writes: voice.wav (16 kHz mono), transcript.txt, words.json [{w,start,end}], audio-analysis.json/.md
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def find_model(explicit):
    if explicit:
        return explicit
    roots = [Path.home() / ".cache" / "whisper", Path.home() / ".cache" / "whisper-models",
             Path("/opt/homebrew/share/whisper.cpp")]
    cands = [p for r in roots if r.is_dir() for p in r.glob("ggml-*.bin")
             if "silero" not in p.name and "for-tests" not in p.name]
    order = ["large-v3-turbo", "large-v3", "large", "medium", "small", "base"]
    cands.sort(key=lambda p: next((i for i, k in enumerate(order) if k in p.name), 99))
    return str(cands[0]) if cands else None


def whisper_cpp(wav, outdir, lang, model):
    base = outdir / "whisper"
    r = sh(["whisper-cli", "-m", model, "-f", str(wav), "-l", lang, "-ojf", "-of", str(base), "-np"])
    jf = base.with_suffix(".json")
    if r.returncode or not jf.exists():
        raise RuntimeError(r.stderr[-800:])
    j = json.loads(jf.read_text(encoding="utf-8"))
    words, text = [], []
    for seg in j.get("transcription", []):
        text.append(seg.get("text", "").strip())
        cur = None
        for tok in seg.get("tokens", []):
            t = tok.get("text", "")
            if t.startswith("[_") or not t.strip():
                continue
            st, en = tok["offsets"]["from"] / 1000, tok["offsets"]["to"] / 1000
            if t.startswith(" ") or cur is None:
                if cur:
                    words.append(cur)
                cur = {"w": t.strip(), "start": st, "end": en}
            else:
                cur["w"] += t
                cur["end"] = en
        if cur:
            words.append(cur)
    detected = j.get("result", {}).get("language", lang)
    return " ".join(text).strip(), words, detected


def faster(wav, lang):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", compute_type="int8")
    segs, info = m.transcribe(str(wav), language=None if lang == "auto" else lang, word_timestamps=True)
    words, text = [], []
    for s in segs:
        text.append(s.text.strip())
        words += [{"w": w.word.strip(), "start": w.start, "end": w.end} for w in s.words]
    return " ".join(text), words, info.language


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("outdir")
    ap.add_argument("--lang", default="auto")
    ap.add_argument("--model")
    a = ap.parse_args()
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    wav = out / "voice.wav"
    r = sh(["ffmpeg", "-y", "-v", "error", "-i", a.input, "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    if r.returncode or not wav.exists():
        sys.exit("No audio track could be extracted: " + r.stderr.strip())

    st = sh(["ffmpeg", "-v", "info", "-i", str(wav), "-af",
             "ebur128,silencedetect=noise=-35dB:d=0.25", "-f", "null", "-"]).stderr
    dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]).stdout.strip() or 0)
    lufs = re.findall(r"I:\s+(-?[0-9.]+) LUFS", st)
    pauses = [float(x) for x in re.findall(r"silence_duration: ([0-9.]+)", st)]

    engine, text, words, lang, missing = None, "", [], a.lang, None
    model = find_model(a.model)
    if shutil.which("whisper-cli") and model:
        try:
            text, words, lang = whisper_cpp(wav, out, a.lang, model)
            engine = f"whisper.cpp ({Path(model).name})"
        except RuntimeError as e:
            missing = f"whisper-cli failed: {e}"
    if engine is None:
        try:
            text, words, lang = faster(wav, a.lang)
            engine = "faster-whisper small"
        except Exception:
            missing = missing or ("No transcriber. Install ONE of: whisper.cpp (`brew install whisper-cpp` + a ggml model, "
                                  "e.g. ggml-large-v3-turbo ~1.6GB) or `pip install faster-whisper` (model ~480MB on first use). "
                                  "Or paste the script text by hand.")

    speech = sum(max(0, w["end"] - w["start"]) for w in words)
    span = (words[-1]["end"] - words[0]["start"]) if words else 0
    res = {
        "duration_s": round(dur, 2), "engine": engine, "language": lang, "missing": missing,
        "integrated_lufs": float(lufs[-1]) if lufs else None,
        "word_count": len(words),
        "words_per_second_overall": round(len(words) / span, 2) if span else None,
        "words_per_second_while_speaking": round(len(words) / speech, 2) if speech else None,
        "pauses_over_0_25s": len(pauses),
        "longest_pause_s": round(max(pauses), 2) if pauses else 0,
        "mean_pause_s": round(sum(pauses) / len(pauses), 2) if pauses else 0,
        "sentences_est": len(re.findall(r"[.!?؟…]", text)) or None,
    }
    (out / "transcript.txt").write_text(text + "\n", encoding="utf-8")
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "audio-analysis.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# Voice analysis: {Path(a.input).name}",
          f"- Duration {res['duration_s']} s, loudness {res['integrated_lufs']} LUFS",
          f"- Transcriber: {engine or 'none'}; language: {lang}",
          f"- Words: {res['word_count']}; pace {res['words_per_second_overall']} w/s overall, "
          f"{res['words_per_second_while_speaking']} w/s while speaking",
          f"- Pauses > 0.25 s: {res['pauses_over_0_25s']} (mean {res['mean_pause_s']} s, longest {res['longest_pause_s']} s)",
          "", "## Transcript", text or "(none)"]
    if missing:
        md += ["", "## Missing", missing]
    (out / "audio-analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:6]))
    if missing:
        print("MISSING:", missing)


if __name__ == "__main__":
    main()
