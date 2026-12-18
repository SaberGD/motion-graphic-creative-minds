# Maven Counting Light (Frames Style)

**ماڤن | MAVEN** · a production kit and Claude skill by Maven ([@maven.iqq](https://instagram.com/maven.iqq), YouTube @maveniqq)

Silent, text-led Quran data reels in the "counting light" style:
- a 9:16 navy night with fog, light rays and dust;
- a dot grid whose light flies as sparks into gold and blue odometer counters;
- lens rings, and blur-to-sharp English and Arabic headings;
- an Uthmani verse with its translation and reference as proof;
- real recorded sound effects, a -14 LUFS master and a Premiere 2026-style export.

![the approved demo, one still per beat](references/demo-sheet.jpg)

The approved demo is **"114 = 114"** (20 s). The Quran has 114 surahs and 113 open with the Basmala: At-Tawbah does
not, but An-Naml 27:30 carries a second one, so the count is 114 = 114. It lives in `examples/basmala-114` and
rebuilds from this kit.

## What's inside
| Folder | What |
|---|---|
| `engine/` | `light.js` (the whole look: ground, headings, counters, grid, sparks, focus rings, verse, equality, star, Maven end card) and `index.html` |
| `examples/basmala-114/` | the approved demo as data: `story.js`, `cues.json`, `project.json` |
| `templates/` | a blank story (the two-counter "race" form) with its cues and project file |
| `scripts/` | `new.py` (start a project), `render.mjs` (parallel frame renderer), `build.py` (stills, render, sound, export, check), `doctor.py` (setup check), `premiere_tags.py` |
| `sounds/` | 16 real Mixkit recordings used by the demo plus 4 spares, catalogued in `sounds.json` |
| `fonts/` | Garamond, Amiri and Amiri Quran (licences in `FONTS.md`) |
| `references/` | `style.md` (the analysis), `story-api.md`, `sound.md`, `facts.md`, gallery images |
| `brand/` | Maven branding rules and the end card |

## Set up (once per PC)
```powershell
cd D:\reels\maven-counting-light
npm ci
npx playwright install chromium
py -3.12 scripts\doctor.py
py -3.12 install.py
```
- `doctor.py` checks ffmpeg, node, Playwright, Pillow, the fonts, the sounds and the real-sfx skill.
- `install.py` copies the kit to `~/.claude/skills/maven-counting-light`. The repo is the source of truth, so edit here
  and reinstall.

Environment overrides:
- `MAVEN_REAL_SFX`: the real-sfx skill folder.
- `MAVEN_SFX_PY`: the Python that runs it (default `py -3.12`).
- `MAVEN_SFX_LIB`: the shared library for `LIB:` cues.

## Make a reel, end to end
```powershell
py -3.12 scripts\new.py D:\reels\my-fact --from basmala-114 --title "My fact"
# 1. edit D:\reels\my-fact\web\story.js   (beats, facts, verse)   see references/story-api.md
py -3.12 scripts\build.py D:\reels\my-fact stills     # one still per beat -> out\check\sheet.jpg
# 2. edit D:\reels\my-fact\cues.json      (sound keyed to timeline marks)   see references/sound.md
py -3.12 scripts\build.py D:\reels\my-fact all        # render -> sound -> export -> check
```
`all` runs four steps:
1. **render**: Chromium draws all frames into `out/picture.mp4` (1080x1920, 30 fps) and writes `out/timeline.json`.
2. **sound**: resolves `cues.json` against the timeline and mixes it with real-sfx at -14 LUFS / -1.8 dBTP.
3. **export**: writes `<title>.mp4` with Premiere 2026 tags, `<title> - sfx track.wav`, `cover.jpg` and
   `out/report.json` (loudness and true peak).
4. **check**: `out/check/final.jpg`, one frame a second.

For a live preview, open `web/index.html?play` in a browser, or `?t=12.5` for a single moment.

## Rules of the format
- Every count is checkable: name the corpus and the method, quote the verse exactly with its reference
  (`references/facts.md`).
- Gold is the subject and blue the comparison. Use one English and one Arabic line per beat, 3–6 s per beat, and no
  voiceover.
- Keep the bottom 30 % free for the app UI, except for the verse.
- The reference channel's name, logo and facts are never used.

## Licence notes
This is private Maven production material.
- The `sounds/` files are from Mixkit: free for commercial use, no credit needed, but not to be redistributed as files.
- `GARA.TTF` / `GARAIT.TTF` are Monotype Garamond from Microsoft Office. They are not in git: `doctor.py` copies them from `C:/Windows/Fonts`.
- `py -3.12 install.py --zip out.zip --public` leaves both out (swap in EB Garamond and re-download the Mixkit IDs).
- Amiri and Amiri Quran are OFL.
