"""Build timed speech, original score, recorded foley and ASS captions."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from coffee.mix_audio import RATE, filter_band, gain, place, read, soften

SEQ = json.loads((HERE / "sequence.json").read_text(encoding="utf-8"))
SCRIPT = json.loads((HERE / "narration.json").read_text(encoding="utf-8"))
SECONDS, EVENTS = SEQ["seconds"], SEQ["events"]
SAMPLES = SECONDS * RATE


def words_for(tokens, speech_at, speech_end):
    words = []
    for token, start, end in tokens:
        if start is None or end is None:
            continue
        if words and not any(ch.isalnum() for ch in token):
            words[-1][0] += token
        else:
            words.append([token, start, end])
    first, last = words[0][1], words[-1][2]
    # Kokoro's token clock includes model lead-in. Use detected audio endpoints for the edit.
    def at(raw):
        return speech_at + (speech_end - speech_at) * (raw - first) / (last - first)

    cues = []
    size = 3 if len(words) >= 6 else 2
    for i in range(0, len(words), size):
        chunk = words[i:i + size]
        tail = at(words[i + size][1]) if i + size < len(words) else speech_end + .095
        cues.append((at(chunk[0][1]), tail, "".join(word[0] for word in chunk).strip()))
    return cues


def voice_and_captions(output, sequence=SEQ, script=SCRIPT, *, title="The Last-Second Cake", filtering=None):
    track = np.zeros((sequence["seconds"]*RATE,2), dtype=np.float64)
    timing = json.loads((output / "voice" / "tokens.json").read_text(encoding="utf-8"))
    cues = []
    active_until = 0.0
    for line in script:
        slug = line["id"]
        start = sequence["narration"][slug]
        mono = read(output / "voice" / f"{slug}.wav").mean(axis=1, keepdims=True)
        active = np.flatnonzero(np.abs(mono[:, 0]) > gain(-41))
        trim = max(0, int(active[0]) - 864)
        last = min(len(mono), int(active[-1]) + 2500)
        clip = filter_band(mono[trim:last], 83, "highpass")
        if filtering is not None:
            clip = filtering(slug,clip)
        clip *= gain(-17.4) / max(1e-8, np.sqrt(np.mean(clip ** 2)))
        clip = .84 * np.tanh(clip / .84)
        if start < active_until - .01:
            raise ValueError(f"{slug} overlaps the previous Kokoro line by {active_until - start:.3f} seconds")
        active_until = start + len(clip) / RATE
        place(track, soften(clip, .013, .038), start)
        speech_start = start + (active[0] - trim) / RATE
        speech_end = start + (active[-1] - trim) / RATE
        cues.extend(words_for(timing[slug], speech_start, speech_end))
        print(f"{slug:<9} {speech_start:06.2f}–{speech_end:05.2f}")
    subtitle(output / "captions.ass", cues, title)
    return track


def ass_time(t):
    h, remaining = divmod(round(t * 100), 360000)
    m, remaining = divmod(remaining, 6000)
    s, ticks = divmod(remaining, 100)
    return f"{h}:{m:02}:{s:02}.{ticks:02}"


def subtitle(path, cues, title="The Last-Second Cake"):
    header = f"""[Script Info]
Title: {title}
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voice,Arial,62,&H00EBF8FF,&H00EBF8FF,&H003A262C,&H900E081B,-1,0,0,0,100,100,0,0,1,7,2,2,82,82,452,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for i, (start, end, text) in enumerate(cues):
        end = min(end, cues[i + 1][0]) if i + 1 < len(cues) else end
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Voice,,0,0,0,,{text}")
    path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def score(voice, tempo=144, shape_points=None):
    """Arrange the ticking chase cue at the requested tempo and mix levels."""
    music = np.zeros_like(voice)
    rng = np.random.default_rng(821)
    beat = 60 / tempo

    def note(when, pitch, level, pan, length, bass=False):
        t = np.arange(round(RATE * length)) / RATE
        phase = 2 * np.pi * 440 * 2 ** ((pitch - 69) / 12) * t
        env = (1 - np.exp(-t * 320)) * np.exp(-t * (8.0 if bass else 15.0))
        wave = np.sin(phase) + .27 * np.sin(phase * 2.003) + .10 * np.sin(phase * 3.01)
        if not bass:
            wave += .31 * np.sin(phase * 4.022) * np.exp(-t * 27)
        place(music, (wave * env * level)[:, None], when, pan)

    roots = (41, 41, 44, 39, 41, 46, 44, 39)
    t = np.arange(round(RATE * .105)) / RATE
    kick = np.sin(2 * np.pi * (47 * t + 1.6 * (1 - np.exp(-39 * t)))) * np.exp(-t * 44)
    for bar in range(int(np.ceil(len(voice)/RATE/(4*beat)))):
        start = .04 + bar * beat * 4
        root = roots[bar % len(roots)]
        for offset, delta in ((0, 0), (.75, 0), (1.50, 7), (2, 0), (2.75, 12), (3.50, 7)):
            note(start + offset * beat, root + delta, .076, 0, .31, True)
        for i, offset in enumerate((.50, 1.75, 2.50, 3.25)):
            note(start + offset * beat, 65 + ((i * 3 + bar) % 6), .046, .48 if i % 2 else -.40, .22)
        for step in range(8):
            when = start + step * beat / 2 + (0.017 if step % 2 else 0)
            noise = rng.uniform(-1, 1, (len(t), 1))
            hats = filter_band(noise, (5100, 10800), "bandpass")[:, 0] * np.exp(-t * 67)
            place(music, (hats * (.027 if step % 2 else .012))[:, None], when, .40 - .1 * step)
            if step in (0, 3, 4, 7):
                place(music, (kick * .075)[:, None], when)
            if step in (2, 6):
                snare = filter_band(noise, (850, 4300), "bandpass")[:, 0] * np.exp(-t * 36)
                place(music, (snare * .053)[:, None], when, -.16)
    seconds = np.arange(len(voice)) / RATE
    default_shape = ([0,.18,7.12,15.41,17.42,19.2,22,24.43,25,26.67,27.10,27.57,28.74,
                               29.8,30.43,31.09,32.23,34.57,36.65,36.92,37.83,38],
                      [.52,.86,.91,.88,1,.50,.50,.71,.62,.44,.08,.44,.22,.34,.19,.25,.58,.27,.17,.89,.83,0])
    shape = np.interp(seconds, *(shape_points or default_shape))
    stride = 480
    envelope = np.sqrt(np.mean(voice.reshape(-1, stride, 2) ** 2, axis=(1, 2)))
    envelope = uniform_filter1d(maximum_filter1d(envelope, 13), 11)
    duck = 1 - .35 * np.minimum(1, envelope / .085)
    gain_line = np.interp(seconds, np.arange(len(duck)) * stride / RATE, duck)
    return music * (shape * gain_line)[:, None]


def fx(output, library):
    assets = output / "assets"
    e = EVENTS
    sequence = [
        (assets / "mixkit-368.wav", 6.88, .2, 8.20, -33, -.15, 5200),
        (library / "water/sea_waves_loop.wav", 0, 4, 38, -33, .19, 6100),
        (library / "transitions/swoosh_flying.wav", .02, .19, .64, -21, -.23, 7300),
        (library / "pops/pop_light_whoosh.wav", 2.83, 0, .16, -24, .23, 7400),
        (library / "water/motorboat.wav", 3.58, 6.31, 4.55, -24, .12, 3450),
        (assets / "mixkit-720.wav", e["horn"], 0, .68, -15, -.12, 2100),
        (assets / "mixkit-542.wav", 7.22, .38, 4.62, -24, .15, 3250),
        (library / "cartoon/game_slide.wav", e["cart_roll"], .11, .91, -22, .24, 5700),
        (library / "impacts/hit_wood.wav", e["handle_break"], 0, .29, -14, -.08, 5000),
        (library / "transitions/swoosh_short.wav", e["slide"], .21, .73, -20, -.15, 6500),
        (library / "pops/pop_silly_cluster.wav", e["fruit"], 0, 1.13, -18, .25, 7800),
        (library / "ui/door_creak_open.wav", e["gate"]-.22, .22, 2.02, -19, -.19, 2750),
        (library / "transitions/whoosh_arrow.wav", e["leap"], 0, .62, -18, .12, 6800),
        (library / "impacts/punch_quick.wav", e["wrist"], 0, .35, -15, -.24, 3900),
        (library / "water/motorboat.wav", 17.85, 19.0, 20.15, -30, .12, 2900),
        (library / "transitions/sweep_fast.wav", e["release"]+.26, .12, .45, -23, .32, 7800),
        (library / "impacts/knife_slice.wav", e["duck"], .08, .35, -27, -.19, 6700),
        (library / "impacts/metal_hammer.wav", 23.07, .033, .11, -26, .24, 7400),
        (library / "impacts/body_fall_sand.wav", e["canopy"], .061, .51, -15, -.15, 5000),
        (library / "transitions/whoosh_air.wav", 25.25, .35, .92, -24, .28, 6200),
        (library / "impacts/bass_hit.wav", e["land"], 0, .35, -14, .06, 1800),
        (library / "pops/pop_dry.wav", e["land"]+.025, 0, .20, -18, .15, 7600),
        (library / "success/ding_bells.wav", 27.59, .07, .67, -23, .17, 6500),
        (library / "transitions/swoosh_accent.wav", e["blow"]-.08, .06, .48, -23, -.13, 6100),
        (library / "pops/pop_hard_click.wav", e["phone"], 0, .15, -24, .18, 7600),
        (library / "pops/pop_long.wav", e["timer"], .025, .22, -22, -.19, 7100),
        (library / "comedy/crowd_laugh.wav", e["reveal"]+.45, .10, .79, -23, .14, 5100),
    ]
    return mix_fx(sequence,SAMPLES)


def mix_fx(sequence,samples_count):
    effects = np.zeros((samples_count,2),dtype=np.float64)
    for source, start, skip, length, peak, pan, cut in sequence:
        samples = read(source)
        clip = samples[round(skip * RATE):round((skip + length) * RATE)]
        clip = filter_band(clip, cut, "lowpass")
        clip *= gain(peak) / max(1e-8, np.abs(clip).max())
        head, end = (.15, .24) if length > 4 else (.011, min(.20, length * .28))
        place(effects, soften(clip, head, end), start, pan)
    return effects


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("library", type=Path)
    args = parser.parse_args()
    voice = voice_and_captions(args.output)
    music, effects = score(voice), fx(args.output, args.library)
    for name, data in (("voice", voice), ("music", music), ("effects", effects), ("premix", voice + music + effects)):
        sf.write(args.output / f"{name}.wav", data, RATE, subtype="FLOAT")


if __name__ == "__main__":
    main()
