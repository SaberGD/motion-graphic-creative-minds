# The style: narrated Islamic story reels in flat painted 2D

Analysed from one reference reel (Instagram, 68 s, 1080 × 1920, 30 fps; a story about Imam Ahmad and a baker,
narrated by a sheikh). The reference channel's name, logo, characters and stories are never copied. Only the
techniques below are used.

## What it is
One short story from the Islamic tradition, told by a single narrator over painted 2D scenes. The pace is calm.
There is no music. The picture never shows a face, and the moral lands on screen as a big vowelled quote.

## Picture
- **Flat painted vector look.** The shapes are simple, with soft vertical gradients on every surface: lit side warm,
  shadow side cool. There are no outlines. A fine film grain sits over everything, with a soft vignette.
- **Warm against cool.** The outside is a cold blue night (rain, wet ground, mud-brick walls, a minaret). The inside is
  lit amber by an oven, an oil lamp or a doorway. The cuts move between the two, and the warm light is the "safe"
  place in the story.
- **Light does the drama.** Radial glows sit round every lamp, fire and door. A light cone falls from a door onto the
  wet ground, a window glows behind bars, and a lit fire breathes. Dust motes drift in the warm light.
- **Living backgrounds.** Rain streaks, ripple rings in puddles, chimney smoke, flickering flames and a hanging lamp
  that sways. Something always moves, even in a held shot.
- **People.** Tall simple puppets: a tube robe with a belt, a sleeve arm with a hand, and a turban with stripes and a
  hanging tail. The faces are blank skin with a beard shape and a hint of a nose: **no eyes, no mouth**. The puppets
  move in a few clear poses (walk, point, kneel, raise hands, bow), not full animation.
- **Camera.** Slow push-ins and drifts on every shot (about 5–15 % over a shot). A story beat cuts between a wide, a
  medium and a close-up of the same set (an over-the-shoulder shot, a close-up of the oven). Most cuts are hard;
  where the time or place changes they are soft cross-dissolves.
- **Layout.** The subject's feet sit around 70–80 % down the frame. The caption sits just under the action
  (y ≈ 1520 of 1920). The sky or ceiling at the top is kept calm for the quotes.

## Text
- **Captions.** One short spoken phrase at a time, white, bold Arabic sans with a soft shadow, centred about 79 % down.
  They change with the narrator's phrases (about 1.5–3 s each) and never show two lines of dialogue at once.
- **Quotes.** The key line of the story (a dua, the punchline, the hadith's words) appears big at the top in a
  vowelled naskh (full tashkeel), white with a dark glow. It blurs in and out, and while it is up the caption below
  goes away.
- **End card.** A wide shot dims. The story's title fades in big at the top, then the channel mark and handle under it.

## Sound (measured with earshot)
- -14.1 LUFS integrated, -2.2 dBTP, LRA 1.2 LU: a very steady, voice-led master.
- The narration carries everything, with speech present in 80–93 % of each section.
- Under the voice there is an ambience bed (rain) and soft accents on many cuts: 82 % of cuts have a sound onset
  within 100 ms. There is no music bed.
- There are a few short drops to near silence around the story's turn (about 0.3–1.1 s), which make the reveal land.

## The Maven version (this kit)
- The same grammar in code: Canvas 2D sets (desert at sunset → night, a rainy night street, a lamplit room), faceless
  puppet people, a dog, a well, rain, dust, smoke, heat shimmer, god rays, captions, quotes, and a title card.
- The captions come from the narration itself (`voice.py`), so they are always in sync with the voice.
- The demo is the authentic hadith of the man who gave water to a thirsty dog (Sahih al-Bukhari 2363). Its three
  on-screen quotes are the hadith's exact words.
- The end card carries the Maven mark (8-point star, ماڤن, @maven.iqq), never the reference's brand.
