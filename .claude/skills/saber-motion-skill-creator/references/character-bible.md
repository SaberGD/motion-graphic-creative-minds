# Character & element bible

The style lives in **numbers and rules**, not adjectives. "Cute character" cannot be drawn; "head = 40 % of height, 6 px ink outline #2B1B3D, dot eyes, no nose" can. Every correction the user gives becomes a new rule here (with the date), so the bible grows into the reusable style.

## 1. Global style rules (fill from the style card or from the user's description)

| Rule | Value | Source |
|---|---|---|
| Canvas | 1080×1920, 30 fps | reference / user |
| Ink outline | colour, width at 600 px height, caps/joins | |
| Head ratio | head diameter / total height | |
| Body shape | bean / rectangle / pear; limbs: tubes / sticks / rubber hose | |
| Face | eyes (dots/ovals/with whites), brows, mouth style, nose yes/no | |
| Shading | flat / one shadow tone (−18 %) / gradient; light from left/right | |
| Palette | 5–8 hexes with roles (sky, ground, skin tones, accent) | |
| Forbidden | e.g. no gradients, no realistic eyes, no text inside art | |
| Motion | anticipation frames, overshoot %, idle breathing, blink every N s | |
| Camera | always drifting? push speed, allowed transitions | |
| Captions | font, size % of frame height, stroke, position, words at a time | |

## 2. Cast (one block per character, derived from the STORY)

```markdown
### <name> — <role in the story>
- Why this character exists in the story: …
- Silhouette idea (must read in black): …
- Height (px at scene scale), build, age read
- Colours: skin, hair, top, bottom, shoes, accent (hex)
- Hair / headwear / signature prop: …
- Default expression; expressions the story needs: …
- Poses/actions the story needs: walk, point, run, fall, hold <prop>…
- Do-nots: …
```

## 3. Elements & locations
For each location: layers (sky, far, mid, ground, foreground), palette, time of day, props list, what must be readable for the story. For each prop: shape, colour, size relative to a character.

## 4. Review checklist (run on EVERY rendered sheet before showing the user)
Look at the PNG yourself (Read the image) and check:
- [ ] Silhouettes distinct between characters at thumbnail size
- [ ] Rules respected (outline width, head ratio, palette only, forbidden list)
- [ ] Expressions readable at 25 % size; eyes not lost in the outline
- [ ] No parts detached, overlapping wrongly or off-canvas; hands attached
- [ ] Text (if any) readable, right-to-left Arabic shaped correctly, not mirrored
- [ ] Contrast: characters pop from backgrounds
Fix what fails, re-render, THEN show the user. Report what you fixed in one line.

## 5. Approval log
| Date | What the user approved / asked to change | Rule added |
|---|---|---|
