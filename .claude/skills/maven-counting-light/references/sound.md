# Sound

No voice and no music: an airy bed, a chime on every reveal, a breath or swell into each new beat, tiny ticks while a
counter rolls, and one low soft boom on the payoff. All real recordings (Mixkit), mixed by the real-sfx skill and
mastered to **-14 LUFS / -1.8 dBTP**.

## cues.json
```json
{ "bed": {"file": "KIT:bed_sea_waves.wav", "level_dbfs": -54, "highpass": 30, "fade_in": 0.8, "fade_out": 1.2},
  "cues": [ {"at": "equal+0.02", "label": "payoff bell", "file": "KIT:bell_of_promise.wav",
             "role": "chime", "anchor": "start", "gain_db": -6, "max_dur": 3.4, "fade_out": 1.0} ] }
```
- `at`: a timeline mark plus or minus seconds (`"focus2_echo"`, `"head3-0.55"`), or a plain number. The marks are
  in `out/timeline.json` (see story-api.md), so retiming the story moves the sound with it.
- `file`: `KIT:<name>` = this skill's `sounds/`, `LIB:<path>` = the shared library (`MAVEN_SFX_LIB`), or a path.
- Every other key goes to real-sfx `mix.py` as is: `role` (chime, hit, whoosh, riser, click, ambience),
  `anchor` (`start` = the file's start lands on t, `arrive` = its attack lands on t), `gain_db`, `slice: [from, len]`,
  `max_dur`, `fade_in`, `fade_out`, `highpass`, `pitch` (semitones), `pan`.

## The sound grammar (from the approved demo)
| Picture | Sound | Kit file |
|---|---|---|
| Dots gather (hook) | light sweep -8 dB + glitter -6 dB | magical_light_sweep, glitter |
| A counter rolls | ticks, slice 0–1.35 s, highpass 1500 | ticking_counter |
| A number lands / a ring opens | harp pluck, slice 0–0.9 s (pitch -2 the 2nd time) | arabian_harp_notify |
| A new heading | breathy air whoosh -6/-7 dB, 50 ms before | whoosh_air, whoosh_sparkle |
| Scan / build-up | reverse swell from 5.2 s, cut off hard on the twist | reverse_cinematic_swell |
| Sparks landing | ticks slice 1.5–3.15 s at -6 dB | ticking_counter |
| A count settles | soft sparkle -4 dB | sparkling_fairy_glow |
| The twist (missing one) | dark glass hit -5 dB | glass_hit_suspense |
| A dot pulses / a big spark flies | sparkle / wand sparkle | sparkle, sparkle_wand |
| The deciding spark lands | astral hit -2 dB + harp sweep under the verse | magic_astral_sweep, relaxing_harp_sweep |
| Payoff `=` | bell -6 dB + deep soft drum -3 dB (highpass 45) | bell_of_promise, deep_drum_subtle |
| Closing star | light sweep -5 dB, max 2.4 s | magical_light_sweep |
| Under everything | sea waves bed at -54 dBFS | bed_sea_waves |

Rules: no file more than twice in one film; keep effects subtle; the loudest moment should be the payoff, not the hook
(the hook sweep at -2 dB was -5 LUFS momentary, too hot, so it sits at -8). `build.py sound --critique` runs the real-sfx
critique; its "variety" axis can flag shared-library Mixkit files as one family because the catalog tags their source
as mixkit. That is a metric artifact, not a repeat.

## Checking
After `export`, `out/report.json` has the integrated loudness and true peak. Then run earshot:
```
D:\reels\earshot\.venv\Scripts\earshot.exe timeline "<project>\<title>.mp4"
```
Say what was measured and what still needs a human listen (headphones and a phone speaker: the hook, every heading
change, the payoff).

## New sounds
Mixkit, Freesound (CC0) and Pixabay are fine to download for this kit. Put new files in `sounds/` with a readable name
(not `mk-1234`, which makes the critique see one family) and add a line to `sounds/sounds.json`.

## Spares in sounds/extra (not in the demo, labelled by earshot, listen first)
`success_glockenspiel_run` (bright chime run), `ratchet_click_burst` (fast tick), `reverse_cymbal_swell` (glassy riser
into a reveal), `low_rumble_bed` (54 s sub rumble for a sombre fact, keep it very low).
