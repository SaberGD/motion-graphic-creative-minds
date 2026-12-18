# Fonts
| File | Family in the engine | Use | Licence |
|---|---|---|---|
| GARA.TTF / GARAIT.TTF | Gara / GaraIt | English headings, numbers, caps, italic translation | Monotype Garamond, installed with Microsoft Office on this PC. **Not redistributable**: keep this kit private, or swap in EB Garamond (OFL, github.com/georgd/EB-Garamond) under the same file names for a public copy. |
| AmiriQuran.ttf | AmiriQ | Uthmani verses and counter words | SIL Open Font License 1.1 (Amiri project) |
| Amiri.ttf | Amiri | Arabic headings and labels (Naskh) | SIL Open Font License 1.1 |

If GARA.TTF is missing, index.html falls back to a local "EB Garamond" or "Garamond".

The git repo (github.com/dagreatmeevo-svg/frames-style) does not carry GARA.TTF / GARAIT.TTF. On a fresh clone,
`py -3.12 scripts/doctor.py` copies them from `C:/Windows/Fonts` when Office is installed.
