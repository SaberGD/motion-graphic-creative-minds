#!/usr/bin/env python3
"""Measure a reference motion video. Needs only ffmpeg + ffprobe (no pip packages).

Usage:
  python3 analyze_video.py REF.mp4 OUTDIR [--mode auto|light|standard|full] [--frames N]
                           [--scene 0.30] [--page-step 1] [--width 360]

Modes (pick by machine power; `auto` decides from RAM, CPU cores, free disk and video length):
  light     N key frames (default 24), motion/colour sampled at 10 fps.        Any laptop, seconds.
  standard  1 key frame per second, motion/colour measured on EVERY frame,
            animation-timing (ones/twos/holds) and micro-cut detection.        8 GB+ RAM.
  full      standard + EVERY frame saved as JPEG (frames_all/), paged contact
            sheets of all frames (pages/), one sheet per shot (shots/).        16 GB+ RAM, ~25 KB/frame disk.

Writes to OUTDIR:
  frames/            key frames  frame_NNN_tSS.SS.jpg  + sheet.jpg
  cuts/              one still after each cut          + cuts.jpg
  series.csv         per measured frame: frame, time, luma, r, g, b, motion
  analysis.json/.md  format, mode, shots, pace, motion, animation timing, palette, loudness, pauses
  full only:         frames_all/f_NNNNN.jpg, pages/page_NNN.jpg (+ pages.json index), shots/shot_NNN.jpg
"""
import argparse
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

W, H = 36, 64  # tiny analysis size for statistics


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


# ---------------------------------------------------------------- machine
def ram_gb():
    try:
        s = platform.system()
        if s == "Darwin":
            return int(sh(["sysctl", "-n", "hw.memsize"]).stdout.strip()) / 2**30
        if s == "Linux":
            for line in open("/proc/meminfo"):
                if line.startswith("MemTotal"):
                    return int(line.split()[1]) / 2**20
        if s == "Windows":
            import ctypes

            class M(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong), ("t", ctypes.c_ulonglong),
                            ("a", ctypes.c_ulonglong), ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong),
                            ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            m = M()
            m.l = ctypes.sizeof(M)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.t / 2**30
    except Exception:
        pass
    return 0.0


def choose_mode(info, outdir, width):
    ram, cores = ram_gb(), os.cpu_count() or 1
    free = shutil.disk_usage(outdir).free / 2**30
    frames = info["frames_est"]
    full_gb = frames * (25 if width <= 360 else 60) / 2**20 * 1.3  # jpgs + pages
    why = f"RAM {ram:.0f} GB, {cores} cores, {free:.0f} GB free, {frames} frames (full needs ~{full_gb:.1f} GB)"
    if ram >= 16 and cores >= 8 and free > max(5, full_gb * 4) and frames <= 30000:
        return "full", why
    if ram >= 8 and cores >= 4:
        return "standard", why
    return "light", why


# ---------------------------------------------------------------- video
def probe(path):
    out = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    if out.returncode:
        sys.exit(f"ffprobe failed: {out.stderr.strip()}")
    j = json.loads(out.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        sys.exit("No video stream.")
    num, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den) if float(den or 0) else 30.0
    dur = float(j["format"].get("duration") or v.get("duration") or 0)
    return {"width": int(v["width"]), "height": int(v["height"]), "fps": round(fps, 3),
            "duration": round(dur, 3), "frames_est": int(round(dur * fps)),
            "video_codec": v.get("codec_name"), "has_audio": bool(a),
            "audio_codec": a.get("codec_name") if a else None}


def grab(path, t, out, width=540):
    sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
        "-vf", f"scale={width}:-2", "-q:v", "3", str(out)])


def sheet(images, out, cols=6, width=270):
    if not images:
        return
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in images), encoding="utf-8")
    rows = math.ceil(len(images) / cols)
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
        "-vf", f"scale={width}:-2,tile={cols}x{rows}:padding=4:color=white", "-frames:v", "1",
        "-q:v", "3", str(out)])
    lst.unlink(missing_ok=True)


def detect_cuts(path, threshold):
    out = sh(["ffmpeg", "-v", "info", "-i", str(path), "-vf",
              f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"])
    return [round(float(m), 3) for m in re.findall(r"pts_time:([0-9.]+)", out.stderr)]


def series(path, sample_fps):
    """Stream tiny frames; per frame: luma, rgb, motion. sample_fps=None -> every decoded frame."""
    vf = f"scale={W}:{H}" if sample_fps is None else f"fps={sample_fps},scale={W}:{H}"
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", vf, "-fps_mode", "passthrough",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n, rows, prev, colors, i = W * H * 3, [], None, Counter(), 0
    while True:
        px = proc.stdout.read(n)
        if len(px) < n:
            break
        r, g, b = sum(px[0::3]) / (W * H), sum(px[1::3]) / (W * H), sum(px[2::3]) / (W * H)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        motion = 0.0 if prev is None else sum(abs(px[k] - prev[k]) for k in range(0, n, 3)) / (W * H)
        prev = px
        rows.append([i, round(luma, 1), round(r, 1), round(g, 1), round(b, 1), round(motion, 2)])
        for k in range(0, n, 3 * 4):
            colors[(px[k] >> 4, px[k + 1] >> 4, px[k + 2] >> 4)] += 1
        i += 1
    proc.wait()
    total = sum(colors.values()) or 1
    palette = [{"hex": "#%02x%02x%02x" % (r * 16 + 8, g * 16 + 8, b * 16 + 8), "share": round(c / total, 3)}
               for (r, g, b), c in colors.most_common(10)]
    return rows, palette


def animation_timing(motion):
    """On every-frame data: how often the picture does not change between frames."""
    if len(motion) < 10:
        return None
    still = [m < 0.35 for m in motion]
    frac = sum(still) / len(still)
    runs, cur = Counter(), 0
    for s in still:
        if s:
            cur += 1
        elif cur:
            runs[cur] += 1
            cur = 0
    if frac < 0.15:
        feel = "on ones / constant camera motion (almost every frame changes)"
    elif frac < 0.4:
        feel = "mixed: moving camera with some held poses"
    elif frac < 0.65:
        feel = "mostly on twos / limited animation"
    else:
        feel = "mostly holds: limited animation on threes+ or static shots"
    longest_hold = max(runs) if runs else 0
    return {"unchanged_frame_ratio": round(frac, 3), "feel": feel, "longest_hold_frames": longest_hold,
            "common_hold_lengths": [k for k, _ in runs.most_common(4)]}


def micro_cuts(rows, fps, known):
    """Spikes in every-frame motion that the scene filter missed (flashes, fast whips, hard cuts)."""
    m = [r[5] for r in rows]
    if len(m) < 5:
        return []
    med = sorted(m)[len(m) // 2] or 0.5
    out = []
    for i in range(1, len(m) - 1):
        if m[i] > max(18, med * 6) and m[i] >= m[i - 1] and m[i] >= m[i + 1]:
            t = round(i / fps, 3)
            if all(abs(t - k) > 0.2 for k in known + out):
                out.append(t)
    return out


def pct(vals, p):
    if not vals:
        return 0
    s = sorted(vals)
    return s[min(len(s) - 1, int(round(p / 100 * (len(s) - 1))))]


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("outdir")
    ap.add_argument("--mode", default="auto", choices=["auto", "light", "standard", "full"])
    ap.add_argument("--frames", type=int, help="key frames to extract (light default 24; standard/full default 1 per second)")
    ap.add_argument("--scene", type=float, default=0.30, help="cut threshold (lower = more cuts)")
    ap.add_argument("--page-step", type=int, default=1, help="full mode: put every Nth frame on the pages (1 = all)")
    ap.add_argument("--width", type=int, default=360, help="full mode: width of saved frames")
    a = ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("ffmpeg/ffprobe not found. Install FFmpeg first.")

    src, out = Path(a.video), Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    info = probe(src)
    dur, fps = info["duration"], info["fps"]
    mode, why = (choose_mode(info, out, a.width) if a.mode == "auto" else (a.mode, "chosen by user"))
    print(f"Mode: {mode} ({why})", flush=True)

    # key frames
    n_key = a.frames or (24 if mode == "light" else max(12, min(240, int(round(dur)))))
    (out / "frames").mkdir(exist_ok=True)
    times = [round((i + 0.5) * dur / n_key, 3) for i in range(n_key)]
    frames = []
    for i, t in enumerate(times):
        p = out / "frames" / f"frame_{i + 1:03d}_t{t:06.2f}.jpg"
        grab(src, t, p)
        frames.append(p)
    sheet([p for p in frames if p.exists()], out / "sheet.jpg", cols=6 if n_key <= 48 else 8)

    # series
    rows, palette = series(src, 10 if mode == "light" else None)
    step = 1 / 10 if mode == "light" else 1 / fps
    with open(out / "series.csv", "w", encoding="utf-8") as f:
        f.write("frame,time,luma,r,g,b,motion\n")
        for r in rows:
            f.write(f"{r[0]},{round(r[0] * step, 3)},{r[1]},{r[2]},{r[3]},{r[4]},{r[5]}\n")
    motion = [r[5] for r in rows[1:]]

    # cuts
    cuts = detect_cuts(src, a.scene)
    extra = micro_cuts(rows, fps, cuts) if mode != "light" else []
    all_cuts = sorted(cuts + extra)
    (out / "cuts").mkdir(exist_ok=True)
    cut_imgs = []
    for i, t in enumerate(all_cuts[:80]):
        p = out / "cuts" / f"cut_{i + 1:03d}_t{t:06.2f}.jpg"
        grab(src, min(t + 0.05, max(dur - 0.05, 0)), p, width=360)
        cut_imgs.append(p)
    sheet([p for p in cut_imgs if p.exists()], out / "cuts.jpg")
    bounds = [0.0] + all_cuts + [dur]
    shots = [round(bounds[i + 1] - bounds[i], 3) for i in range(len(bounds) - 1) if bounds[i + 1] > bounds[i]]

    # full: every frame on disk, pages, per-shot sheets
    full = None
    if mode == "full":
        fa = out / "frames_all"
        fa.mkdir(exist_ok=True)
        print("Saving every frame...", flush=True)
        sh(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", f"scale={a.width}:-2", "-fps_mode", "passthrough",
            "-q:v", "4", str(fa / "f_%05d.jpg")])
        all_files = sorted(fa.glob("f_*.jpg"))
        picked = all_files[::max(1, a.page_step)]
        per_page, pages, index = 48, out / "pages", []
        pages.mkdir(exist_ok=True)
        for pi in range(math.ceil(len(picked) / per_page)):
            chunk = picked[pi * per_page:(pi + 1) * per_page]
            pth = pages / f"page_{pi + 1:03d}.jpg"
            sheet(chunk, pth, cols=8, width=180)
            f0, f1 = int(chunk[0].stem[2:]) - 1, int(chunk[-1].stem[2:]) - 1
            index.append({"page": pth.name, "first_frame": f0, "last_frame": f1,
                          "from_s": round(f0 / fps, 3), "to_s": round(f1 / fps, 3)})
        (out / "pages.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
        sd = out / "shots"
        sd.mkdir(exist_ok=True)
        for si in range(len(bounds) - 1):
            a0, a1 = int(bounds[si] * fps), max(int(bounds[si] * fps) + 1, int(bounds[si + 1] * fps))
            seg = all_files[a0:a1]
            if seg:
                k = max(1, len(seg) // 12)
                sheet(seg[::k][:12], sd / f"shot_{si + 1:03d}_t{bounds[si]:06.2f}.jpg", cols=6, width=180)
        size = sum(p.stat().st_size for p in fa.glob("*.jpg")) / 2**20
        full = {"frames_saved": len(all_files), "disk_mb": round(size, 1), "pages": len(index),
                "page_step": a.page_step, "per_page": per_page}

    timing = animation_timing(motion) if mode != "light" else None
    peaks = sorted(rows[1:], key=lambda r: -r[5])[:6]
    result = {
        "source": src.name, "mode": mode, "mode_reason": why, "format": info,
        "key_frames": {"count": len(frames), "times": times},
        "measured_frames": len(rows), "measured_every": "frame" if mode != "light" else "0.1 s",
        "shots": {"count": len(shots), "cuts_scene_filter": cuts, "cuts_motion_spikes": extra,
                  "mean_s": round(sum(shots) / len(shots), 2) if shots else dur,
                  "min_s": min(shots) if shots else dur, "max_s": max(shots) if shots else dur,
                  "cuts_per_minute": round(len(all_cuts) / dur * 60, 1) if dur else 0},
        "motion": {"median": pct(motion, 50), "p90": pct(motion, 90),
                   "peaks": [{"t": round(r[0] * step, 3), "motion": r[5]} for r in peaks],
                   "note": "mean abs luma change between measured frames on a 36x64 thumbnail; 0-3 calm, 3-10 moving, >10 cut/flash/whip"},
        "animation_timing": timing,
        "light": {"mean_luma": round(sum(r[1] for r in rows) / len(rows), 1) if rows else None},
        "palette_top10": palette,
        "full": full,
        "audio": audio_stats(src) if info["has_audio"] else None,
    }
    (out / "analysis.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    s, m = result["shots"], result["motion"]
    md = [f"# Video analysis: {src.name}", "",
          f"- Mode: **{mode}** ({why})",
          f"- Format: {info['width']}x{info['height']}, {fps} fps, {dur} s (~{info['frames_est']} frames); measured {len(rows)} frames ({result['measured_every']})",
          f"- Key frames: {len(frames)} -> `frames/`, `sheet.jpg`",
          f"- Shots: {s['count']} ({len(cuts)} scene cuts at {a.scene} + {len(extra)} motion spikes), mean {s['mean_s']} s, min {s['min_s']} s, max {s['max_s']} s, {s['cuts_per_minute']} cuts/min -> `cuts.jpg`",
          f"- Motion: median {m['median']}, p90 {m['p90']}; biggest at " + ", ".join(f"{p['t']}s" for p in m["peaks"])]
    if timing:
        md.append(f"- Animation timing: {int(timing['unchanged_frame_ratio'] * 100)}% of frames unchanged -> {timing['feel']}; "
                  f"longest hold {timing['longest_hold_frames']} frames; common holds {timing['common_hold_lengths']}")
    md += [f"- Mean brightness: {result['light']['mean_luma']} / 255",
           "- Palette: " + " ".join(f"{c['hex']} ({int(c['share'] * 100)}%)" for c in palette[:8])]
    if full:
        md.append(f"- Every frame saved: {full['frames_saved']} -> `frames_all/` ({full['disk_mb']} MB); "
                  f"{full['pages']} pages of {full['per_page']} -> `pages/` (index `pages.json`); one sheet per shot -> `shots/`")
    if result["audio"]:
        au = result["audio"]
        md.append(f"- Audio: {au['integrated_lufs']} LUFS, peak {au['true_peak_dbfs']} dBFS, LRA {au['loudness_range_lu']} LU, "
                  f"{au['pauses_over_0_25s']} pauses > 0.25 s (mean {au['pause_mean_s']} s)")
    md += ["", "Limits: soft transitions (whip, zoom-through, blur) may not register as cuts; palette is from tiny thumbnails; "
           "LOOK at sheet.jpg, cuts.jpg (and shots/, pages/ in full mode) before concluding anything about style."]
    (out / "analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def audio_stats(path):
    out = sh(["ffmpeg", "-v", "info", "-i", str(path), "-vn", "-af",
              "ebur128=peak=true,silencedetect=noise=-35dB:d=0.25", "-f", "null", "-"]).stderr
    lufs = re.findall(r"I:\s+(-?[0-9.]+) LUFS", out)
    peak = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", out)
    lra = re.findall(r"LRA:\s+([0-9.]+) LU", out)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[0-9.]+)", out)]
    durs = [float(x) for x in re.findall(r"silence_duration: ([0-9.]+)", out)]
    return {"integrated_lufs": float(lufs[-1]) if lufs else None,
            "true_peak_dbfs": float(peak[-1]) if peak else None,
            "loudness_range_lu": float(lra[-1]) if lra else None,
            "pauses_over_0_25s": len(durs),
            "pause_mean_s": round(sum(durs) / len(durs), 2) if durs else 0,
            "pauses": [{"start": round(s, 2), "dur": round(d, 2)} for s, d in zip(starts, durs)][:200]}


if __name__ == "__main__":
    main()
