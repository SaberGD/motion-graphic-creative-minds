# Production notes (learned on One Kick)

## Cameras

- **Faces, not backs.** Characters at the machine face +Y in machine space, so any camera at y < their y sees their backs. The user flagged exactly this.
  - For the press, reactions, the catch and the payoff, shoot from **beside the machine looking back at them**: `L(1.1 to 1.6, −0.1 to −0.2, 1.0 to 1.3)` for Juno, `L(−1.1, −0.05, 1.35)` for Hana.
  - Shots from behind only work for wides and for the walk-in.
- **Physical action in profile:** kicks, throws and catches read side-on. One Kick's kick camera is `L(−2.0, −1.05, 0.8)`, looking at `L(−0.02, −0.86, 0.76)`.
- **Low and wide (16–20 mm) for floods of objects,** with the stream coming at the lens.
- **Close-ups of small things** (slot, dollar): 30–34 mm from the side, `L(0.8 to 0.95, −0.55 to −0.7, 1.0 to 1.25)`, so the arm reaches into frame without blocking it.
- **A flat solid colour in a preview means the camera is inside a wall.** Run `probe.py <set> --near X Y 3` and move the camera.
- **Check the ground:** the boardwalk ends at `L(*, −6.5)`. A camera beyond it floats over the beach, and paths beyond it roll on air.
- **One shot per line, about 1–4 s,** and the camera always drifts a little (pos[0] → pos[1]). Add a shake on impacts only.

## Timing

- Get the voice first, then key every event to its word: `voice.py` prints `index frame time word`.
  - **Cut:** a few frames before the word.
  - **Action:** on the word (the kick on "kick", the catch on "one").
  - **Reaction:** 6–10 frames after.
- `frames` = voice length + 1–1.5 s, holding the last shot.
- Walks: `step=9–10` frames. A 4–5 m walk needs about 100 frames.

## Previews, then render

- `build.py <p> previews` renders one still per shot mid-point. Check `check/previews.jpg` for:
  - backs instead of faces
  - walls or the machine side filling the frame
  - subjects off-frame (a 9:16 frame at 20 mm sees about ±27° sideways)
  - characters hidden behind props
  - effects that didn't happen (count objects if unsure)
- Fix it and re-preview. Add extra frames for action moments (`previews 299 340 ...`).
- Render: about 1.7 s/frame on this PC (EEVEE, 16 samples), so 30 s ≈ 25 min. Run it in the background.
  - **Resume:** if a session ends mid-render, `build.py render --from N` picks up from the first missing frame.

## Sound (real-sfx rules apply)

- **Narrated reel:** voice plus real effects, **no music** (the user adds it in-app). Deliver at −14 LUFS / −1.5 dBTP.
- `cues.json` entries:
  - `{"f": 299, ...}` keys to a frame; `{"word": 12, "dt": 0.05, ...}` keys to a word; `"file": "LIB/foley/…"` points into the shared library.
  - Roles: `hit`, `foley`, `click`, `whoosh`, `paper`, `pop`.
  - Use `layers` for big moments; use `slice: "first"` for clicks.
- **Recordings that fit the kit's actions** (all real; Mixkit ids in the names):

| Moment | File (LIB/...) |
|---|---|
| button press | `foley/mk-1122_metal_click.wav` (slice first) |
| bill in / out | `paper/paper_slide.wav`, `paper/paper_quick_a.wav` |
| palm on glass, catch | `impacts/slap.wav` (highpass 200–250, about −10 dB) |
| door swing, throw | `transitions/whoosh_air.wav`, `transitions/swoosh_short.wav` |
| wrench / tool hits ground | `foley/mk-835_metal_tool_drop.wav`, `foley/mk-820_metal_tool_falling.wav` |
| kick on metal | `foley/mk-2980_metal_hit_factory.wav` + `impacts/punch_strong.wav` layer −7 |
| can gush / flood | `foley/mk-396_metal_objects_falling.wav` (anchor start, max_dur 2) |
| cans on hard ground | `foley/mk-389_can_fall_empty.wav`, `foley/mk-399_can_fall_metal.wav`, `foley/mk-785_metal_cans_impacts.wav`, `foley/mk-393_metal_falling_noisy.wav` |
| can on a head | `foley/mk-2177_metal_grill_hit.wav` (max_dur 0.35) |
| spanner work | `foley/mk-853_wrench_metal_noises.wav` |
| object pops out | `pops/pop_hard_click.wav` |
| footsteps | `foley/mk-542_pavement_footsteps.wav`, slices at 0.19/0.8/1.39/1.98/2.52/3.08/3.66/4.24/4.82 s (one-source, −16 dB) |

- **Missing sounds:** download them from Mixkit (allowed without asking; report them after). The ids come from the page HTML (`item-id-value`), and the file is `assets.mixkit.co/active_storage/sfx/<id>/<id>-preview.mp3`.
- **Reading the critique:**
  - Variety fails on footsteps: one person walking is one source, which is fine.
  - Speech flags on the payoff sounds (gush, kick) are on purpose.
  - Fix sync offsets above 100 ms (shift `t`).
- **Before describing the sound:** run earshot `timeline` / `measure` on the final MP4. Report the measured numbers and the moments that need a human listen.

## Captions

- Only the script's words, nothing else on screen.
- **English:** Arial bold 62, 3 words per card.
- **Arabic:** Lalezar 78, 2 words per card, right-to-left (libass shapes it; the font ships in `fonts/`).
- Cards break on punctuation.

## Delivery

- `<slug>.mp4`: 1080×1920 at 30 fps, H.264 CRF 17, AAC 256k bitexact (bitexact avoids true-peak overshoot and odd tags).
- Report: the length, the measured LUFS / dBTP, the shot list, the downloaded sounds, what still needs a listen, and the size of `out/frames` (about 0.5 GB per 30 s; it can be deleted after delivery).
