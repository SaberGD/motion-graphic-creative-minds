// "114 = 114": the approved Maven Counting Light demo (20 s, 2026-11-29).
// 114 surahs -> 113 open with the Basmala (At-Tawbah, 9, does not) -> An-Naml 27:30 holds a second one -> 114 = 114.
// Facts: Hafs text, standard surah numbering. Stage is 540 x 960; x 270 is the centre.
const T = {
  surah0: 0.7, surah1: 2.1,         // blue counter rolls to 114
  h2: 3.0, scan: 3.5, rowDt: 0.36,  // scan lights each surah row by row
  h3: 7.7, ring9: 8.0,              // "Except one."
  h4: 10.9, ring27: 11.3, pulseA: 11.7, pulseB: 12.3, travel: 0.65,
  verse: 13.4,
  h5: 15.8,
  end: 18.6,
};
window.STORY = {
  dur: 20, end: T.end, T,
  heads: [
    { t: -1, en: 'The Quran has 114 surahs.', ar: 'في القرآن ١١٤ سورة.' },
    { t: T.h2, en: 'Each one opens with the Basmala…', ar: 'وكلُّ سورةٍ تُفتتح بالبسملة…' },
    { t: T.h3, en: 'Except one.', ar: 'إلّا سورةً واحدة.' },
    { t: T.h4, en: 'Yet in An-Naml, it comes twice.', ar: 'لكنّها في سورة النمل تأتي مرّتين.' },
    { t: T.h5, en: '114 surahs. 114 Basmalas.', ar: '١١٤ سورة… و١١٤ بسملة.' },
  ],
  counters: [
    { id: 'left', x: 168, y: 318, color: 'gold', show: T.h2 + 0.2,
      label: { ar: 'بِسْمِ ٱللَّهِ', caps: 'BASMALA', gloss: 'in the name of Allah' },
      value: { sparks: true }, flares: [T.pulseB + T.travel] },
    { id: 'right', x: 372, y: 318, color: 'blue', show: T.surah0 - 0.3,
      label: { ar: 'سُورَة', caps: 'SURAHS', gloss: 'chapters' },
      value: { roll: [T.surah0, T.surah1, 114] } },
  ],
  sign: { x: 270, y: 306, show: T.h2 + 0.2, notEqual: T.h3, clear: T.pulseB + T.travel + 0.2, equal: T.h5 },
  grid: {
    n: 114, cols: 12, sp: 21, cx: 270, y: 392, form: 0, seed: 7,
    scan: { t: T.scan, rowDt: T.rowDt }, travel: T.travel, to: 'left',
    skip: [8],                                    // At-Tawbah (9) never lights
    pulses: [{ k: 26, t: T.pulseA }, { k: 26, t: T.pulseB }],
    extra: [{ k: 26, t: T.pulseB }],              // the second Basmala inside 27:30
    shimmer: T.h5,
  },
  focus: [
    { k: 8, t: T.ring9, until: T.h4, label: { ar: 'سورة التوبة', caps: 'AT-TAWBAH · 9', gloss: 'opens without it' } },
    { k: 26, t: T.ring27, echo: T.pulseB, color: 'gold',
      label: { t: T.ring27 + 0.2, until: T.verse - 0.5, ar: 'سورة النمل', caps: 'AN-NAML · 27', gloss: 'it comes twice' } },
  ],
  verse: {
    t: T.verse, y: 650,
    lines: [
      { ar: 'إِنَّهُۥ مِن سُلَيْمَـٰنَ وَإِنَّهُۥ' },
      { ar: 'بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ', hl: true },
    ],
    tr: [
      { en: '“It is from Solomon, and it reads:' },
      { en: 'In the name of Allah, the Most Compassionate, the Most Merciful.”', hl: true },
    ],
    ref: 'AN-NAML 27:30',
  },
  equality: { t: T.h5 },
  mark: { t: T.end + 0.2 },
  brand: { endcard: false, name: 'صابر جروب', wordmark: 'SABER GROUP', handle: 'SABERGROUPACADEMY.COM' },   // end card only if the client asks (or put the client's brand here)
};
