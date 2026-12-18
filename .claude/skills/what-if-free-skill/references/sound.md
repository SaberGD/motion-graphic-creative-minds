# Sound and finishing

No commercial recordings, private libraries or narration are included. Source appropriate recorded effects locally. Use assets cleared for the intended use. Keep a cue sheet with timeline time, file, trim, gain, pan and rate.

For an effects-only sequence, start with exterior ambience. Put a movement sound just ahead of a fast action and the measured transient on the contact frame. Vary takes, avoid using one sample more than twice, and leave quiet reactions. The Last Bell example uses a bell at 2.4 and 33.2 seconds, a landing at 13.93, the strongest clash at 31.1 and a small glove tap at 36.9. Use these timings only for scene.json. Build a 48 kHz stereo stem with the supplied voice if applicable. Keep speech intelligible.

When music is requested, align a strong accent with the main payoff and a break with the reaction. For the demo, the local track cinematic-sport-action-trailer-185198 starts at source time 36.01 seconds. Its break leaves room for the bell. The original arrangement dips about 3 dB at contact, starting 90 ms before and recovering over 340 ms. For precise automation, prepare a timed music WAV with fades and dips and use --music-db 0. Otherwise the helper accepts a fixed music gain and optional source offset in seconds. With only a music input the helper normalizes that single track. For effects alone omit --music.

    python scripts/movie.py film PROJECT --scene episode.json --audio effects.wav --music track.wav --offset 0 --music-db -10

The helper renders 1920 × 1080 at 30 fps, applies two-pass loudness normalization targeting −14 LUFS, encodes stereo AAC, checks frame count and logs decoded audio levels and black intervals. Inspect PROJECT/episode.qc.txt. Verify true peak at or below −1.5 dBTP. Measure and adjust again if needed. Verify the camera and duration stayed unchanged on audio-only revisions by copying the video stream and comparing its hash. Report whether you listened or only measured.

Where the Maven workspace requires Premiere metadata, use its existing local finishing utility on a separate output, then recheck duration, black frames, loudness, peak, Premiere tags and zero Lavf, Lavc and x264 strings. That workspace utility is not bundled.
