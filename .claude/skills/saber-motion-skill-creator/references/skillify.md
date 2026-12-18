# Turn a finished project into a reusable skill

The point of this skill is not one video: it is to leave behind a **new skill** that makes more videos in the same style without the reference. Do this only when the user approves a finished video (or asks).

## What goes into the new skill
```
<new-skill-name>/
├── SKILL.md                 workflow for THIS style: script formula, stages, approval gates, rules
├── references/
│   ├── style.md             the approved character bible + style card, rules with dates
│   ├── voice.md             the voice card: dialect, pace, tone, hook formula, script template
│   ├── kit.md               every function in kit/ with parameters
│   └── ideas.md             10 idea seeds that fit this style + how to generate more
├── kit/                     character.js, cast.js, motion.js, world/props code — the approved versions
├── templates/               scene.html, character-sheet.html, lineup.html for new projects
├── scripts/                 copy render.mjs, analyze_audio.py, new_project.py from this skill
└── examples/<project>/      the approved project: script, words.json, scene.html (no big media)
```

## Steps
1. Ask for the skill name (kebab-case) and where to install it (default `~/.claude/skills/<name>/`; or a project's `.claude/skills/`; for Antigravity `.agents/skills/<name>/`).
2. Generalise: replace story-specific code with parameters (cast from `cast.js`, shots from a storyboard JSON), keep the drawing rules fixed.
3. Write `SKILL.md` with a `description` that says when to trigger (style name, what videos, Arabic and English trigger words).
4. Test it fresh: in a new session with no context, ask for a different short story in this style and check that sheet + 5 s render follow the bible. Fix the skill, not the test.
5. Record the origin in `references/style.md`: reference analysed, date, what was kept and dropped (never the other creator's characters, logo, script or music).
