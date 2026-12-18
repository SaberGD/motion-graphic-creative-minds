#!/usr/bin/env python3
"""Read-only check of what this machine has for analysis, drawing, rendering and voice.

Installs nothing, prints no secrets (only whether a key variable is set).
Usage: python3 doctor.py [--json out.json]
"""
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr) else ""
    except Exception:
        return ""


def find_chrome():
    env = os.environ.get("CHROME")
    if env and Path(env).exists():
        return env
    cands = {
        "Darwin": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                   "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                   "/Applications/Chromium.app/Contents/MacOS/Chromium"],
        "Windows": [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"],
    }.get(platform.system(), [])
    for c in cands:
        if Path(c).exists():
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        p = shutil.which(name)
        if p:
            return p
    return None


def find_whisper_models():
    roots = [Path.home() / ".cache" / "whisper", Path.home() / ".cache" / "whisper-models",
             Path("/opt/homebrew/share/whisper.cpp"), Path("/usr/local/share/whisper.cpp")]
    found = []
    for r in roots:
        if r.is_dir():
            found += [str(p) for p in r.glob("ggml-*.bin") if "silero" not in p.name and "for-tests" not in p.name]
    return found


def has_module(name):
    import importlib.util
    return importlib.util.find_spec(name) is not None


def find_blender():
    p = shutil.which("blender")
    if p:
        return p
    for c in ["/Applications/Blender.app/Contents/MacOS/Blender"]:
        if Path(c).exists():
            return c
    return None


def main():
    r = {"os": f"{platform.system()} {platform.machine()}", "python": sys.version.split()[0]}
    r["ffmpeg"] = run(["ffmpeg", "-version"]) if shutil.which("ffmpeg") else None
    r["ffprobe"] = bool(shutil.which("ffprobe"))
    node = shutil.which("node")
    r["node"] = run(["node", "--version"]) if node else None
    try:
        major = int((r["node"] or "v0").lstrip("v").split(".")[0])
    except ValueError:
        major = 0
    r["node_ok_for_render"] = major >= 22  # built-in WebSocket used by render.mjs
    sys.path.insert(0, str(Path(__file__).parent))
    from analyze_video import ram_gb  # same detection the analysis uses
    ram, cores, free = ram_gb(), os.cpu_count() or 1, shutil.disk_usage(Path.cwd()).free / 2**30
    r["hardware"] = {"ram_gb": round(ram, 1), "cpu_cores": cores, "free_disk_gb": round(free, 1),
                     "analysis_mode": "full" if ram >= 16 and cores >= 8 and free > 5 else
                                      "standard" if ram >= 8 and cores >= 4 else "light"}
    r["chrome"] = find_chrome()
    r["blender"] = find_blender()
    r["imagemagick"] = bool(shutil.which("magick"))
    r["yt_dlp"] = bool(shutil.which("yt-dlp"))
    r["whisper_cli"] = shutil.which("whisper-cli")
    r["whisper_models"] = find_whisper_models()
    r["faster_whisper"] = has_module("faster_whisper")
    r["voice"] = {
        "elevenlabs_key_set": bool(os.environ.get("ELEVENLABS_API_KEY")),
        "edge_tts": bool(shutil.which("edge-tts")) or has_module("edge_tts"),
        "kokoro_onnx": has_module("kokoro_onnx"),
        "piper": bool(shutil.which("piper")) or has_module("piper"),
        "macos_say": platform.system() == "Darwin" and bool(shutil.which("say")),
    }
    r["can"] = {
        "analyze_video": bool(r["ffmpeg"] and r["ffprobe"]),
        "transcribe": bool((r["whisper_cli"] and r["whisper_models"]) or r["faster_whisper"]),
        "render_code_to_png_mp4": bool(r["chrome"] and r["node_ok_for_render"] and r["ffmpeg"]),
        "generate_voice": any(r["voice"].values()),
    }

    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(r, indent=2), encoding="utf-8")

    def mark(v):
        return "OK " if v else "-- "
    print(f"System: {r['os']}  Python {r['python']}")
    hw = r["hardware"]
    print(f"Hardware: {hw['ram_gb']} GB RAM, {hw['cpu_cores']} cores, {hw['free_disk_gb']} GB free "
          f"-> recommended video analysis mode: {hw['analysis_mode']}")
    for k in ["ffmpeg", "ffprobe", "node", "chrome", "blender", "imagemagick", "yt_dlp", "whisper_cli", "faster_whisper"]:
        print(f"  {mark(r[k])} {k}: {r[k] if r[k] not in (True, False) else ''}")
    print(f"  {mark(r['whisper_models'])} whisper models: {len(r['whisper_models'])}")
    print("Voice:")
    for k, v in r["voice"].items():
        print(f"  {mark(v)} {k}")
    print("Can do:")
    for k, v in r["can"].items():
        print(f"  {mark(v)} {k}")


if __name__ == "__main__":
    main()
