---
name: saber-group-video-studio
description: Saber Group Video Studio, the front door for all Saber Group motion-graphics video skills. Takes any video request (ad, cartoon story, science explainer, map or history short, Islamic story, Quran numbers reel, 3D story, What If action), picks the right skill, runs the voice step with saber-group-voice (ElevenLabs or free, the client chooses), keeps every video free of watermarks and signatures, and adds an end card only when the client asks (Saber Group's or the client's own brand). Use when the user asks for a video, reel, Short, إعلان, فيديو موشن, كرتون, or says Saber Group studio, even without naming a skill.
---

# Saber Group Video Studio

Reply in Egyptian Arabic unless the user writes English. This skill routes and sets the house rules; the work is done by the skills below.

## 1. Pick the skill (ask one question if two fit)
| Request | Skill |
|---|---|
| Ad for a course, brand, app; original characters; "make it like this reel" with characters | `saber-motion-skill-creator` |
| Copy the style of a reel for a brand or app ad, founder story | `maven-reels` |
| Cartoon story, Arabic cast, 2D | `maven-toon` |
| The client already has a voice-over and wants a cartoon | `saber-group-cartoon-short` |
| Animals or science explainer | `maven-animate` |
| Map, geography, politics, borders (Arabic) | `maven-map` |
| History with maps and cartoon scenes (English) | `maven-map-v2` |
| Islamic story, hadith, seera | `maven-islamic-2d` |
| Quran numbers / statistics reel | `maven-counting-light` |
| "In this world…" 3D blocky story | `maven-3d` |
| 3D mystery or horror with rules | `maven-3d-v2` |
| Deadpan chain-reaction comedy in a cartoon city | `maven-gta` |
| School action, What If | `what-if-free-skill` (school sets only) |

## 2. House rules for every video
1. **No watermark or signature.** No handle, logo, "made by", channel name or credit line burned into the picture, from any skill. The finished video belongs to the client.
2. **End card only on request.** Ask: "عاوز end card في الآخر؟ (صابر جروب / براند العميل / من غير)".
   - Saber Group card: charcoal plate `#0A0A0A`, the wordmark `assets/saber-group-wordmark.png` as an intact image (never redrawn, recoloured or stretched), Cairo font, red `#C4321F` button «اعرف أكتر», `SABERGROUPACADEMY.COM` under it, held at least 2–3 s. Colours and sizes in `assets/brand-tokens.json`.
   - Client card: the client's own logo file and wording only. Never invent claims, prices or numbers.
3. **Voice** through `saber-group-voice`: the client picks ElevenLabs (paid, estimate first), a free voice (edge-tts / Kokoro), or their own recording.
4. **Facts first.** Quran, hadith, history, science and numbers are checked before the voice and the render.
5. **One render at a time.** Show a contact sheet before the full render. Before delivery check the MP4 with `ffprobe` (length, 1080×1920, audio).
6. **No installs, downloads or paid calls without a yes** (name, source, size or cost). API keys live only in `.env`.
7. Never run `premiere_tags.py` or any "Premiere-style" metadata export: it writes fake camera/editor metadata. Export a plain H.264 + AAC MP4.
8. Copy a technique, never content: no real people or brand mascots as characters unless it is the client's own brand.

## 3. Credits inside the skills
The `maven-*` skills are by Maven (@maven.iqq), free to use for your own videos (including paid client work). Their rights files say: do not sell or share the skill files, and do not remove Maven's name from them. So their code headers and `rights/` folders stay; only the picture is kept free of marks. `saber-group-cartoon-short` is built on claude-animated-shorts (MIT), whose licence stays in `vendor/`.
