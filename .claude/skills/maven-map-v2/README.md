# Maven Map v2

A Claude Code skill for vertical history and geography videos with satellite maps and 2D cartoon scenes.

## Install

1. Install Claude Code, Node.js 20+, Python 3.10+ and FFmpeg (with ffprobe available on PATH).
2. Extract the ZIP into your Claude skills folder so SKILL.md is at ~/.claude/skills/maven-map-v2/SKILL.md. On Windows the folder is %USERPROFILE%\.claude\skills.
3. Open a terminal inside maven-map-v2 and run:

    python -m pip install -r requirements.txt
    npm ci
    npx playwright install chromium

   On Linux, Chromium system libraries may also need to be installed with npx playwright install-deps chromium.
4. Start a new Claude Code session and ask it to use Maven Map v2.

## Try the Rome example

Run these commands inside the skill folder. The example already includes word timestamps, so you can preview the animation before adding narration. The prep step downloads satellite imagery.

    python scripts/new.py ../rome-demo --from rome-en
    python scripts/build.py ../rome-demo prep
    python scripts/build.py ../rome-demo stills 1.2,5.5,20

For your own narration, put a WAV at vo/raw.wav inside your project and run scripts/voice.py PROJECT --file. The English aligner downloads its faster-whisper model on its first run. To generate English voice with Kokoro, also install kokoro-onnx and put kokoro-v1.0.onnx and voices-v1.0.bin in the skill's models directory, or point MAVEN_KOKORO_DIR to the directory containing them.

Sound effects are optional. Use files you have permission to use and set the project's config.json sfx pools to lists of files or folders for whoosh, pop, hit, punch, swish and boing. Paths can be absolute or relative to the project folder.

See [SKILL.md](SKILL.md) for the full workflow and [the rights folder](rights/LICENSES.md) for map credits and licenses.
