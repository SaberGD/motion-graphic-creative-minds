---
name: what-if-free-skill
description: Create original What If animated stories, rooftop action sequences, school scenes and character cutouts in the Last Bell style using code-drawn actors and Blender sets. Use for this animation kit, its scene JSON, and its effects or music workflow.
---

# What If Free Skill

## Saber Group rules for this copy (read first)
- **Voice:** before the voice step ask the client: ElevenLabs (paid, give an estimate) or a free voice (edge-tts Egyptian / Kokoro) or their own recording. Make it with the `saber-group-voice` skill, mix it with the effects and pass it to `movie.py film ... --audio`. Never pick a paid engine without the client's yes.
- **No watermark or signature** on the video: no handle, logo, channel name or credit line in the picture. The video is the client's.
- **End card only if the client asks**: Saber Group card or the client's brand, as in `saber-group-video-studio`.
- **Plain MP4 export.** Never run `premiere_tags.py` or a "premiere" build step; no fake editor metadata.
- One render at a time; check facts and numbers before the voice; no installs or paid calls without a yes.

Start from the packaged Last Bell project. Use procedural Blender geometry and articulated Canvas characters. Keep generated imagery out of this workflow. Read [the reference study](references/style.md) for the visual language and [scene fields](references/scene.md) before authoring animation.

## Start a working copy

Run the following from the skill root. Replace PROJECT with a new writable folder outside the skill. In Windows PowerShell use py -3.12 for python. The copy includes rendered plates, so Blender is needed only to change the geometry. Rendering uses local Chrome or Chromium, Python 3.12 and FFmpeg with ffprobe. Set CHROME to the browser executable if needed.

    python scripts/movie.py new PROJECT

Use PROJECT/kit/workshop.html for actor PNG exports and asset browsing. For animation, duplicate example.json as episode.json inside PROJECT/kit. Use scene.json as the full 39-second choreography reference. Keep the originals untouched. A future writing engine can supply this same JSON. Today translate the user's premise, supplied script or recorded timing into the scene directly.

## Direct the episode

1. Select the changing condition, show its immediate consequence and close on a visual payoff. Adapt to the supplied story. Pick one readable action per shot. With supplied narration, match timing to spoken beats. Keep a silent request free of speech. Do not synthesize Arabic narration.
2. Establish geography in a wide shot. Use a close reaction to sell the change, then return wide enough to see its effect. Preserve screen direction. Compose the peak of a jump before deciding zoom. Alternate holds with short bursts of motion.
3. For action, key anticipation, travel, contact, recoil and recovery. Place hits at actual contact coordinates and reserve the largest burst for the climax. Use a few frames of hold where needed. For other scenes, adapt rig.js in the working copy with new arm and leg poses. Keep face acting legible.
4. Add props and locations as needed. Edit the relevant .blend and render to the matching PNG. For procedural changes run Blender 5.2 in background with --factory-startup --python PROJECT/kit/sets.py in a separate copy. It rebuilds every set and overwrites matching files. Register new plate names in player.js and workshop.html.
5. Preview the first and last frames, shot changes, pose extremes and the frames just before and after contact. Use actual frame numbers within the scene. Open the resulting JPEGs in PROJECT/frames/episode and scrub PROJECT/kit/index.html. Fix clipping, missed hits, sliding feet, pose tangles and unclear eye lines before exporting.

    python scripts/movie.py preview PROJECT --scene episode.json --frames 0 30 60
    python scripts/movie.py film PROJECT --scene episode.json

## Sound and delivery

Read [sound and finishing](references/sound.md) for effects, music or narration. The second command above produces a silent MP4. For sound, use the film command once with the prepared tracks. Existing outputs are protected. Inspect the QC log and final frames. Deliver the MP4, editable project, duration, measurements and any checks still outstanding. Follow the host workspace's finishing rules where available.
