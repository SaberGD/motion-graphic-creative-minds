---
name: maven-counting-light
description: Maven Counting Light, by Maven (@maven.iqq). Makes silent, text-led Quran data reels in the "counting light" style. Each one is a 9:16 navy night with fog, god rays and dust. A dot grid's light flies as sparks into gold and blue odometer counters that land equal, short by one, or at zero. Lens rings and blur-to-sharp English and Arabic headings carry the story, and an Uthmani verse with its translation and reference is the proof. Sound is real Mixkit SFX mastered to -14 LUFS with a plain MP4 export. Use it whenever the user asks for a counting light / "114 = 114" style reel, a Frames-of-Quran-like data reel, a Quran numbers or statistics Short, a Maven Counting Light video, or a new fact in this style, even if they only paste a fact or a reel link.
---

# Maven Counting Light

## Saber Group rules for this copy (read first)
- **Voice:** this kit is silent (text + SFX). If the client wants narration, make it with `saber-group-voice` and add it in the mix.
- **No watermark or signature** on the video: no handle, logo, channel name or credit line in the picture. The video is the client's.
- **End card only if the client asks**: Saber Group card or the client's brand, as in `saber-group-video-studio`.
- **Plain MP4 export.** Never run `premiere_tags.py` or a "premiere" build step; no fake editor metadata.
- One render at a time; check facts and numbers before the voice; no installs or paid calls without a yes.

A story file (`web/story.js`) declares the beats as data: headings, counters, a dot grid, focus rings, the verse and
the close. The engine (`web/light.js`) draws every frame on a 2D canvas as a pure function of time. `render.mjs`
renders it in parallel headless-Chromium workers. `build.py` mixes real SFX with the real-sfx skill, masters to
-14 LUFS / -1.8 dBTP and writes a plain MP4, the SFX track and a cover.

Start from `examples/basmala-114`, the approved 20 s demo "114 = 114" (2026-11-29). The style analysis is in
[references/style.md](references/style.md).

## Commands (this PC)
```
K = C:/Users/Orbit/.claude/skills/maven-counting-light      # source repo: D:/reels/maven-counting-light (install.py)
py -3.12 $K/scripts/new.py D:/reels/<slug> [--from basmala-114|blank] [--title "..."]
py -3.12 $K/scripts/build.py D:/reels/<slug> stills              # one still per beat -> out/check/sheet.jpg
py -3.12 $K/scripts/build.py D:/reels/<slug> stills 8.2,12.95    # chosen moments
py -3.12 $K/scripts/build.py D:/reels/<slug> all                 # render -> sound -> export -> out/check/final.jpg
py -3.12 $K/scripts/build.py D:/reels/<slug> render | sound [--critique] | export | check
```
- Live preview: open `web/index.html?play` (loops) or `?t=12.5` (one moment) in the browser pane.
- A 20 s film renders in about 5 minutes with 6–7 workers (`--workers N`). If an encoder crashes, the renderer redoes that segment.
- It relies on node + Playwright in the skill folder (`npm ci`, `npx playwright install chromium`), ffmpeg/ffprobe,
  Pillow, the real-sfx skill (`MAVEN_REAL_SFX`), and the shared library for `LIB:` cues (`MAVEN_SFX_LIB`).

## Workflow
1. **Fact.** Pick a count with a turn: two numbers land equal, one is missing, one comes twice, or one is zero. Check it
   against a named corpus and write the source into `project.json`. Read [references/facts.md](references/facts.md)
   first: viral word-count claims often depend on a hand-picked method. If you can't reproduce a number, don't use it.
2. **Project.** Run `new.py`. Use `--from basmala-114` for the missing/twice form and `--from blank` for the
   two-counter race.
3. **Beats.** Edit `web/story.js` ([references/story-api.md](references/story-api.md)).
   - Lay out 3–6 s per beat: hook claim → method (the grid) → count → turn → verse as proof → equality / close.
   - Use one line of English and one of Arabic per beat, the English under ~38 characters.
   - Gold is the subject and blue is the comparison. Never add a third accent.
   - Copy verse text from Tanzil or Quran.com, never retype it.
4. **Look.** Run `build.py stills`, then read `out/check/sheet.jpg` at full size.
   - Check for tashkeel touching the caps, lines wider than about 480 px, and text in the bottom 30 % other than the verse.
   - Check that the counter values are right at each beat and that frame 0 reads as a cover.
5. **Sound.** Edit `cues.json` ([references/sound.md](references/sound.md)). Key each cue to a timeline mark
   (`"at": "focus2_echo"`), so retiming the story moves the sound with it.
   - Use a chime on each reveal, air into each heading, ticks while counting, and a bell plus a soft drum on the payoff.
   - Keep the sea bed at -54. Use no file more than twice.
6. **Build.** Run `build.py all`.
   - Check `out/check/final.jpg`, then run earshot `timeline` on the MP4.
   - Report the loudness and true peak from `out/report.json`, plus the sync, and say what still needs a human listen.
7. **Deliver** to the project folder:
   - `<title>.mp4`: 1080x1920, 30 fps, plain H.264 + AAC (no editor tags).
   - `<title> - sfx track.wav`.
   - `cover.jpg`: the payoff frame, because frame 0 is quiet.
   - `out/picture.mp4` can be deleted.

## Rules
- Facts must be checkable: every verse carries its reference, and the counting method is stated when it matters.
- Never use the reference channel's name, logo or its specific facts. The closing star is an original mark.
- Keep the Maven credit in the kit. The Maven end card (`brand.endcard`, [brand/BRAND.md](brand/BRAND.md)) is opt-in;
  the film has no watermark by default.
- This kit is private Maven production material. The sounds (Mixkit licence) and Garamond (Monotype) must not be
  redistributed. See `install.py --zip --public` to make a shareable copy.
- Don't change the engine for one film. Use the story's `under` / `draw` hooks, then fold anything reusable back into
  the repo and reinstall.
