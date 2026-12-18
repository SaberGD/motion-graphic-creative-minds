---
name: saber-group-cartoon-short
description: Saber Group Cartoon Short. Turns an Arabic or English voice recording into a finished vertical (9:16) cartoon short - 2D bean-head character cards inside an inked, painted 3D world (three.js in headless Chromium, no GPU), word-timed captions, a synthesized music bed and sound effects. Use when the user has a voiceover or script and wants a short cartoon story video in this inked 2D-in-3D look, or says Saber Group cartoon, cartoon short kit or cartoon-audio-short.
---

# Saber Group Cartoon Short

## Saber Group rules for this copy (read first)
- **Voice:** before the voice step ask the client: ElevenLabs (paid, give an estimate) or a free voice (edge-tts Egyptian / Kokoro) or their own recording. Make it with the `saber-group-voice` skill, save it as `voice.mp3` and run `timing.py voice.mp3 script.txt --out work`. Never pick a paid engine without the client's yes.
- **No watermark or signature** on the video: no handle, logo, channel name or credit line in the picture. The video is the client's.
- **End card only if the client asks**: Saber Group card or the client's brand, as in `saber-group-video-studio`.
- **Plain MP4 export.** Never run `premiere_tags.py` or a "premiere" build step; no fake editor metadata.
- One render at a time; check facts and numbers before the voice; no installs or paid calls without a yes.

Audio in, vertical cartoon short out. Read `README.md` first.

| Path | What it is |
|---|---|
| `engine/` | renderer: world helpers, cards, ink pass, lens blur, grade (`main.js`), painted textures (`paint.js`), cast drawing (`roman.js`), motion helpers (`motion.js`) |
| `example/soldier/` | worked example: `story.js` shot plan + `audio.py` cue table |
| `tools/` | `setup.sh` (new project), `timing.py` (word timings), `render.mjs` (frames), `sheet.py` (contact sheets), `finish.sh` (encode + QA) |

## Steps
1. New project outside the skill: `bash tools/setup.sh ~/shorts/my-short` (on Windows do the same steps by hand).
2. Word timings: `python3 timing.py voice.mp3 script.txt --out work` (Arabic punctuation, tashkeel and [tags] handled).
3. Write the shot plan in `story.js` like `example/soldier/story.js`: one clear event per line, camera always moving.
4. Render frames with `tools/render.mjs`, check a contact sheet with `tools/sheet.py`, then `tools/finish.sh` to encode and QA.
5. Arabic text: use `drawText` / `carvedText` / `signCanvas` from `engine/paint.js` so letters stay joined.

Needs Node + Playwright Chromium, Python 3.12 with numpy and Pillow, FFmpeg. Ask before installing anything.
Licences: three.js (MIT), toon.ts (MIT, see vendor/), Lalezar font (SIL OFL).
