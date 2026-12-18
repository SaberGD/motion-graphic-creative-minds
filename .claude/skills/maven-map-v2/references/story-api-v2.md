# story.js API, v2 layers

The base calls (`cam`, `region`, `river`, `pin`, `label`, `path`, `ping`, `title`, `dim`, `captions`, `end`, `T`, `start`, ...) are in `story-api.md`.
This file covers what v2 adds:
- `cue` in `map.js`
- `v2.js`, the map extras
- `toon.js`, the code-drawn cartoon kit
- `cast.js`, the characters

Everything is a pure function of time. Every `at` / `until` takes seconds or a word key (`T('Rome#6.end')`).

```js
import { cam, region, pin, label, path, ping, title, dim, captions, end, T, start, X, cue } from './map.js';
import { area, loadArea, slamYear, heroName, flagChar, stamp, transition, clouds, grade } from './v2.js';
import { stage, drawActor, mapActor, prop, PROPS, elephants, drawElephant, roads, empire, domain, snow, wash, counter, bubble,
         sky, hill, cloud, column, kv } from './toon.js';
import { CAST, SKIN } from './cast.js';
```

## Word keys: count the repeats

`T('in')` is the first "in" of the whole script. Before you key a common word, count it in `web/timing.json` and use `#n`: `T('His#2')`, `T('From#3')`.
Prefer rare words: names, numbers, verbs. If you choose the wrong occurrence, the item shows up in the wrong scene.

## Sound: `cue(t, kind, {gain})`

Most items carry their own sound. Use `sfx` on `pin`, `prop`, `counter` and `slamYear`; `stage` adds a whoosh on its own.
Use `cue()` for a sound that has no picture item: a camera move, a jump, the strokes of a hammer.

The kinds are `whoosh`, `pop`, `pin`, `hit`, `stamp`, `slam`, `punch`, `swish` and `boing`. `scripts/cues.py` maps them to real samples.
Pass `sfx: false` to keep an item silent.

## v2.js: map extras

| call | what |
|---|---|
| `slamYear(text, {at, until, y, size, color, stroke:true, z})` | A big serif year that flies in past the lens, with trails. Inside a cartoon scene, use `z: 60` and `stroke: true`. |
| `heroName(pt\|{x,y}, text, {at, until, size, radius, rotate, color})` | Serif letters laid on an arc, one by one. |
| `area(rings, {at, until, color, label, labelAt, fade, neon})` / `loadArea(url)` | A GeoJSON area (`kit/history/*.geojson`) that flashes white, then settles into colour. |
| `flagChar([lon,lat], iso, {look, brows, crown})` | A waving flag with googly eyes (`kit/flags/<iso>.svg`). |
| `stamp(pos, text, {at, round})` | A red rubber stamp that slams down. |
| `transition(t, 'zoom'\|'whip', {dur, dir})` | Motion blur on the finished frame. `stage` adds it for you. |
| `clouds(t0, t1)`, `grade(t0, t1, {k, color})` | A cloud fly-through; a warm "old times" grade. |

## toon.js: cartoon kit (all vector, no image files)

**Characters.** Use `drawActor(A, t)` inside a stage, or `mapActor([lon,lat] | {x,y}, A)` on the map.
- `A = {spec, x, y, size (px tall, feet at y), at, until, flip, seed, ...pose keys}`
- Pose keys are lists of `[time, value]`. Times are word keys or seconds, eased between keys.
  - `mood: [[t, 'neutral'|'happy'|'angry'|'shock'|'laugh'|'worried'|'smug'|'proud']]`
  - `talk: [[t0, t1]]` makes the mouth move.
  - `mouth: [[t, 'o'|'wide'|...]]` overrides the mouth.
  - `look: [[t, [dx, dy]]]` moves the pupils, from -1 to 1.
  - `armL` / `armR: [[t, [shoulder, elbow]]]` in degrees. `[8,6]` hangs down, `[150,20]` raises the arm, `[90,0]` points sideways.
  - `itemL` / `itemR: [[t, 'sword'|'dagger'|'trowel'|'hammer'|'scroll'|'shield'|null]]`
  - `walk: [[t0, t1]]`, `walkSpeed` (9 by default), `jump: [{at, dur, h, dx}]`
  - `tilt`, `lean`, `spin: [[t, deg]]`, `itemRot`
  - `flash: t => 0..1` adds a glint on a blade.
- `mapActor` extras:
  - `route: [[t, [lon,lat]], ...]` walks the character across the map.
  - `offX` / `offY: [[t, px]]` handle flying away.
  - `dx`, `dy` are fixed screen offsets.
  - The character grows a little with the zoom. Pass `{anchor: false}` to stop that.

**Specs** (`cast.js`):

```js
{ skin, hair: {c, style: 'short'|'curly'|'messy'|'wavy'|'bald'}, beard: {c, style: 'full'|'short'|'stubble'},
  tunic, trim, belt, toga: {c, trim, under}, robe: {c, trim}, armor: 'legion'|'bronze', cape,
  helmet: {c, crest}, wreath: colour, crown: true, age: 1, cheeks: false, shoe, seed }
```

To make a new person, copy the closest spec and change its colours and pieces. The ready-made specs are:
- Rome: romulus, remus, king, consulA–D, hannibal, caesar, legion, senA–D, augustus
- Generic: merchant, scholar, worker, kid, sultan, guard

**Scenes.** `stage({at, until, enter, exit, whipDir, cam, bg(t), draw(t), sound})` paints a full-screen scene in 1080×1920 scene coordinates.
- `enter` and `exit` take `'zoom'` or `'whip'`.
- `cam: [[t, [x, y, zoom]]]` sets the scene's own camera.
- The map behind a stage is hidden, so `prep` downloads no imagery for those frames.
- To change shot inside a scene, end the stage with `exit: 'whip'` and start the next one with `enter: 'whip'`.

Painting helpers:
- `sky(top, bottom, y0, y1)`
- `cloud(x, y, scale, t)`
- `hill(x, groundY, w, h, colour, grow0..1)`
- `column(x, groundY, h)`
- `bubble(t, {at, until, x, y, text, size, tail})`
- Any canvas code on `X`. Use ink `#2a1c15`, 9–14 px outlines, flat colour plus one shade.

**Props** are `prop(pt|{x,y}, name, {at, until, size, anchor, rotate, noPop, bob, sfx})`, or `PROPS[name](t, o)` inside a stage. Sizes are a 1000-unit box with the base at y=0. The props are:
- `wall` (`k` builds it up from 0 to 1)
- `grave`
- `sign` (`text`)
- `flames` (`n`)
- `swords` (a battle badge)
- `shield`
- `dagger`
- `boot` (a kicking leg)
- `person` (`c`, `wreath`)

**Map-scale animation**:

| call | what |
|---|---|
| `elephants(route, {at, dur, count, spacing, size, rider: spec})` | A column of walking elephants along a lon/lat route. Pair it with `path(route, {dur})`. `drawElephant(t, {rider, cloth})` draws one. |
| `roads(cities, edges, {hub, at, dur, flow, width, until})` | A network that grows out from the hub one generation at a time. `[a, b, 1]` marks a dashed sea link. After `flow`, light runs toward the hub. |
| `empire(rings, {at, from, dur, color, until, split: {lon, at, west, crack}})` | An area that spreads from a point; `split` greys and cracks everything west of a meridian. |
| `domain(isoList, polygons, {at, until, color, label, labelAt})` | A territory clipped to the real coastline of the given countries (draw rough polygons and the coast comes out exact). |
| `counter(text, {at, until, x, y, size, color, count: {from, to, at, dur}})` | A big tilted number. `#` is replaced by the count. |
| `snow(t0, t1)`, `wash(t, {color, dur})` | Snowfall over the frame; a red pulse (e.g. on "murder"). |

## Rules that came from the user's feedback

- **No globe-from-space opening** unless it is asked for. Start over the region.
- **One focal item at a time**, and make it big. Drop clusters of small stock icons.
- **Characters and props are drawn in code**, not PNG cut-outs. Keep the style consistent.
- **Imagery quality**: `quality` 1.5 in `config.json`. Re-run `prep` after any camera change.
  - Between two far-apart close-ups, add a zoom-out key in the middle. Otherwise a long low pan needs dozens of patches.
- **No Sneaky Pete in long videos** (copyright claims). Music is off by default.
