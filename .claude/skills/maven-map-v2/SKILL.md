---
name: maven-map-v2
description: Maven Map v2, by Maven (@maven.iqq). Turns a history or geography script into a vertical map Short in the GeoGlobeTales style. It mixes sharp real-satellite map animation (empires spreading, routes marching, territories clipped to real coastlines, slam-in years, curved serif names) with code-drawn 2D cartoon scenes. Characters blink, talk, change expression, gesture, walk and jump. There are elephants, armies, kings and senators, and painted scenes the camera zooms or whips into with no hard cuts. Real recorded sound effects, -14 LUFS master, plain MP4 export. English with Kokoro voices (Arabic captions are supported by the engine). Use it when the user asks for a Maven Map v2 video, a history map Short with cartoon characters, an empire / war / founding-story map video, or a map video like GeoGlobeTales.
---

# Maven Map v2

## Saber Group rules for this copy (read first)
- **Voice:** before the voice step ask the client: ElevenLabs (paid, give an estimate) or a free voice (edge-tts Egyptian / Kokoro) or their own recording. Make it with the `saber-group-voice` skill, save it as `vo/raw.wav`, then `voice.py <project> --file`. Never pick a paid engine without the client's yes.
- **No watermark or signature** on the video: no handle, logo, channel name or credit line in the picture. The video is the client's.
- **End card only if the client asks**: Saber Group card or the client's brand, as in `saber-group-video-studio`.
- **Plain MP4 export.** Never run `premiere_tags.py` or a "premiere" build step; no fake editor metadata.
- One render at a time; check facts and numbers before the voice; no installs or paid calls without a yes.

A story file (`web/story.js`) declares a camera path over real satellite imagery, map graphics, and cartoon scenes.
Everything is keyed to the words of the voice. The engine draws every frame on the GPU in headless Chromium, at about 40 ms a frame at 60 fps.
- The cast, props and scenes are drawn **entirely in code** (`engine/toon.js`, `engine/cast.js`): ink outlines, flat colour, one cel shade. They stay sharp at any size and need no image generation.
- The example `examples/rome-en` is the approved demo: "Rome started with a murder", 70 s.

## Install
See [README.md](README.md) for dependencies, setup, optional Kokoro voice and sound effects.

- `S = <this skill>/scripts`. Use the Python installation where you installed the skill dependencies. Run the Node renderer through the build script.
- Voice: Kokoro is optional. You can supply your own voice. The default English timing pipeline uses faster-whisper large-v3 on CPU.
- SFX: add your own files to the project and set the sound pools in config.json.

## Workflow
1. **New project**: `python S/new.py <folder> --from rome-en` (or `blank`).
2. **Script**: write `script.txt` (captions) and `script_tts.txt` (the same lines, with numbers spelled out and names spelled phonetically, e.g. "Reemus", "seven fifty-three B.C.").
   - One map idea or one beat per line, about 3 words/s, around 60–70 s.
   - Shape: a paradox hook, then the story in beats, then a one-line payoff that calls back to the hook.
   - Check every fact against a source and list the sources in `SOURCES.md`. Keep legends phrased as legends.
3. **Voice**: `python S/voice.py <folder>` (Kokoro `am_adam` 1.1 by default; `--file` uses your own `vo/raw.wav`).
   - Read `web/timing.json`: check that names were heard right, and count words that repeat ("in", "the", "Rome") for `#n` keys.
4. **Story**: edit `web/story.js`. The API is in `references/story-api-v2.md` (v2, cartoon kit) and `references/story-api.md` (base map calls).
   - Plan it as a beat sheet first: for each line, the map move or the scene, and the one focal item.
5. **Imagery**: `python S/build.py <folder> prep`. Re-run after every camera change.
   - Frames hidden behind a full-screen `stage` are skipped automatically.
   - If it lists more than about 30 patches, add a mid zoom-out key between far-apart close-ups.
6. **Check**: `python S/build.py <folder> stills 1,3.5,...`, then look at `check/sheet.jpg`. Every beat must show:
   - one big readable focal item;
   - labels and years that don't collide with each other or with the caption band (y ≈ 1500);
   - characters that face the action;
   - a sharp map (not soft).
7. **Render**: `python S/build.py <folder> frames 60` (about 3 min for 70 s).
8. **Sound**: `python S/cues.py <folder>` writes cues.json from the picture events and the `cue()` calls. Then run `python S/build.py <folder> final`.
   - There is no music by default. Never use Sneaky Pete in long videos.
   - The voice should stay at least 10 dB above the effects (build prints the margin).
9. **Export**: the `final` build step is the delivery file (plain H.264 + AAC). Do not run the `premiere` step in the Saber Group copy.
10. **Credit** in the description: EOxCloudless 2016 (CC BY 4.0) + Natural Earth. When used, also add AWMC (ODbL) or historical-basemaps (GPL-3.0); see `rights/LICENSES.md`.

## Look rules (approved on the Rome demo, 2026-12-04)
- Start over the region with a strong hook visual (e.g. the whole empire flashing red), never a globe from space.
- The map never sits still: slow pushes on holds, 0.5–1.5 s moves on reveals. Use zoom-through or whip into cartoon scenes; almost no hard cuts.
- **One focal item per beat, big.** No clusters of little stock icons. Years slam in at the top (y 330–400); the caption band stays clear.
- Cartoon scenes show the human moments (a founding legend, a betrayal, a coronation). The map carries geography, scale and time (routes, spreading areas, roads, splits).
- Characters show emotion clearly (mood changes on the word) and keep gestures readable. Violence stays cartoon: swishes and shock faces, no blood.
- Colour: the empire or subject in deep red `#a3162b`, the rival in orange `#e3901e`, the fallen or old in grey, the accent in yellow `#ffd23f`.

## Files
- `engine/`:
  - `map.js`: the globe, camera, base elements and captions. Fixed patch selection; up to 6 detail patches per frame.
  - `v2.js`: years, hero names, areas, flags, stamps, transitions.
  - `toon.js`: the cartoon kit.
  - `cast.js`: 21 ready characters.
  - `fonts/`
  - `kit/`: ui stamps and bubble, crown, 249 flags, 9 historical areas (Roman 117, Abbasid, Umayyad, Ottoman, Mongol, Achaemenid, Babylon, mandates, Sykes-Picot).
- `scripts/`: new, voice (`say.py` + `align.py`), prep, render.mjs, build (prep / stills / frames / final / premiere), cues, mix, sheet.
- `examples/rome-en/`: the full approved demo, with script, TTS spelling, timings, story and sources.
- `templates/`: a blank starter (a map moment, a dive into a scene, a character with a bubble).
- `references/`:
  - `story-api-v2.md`, `story-api.md`
  - `geoglobetales-breakdown.md`: the frame-by-frame study of the 3 reference Shorts.
  - `style.md`, `viral-map-shorts-analysis.md`
- `rights/`: Maven rights + third-party licences. Keep it in every copy.

## Next (planned)
Per-country Pro kits (50–80 countries): a cast, painted scene backgrounds, history areas and a story starter for each.

## Ownership
Maven Map v2 belongs to Maven (Instagram @maven.iqq, YouTube maveniqq). Read `rights/MAVEN-RIGHTS.txt`.
