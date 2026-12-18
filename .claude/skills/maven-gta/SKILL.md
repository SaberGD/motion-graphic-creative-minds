---
name: maven-gta
description: Maven's GTA-style 3D cartoon shorts in the original "Coastal City" (Blender 5.2 EEVEE, 9:16) - deadpan second-person chain-reaction stories like "One Kick", plus GTA VI lore/secrets/Easter-egg/theory shorts re-enacted in the city, with script writing in English and Arabic (with ElevenLabs delivery tags), voice and word timing, a rigged cast of eight on arcade, marina and pool sets, can floods and other effects, real SFX, captions and a -14 LUFS master. Use it whenever the user (Maven) says gta kit, gta style, coastal city, One Kick, asks for a new short in this city, a script for one (English or Arabic), a GTA 6 / GTA VI lore, secret, Easter egg, theory or "things you missed" script, or wants to change the kit.
---

# Maven GTA (Coastal City)

## Saber Group rules for this copy (read first)
- **Voice:** before the voice step ask the client: ElevenLabs (paid, give an estimate) or a free voice (edge-tts Egyptian / Kokoro) or their own recording. Make it with the `saber-group-voice` skill, save it as `vo/voice.wav` with `"engine": "file"`, then `voice.py`. Never pick a paid engine without the client's yes.
- **No watermark or signature** on the video: no handle, logo, channel name or credit line in the picture. The video is the client's.
- **End card only if the client asks**: Saber Group card or the client's brand, as in `saber-group-video-studio`.
- **Plain MP4 export.** Never run `premiere_tags.py` or a "premiere" build step; no fake editor metadata.
- One render at a time; check facts and numbers before the voice; no installs or paid calls without a yes.

Made by Maven (YouTube @maveniqq, Instagram @maven.iqq) and shared free. It is an original seaside cartoon city, not any game's assets or names.

The format: a tiny everyday problem meets an overreacting specialist, the result rolls across the city picking up victims, then come a silent stare-down, an ironic reversal and a one-line callback. One line is one shot.

**Read `references/scripts.md` before writing anything** (the formula, rules, word budgets, tags, Arabic, hook bank).

**Two formats:**
- **Chain reaction** (One Kick): an original story, `references/scripts.md`.
- **GTA VI lore and secrets**: real facts about the game, acted out by our own cast. Read `references/lore.md` (formulas A secret / B three you missed / C theory / D lore in 30, the copyright and truth rules, the Arabic names) and `references/gta6-facts.md` (a dated fact bank with tiers R/P/C/T). **Search the web again before every lore script.** The game came out on 2026-11-19 and the finds change daily. The pictures are always Coastal City: never game footage or logos, and never a redraw of Lucia, Jason or other GTA characters.

## What's inside
- `city/`: the kit and engine.
  - `asset_kit/out/Coastal-City-Asset-Kit.blend`: 8 rigged characters, 3 sets, 6 props.
  - `engine.py`: one import for a new short.
  - `soda_demo/`, `soda_full/`: One Kick at 10 s and 29 s (the reference implementation).
  - `coffee/`, `delivery/`, `mission/`: older shorts with more sets (roadster, bakery, market, drawbridge, water taxi, pickup, tunnel).
- `scripts/`: `new.py`, `voice.py`, `build.py`, `finish.py`, `probe.py`.
- `template/`: a working 6 s short (Juno walks up and presses), plus English and Arabic script forms.
- `examples/`:
  - `one-kick-en.md` (the 29 s English script and beat table) and `one-kick-ar.md` (fusha, plus an Iraqi variant).
  - Lore examples: `gta6-mast-egg-en.md` and `gta6-mast-egg-ar.md` (with Iraqi), and `gta6-three-missed-en.md` (EN and AR).
- `references/`:
  - `scripts.md`: writing in English and Arabic.
  - `lore.md`: GTA VI lore and secrets formats.
  - `gta6-facts.md`: the fact bank, with tiers and sources.
  - `kit.md`: cast, sets and coordinates, props.
  - `engine.md`: API.
  - `production.md`: cameras, timing, sound list, captions, lessons.
- `fonts/`: Lalezar, for Arabic captions.

## Commands
```
S = <this skill's folder>/scripts      (Python 3.10+; on Windows `py -3`, elsewhere `python3`)
python $S/new.py <project folder> [--lang en|ar]
python $S/voice.py <project folder>            # voice + vo/timing.json, prints every word with its frame
python $S/build.py <project folder> previews   # bake + one still per shot -> check/previews.jpg
python $S/build.py <project folder> render     # all frames (background it; --from N resumes)
python $S/finish.py <project folder>           # picture + sound effects + captions + -14 LUFS -> <slug>.mp4
python $S/probe.py arcade|marina|pool [--near X Y R]   # real coordinates before placing cameras/paths
```

**Setup on a new computer (do this once, before the first short):**
- **A computer, not a phone:** Blender renders real 3D. 30 s of film is about 900 frames, roughly 25 minutes.
- **Blender 5.2** (free, blender.org). If it isn't in the default Windows folder or on PATH, set `GTA_BLENDER`.
- **ffmpeg** and **ImageMagick** (`magick`, for the preview sheet) on PATH.
- **Word timing:** whisper.cpp (`GTA_WHISPER` = whisper-cli, `GTA_WHISPER_MODEL` = a ggml model such as
  large-v3-turbo), or simply `pip install faster-whisper` and the scripts use it.
- **Voice:** a recording or an ElevenLabs take (`"engine": "file"`), or free draft voices with `pip install edge-tts`
  (`"engine": "edge"`; Arabic `ar-SA-HamedNeural` or `ar-IQ-BasselNeural`). Kokoro is optional (`GTA_KOKORO_PY`, `GTA_KOKORO_SAY`).
- **Sound effects (optional):** a real-sfx style mixer (`GTA_REAL_SFX`) and a sound library folder (`GTA_SFX_LIB`).
  Without them `finish.py` still makes the film with voice, picture, captions and the -14 LUFS master.
- Check each tool once and tell the user what is missing before building anything.

Override any tool path with the `GTA_*` env vars (see `scripts/common.py`).

## Workflow
1. **Script.** Use the formula in `references/scripts.md`, or for lore, research first and then use `references/lore.md`. Lore scripts add a Claims table (claim, tier, two sources, date).
   - Write in English or Arabic (simple fusha by default; Iraqi only when asked), with ElevenLabs tags in English brackets and never whisper tags.
   - Write the beat table: line → set → who/props → picture, with NEW marking anything the kit can't show yet. Check every noun against `references/kit.md`.
   - Budget about 3.1 English or 2.4 Arabic words per second, plus about 25% for pauses and tags.
   - Show the user the script before voicing, unless they wrote it.
2. **Project.** Run `new.py`, then put the script in `script.md` under "## Voiceover".
3. **Voice.**
   - A recording or ElevenLabs take: drop it at `vo/voice.mp3` and set `"engine": "file"`.
   - English drafts: Kokoro `am_onyx` at speed 1.1.
   - Arabic drafts: Edge `ar-SA-HamedNeural` (or `ar-IQ-BasselNeural`).
   - Ask before spending ElevenLabs credits. `voice.py` prints every word with its frame.
4. **Timeline.** In `timeline.json`, set `frames` (voice + 1–1.5 s), one shot per line, events keyed to words (action on the word), and a camera per shot. Follow `references/production.md`: faces not backs, action in profile, never inside walls.
5. **Build.** `build.py`'s `perform()` holds the story: start from the template and lift helpers from `city/soda_full/build_full.py`. Then:
   - Run `build.py previews` and look at `check/previews.jpg`.
   - Add frames for every action moment, then fix and repeat until every shot reads.
   - Don't render until the previews are right.
6. **Render** in the background (about 1.7 s/frame).
7. **Sound and finish.** Key `cues.json` to frames or words, using the recordings table in production.md.
   - Real recordings only. Download from Mixkit if something is missing, then report it.
   - No sample more than twice (except one-source footsteps). No music.
   - Run `finish.py`, then earshot `timeline` on the MP4.
8. **Deliver.** Send `<slug>.mp4` with the length, LUFS/dBTP, the shot list, sounds added, what needs a human listen, and the size of `out/frames` (deletable).

## Rules
- **Cold open** inside the action. The narrator is flat and second-person. Pictures carry the joke.
- **On screen:** only the captions. No extra text, numbers or handle, and no CTA unless asked.
- **Engine and kit changes:** keep the kit original: no real game's models, names or logos.
