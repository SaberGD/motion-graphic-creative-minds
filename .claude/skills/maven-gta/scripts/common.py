"""Shared paths and helpers for the maven-gta scripts. Override any tool path with the GTA_* env vars."""
import json
import os
import shutil
import subprocess
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
CITY = SKILL / "city"
FONTS = SKILL / "fonts"
def tool(env, default, *names):
    """A tool path: the GTA_* env var, else the default path if it exists, else the first name found on PATH."""
    if os.environ.get(env):
        return os.environ[env]
    if Path(default).exists():
        return default
    for n in names:
        found = shutil.which(n)
        if found:
            return found
    return default


BLENDER = tool("GTA_BLENDER", r"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "blender")
WHISPER = tool("GTA_WHISPER", r"D:/reels/tools/whisper-cpp/Release/whisper-cli.exe", "whisper-cli", "whisper-cpp")
WHISPER_MODEL = os.environ.get("GTA_WHISPER_MODEL", r"D:/reels/tools/whisper-cpp/models/ggml-large-v3-turbo.bin")
KOKORO_PY = os.environ.get("GTA_KOKORO_PY", r"D:/reels/tools/kokoro/.venv/Scripts/python.exe")
KOKORO_SAY = os.environ.get("GTA_KOKORO_SAY", r"D:/reels/tools/kokoro/say.py")
HF_HOME = os.environ.get("GTA_HF_HOME", r"D:/AI/voicebox/huggingface")
REAL_SFX = Path(os.environ.get("GTA_REAL_SFX", str(Path.home() / ".claude/skills/real-sfx/scripts")))
SFX_LIB = os.environ.get("GTA_SFX_LIB", r"D:/reels/assets-shared/sfx")
# real sound effects need the real-sfx skill and a sound library; without them finish.py makes voice + picture + captions
HAS_SFX = (REAL_SFX / "mix.py").exists() and Path(SFX_LIB).exists()


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, data):
    Path(p).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd)[:300])
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def ffmpeg():
    return shutil.which("ffmpeg") or "ffmpeg"


def ffprobe():
    return shutil.which("ffprobe") or "ffprobe"


def frame_of(t, fps=30):
    return int(round(t * fps)) + 1


def t_of(f, fps=30):
    return (f - 1) / fps
