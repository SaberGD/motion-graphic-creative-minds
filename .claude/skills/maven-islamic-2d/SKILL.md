---
name: maven-islamic-2d
description: Maven Islamic 2D Style, by Maven (@maven.iqq). Makes narrated Arabic Islamic story reels in flat painted 2D. Gradient-lit sets (a desert at sunset going to night, a rainy night lane, a lamplit arcade) hold faceless puppet people and animals. Warm lamplight plays against a cool night, with rain, dust, smoke and god rays, and the camera pushes in slowly. Captions come from the narration, the story's key words appear as big vowelled quotes, and a title card shows the title and its source (no watermark). The voice is a draft TTS or your own recording, with real Mixkit SFX ducked under it, a -14 LUFS master and a plain MP4 export. Use it whenever the user asks for an Islamic 2D reel, a hadith or seerah-style story Short, a story of the righteous, an abyat-like narrated story video, the "Islamic 2D style", or sends a story, a hadith or a voiceover for this style, even if they only paste the text.
---

# Maven Islamic 2D

## Saber Group rules for this copy (read first)
- **Voice:** before the voice step ask the client: ElevenLabs (paid, give an estimate) or a free voice (edge-tts Egyptian / Kokoro) or their own recording. Make it with the `saber-group-voice` skill, then `build.py <project> voice record vo.wav`. Never pick a paid engine without the client's yes.
- **No watermark or signature** on the video: no handle, logo, channel name or credit line in the picture. The video is the client's.
- **End card only if the client asks**: Saber Group card or the client's brand, as in `saber-group-video-studio`.
- **Plain MP4 export.** Never run `premiere_tags.py` or a "premiere" build step; no fake editor metadata.
- One render at a time; check facts and numbers before the voice; no installs or paid calls without a yes.

`script.json` holds what is said and `web/story.js` holds what is seen.
- `voice.py` turns the script into narration (a draft voice or your own recording) and line and caption times
  (`web/voice.js`).
- The engine (`web/islamic2d.js`) draws every frame on a 2D canvas as a pure function of time. Every time in the story
  is a voice mark (`'L3c2+0.4'`), so a new recording retimes the whole film.
- `render.mjs` renders it in parallel headless-Chromium workers.
- `build.py` mixes real SFX under the voice with the real-sfx skill, masters to -14 LUFS / -1.8 dBTP, and writes a
  plain MP4, the SFX track and a cover.

Start from `examples/thirsty-dog`, the 28 s demo "رجلٌ سقى كلبًا" (Sahih al-Bukhari 2363, 2026-11-29). The style
analysis is in [references/style.md](references/style.md).

## Commands (this PC)
```
K = C:/Users/Orbit/.claude/skills/maven-islamic-2d            # source repo: D:/reels/maven-islamic-2d (install.py)
py -3.12 $K/scripts/new.py D:/reels/<slug> [--from thirsty-dog|blank] [--title "..."]
py -3.12 $K/scripts/build.py D:/reels/<slug> voice tts                 # draft narration (edge-tts, online)
py -3.12 $K/scripts/build.py D:/reels/<slug> voice record my-voice.wav # your recording -> line + caption times
py -3.12 $K/scripts/build.py D:/reels/<slug> stills                    # two stills per shot -> out/check/sheet.jpg
py -3.12 $K/scripts/build.py D:/reels/<slug> all                       # render -> sound -> export -> out/check/final.jpg
py -3.12 $K/scripts/build.py D:/reels/<slug> render | sound [--critique] | export | check
```
- Live preview: open `web/index.html?play` (loops) or `?t=12.5` (one moment) in the browser pane.
- A 28 s film renders in about 6–7 minutes with 6 workers.
- It relies on:
  - node + Playwright in the skill folder (`npm ci`, `npx playwright install chromium`);
  - ffmpeg/ffprobe and Pillow;
  - the real-sfx skill (`MAVEN_REAL_SFX`);
  - edge-tts (draft voices) and whisper.cpp (`WHISPER_CLI`, `WHISPER_MODEL`) for your own recordings.
  `scripts/doctor.py` checks all of it.

## Workflow
1. **Story.** Pick one short, authentic story and read [references/facts.md](references/facts.md) first.
   - Name the source (collection + number) and copy any on-screen quote exactly, with tashkeel, from sunnah.com,
     dorar.net or Tanzil.
   - Never draw a prophet or an angel, and keep every person faceless.
2. **Project.** Run `new.py`: `--from thirsty-dog` for a desert story, `--from blank` for the rainy night lane and
   the lamplit room.
3. **Script.** Edit `script.json`. Write one line per breath: `say` is spoken, `cap` is the captions split by `|`.
   Use `cap: ""` on lines whose words appear as a quote. Aim for 20–45 s of voice.
4. **Voice.** If the user sent a voiceover, run `voice record FILE`. Otherwise run `voice tts` for a draft to time
   against, and say plainly that it is a draft TTS voice to replace before posting.
5. **Shots.** Edit `web/story.js` ([references/story-api.md](references/story-api.md)).
   - Use one shot per line or caption. Cut wide → medium → close-up within a set, and cross-fade when the time or
     place changes.
   - Push in slowly on every shot. Keep the feet about 70 % down and the top calm for quotes.
   - Something always moves: dust, rain, smoke, a flame, panting.
   - Show 1–3 quotes (the story's own words), each while its line is spoken, and close on the title card with the source.
6. **Look.** Run `build.py stills` and read `out/check/sheet.jpg`, then crop close-ups at full size. Check:
   - hands, props and mouths meet (a pour lands in the mouth, a hand holds the rope);
   - nothing pokes through a wall or the well;
   - captions sit clear of faces and feet;
   - the Arabic shapes correctly with its tashkeel.
7. **Sound.** Edit `cues.json` ([references/sound.md](references/sound.md)). Use one bed, foley where the picture
   touches something, an air swell under each quote and a swoosh on the card. Use no music or instruments by default,
   and no file more than twice.
8. **Build.** Run `build.py all`.
   - Check `out/check/final.jpg`, then run earshot `timeline` on the MP4.
   - Report the loudness and true peak from `out/report.json`, and say what still needs a human listen.
9. **Deliver** to the project folder:
   - `<title>.mp4`: 1080x1920, 30 fps, plain H.264 + AAC (no editor tags).
   - `<title> - sfx track.wav`.
   - `cover.jpg`.
   - `voice/voice.wav`.

## Rules
- Use authentic sources only. Label a weak or circulated story as such in the post, as the reference did.
- Never use the reference channel's name, logo, characters or stories. The 8-point star mark is Maven's own.
- Keep the Maven credit in the kit. The film closes on the Maven title card ([brand/BRAND.md](brand/BRAND.md)), and
  there is no watermark during the story.
- This kit is private Maven production material. The Mixkit sounds must not be redistributed as files; use
  `install.py --zip --public` to make a shareable copy without them. The fonts are OFL.
- Don't change the engine for one film. Draw the special parts in the story's `draw`, then fold anything reusable
  (a new set, prop or animal) back into `engine/islamic2d.js` and reinstall.
