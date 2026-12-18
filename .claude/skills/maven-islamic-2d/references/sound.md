# Sound

The narration leads. Under it there is one ambience bed (desert wind, rain, a room), plus soft real foley where the
picture touches something: steps, water, the dog, a rope. A gentle air swell sits under each quote and a soft wind
swoosh on the title card. **No music and no instruments by default** (no harp, no bells, no choir): many viewers of
this genre avoid them, and the reference had none. Everything is a real Mixkit recording, mixed by the real-sfx skill
with `--voice-safe` (the effects duck under the speech) and mastered to **-14 LUFS / -1.8 dBTP**.

## cues.json
```json
{ "bed": {"file": "KIT:bed_desert_wind.wav", "level_dbfs": -50, "highpass": 40, "fade_in": 0.8, "fade_out": 1.5},
  "cues": [ {"at": "L3c2+0.4", "label": "licking the earth", "file": "KIT:dog_sniffing_ground.wav",
             "role": "foley", "anchor": "start", "max_dur": 1.5, "gain_db": -10} ] }
```
- `at`: a timeline mark plus or minus seconds, or a number. The marks are in `out/timeline.json`:
  - `L3`: line 3 starts; `L3e`: it ends; `L3c2`: its 2nd caption;
  - `S4`: shot 4 starts; `Q1`: quote 1 starts; `card`: the title card;
  - `V`: the voice ends; `dur`: the film ends.
  When the voice changes (a new recording), the sound moves with it.
- `file`: `KIT:<name>` = this skill's `sounds/`, `LIB:<path>` = the shared library (`MAVEN_SFX_LIB`), or a path.
- Every other key goes to real-sfx `mix.py` unchanged: `role`, `anchor`, `gain_db`, `slice: [from, len]`, `max_dur`,
  `fade_in`, `fade_out`, `highpass`, `lowpass`, `pitch`, `pan`.

## The sound grammar (from the demo)
| Picture | Sound | Kit file |
|---|---|---|
| Under every desert shot | wind bed at -50 dBFS | bed_desert_wind |
| Someone walks | steps on grit, slice 2–4.8 s, -10 dB, highpass 120 | footsteps_gravel_sand |
| A soft cut / dissolve | air whoosh -12 dB | whoosh_wind_transition, _cinematic, _sweep |
| Down a well | a water drop with cave echo | water_drop_cave |
| A hand or vessel in water | splash -10 dB | water_splash |
| A thirsty dog | panting -8 dB, then sniffing the ground | dog_panting, dog_sniffing_ground |
| An animal drinks | lapping, slice 1–3 s, -12 dB | animal_drinking_water |
| A quote arrives | deep air swell, lowpass 2 kHz, -14 to -16 dB | air_swell_deep |
| The title card | wind swoosh + a low hum | wind_swoosh_ending, deep_wind_hum |

Rules:
- No file more than twice in one film.
- The voice must stay clear, so keep every effect 8–16 dB down: the loudest thing is the narrator.
- Leave a short near-silence before the story's turn if the voice has one (the reference does).

`sounds/extra` has spares: a short desert ambience, sand hiss, a person sipping water, a colder night wind, and steps
on stone (for streets and courtyards).

## Night rain or a lamplit room
- For rain, use the shared library's rain loops (`LIB:`) or download a Mixkit rain loop into `sounds/`. Good IDs to
  try: 1225 forest rain loop, and the rain category on mixkit.co.
- For an oven or fire, try the fire crackle loops on mixkit.co.
- Name new files by what they are, not `mk-1234`, and add a line to `sounds/sounds.json`.

## Checking
After `export`, `out/report.json` has the integrated loudness and true peak. Then run earshot:
```
D:\reels\earshot\.venv\Scripts\earshot.exe timeline "<project>\<title>.mp4"
```
Say what was measured and what still needs a human listen (headphones and a phone speaker): the voice over the bed,
each quote's swell, and the dog.
