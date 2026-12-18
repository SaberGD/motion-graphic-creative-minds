# Maven Islamic 2D Style

**ماڤن | MAVEN** · a production kit and Claude skill by Maven ([@maven.iqq](https://instagram.com/maven.iqq), YouTube @maveniqq)

Narrated Arabic Islamic story reels in flat painted 2D:
- gradient-lit sets, faceless puppet people and animals;
- warm lamplight against a cool night, with rain, dust, smoke and god rays;
- slow camera pushes;
- captions from the narration and big vowelled quotes for the story's own words;
- a title card with the Maven mark;
- real recorded SFX ducked under the voice, a -14 LUFS master and a Premiere 2026-style export.

![the demo, two stills per shot](references/demo-sheet.jpg)

The demo is **"رجلٌ سقى كلبًا"** (28 s), the hadith of the man who gave water to a thirsty dog (Sahih al-Bukhari
2363). It lives in `examples/thirsty-dog` and rebuilds from this kit. Its voice is a draft TTS voice
(ar-SA-HamedNeural): replace it with a real narrator before posting.

## What's inside
| Folder | What |
|---|---|
| `engine/` | `islamic2d.js` and `index.html`. The engine draws the sets (desert sunset → night, rainy night lane, lamplit arcade), people, a dog, a well, props, the atmosphere, the camera, captions, quotes, the title card and the grain |
| `examples/thirsty-dog/` | the demo: `script.json` (narration), `story.js` (shots), `cues.json` (sound), `project.json` |
| `templates/` | a blank story on the rainy night lane and the lamplit room, with its script, cues and project file |
| `scripts/` | `new.py` (start a project), `voice.py` (draft TTS or your recording → line and caption times), `render.mjs` (parallel frame renderer), `build.py` (voice, stills, render, sound, export, check), `doctor.py` (setup check), `premiere_tags.py` |
| `sounds/` | 13 real Mixkit recordings used by the demo plus 5 spares, catalogued in `sounds/sounds.json` |
| `fonts/` | Cairo and Amiri (OFL) |
| `references/` | `style.md` (the analysis), `story-api.md`, `sound.md`, `facts.md` (sources and what may be drawn), the demo sheet |
| `brand/` | Maven branding rules and the title card |

## Set up (once per PC)
```powershell
cd D:\reels\maven-islamic-2d
npm ci
npx playwright install chromium
py -3.12 scripts\doctor.py
py -3.12 install.py
```
- `doctor.py` checks the setup:
  - required: ffmpeg, node, Playwright, Pillow, the fonts, the sounds and the real-sfx skill;
  - optional: edge-tts (draft voices) and whisper.cpp (your own recordings).
- `install.py` copies the kit to `~/.claude/skills/maven-islamic-2d`. The repo is the source of truth, so edit here and
  reinstall.

Environment overrides:
- `MAVEN_REAL_SFX`: the real-sfx skill folder.
- `MAVEN_SFX_PY`: the Python that runs it.
- `MAVEN_SFX_LIB`: the shared library for `LIB:` cues.
- `WHISPER_CLI` / `WHISPER_MODEL`: whisper.cpp, for `voice record`.

## Make a reel, end to end
```powershell
py -3.12 scripts\new.py D:\reels\my-story --from thirsty-dog --title "My story"
# 1. edit D:\reels\my-story\script.json   (what is said: lines + captions)   see references/story-api.md
py -3.12 scripts\build.py D:\reels\my-story voice record D:\path\my-voice.wav    # or: voice tts (draft)
# 2. edit D:\reels\my-story\web\story.js  (shots, quotes, title card)
py -3.12 scripts\build.py D:\reels\my-story stills     # two stills per shot -> out\check\sheet.jpg
# 3. edit D:\reels\my-story\cues.json     (sound keyed to voice and shot marks)   see references/sound.md
py -3.12 scripts\build.py D:\reels\my-story all        # render -> sound -> export -> check
```
`all` runs four steps:
1. **render**: Chromium draws every frame into `out/picture.mp4` (1080x1920, 30 fps) and writes `out/timeline.json`.
2. **sound**: puts the narration under `cues.json`, resolved against the timeline. It mixes them with real-sfx: the
   SFX duck under the speech, at -14 LUFS / -1.8 dBTP.
3. **export**: writes four files:
   - `<title>.mp4` with Premiere 2026 tags;
   - `<title> - sfx track.wav`;
   - `cover.jpg`;
   - `out/report.json` (loudness and true peak).
4. **check**: `out/check/final.jpg`, one frame a second.

For a live preview, open `web/index.html?play` in a browser, or `?t=12.5` for a single moment.

## Rules of the format
- Tell authentic stories with a named source. On-screen quotes are copied exactly, with tashkeel
  (`references/facts.md`).
- Never draw a prophet or an angel. Every person is faceless.
- Use one narrator, one caption phrase at a time, and a quote at the top instead of the caption when the story's own
  words are spoken.
- Use no music or instruments by default: a bed, foley and soft air swells only.
- The reference channel's name, logo, characters and stories are never used.

## Licence notes
This is private Maven production material.
- The `sounds/` files are from Mixkit: free for commercial use, no credit needed, but not to be redistributed as files.
- `py -3.12 install.py --zip out.zip --public` leaves them out; their IDs are in `sounds/sounds.json`.
- Cairo and Amiri are OFL.
- Draft voices come from Microsoft's online neural TTS (edge-tts). Use them for timing; post with a real narrator.
