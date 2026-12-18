# Story API: `script.json` + `web/story.js`

A reel has two source files:
- `script.json` holds what is **said**: the narration lines and their captions. `voice.py` turns it into
  `voice/voice.wav` and `web/voice.js` (`window.VOICE`: the time of every line and caption).
- `web/story.js` holds what is **seen**: shots, quotes and the title card. It sets `window.STORY`.

The engine (`web/islamic2d.js`) draws every frame as a pure function of `t`. The stage is 540 × 960 CSS px, drawn at
2× (1080 × 1920).

## script.json
```json
{ "voice": {"engine": "edge", "name": "ar-SA-HamedNeural", "rate": "+0%", "pitch": "-3Hz"},
  "lead": 0.6, "gap": 0.28,
  "lines": [
    {"id": "L1", "say": "رَجُلٌ يمشي في طريقٍ، اشتدَّ عليه العطش.", "cap": "رجلٌ يمشي في طريقٍ|اشتدَّ عليه العطش"},
    {"id": "L4", "say": "…", "cap": "", "pause": 0.3, "shift": 0.0} ] }
```
- `say`: the spoken text. Tashkeel on tricky words helps the draft voice.
- `cap`: the captions, split by `|`. Each part gets its share of the line's time, snapped to word starts. Use `""`
  when a quote is on screen instead (the reference never shows both).
- `pause`: extra silence after the line. `shift`: nudge a line's timing by hand (seconds).
- `lead`: silence before the first line. `gap`: silence between lines (tts mode).

`voice.py` modes:
- `estimate`: times from the text alone, for stills before any audio exists.
- `tts`: a draft voice from edge-tts (online Microsoft neural voices; ar-SA-HamedNeural reads fusha well;
  ar-IQ-BasselNeural is Iraqi).
- `record FILE`: your own recording. whisper.cpp gives word times, and each line starts where its share of the
  script's letters begins.

## Times in story.js
Anywhere a time goes you can write a number or a mark plus or minus seconds:
- `'L3'`: line 3 starts; `'L3e'`: it ends; `'L3c2'`: its 2nd caption;
- `'V'`: the voice ends; `'end'`: the film ends;
- `'S2'` / `'Q1'` / `'card'`: shot 2, quote 1, the title card (for cues).
Because of this, a new recording retimes the whole film. `L.at('L3c2+0.4')` turns a mark into seconds.

## STORY
```js
window.STORY = {
  title, tail: 3.4,                 // seconds after the voice for the title card (dur = voice + tail, or set dur)
  grade: { vignette: 0.55, grain: 0.06 }, fadeIn: 0.35, fadeOut: 0.4,
  shots: [{ at: 'L2-0.1', cut: 'cut'|'fade'|'dip', fade: 0.45,
            cam: { from: {x, y, z}, to: {x, y, z}, ease: 'io'|'out'|'linear' },
            draw(L, s) { /* s = {t, lt (time in shot), k (0..1 through the shot), dur, i} */ } }],
  quotes: [{ at: 'L4+0.05', until: 'L4e+0.45', lines: ['لَقَدْ بَلَغَ هَذَا', 'مِثْلُ الَّذِي بَلَغَ بِي'], y: 178, size: 40 }],
  card: { at: 'V+0.25', title: 'رجلٌ سقى كلبًا', sub: 'صحيح البخاري ٢٣٦٣', handle: '@maven.iqq', y: 210 },
  captions: [{ at, until, text }],  // optional: replaces the captions from script.json
  captionStyle: { y: 768, size: 26 },
  marks: { drink: 'S6+0.1' },       // extra marks for cues.json
  overlay(L, t) {},                 // optional: draws on the stage above every shot, under the text
};
```
- A shot runs until the next one starts. `cam` is the camera centre in world px plus a zoom. The world is the 540 × 960
  stage, with the ground around y 700–760 and the horizon around y 560.
- **Composition:** put the subject's feet about 70 % down the screen (screen y ≈ 670). With zoom z, that means
  `cam.y ≈ feetY - 190 / z`. Keep the top 25 % calm for quotes.
- Push in about 5–15 % per shot. Cut between a wide, a medium and a close-up of the same set. Cross-fade when the time
  or place changes.

## The L object (inside draw)
- **Layers:**
  - `L.layer(p, fn)`: draw with parallax (p = 0 is fixed sky, 0.25 far, 0.5 mid, 1 the ground plane).
  - `L.screen(fn)`: draw in stage pixels, untouched by the camera.
- **Sets** (each does its own layers):
  - `L.set.desert(t, {dusk: 0 sunset .. 1 night, sunX, sunY, moon: [x, y], palms})`
  - `L.set.street(t, {rain, doorX, minaretX})`: a cool night lane with a lit door, rain and ripples.
  - `L.set.room(t, {lamps: [x…], color})`: a lamplit arcade with a rug and dust.
- **Pieces:** `dune, palm, rock, shrub, house(x, y, w, h, {door, window, lit}), minaret, lamp, arches,
  well(x, y, r, 'back'|'front', {t, rope, bucket, water})`. Draw people between the well's back and front.
- **Atmosphere:** `stars, dust, rain, ripples, smoke, heat, rays, cone, glow(x, y, r, color, a)`.
- **People:** `L.person(x, y, o)` is a faceless puppet. Its feet are at (x, y), and it is about 200 px tall at
  `s: 1`.
  - Placement: `s`, `face` (1 right, -1 left).
  - Motion: `walk` (a phase, from `L.walk`), `lean`, `head` (tilt), `kneel` 0..1.
  - Arms: `armF` / `armB` = [upper, fore] in radians (0 down, π/2 forward, π up).
  - Look: `robe`, `cloak`, `belt`, `skin`, `beard`, `wrap` ('turban' | 'cap' | 'none'), `wrapColor`, `stripe`.
  - Props: `staff`, `hand(g, x, y)`, `mouth(g, x, y)`.
  - Light: `light`, `lightK`.
- **Animals:** `L.dog(x, y, {s, face, walk, head 0..1, pant, wag, drink, thin, coat, onMouth(g, x, y)})`.
- **Props:** `khuff(g, x, y, angle, s)`, `pour(t, x1, y1, x2, y2)`, `splash(t, x, y)`, and
  `L.toScreen(g, x, y)` to find where a prop or mouth lands on the stage.
- **Motion helpers:**
  - `L.walk(x0, x1, t0, t1, t)` gives `{x, phase}`;
  - `L.tween(t, [[mark, v], …])` eases between keys (numbers or arrays);
  - `L.lin`, `L.eio`, `L.eo`, `L.mix`, `L.clamp`.
- **Colour:** `L.rgba(hex, a)`, `L.mixc(a, b, k)`, `L.shade(hex, k)`.

Fonts: `Cairo` (captions), `CairoBlack` (title), `AmiriB` (quotes, bold naskh with tashkeel), `Amiri`.
