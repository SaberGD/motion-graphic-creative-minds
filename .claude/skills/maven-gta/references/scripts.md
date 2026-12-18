# Writing Coastal City scripts (English and Arabic)

A Coastal City short is a **deadpan second-person chain reaction**. A tiny everyday problem meets a character who overreacts, and the overreaction rolls across the city, picking up victims, until an ironic reversal and a one-line callback. Every line is one shot of one visible action, built from the kit.

## 1. The formula (the One Kick shape)

| Beat | Job | One Kick line |
|---|---|---|
| 1. Problem (cold open) | Start inside the action, with a "you" problem anyone has had. No teaser, no "imagine". | The soda machine just ate your last dollar. |
| 2. Try | You try the normal fix, and it fails. | You press the button again. Nothing. |
| 3. Call | Bring in the specialist. | So you call the arcade tech. |
| 4. Trait | One line that defines the specialist: "[Name] doesn't [normal thing]." Then show it. | Hana doesn't use tools. She throws the wrench away. |
| 5. Act | The overreaction, in 2–3 words. | One kick. |
| 6. Too much | The result is far bigger than the problem. | Every can in the machine. |
| 7. Chain | Three places said fast, each a new location and a victim. | They roll off the boardwalk, past Luis's fruit cart, down the jetty, straight into Rami's workshop. |
| 8. Victim | Before and after, deadpan. | Rami was fixing a scooter. Now he's swimming in soda. |
| 9. Looks | A silent stare-down, two short lines. | He looks at Hana. Hana looks at the machine. |
| 10. Reversal | A pause, then the cause does the thing it should have done at the start. | It spits out a dollar. |
| 11. Button | A callback to the problem, short, said to "you". | You only wanted one. |

- **10 s version:** beats 1, 2/3, 5, 6, 11 (about 30 English or 22 Arabic words).
- **30 s version:** all eleven beats (about 90 English or 62 Arabic words).
- **45–60 s:** two chains, with a second specialist who makes it worse, before the reversal.

## 2. Rules

- **"You" and present tense.** The narrator never jokes and never explains the joke. The pictures are funny; the voice is flat.
- **Cold open:** the first line is already the problem, and its picture is the first shot (the user's rule: hooks start inside the action).
- **One line = one shot = one action you can show.** If a line has two actions, split it or cut one.
- **Write only what the kit can show.** Check every noun against `references/kit.md`. In the beat table, mark anything that needs a new build (a new prop, effect or location) as NEW, and keep NEW items to two or fewer per short.
- **Name the cast.** Juno, Hana, Rami, Marisol, Maya, Arjun, Nia and Luis each have a look and a natural place (see kit.md). Introduce a character by job or trait the first time ("the arcade tech", "Rami, the marina mechanic").
- **Lists of three, said fast,** for the chain. Each item is a new location or a new victim.
- **Put a pause before the reversal.** It is the only silence in the short, and the looks beat sets it up.
- **The button calls back to line 1.** Keep it to 3–5 words. No moral and no question.
- **No on-screen text** beyond the captions (house rule), and no CTA unless the user asks.
- **Original premises only.** The city is original. No real brands, game names, characters or places beyond the kit's own (Tide Soda, Tide Runner, Pelican Arcade, Blue Current, Vista Motel).
  - The one exception is the GTA VI lore format (`lore.md`). There the narration may name the real game, places and characters as commentary, but the pictures still use only our cast and sets.

## 3. Word budget (measured)

| Voice | Words per second |
|---|---|
| ElevenLabs "Jacob L." with v3 tags | 3.2 (88 words → 27.4 s) |
| Kokoro `am_onyx` at speed 1.1 | 3.1 |
| Arabic fusha (Edge Hamed / ElevenLabs) | about 2.4 |

The film is the voice plus a 1–1.5 s tail on the last shot. The user once asked for "40 s" and the tagged 88-word script came back at 27 s. **For a target length, budget words × 1.25 for pauses and tag delivery,** or write the extra beats.

## 4. Delivery tags (ElevenLabs v3)

- **Use tags in English inside square brackets, at the start of a line or a clause, in both languages:** `[deadpan]`, `[annoyed]`, `[matter-of-fact]`, `[impressed]`, `[tense]`, `[excited]`, `[fast]`, `[building]`, `[serious]`, `[amused]`, `[laughs]`, `[sighs]`, `[short pause]`, `[long pause]`.
- **Never use** `[whispers]`, `[softly]` or anything whispered (house rule). Use `[serious]`, `[tense]` or `[calm]` instead.
- **Default shape:** a deadpan base, `[fast]`/`[building]` for the chain, a `[long pause]` before the reversal, and `[amused]` on the button.
- `voice.py` strips the tags for Kokoro and Edge and keeps them in `script.md` for pasting into ElevenLabs.

## 5. Arabic

- **Register:** simple fusha (فصحى بسيطة). Use short verb-first sentences and present tense (تضغط، تتصل، تتدحرج). Write in Iraqi dialect only when the user asks for it. A good Iraqi colloquial line is still short and verb-first.
- **The "you" voice:** use أنت / -ك. The button line keeps it: «أنت أردتَ واحدةً فقط».
- **Character names:** keep them as they are (هانا، رامي، لويس، جونو، مارِيسول، مايا، أرجُن، نِيا). Places can be translated (صالة الألعاب، الممشى، رصيف الميناء، ورشة رامي، مسبح الفندق).
- **Numbers:** write them as words (دولارٌ واحد، ثلاث علب). Diacritics only where a word could be misread.
- **Voices:**
  - Edge `ar-SA-HamedNeural` (clear fusha, the default).
  - `ar-IQ-BasselNeural` (Iraqi accent).
  - An ElevenLabs take as a file. Ask before spending credits.
- **Captions** use Lalezar, two words per card, right-to-left, which libass handles automatically.

## 6. The script.md the user sees

Two sections. `voice.py` reads only the fenced block under "## Voiceover".

```
## Voiceover
` ` `
[deadpan] The soda machine just ate your last dollar.
...
` ` `

## Shot beats
| # | ~Time | Line | Where (set) | Who / props | Picture | NEW? |
```

Show the user the script and beat table before voicing, unless they gave you the script.

## 7. Hook bank: openers that fit the kit

| English | العربية |
|---|---|
| The soda machine just ate your last dollar. | آلةُ الصودا ابتلعت آخرَ دولارٍ معك. |
| Your scooter won't start, and the water taxi leaves in one minute. | دراجتُك لا تعمل، وقاربُ الأجرة يغادر بعد دقيقة. |
| The Tide Runner high score has been yours for six years. Until today. | الرقمُ القياسيُّ في «تايد رنر» لك منذ ستّ سنوات. حتى اليوم. |
| Marisol has one rule: nobody runs by the pool. | لمارِيسول قاعدةٌ واحدة: لا أحدَ يركض قربَ المسبح. |
| Luis gave you one free orange. Now the whole boardwalk wants one. | أعطاك لويس برتقالةً مجانية. والآن يريدها الممشى كلُّه. |
| The dock crane is holding your scooter. Over the water. | رافعةُ الميناء تحمل دراجتَك. فوقَ الماء. |
| Arjun says the water taxi always has room for one more. | أرجُن يقول إن قاربَ الأجرة يتّسع دائمًا لواحدٍ آخر. |
| Maya has to deliver one cake across the whole city. In ten minutes. | على مايا أن توصلَ كعكةً واحدة عبرَ المدينة كلِّها. في عشر دقائق. |
| The pool umbrella just flew off. | مظلّةُ المسبح طارت للتو. |
| Nia's party starts in five minutes, and the lights just went out. | حفلةُ نِيا تبدأ بعد خمس دقائق، والأضواء انطفأت للتو. |

## 8. Worked examples (both are in `examples/`)

- `examples/one-kick-en.md`: the English 29 s script with tags and its beat table (it became `city/soda_full`).
- `examples/one-kick-ar.md`: the same short in Arabic fusha with tags.
