# Maven Map v2 — reference breakdown (GeoGlobeTales, 3 Shorts)

| id | title | length | views | type |
|---|---|---|---|---|
| jW0QR07SykY | How a Tiny Island Got Richer Than the USA (Nauru) | 86 s | 2.17M | map + 2D cartoon scenes + photo inserts |
| X4xOSvcREyI | Is the UK a Country? | 83 s | 1.48M | 100% map, cartoon props live ON the map |
| fkAESEp1ZiA | The Difference Between Asia's Regions | 98 s | 3.02M | 100% map, region colouring + labels |

All 1080x1920, 30 fps, about -14 LUFS. Scene detection finds only 0–4 hard cuts per video: **everything is one continuous camera** with motion-blurred moves. Frame sheets: `<id>/sheet_NN.jpg` (2 fps), transition strips `jW0QR07SykY/t1..t5.jpg` (10 fps).

---

## 1. The map base (all three)
- Bright satellite (Blue Marble-style) with a **teal, deep-relief ocean** (sea-floor ridges visible), white polar ice, no labels on the base.
- Soft **vignette + dark sea** when the camera is close to a small place (Nauru): the island sits in a pool of light, the rest falls to near-black. That vignette is a "spotlight" tool.
- Clouds: real soft cloud layer at globe scale (Nauru 0–2 s, Asia "Far East" 1:19). Cloud fly-through hides a jump.
- Camera never still: slow 2–4 %/s push, slight rotation (−5°..+5°) on holds.

## 2. Region colour (the signature)
- Fill is **semi-opaque and textured** (relief shows through), slightly raised: soft dark drop shadow + thin lighter inner edge + a **glowing border line in a brighter tint** (Central Asia red with red neon edge at 39.5 s, East Asia yellow outline on Japan).
- Reveal = **flash white (pale) → cool to colour in ~0.4 s**, one country after another every ~0.25–0.5 s, each on its spoken word (Asia 22–24 s: India → Pakistan → Afghanistan → Bangladesh; Middle East 1:24–1:28).
- Palette per region, saturated but not neon: red #c0392b-ish, blue #2b55b8, green #3fae2a, yellow #d6cf2f, orange #f0a020, cyan #3cc4d6, pale pink for "former / partial".
- Pale white flash also used as **"which one?" highlight** (Iran turns white before orange, Egypt white, Africa white at 1:35.5).
- **Fade back to neutral** when a region "loses" (Ireland goes orange → pale → red when it is bought).
- Strike-through labels for exceptions (Afghanistan/Pakistan crossed out at 38.5 s).

## 3. Labels & text
- Country names: small white sans (Roboto/Inter bold) with dark shadow, placed at the country centroid, **appear exactly on the word**.
- Region tags: small **coloured pill** in the region colour (green "South Asia", red "Central Asia") that follows the camera.
- Hero names: **serif (Garamond-like) curved along the land** ("United Kingdom", "Ireland" rotated to the island's axis), typed letter by letter, with a little hand-drawn curved arrow pointing to the shape.
- Years: **big serif year** that slams in from huge + motion blur, then settles ("1603", "1801", "1970s", "XIII").
- Numbers: bold white/yellow sans, count-up ("$48,285 → $50,000", "77%", "8,000 people"), green glow for money.
- Typography gags: "U n i o n . . ." letters spreading; "stan" suffix in yellow on each -stan country; "FAR EAST" in cloud letters.
- Captions: **one small white line, bottom third (y≈1300/1920), 2–5 words**, fade per phrase, no box. Very quiet — the picture carries it.

## 4. Cartoon layer ON the map (UK video = the template)
- **Flag-characters**: a waving flag with big googly eyes and a crown/sword; they fight, look at each other, get stamped. They move on the map like game pieces.
- Country with **face**: Wales/Ireland get eyes + eyebrows on the land shape (angry, side-eye) — "Wait… that was an option?!" speech bubble.
- Props in a clean **3D-emoji style** with soft shadow: crowns, castles ring, swords, raised fists, ballot hands, eggs/splat, coins, parliament building, rowing boat, palm trees + hammock, cars, planes, seagull, poop pile, money stack, passport.
- **Icon badges**: glowing hexagons (crown/passport/soldier) and white round badges (house, pylon, hospital, school) that pop in with overshoot, then **shrink into the country**.
- **Stamps**: red rubber-stamp words (FREE, NO TAXES, BROKE, BRIBED) slam with a shake.
- **People pictograms**: white figure crowds, coloured per region; one big figure with a $ number for "per person".
- Pins on map with a **character face in a circle** + dashed flight arcs with little planes (Nauru 52 s).

## 5. Full 2D cartoon scenes (Nauru only)
- Original chibi "bean" people (short round bodies, big heads, no neck) in a **detailed painted 2D room** (president's office with the national flag, palm windows) and a **beach road** with a red sports car.
- Used for **dialogue jokes** (comic speech text, yellow emphasis word "SEVEN!"), 3–12 s each, 2 scenes in 86 s.
- Characters: blink, mouth flaps, arm gestures, held props (keys, money stack, peace fingers). Camera pans across the room between speakers.
- Photo-real inserts: AI/stock aerial of mined pinnacles (1:09) shown as a **3-row strip** (sharp middle, blurred top/bottom copies) = a cheap "vertical cinema" frame.

## 6. Transitions (how map and cartoon mix with no cuts)
| strip | move | detail |
|---|---|---|
| t1 6.2 s map→cartoon | **zoom-through**: title "Nauru" grows past camera, island zooms in hard with radial blur, at full zoom a whip into the cartoon office (radial/zoom blur on both sides, ~0.3 s) |
| t2 22.6 s cartoon→map | **pull back + tilt up** on the cartoon (blur), lands on a radially blurred island which settles; "1970s" slams in |
| t3 40.3 s map→cartoon | quick cross-dissolve with zoom (~0.2 s) |
| t4 44.6 s cartoon→map | **whip pan sideways** (directional blur) into a top-down satellite runway |
| t5 1:09 map→photo | jump-cut into the 3-row photo strip |
| Nauru 27.5 s | **diagonal split-screen wipe**: Nauru vs USA side by side, white divider slides in |
| Asia 8–10 s | split into 3 panels (South / East / Southeast) with white diagonal lines |
| Asia 3 s, 10.5 s | **motion-blur whip** between far-apart places on the same globe |
| Asia 11.5 s | globe → **flat grid board** of continents cut out (ranking list, sizes), then back |
| Nauru 24 s | map → dark HUD **bar-chart ranking** ("Wealth index 1970s", Nauru bar highlighted) under the island |

Rule: the camera always moves *through* something (title, island, cloud, blur) so the eye never sees a cut.

## 7. Script & pace
- Hook = paradox in 3 s ("In the middle of nowhere there's a country you've never heard of…", "Did you know the UK has one king… but inside it there are four countries?").
- Story beats every 2–3 s, each tied to one map action. Jokes come from characters reacting.
- Ends on a twist/punch (Nauru passport "Background check: SKIPPED"), or a loop back to the opening frame (UK ends on "1").
- Measured pace: 3.0 words/s in all three (255 words / 85 s, 249 / 83 s, 285 / 98 s). Arabic equivalent ≈ 2.3–2.5 words/s. Transcripts: `<id>/transcript.txt`, word times `<id>/words.json`.

## 8. Sound
- -14 LUFS, voice clear, soft music bed; whooshes on every camera move, pops on badges, stamp thuds, cartoon foley (car door, keys, cash). Check with earshot before copying.

---

## What Maven Map v1 already has vs. what v2 needs
| feature | v1 | v2 work |
|---|---|---|
| satellite globe + dive | yes | add clouds layer, spotlight vignette, slight roll |
| country fill | tint/solid/glow | **textured semi-opaque fill + raised edge + neon border + white flash → colour stagger**, pale "lost" state, strike-through label |
| admin-1 / regions groups | no | provinces + named region groups (Middle East, Central Asia…) |
| labels | Lalezar/atlas | centroid labels on word, **region pills**, curved serif hero names with arrow, slam years |
| icons | hex badge | **prop library (3D-emoji PNGs)**, flag-characters with eyes, faces on countries, stamps, crowds |
| transitions | dive only | zoom-through, whip blur, split-screen, cloud wipe, map→cartoon scene, map→board/chart |
| cartoon scenes | no | **2D scene player**: painted background + bean characters (blink, talk, gesture, props) |
| charts | count-up | HUD ranking bars, per-person comparison, split comparison |
| captions | big Lalezar | small clean one-liners (option) |
