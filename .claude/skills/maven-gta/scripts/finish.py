"""Sound, captions and master for a rendered short.

  finish.py <project> [--no-captions] [--no-sfx]

1. encodes out/frames -> out/sound/picture.mp4
2. turns cues.json into a real-sfx cue sheet (times by frame "f", by word "word": index, or seconds "t";
   "file" may start with LIB/ for the shared SFX library), mixes it over vo/voice.wav with real-sfx mix.py
   (--voice-safe, -14 LUFS, -1.5 dB ceiling) and runs real-sfx critique.py
3. writes captions.ass from vo/timing.json (English: Arial; Arabic: Lalezar, right-to-left handled by libass)
4. burns the captions, encodes AAC 256k bitexact -> <slug>.mp4, and prints the measured loudness and true peak
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

from common import FONTS, HAS_SFX, REAL_SFX, SFX_LIB, ffmpeg, load, run, save, t_of

ap = argparse.ArgumentParser()
ap.add_argument("project", type=Path)
ap.add_argument("--no-captions", action="store_true")
ap.add_argument("--no-sfx", action="store_true")
a = ap.parse_args()
p = a.project.resolve()
cfg, tl = load(p / "config.json"), load(p / "timeline.json")
fps, n = tl["fps"], tl["frames"]
timing = load(p / "vo" / "timing.json")
words = timing["words"]
snd = p / "out" / "sound"
snd.mkdir(parents=True, exist_ok=True)
FF = ffmpeg()
dur = n / fps

# 1 picture
frames = sorted((p / "out" / "frames").glob("*.jpg"))
if len(frames) < n:
    raise SystemExit(f"only {len(frames)}/{n} frames rendered")
pattern = re.sub(r"\d+(?=\.jpg$)", lambda m: f"%0{len(m.group())}d", frames[0].name)
run([FF, "-v", "error", "-y", "-framerate", fps, "-start_number", 1, "-i", p / "out" / "frames" / pattern, "-frames:v", n,
     "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-crf", 17, "-colorspace", "bt709",
     "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", snd / "picture.mp4"])
run([FF, "-v", "error", "-y", "-i", p / "vo" / "voice.wav", "-af", f"apad=whole_dur={dur}", "-t", dur, "-ar", 48000, "-ac", 2,
     "-c:a", "pcm_s24le", snd / "voice.wav"])

# 2 sound
mixed = snd / "mix.mp4"
if not a.no_sfx and not HAS_SFX:
    print("note: no real-sfx skill / sound library found (GTA_REAL_SFX, GTA_SFX_LIB), finishing without sound effects")
if a.no_sfx or not HAS_SFX:
    run([FF, "-v", "error", "-y", "-i", snd / "picture.mp4", "-i", snd / "voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-af", "loudnorm=I=-14:TP=-1.5", "-ar", 48000, "-c:a", "aac", "-b:a", "320k", mixed])
else:
    cues = []
    for c in load(p / "cues.json"):
        c = dict(c)
        if "f" in c:
            c["t"] = round(t_of(c.pop("f"), fps), 3)
        elif "word" in c:
            c["t"] = round(words[c.pop("word")]["t0"] + c.pop("dt", 0.0), 3)
        if c.get("file", "").startswith("LIB/"):
            c["file"] = SFX_LIB + c["file"][3:]
        for lay in c.get("layers", []):
            if lay.get("file", "").startswith("LIB/"):
                lay["file"] = SFX_LIB + lay["file"][3:]
        cues.append(c)
    cues.sort(key=lambda c: c["t"])
    sheet = {"video": (snd / "picture.mp4").as_posix(), "keep_audio": "auto",
             "base_audio": [{"file": (snd / "voice.wav").as_posix(), "keep_level": True}], "cues": cues}
    save(snd / "cues.json", sheet)
    py = "py"
    run([py, "-3.12", REAL_SFX / "mix.py", snd / "cues.json", "--out", mixed, "--voice-safe", "--voice-depth", "normal",
         "--no-level-roles", "--target-lufs", "-14", "--ceiling-db", "-1.5"])
    stem = mixed.with_suffix("")
    subprocess.run([py, "-3.12", str(REAL_SFX / "critique.py"), f"{stem}_resolved_cues.json", f"{stem}_sfx_track.wav",
                    "--out", str(snd / "critique.md")])

# 3 captions
ar = cfg["lang"] == "ar"
head = (Path(__file__).resolve().parent.parent / "city" / "caption_style.ass").read_text(encoding="utf-8")
if ar:
    head = head.replace("Style: Voice,Arial,62", "Style: Voice,Lalezar,78")


def ts(t):
    cs = int(round(t * 100))
    return f"0:{cs // 6000:02}:{cs // 100 % 60:02}.{cs % 100:02}"


TASHKEEL = re.compile(r"[ً-ْٰ]")
if ar:
    words = [dict(w, w=TASHKEEL.sub("", w["w"])) for w in words]
chunks, cur = [], []
limit = 2 if ar else 3
for w in words:
    cur.append(w)
    if len(cur) == limit or w["w"][-1:] in ".,?!،؟":
        chunks.append(cur)
        cur = []
if cur:
    chunks.append(cur)
lines = []
for i, ch in enumerate(chunks):
    a0 = ch[0]["t0"]
    nxt = chunks[i + 1][0]["t0"] if i + 1 < len(chunks) else ch[-1]["t1"] + 0.6
    b = min(max(ch[-1]["t1"] + 0.15, a0 + 0.4), nxt)
    lines.append(f"Dialogue: 0,{ts(a0)},{ts(b)},Voice,,0,0,0,," + " ".join(w["w"] for w in ch))
(snd / "captions.ass").write_text(head + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                                  + "\n".join(lines) + "\n", encoding="utf-8")

# 4 final
out = p / f"{p.name}.mp4"


def loudness(path):
    e = subprocess.run([FF, "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i_, p_ = re.findall(r"I:\s+(-?[\d.]+) LUFS", e), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)
    return (float(i_[-1]) if i_ else None), (float(p_[-1]) if p_ else None)


# sparse films come out of the mixer quieter than -14: add the missing gain, then a true-peak-safe limiter
I0, _ = loudness(mixed)
af = []
if I0 is not None and abs(I0 + 14) > 0.3:
    af = ["-af", f"aresample=192000,volume={-14 - I0 + 0.15:.2f}dB,alimiter=limit=0.82:attack=2:release=80:level=false,"
                 "aresample=48000"]
import shutil
shutil.copytree(FONTS, snd / "fonts", dirs_exist_ok=True)     # relative fontsdir: a drive colon breaks the filter syntax
vf = [] if a.no_captions else ["-vf", "ass=captions.ass:fontsdir=fonts"]
run([FF, "-v", "error", "-y", "-i", mixed.name, *vf, *af, "-c:v", "libx264", "-crf", 17, "-pix_fmt", "yuv420p",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k",
     "-flags:a", "+bitexact", "-movflags", "+faststart", out], cwd=snd)
m = subprocess.run([FF, "-hide_banner", "-i", str(out), "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", m)
P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)
print(f"\nfinal: {out}\n  loudness {I[-1] if I else '?'} LUFS, true peak {P[-1] if P else '?'} dBTP, {dur:.2f} s"
      + (f"\n  sound critique: {snd / 'critique.md'}  (still needs a human listen)" if HAS_SFX and not a.no_sfx
         else "\n  no sound effects in this film (voice only)"))
