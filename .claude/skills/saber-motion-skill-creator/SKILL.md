---
name: saber-motion-skill-creator
description: Saber Group's motion-video builder and skill maker. Analyses any motion-graphics or cartoon reference video (split into a chosen number of key frames, cuts, pace, palette, motion, loudness) and its voice (dialect, pace, tone, explanation and storytelling style), then designs original characters and elements for the user's own story, draws them in code, self-reviews and improves them, gets the user's approval, builds and renders the story as an MP4, and can package the approved style as a new reusable skill. Asks which tools to use at each step (code-drawn vs Codex vs Higgsfield images; ElevenLabs vs free voices vs own recording) and reports every decision, reference and tool. Use when the user says saber motion, "حلل الفيديو ده", "اعمل قصة شبه ده", "عاوز ستايل زي ده", "اعمل شخصيات للقصة", "حوّل الستايل ده لمهارة", or sends a reference video and a story idea, even without naming the skill.
---

# Saber Motion Skill Creator

## Saber Group rules for this copy (read first)
- **Voice:** before the voice step ask the client: ElevenLabs (paid, give an estimate) or a free voice (edge-tts Egyptian / Kokoro) or their own recording. Make it with the `saber-group-voice` skill, put the result in `PROJECT/05-voice/` (vo.wav + words.json) and continue at Stage 6. Never pick a paid engine without the client's yes.
- **No watermark or signature** on the video: no handle, logo, channel name or credit line in the picture. The video is the client's.
- **End card only if the client asks**: Saber Group card or the client's brand, as in `saber-group-video-studio`.
- **Plain MP4 export.** Never run `premiere_tags.py` or a "premiere" build step; no fake editor metadata.
- One render at a time; check facts and numbers before the voice; no installs or paid calls without a yes.

From a reference video (or only an idea in the user's head) to: a measured style, original characters drawn in code, an approved story video, and optionally a new skill that repeats the style.

**Reply in Egyptian Arabic** unless the user writes English. File names and commands stay in English on their own line.

## Files
| Path | Use |
|---|---|
| `scripts/doctor.py` | read-only machine check (ffmpeg, Chrome, Node, whisper, voices). Run first. |
| `scripts/new_project.py PROJECT` | creates stage folders, copies the code kit to `PROJECT/build/`, writes `DIRECTION.md` |
| `scripts/analyze_video.py REF OUT --mode auto` | light / standard / full (every frame): key frames, cuts + hidden cuts, contact sheets, per-shot sheets, frame pages, animation timing, palette, loudness |
| `scripts/analyze_audio.py REF OUT --lang auto` | transcript + word timings + pace + pauses (whisper.cpp or faster-whisper) |
| `scripts/render.mjs page.html out.(png\|jpg\|mp4)` | code → still (`--still t`), contact sheet (`--sheet N`), video (`--fps 30 --audio vo.wav`). No npm installs. |
| `scripts/voice_elevenlabs.py` | ElevenLabs TTS + word timings (paid; key from `.env`, never printed) |
| `templates/kit/character.js` | parametric cartoon character (expressions, poses, walk, talk, blink). Starter: reshape per bible, keep the API |
| `templates/kit/motion.js` | deterministic easing/keys/breathe/blink/talk helpers |
| `templates/cast.js`, `character-sheet.html`, `lineup.html`, `scene.html` | cast data, per-character sheet, cast lineup, a working 9:16 scene with camera + captions |
| `references/style-card.md` | how to turn measurements into a style card |
| `references/voice-card.md` | how to infer dialect, tone, explanation and story structure |
| `references/character-bible.md` | numbers-first style rules, cast template, **review checklist** |
| `references/tools-menu.md` | options per stage, free vs paid, install commands (Mac/Windows) |
| `references/direction-report.md` | template of `DIRECTION.md` — the user-facing record of every decision |
| `references/skillify.md` | turning an approved project into a reusable skill |

Paths below are relative to this skill folder (`SKILL`). Use `python3.12` on this Mac if `python3` is another version; on Windows use `py -3.12`.

## Global rules
- **Approval gates are real stops.** At each ⛔ show the result and wait for the user's answer. Use AskUserQuestion when available; otherwise ask in plain text.
- **Ask, don't assume, at each 🧰 ASK TOOL** (see `references/tools-menu.md`). Offer the recommended option first, say free/paid/local/online. If the user has an alternative to a paid tool, use theirs.
- **No installs, downloads, uploads or online TTS without a yes** (name, source, size). Nothing that costs credits without a cost estimate and a yes.
- **Copy the technique, never the content**: no reuse of the reference's characters, logo, script, music or exact designs. Characters are original and come from the user's story. No real living people or brand mascots as characters unless it is the user's own brand.
- **Look before you claim.** Read the contact sheets and frames as images before describing a style; Read every rendered sheet before showing it. Mark facts as measured vs inferred.
- **Keep `DIRECTION.md` current** at the end of every stage; at the end of the job it lists every decision, reference and tool.
- Secrets (API keys) live only in the project `.env` or environment; never in chat, never in files you show.
- Facts on screen (numbers, history, religion) are verified before render.
- Render one video at a time.

## Stage 0 — Intake and setup
1. `python3 SKILL/scripts/doctor.py` — note what is missing.
2. Ask in one message (skip what is already known):
   - Reference video? (file path, or link → `yt-dlp -o ref.mp4 URL` if installed and the user agrees) — or "no reference, it's in my head".
   - The story/idea they want (or "need ideas").
   - Length (default 30 s), format (default 9:16 1080×1920), language/dialect (default Egyptian).
   - **Analysis depth** — default `auto` (doctor prints the recommended mode for this machine):
     - `light` — 24 key frames (or a number the user gives), measured at 10 fps. Weak laptops, phones/sandboxes.
     - `standard` — 1 key frame per second, **every frame measured** (motion, colour, animation on ones/twos, hidden cuts). 8 GB+ RAM.
     - `full` — standard + **every frame saved and laid out on pages** + one sheet per shot. 16 GB+ RAM; ~25 KB disk per frame (86 s @ 24 fps ≈ 41 MB, ~25 s on an M4 Pro).
     The user may force a mode or a key-frame count (`--frames N`).
3. `python3 SKILL/scripts/new_project.py PROJECT --title "…"` with PROJECT outside the skill (default: `<working dir>/projects/<slug>/`). Copy the reference into `PROJECT/00-reference/`.

## Stage 1 — Analyse the video (skip if no reference)
1. `python3 SKILL/scripts/analyze_video.py PROJECT/00-reference/ref.mp4 PROJECT/01-analysis/video --mode auto` (or `--mode light|standard|full`, `--frames N`). It prints the mode it chose and why.
2. **Look at** `sheet.jpg` and `cuts.jpg` first. Then:
   - standard/full: read `animation_timing` (on ones / twos / holds) and the motion-spike cuts — soft transitions (whip, zoom-through, blur) show up there, not in the scene filter.
   - full: open `shots/` (one sheet per shot) to name every transition, and `pages/` (48 consecutive frames each; `pages.json` maps page → time) **only around cuts, motion peaks and key story moments** — reading every page costs a lot of context; say which pages you studied.
   If cuts look wrong, rerun with `--scene 0.2` (more) or `0.45` (fewer).
3. Write `PROJECT/01-analysis/style-card.md` per `references/style-card.md` (measured vs seen; keep vs drop).
4. ⛔ Show the 5–8 line summary + `sheet.jpg`. Ask: "ده الستايل اللي هنبني عليه؟"

No reference: interview the user into the same card — ask for 3–5 adjectives, then convert each into numbers with them (head ratio, outline, palette, camera, pace). Offer a photo of a hand sketch as input. Same ⛔.

## Stage 2 — Analyse the voice and storytelling (skip if no audio)
1. `python3 SKILL/scripts/analyze_audio.py PROJECT/00-reference/ref.mp4 PROJECT/01-analysis/audio --lang auto`
   - If it reports MISSING: tell the user exactly what to install (from the message + `tools-menu.md` C), or ask them to paste the script.
2. Read `transcript.txt` and `audio-analysis.json`; write `PROJECT/01-analysis/voice-card.md` per `references/voice-card.md`: dialect (with evidence words + confidence), pace, pauses, energy, tone, explanation style, beat map, hook formula.
3. ⛔ Summarise in a few lines and confirm the dialect/tone target for OUR video.

## Stage 3 — Story and script
1. If no idea: offer 10 ideas that fit the style (title, hook line, twist, 2–3 big visual moments, true/legend).
2. Write `PROJECT/02-story/script.txt` in the reference's beat structure and pace (words ≈ w/s × seconds), in the chosen dialect. Add `02-story/beats.md`: | time | line | on-screen event | characters | location |.
3. ⛔ Script approval. If the user already recorded a voice, the words are fixed: never "improve" them.

## Stage 4 — Characters and elements (the core loop)
1. From the story, list every character, location and key prop needed (and why). Write `PROJECT/03-characters/bible.md` per `references/character-bible.md`: global rules in numbers + one block per character.
2. 🧰 **ASK TOOL — reference images**: "أرسم الشخصيات بالكود بنفسي (مجاني ومتوافق مع الأنيميشن) ولا تحب تولّدها بـ Codex / Higgsfield / أداة تانية وتبعتهالي؟" (`tools-menu.md` A). If an external tool: write a prompt pack (`03-characters/prompts.md`: one shared style block + one prompt per character/location), wait for the images in `03-characters/refs/`, then extract proportions/colours from them into the bible. The animatable version is still built in code.
3. Build in code inside `PROJECT/build/`: edit `cast.js` (cast + palette) and reshape `kit/character.js` to the bible (keep the `drawCharacter(spec,state)` API). Add `kit/world.js` for locations/props if needed.
4. Render: `node SKILL/scripts/render.mjs PROJECT/build/lineup.html PROJECT/03-characters/lineup.png` and, per character i, `node SKILL/scripts/render.mjs PROJECT/build/character-sheet.html PROJECT/03-characters/sheet-<name>.png --set SHEET_INDEX=i`. Locations: a still per location.
5. **Self-review**: Read every PNG; run the checklist in `character-bible.md` §4; fix and re-render (max 3 passes). Note what you fixed.
6. ⛔ Show lineup + sheets + locations. Ask for approval per character. Every change request → fix + add a dated rule to the bible's approval log. Loop until approved. Do not animate before this approval.

## Stage 5 — Voice
1. 🧰 **ASK TOOL — voice** (`tools-menu.md` B), matched to the voice card: own recording (best for dialect) / ElevenLabs (paid; key in `.env`; offer to list voices) / edge-tts Egyptian (free online) / local options. Say exactly what must be installed or prepared for each and its size; if nothing is available, tell the user what to download or connect first.
2. Get `PROJECT/05-voice/vo.wav|mp3`. Timings: ElevenLabs gives `*.words.json`; otherwise `analyze_audio.py vo.mp3 05-voice --lang ar` → `words.json`. Spelling from the script, times from the audio.
3. No voice yet? Continue with estimated timings (Arabic ≈ 2.2 w/s) and swap later.

## Stage 6 — Build the story
1. In `PROJECT/build/scene.html` (or one file per scene): set `WORDS` from words.json, `window.__duration`, `SHOTS` (camera keys), and write actors/world per `beats.md`. One clear event per beat, landing 0–3 frames before its stressed word; the camera keeps moving; captions per the style card.
2. Check: `node SKILL/scripts/render.mjs PROJECT/build/scene.html PROJECT/06-renders/sheet.jpg --sheet 12`, Read it: no empty frames, nothing off-screen, text not over faces, hook has action in the first second. Spot-check with `--still t`.
3. ⛔ Show the contact sheet before the full render.
4. Render: `node SKILL/scripts/render.mjs PROJECT/build/scene.html PROJECT/06-renders/final.mp4 --fps 30 --audio PROJECT/05-voice/vo.wav`. Music/SFX per `tools-menu.md` E (use the `sound-effects` skill if installed).
5. Compare: run `analyze_video.py` on `final.mp4` and compare shot length, motion, palette, w/s with the reference; fix big gaps.

## Stage 7 — Report and (optional) new skill
1. Finish `DIRECTION.md`: reference analysis, style decisions, voice decisions, characters and their approval, references built and with what, tools used (free/paid, alternatives), what to install, approvals log.
2. Deliver: MP4 path, duration, project folder, and anything not done or not verified.
3. Offer: "تحب أحوّل الستايل ده لمهارة جديدة باسمك تعمل بيها فيديوهات تانية من غير مرجع؟" → `references/skillify.md`.
