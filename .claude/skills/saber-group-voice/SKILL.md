---
name: saber-group-voice
description: Saber Group voice-over step for every video skill. Asks the client which voice they want (ElevenLabs paid, a free voice, or their own recording), writes the narration in the right dialect, and makes vo.wav + vo.mp3 + words.json in the format the video skill expects. Use whenever a video needs narration or a voice-over (Arabic Egyptian by default, or English), when the user says ElevenLabs, edge-tts, Kokoro, تعليق صوتي, صوت, voice over, or when another Saber Group video skill reaches its voice step.
---

# Saber Group Voice

One voice step for all the Saber Group video skills. Reply in Egyptian Arabic unless the user writes English.

## 1. Ask the client first (one message)
"الصوت هيبقى إزاي؟"
1. **ElevenLabs** (paid, the best Egyptian dialect). Needs `ELEVENLABS_API_KEY` in the project's `.env`, never in chat. Give an estimate before generating: about 1 credit per character on `eleven_v4` (a 45 s Arabic script ≈ 600–800 characters).
2. **Free voice**: Microsoft Edge TTS (`ar-EG-ShakirNeural` male, `ar-EG-SalmaNeural` female, English `en-US-GuyNeural`...). Needs internet and `pip install edge-tts` (ask before installing). Kokoro (local, English only) if the target skill already has it set up.
3. **Own recording**: the client sends a file (or a take they made on the ElevenLabs website).
Do what the client picks. Never switch to a paid engine on your own.

## 2. Write the narration (Egyptian rules)
Read `references/elevenlabs-arabic-guide.md` before any ElevenLabs job. Short version:
- Write directly in Egyptian dialect and choose an Egyptian voice. No فصحى unless the client asks (Quran, hadith and quotes stay as they are).
- Numbers, dates and symbols as words ("ألفين وستة وعشرين", not 2026). Add تشكيل only on ambiguous words.
- `eleven_v4`: audio tags in English at the start of a line: `[excited]`, `[whispers]`, `[sighs]`, `[laughs]`, `[pause]`. `...` for a thinking pause, `—` for a short cut.
- Settings: stability 0.30–0.55 for stories and dialogue, 0.60–0.85 for calm explainers; similarity 0.75–0.90; style 0–0.20.
- v4 ignores the API speed: speed up with `--tempo` (ffmpeg atempo, 1.1–1.3 for fast Shorts).
- A voice_id comes only from `--list-voices` (or the ElevenLabs MCP `creative_list_voices`) or from the client. Never guess one. Generate each line once; never re-run a paid call to "retry" without saying so.
- If the client already recorded the voice, the words are fixed: copy them exactly into the captions.

## 3. Make the files
`script.txt`: one sentence per line.
```
python3.12 scripts/saber_voice.py --list-voices --search egypt --env PROJECT/.env
python3.12 scripts/saber_voice.py script.txt PROJECT/vo --engine eleven --voice VOICE_ID --tempo 1.15 --env PROJECT/.env
python3.12 scripts/saber_voice.py script.txt PROJECT/vo --engine edge --edge-voice ar-EG-ShakirNeural --rate +8%
python3.12 scripts/saber_voice.py script.txt PROJECT/vo --engine file --input client-voice.m4a
```
Output: `vo.wav` (48 kHz mono), `vo.mp3`, `words.json` (`[{w,start,end}]`; empty for `file`, the target skill aligns it).
Listen to the start and the end before handing the file on. Check the length with `ffprobe`.

## 4. Hand the file to the video skill
| Skill | Where the file goes | Then |
|---|---|---|
| saber-motion-skill-creator | `PROJECT/05-voice/vo.wav` (+ `words.json`) | Stage 6 of the skill |
| saber-group-cartoon-short | `voice.mp3` in the project | `python3 timing.py voice.mp3 script.txt --out work` |
| maven-toon | `voice.wav` next to `script.txt` | the skill's own run |
| maven-animate, maven-reels | `vo.mp3` | `python scripts/timestamps.py vo.mp3 words.json --lang ar` |
| maven-map, maven-3d, maven-3d-v2 | `vo/raw.wav`, config `"engine": "file"` | `voice.py <project>` |
| maven-map-v2 | `vo/raw.wav` | `voice.py <project> --file` |
| maven-gta | `vo/voice.wav`, config `"engine": "file"` | `voice.py <project>` |
| maven-islamic-2d | any path | `build.py <project> voice record vo.wav` |
| what-if-free-skill | `--audio vo.wav` (mix with effects first) | `movie.py film ...` |
| maven-counting-light | no narration (text-led, SFX only) | — |
