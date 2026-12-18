// Maven Counting Light story template, by Maven (@maven.iqq).
// Replace every PLACEHOLDER with a checked fact. The API is in references/story-api.md.
// This template shows the "race" form: one grid, each dot's light flies to the gold or the blue counter,
// and both land on the same number. For the "one is missing / one comes twice" form, start from
// examples/basmala-114 (new.py --from basmala-114).
// Stage is 540 x 960 CSS px (x 270 = centre). Keep the bottom 30 % (y > 680) free of key text except the verse.
const T = {
  h2: 3.2, scan: 3.6, rowDt: 0.42,   // second heading, then the scan lights the grid row by row
  h3: 9.0,                           // the turn: both counters landed
  verse: 11.0,
  h4: 14.2,                          // the payoff line
  end: 16.6,
};
window.STORY = {
  dur: 18, end: T.end, T,
  heads: [
    { t: -1, en: 'PLACEHOLDER: the claim in one plain line.', ar: 'PLACEHOLDER: الجملة بالعربية.' },
    { t: T.h2, en: 'PLACEHOLDER: how it is counted…', ar: 'PLACEHOLDER: طريقة العدّ…' },
    { t: T.h3, en: 'PLACEHOLDER: the same number.', ar: 'PLACEHOLDER: العدد نفسه.' },
    { t: T.h4, en: 'PLACEHOLDER: 30 and 30.', ar: 'PLACEHOLDER: ٣٠ و٣٠.' },
  ],
  counters: [
    { id: 'left', x: 168, y: 318, color: 'gold', show: T.h2 + 0.2,
      label: { ar: 'كلمة', caps: 'WORD A', gloss: 'PLACEHOLDER meaning' }, value: { sparks: true } },
    { id: 'right', x: 372, y: 318, color: 'blue', show: T.h2 + 0.2,
      label: { ar: 'كلمة', caps: 'WORD B', gloss: 'PLACEHOLDER meaning' }, value: { sparks: true } },
  ],
  sign: { x: 270, y: 306, show: T.h2 + 0.2, equal: T.h3 },
  grid: {
    n: 60, cols: 10, sp: 24, cx: 270, y: 400, form: 0, seed: 7,
    scan: { t: T.scan, rowDt: T.rowDt }, travel: 0.65,
    target: (d) => (d.k % 2 ? 'right' : 'left'),     // which counter each dot counts for (null = no spark)
    shimmer: T.h4,
  },
  verse: {
    t: T.verse, y: 650,
    lines: [{ ar: 'PLACEHOLDER آية بالرسم العثماني' }, { ar: 'PLACEHOLDER السطر المميّز', hl: true }],
    tr: [{ en: '“PLACEHOLDER translation,' }, { en: 'the highlighted part.”', hl: true }],
    ref: 'SURAH 0:0',
  },
  equality: { t: T.h4 },
  mark: { t: T.end + 0.2 },
  brand: { endcard: false, name: 'صابر جروب', wordmark: 'SABER GROUP', handle: 'SABERGROUPACADEMY.COM' },   // end card only if the client asks (or put the client's brand here)
};
