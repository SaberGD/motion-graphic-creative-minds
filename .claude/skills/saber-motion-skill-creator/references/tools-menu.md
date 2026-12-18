# Tools menu — ask, don't assume

At each stage marked "ASK TOOL" in SKILL.md, offer these options (recommended first), say which are **free / paid / local / online**, and use what the user picks. If the user has an alternative for something paid, use theirs. Run `scripts/doctor.py` first so you only offer what exists or say what must be installed.

## A. Reference images / concept art for characters & locations
| Option | Cost | How |
|---|---|---|
| **Code-drawn by Claude (default)** | free, local | SVG/Canvas from the bible → `render.mjs --still`. Fully editable, consistent, animatable. |
| **Codex (OpenAI)** | user's ChatGPT/Codex plan | Write the prompt pack (one prompt per character + per location, same style block). The user runs Codex, or if a Codex CLI is installed and the user agrees, run it. Save results to `03-characters/refs/`. Use them as look references; the animation still gets built in code. |
| **Higgsfield MCP** (`generate_image`, character sheets) | credits | Only after a cost estimate and the user's yes. Model "auto" unless the user names one. |
| **ChatGPT / Gemini / Midjourney / Dreamina** by the user | user's plan | Give the prompt pack; the user uploads results. |
| **User's own sketch / photo** | free | Ask for a photo of a hand drawing; extract proportions into the bible. |

## B. Voice
| Option | Cost | Needs | Quality notes |
|---|---|---|---|
| **User records it** | free | phone mic, quiet room | Best for Egyptian dialect and authenticity. Give recording tips: 20–30 cm from mic, no echo, read the script at the target w/s. |
| **ElevenLabs** | paid (credits) | `ELEVENLABS_API_KEY` in project `.env` (never in chat), a voice ID | Best TTS for Arabic dialects with v2/v3 models; can clone the user's voice. Use `scripts/voice_elevenlabs.py` (also returns word timings). |
| **edge-tts** | free, online (Microsoft) | `pip install edge-tts` (~1 MB) | Good Arabic voices incl. Egyptian: `ar-EG-SalmaNeural`, `ar-EG-ShakirNeural`. Text is sent to Microsoft: ask first. |
| **Kokoro (kokoro-onnx)** | free, local | `pip install kokoro-onnx` + model files ~350 MB | English mainly; good quality, no Arabic dialects. |
| **Piper** | free, local | `pip install piper-tts` + a voice ~60 MB | Has an Arabic (Jordanian) voice; robotic for storytelling. |
| **macOS `say`** | free, local | built in | Draft/timing only (voice "Majed" Arabic). Never for the final unless the user wants. |
| **Windows SAPI** | free, local | built in | Draft only. |

Voice similarity to the reference: match dialect, pace (w/s), energy and pauses from the voice card. With ElevenLabs pick a voice by labels (gender/age/accent) and tune stability (lower = more expressive), style, speed. Never clone a real person's voice without their consent — the user's own voice is fine.

## C. Transcription (for analysis and word timings)
whisper.cpp (`whisper-cli` + ggml model, local, free) → faster-whisper (pip, local, free) → ElevenLabs Scribe (paid) → the user pastes the script. Whisper often misspells Arabic dialect: **take spelling from the script, times from the audio**.

## D. Rendering
| Option | Notes |
|---|---|
| **This skill's HTML/SVG + `render.mjs` (default)** | No npm installs: uses installed Chrome + ffmpeg + Node 22+. |
| GSAP / Three.js inside the page | allowed if the user agrees to load them (vendor the file locally; no CDN at render time). |
| Remotion, After Effects, Blender | only if the user asks / has them; export the bible + storyboard for that tool instead. |

## E. Music & SFX
Free: user's own, YouTube Audio Library, Pixabay, Mixkit (check licences), synthesized tones. Paid: Epidemic, Artlist, ElevenLabs SFX. If the `sound-effects` skill is installed, use it for the sound pass. Mix: voice on top, music ≈ −16 to −20 dB under voice, final ≈ −14 LUFS.

## Install commands (only after the user's yes; state size)
macOS: `brew install ffmpeg node`, Chrome from google.com/chrome, `brew install whisper-cpp` + model (`ggml-large-v3-turbo` ~1.6 GB or `ggml-small` ~480 MB), `python3.12 -m venv .venv && .venv/bin/pip install edge-tts`.
Windows: `winget install Gyan.FFmpeg OpenJS.NodeJS.LTS Google.Chrome Python.Python.3.12`, then `py -3.12 -m venv .venv` and `.venv\Scripts\pip install edge-tts faster-whisper`.
