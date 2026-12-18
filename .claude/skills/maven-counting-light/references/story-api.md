# Story API: `web/story.js`

A story sets `window.STORY`. The engine (`web/light.js`) draws every layer from it as a pure function of `t`
(seconds), so any frame renders the same anywhere. The stage is 540 × 960 CSS px at 2× (1080 × 1920): x 270 is the
centre, the heading sits at y 150/184, the counters at y ~318, the grid from y ~392, labels and the verse at y 640–780.
Keep the bottom 30 % (y > 680) for the verse only: the app UI covers it.

Put every time in one `T` object at the top and pass it as `STORY.T`. Its keys become timeline marks for the cue sheet.

```js
const T = { h2: 3.0, scan: 3.5, rowDt: 0.36, h3: 7.7, /* … */ end: 18.6 };
window.STORY = {
  dur: 20,            // length in seconds
  end: T.end,         // from here the grid and verse dim to 15 % (the close)
  fadeOut: 0.35,      // fade to black over the last 0.35 s (default)
  fps: 30,            // default 30
  T,                  // your marks, exported to out/timeline.json
  heads, counters, sign, grid, focus, verse, equality, mark, brand,
  under(t, L, endFade) {},  // optional: draw after the grid, before labels and verse
  draw(t, L, endFade) {},   // optional: draw on top, before the vignette and grain
};
```

## heads: the bilingual headline
`[{ t, en, ar, out?, size?, arSize? }]`. One at a time: each blurs in (EN, then AR 0.25 s later) and leaves 0.35 s
before the next one's `t`. `t: -1` means it is already on screen at frame 0 (the cover). `size` defaults to 25 px
(Garamond), `arSize` to 19 px (Amiri). Keep EN lines under ~38 characters at 25 px. A gold hairline with a diamond
sits under the heading (`divider: false` removes it).

## counters: the odometers
`[{ id, x, y, color: 'gold'|'blue', show, label: { ar, caps, gloss }, value, flares?, size?, zero? }]`
- `show`: when it fades in (0.8 s).
- `label`: the Uthmani word (25 px Amiri Quran, in the counter's colour), letter-spaced caps, italic gloss, stacked
  above the number.
- `value: { roll: [t0, t1, to] }` rolls from 0 to `to` between t0 and t1.
  `value: { sparks: true, start? }` counts every spark that lands on this counter (see grid). It shows an empty "O"
  ring until the first spark lands (`zero: false` hides it).
- `flares: [t]`: a star flare and two rings on the number at each time (the deciding spark landing).
- Gold = the main subject, blue = the comparison. Never a third accent.

## sign: the `=` between the counters
`{ x, y, show, notEqual?, clear?, equal? }`. Grey `=` from `show`; a slash makes it `≠` at `notEqual`; the slash
fades at `clear`; at `equal` the sign turns ink-white and glows.

## grid: one dot per item of the data set
```js
grid: {
  n: 114, cols: 12, sp: 21,   // count, columns, spacing (px)
  cx: 270, y: 392,            // centre x, first row y
  rtl: true,                  // first dot top-right (Arabic order); false = top-left
  form: 0,                    // when the dots start gathering from the dust (~2 s)
  seed: 7,                    // scatter pattern
  panel: true,                // faint dot-matrix panel behind (300 × 250 px)
  scan: { t, rowDt },         // a light bar sweeps the rows; each dot lights as it passes
  lit: (d) => time | null,    // OR your own lighting time per dot (d.k index, d.r row, d.c column)
  to: 'left',                 // counter every spark flies to …
  target: (d) => 'left'|'right'|null,   // … or per dot (the race form; null = no spark)
  travel: 0.65,               // spark flight time
  skip: [8],                  // dots that never light: they flicker when the light reaches them, then stay dark
  pulses: [{ k: 26, t: 11.7 }],         // a dot flashes brighter
  extra: [{ k: 26, t: 12.3, to? }],     // a second, bigger spark from that dot (counts +1)
  shimmer: 15.8,              // a diagonal shimmer runs across the lit grid
}
```
Dot index `k` runs 0…n-1 in reading order, so surah 9 is `k: 8`. Lit dots take their counter's colour. Every spark
landing adds 1 to its counter with a tiny glow, so the number is always exact. The grid should fit inside x 120–420
(width = (cols-1) × sp ≤ 300).

## focus: a ring on one dot plus a label under the grid
`[{ k, t, until?, color: 'ink'|'gold'|'blue', echo?, label: { ar, caps, gloss, t?, until?, y? } }]`
Rings pulse out from the dot at `t`, a fixed ring stays until `until` (default `end`). `echo: t` adds a second pulse and
an outer ring (the "it happens twice" beat). The label (Amiri name, gold caps, italic gloss) sits at `y` 640 by
default and has its own `t` / `until`, so it can leave before the verse arrives.

## verse: the proof
```js
verse: { t, y: 650,
  lines: [{ ar, hl?, size?, color? }],   // Uthmani, full tashkeel; hl = gold, glowing (the counted word / phrase)
  tr: [{ en, hl? }],                     // italic translation, hl lines in gold
  ref: 'AN-NAML 27:30' }                 // small gold caps with hairlines either side
```
Lines are 44 px apart and arrive 0.35 s apart, then the translation (0.8 s), then the reference. Use a proper Uthmani
text (Tanzil / Quran.com, Hafs) and copy it exactly; Amiri Quran renders it.

## equality, mark, brand: the close
- `equality: { t, x?, y? }`: wide rings, a flare and a ticked lens ring around the sign.
- `mark: { t, size? }`: the closing 8-point star drawn on around the sign.
- `brand: { endcard: true, t?, y?, handle?, wordmark?, tagline? }`: the Maven end card (star, ماڤن, MAVEN, handle)
  in the field the grid and verse leave (they fade out first). Off unless `endcard: true`. Default time `end + 0.4`, y 500; add ~2 s to `dur`.

## Timeline marks (for cues.json)
`out/timeline.json` holds every key of `T` plus: `dur`, `end`, `head2…headN`, `<counter>_first` / `_last` (first and
last spark landing), `<counter>_roll` / `_lands` (roll start / end), `<counter>_flare1…`, `focus1…` (+ `focusN_echo`),
`scan`, `verse`, `equal`, `mark`, `brand`.

## The L helper object (for under/draw hooks)
`L.ctx, L.W, L.H, L.COLORS, L.RGB, L.lin, L.eo, L.eio, L.ei, L.rng, L.text(s, x, y, {font, color, alpha, blur, rtl,
ls, glow}), L.glowDot, L.ring, L.pulseRings, L.flare, L.odometer, L.star, L.appear(t, t0, t1), L.dots, L.counters,
L.counterValue(c, t)`. Fonts: `Gara`, `GaraIt`, `Amiri`, `AmiriQ`.
