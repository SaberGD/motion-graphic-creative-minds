# Voice & storytelling card (from the reference audio)

Built from `analyze_audio.py` output (`transcript.txt`, `words.json`, `audio-analysis.json`) plus listening-by-numbers. Separate **measured** facts from **inferred** ones and say how sure you are.

## How to infer each item

| Item | Evidence to use |
|---|---|
| **Language & dialect** | Words in the transcript. Egyptian: النهارده، هنحكي، ده/دي، إزاي، كده، عشان، بقى، مش. Gulf: وايد، شلون، زين. Levantine: هلق، شو، كتير، منيح. Iraqi: شكو، هواية، ليش، اكو. MSA/fusha: سوف، لماذا، هذا، إنّ، full case endings. English: accent cannot be measured from text — say so. Whisper can "correct" dialect toward MSA, so look for leftovers. |
| **Pace** | `words_per_second_*`. Arabic narration: ~2.0 calm, 2.3–2.6 energetic, >2.8 very fast. English: 2.5 calm, 3.0+ fast (viral explainers ~3.0–3.1). |
| **Pauses / breath** | `pauses_over_0_25s`, `mean_pause_s`, longest pause and where it falls (before a reveal = dramatic). |
| **Energy / loudness** | LUFS (−14 ≈ social-ready master), loudness range: small = compressed, punchy narrator. |
| **Person & address** | "إنت/you" (second person, direct), "أنا" (personal story), "هو/they" (narrator). |
| **Explanation style** | question-led ("طب ليه…؟"), fact-stacking, analogy ("تخيل إن…"), myth-vs-truth, countdown/list. |
| **Story structure** | Map each sentence to a beat: hook (first ≤ 3 s) → context → escalation → turn ("بس المفاجأة…") → payoff → CTA/loop. Note the hook formula (paradox, number, "what if", direct challenge). |
| **Humour / tone** | deadpan, excited, mysterious, warm, sarcastic — quote the 1–2 lines that show it. |

## Card format

```markdown
# Voice card — <reference>
- Language / dialect: … (evidence: words …) — confidence: high/medium/low
- Narrator: gender/age impression (inferred), person (I / you / narrator)
- Pace: X w/s overall, Y while speaking (measured) → feel: …
- Pauses: N > 0.25 s, mean …, longest … at … s (measured) → used for: …
- Loudness: … LUFS (measured)
- Tone: … (quote)
- Explanation style: …
- Story beats: | time | sentence | beat |
- Hook formula: …
- Words to copy in OUR script (style markers, not their content): …
- Voice target for our video: dialect, pace (w/s), energy, pauses, delivery notes (ElevenLabs tags if used: [excited], [whispers], [pause])
```

Then write the new script to the same beat structure and about the same words per second, so a 30 s target ≈ (w/s × 30) words.
