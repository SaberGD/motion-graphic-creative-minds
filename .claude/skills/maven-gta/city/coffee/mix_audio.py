"""Cut the five Kokoro lines, score the short and place recorded effects."""

import argparse
import json
from pathlib import Path
from math import gcd

import numpy as np
import soundfile as sf
from scipy import signal


HERE = Path(__file__).resolve().parent
RATE = 48000
TIMELINE = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
EVENTS = TIMELINE["events"]
SAMPLES = RATE * TIMELINE["seconds"]


def gain(db):
    return 10 ** (db / 20)


def stereo():
    return np.zeros((SAMPLES, 2), dtype=np.float64)


def read(path):
    samples, rate = sf.read(path, always_2d=True)
    common = gcd(rate, RATE)
    return signal.resample_poly(samples, RATE // common, rate // common, axis=0) if rate != RATE else samples


def filter_band(samples, cutoff, kind):
    return signal.sosfilt(signal.butter(2, cutoff, kind, fs=RATE, output="sos"), samples, axis=0)


def soften(samples, head, tail):
    for length, at_start in ((head, True), (tail, False)):
        count = min(len(samples), round(length * RATE))
        if count:
            ramp = np.linspace(0, 1, count)[:, None]
            if at_start:
                samples[:count] *= ramp
            else:
                samples[-count:] *= ramp[::-1]
    return samples


def place(bus, samples, seconds, pan=0.0):
    begin = round(seconds * RATE)
    remaining = min(len(samples), len(bus) - begin)
    if remaining > 0:
        bus[begin:begin + remaining] += samples[:remaining] * np.sqrt([1 - pan, 1 + pan])


def narrator(out):
    bus = stereo()
    used_until = 0
    for line in json.loads((HERE / "narration.json").read_text(encoding="utf-8")):
        mono = read(out / "voice" / f"{line['id']}.wav").mean(axis=1, keepdims=True)
        active = np.flatnonzero(np.abs(mono[:, 0]) > gain(-41))
        first, last = max(0, active[0] - 1440), min(len(mono), active[-1] + 2500)
        clip = filter_band(mono[first:last], 82, "highpass")
        clip *= gain(-17.5) / max(1e-8, np.sqrt(np.mean(clip ** 2)))
        clip = 0.84 * np.tanh(clip / 0.84)
        if line["start"] < used_until:
            raise ValueError(f"Narration overlaps at {line['id']}")
        used_until = line["start"] + len(clip) / RATE
        place(bus, soften(clip, 0.016, 0.047), line["start"])
        print(f"{line['id']}: {line['start']:.3f} to {used_until:.3f}", flush=True)
    return bus


def score():
    """An original 116 BPM muted-bass and plucked-key cue."""
    bus = stereo()
    rng = np.random.default_rng(716)
    beat = 60 / 116

    def note(when, pitch, length, level, pan, bass=False):
        t = np.arange(round(RATE * length)) / RATE
        frequency = 440 * 2 ** ((pitch - 69) / 12)
        phase = 2 * np.pi * frequency * t
        envelope = (1 - np.exp(-350 * t)) * np.exp(-t * (8 if bass else 12))
        color = np.sin(phase) + 0.31 * np.sin(phase * 2.006) + 0.12 * np.sin(phase * 3.01)
        if not bass:
            color += 0.20 * np.sin(phase * 4.006) * np.exp(-t * 18)
        clip = soften((level * color * envelope)[:, None], 0.002, 0.025)
        place(bus, clip, when, pan)

    roots = [43, 39, 46, 41, 43, 39, 46, 43]
    chords = [(67, 70, 74), (67, 70, 75), (65, 69, 72), (65, 69, 72)]
    for bar, root in enumerate(roots):
        start = 0.02 + bar * 4 * beat
        for offset, delta in ((0, 0), (0.75, 0), (1.5, 7), (2.75, 0), (3.5, 12)):
            note(start + offset * beat, root + delta, 0.39, 0.095, 0, True)
        for offset in (0.5, 2.5, 3.25):
            for i, pitch in enumerate(chords[bar % len(chords)]):
                note(start + offset * beat + i * 0.012, pitch, 0.33, 0.025, (-0.55, 0.43, 0.13)[i])
        for division in range(8):
            start_hit = start + division * beat / 2 + (0.016 if division % 2 else 0)
            t = np.arange(round(RATE * 0.09)) / RATE
            noise = filter_band(rng.uniform(-1, 1, (len(t), 1)), 4200, "highpass")[:, 0]
            clipped_hat = noise * np.exp(-t * 69) * (0.022 if division in (2, 6) else 0.012)
            place(bus, clipped_hat[:, None], start_hit, 0.30 if division % 2 else -0.25)
            if division in (0, 4, 7):
                kick = np.sin(2 * np.pi * (47 * t + 1.4 * (1 - np.exp(-40 * t)))) * np.exp(-t * 42)
                place(bus, (kick * 0.077)[:, None], start_hit)
    # Let the bump, cup click and splash each take the foreground before the groove returns.
    seconds = np.arange(SAMPLES) / RATE
    envelope = np.interp(seconds, [0, 0.13, 5.9, 6.29, 6.45, 7.0, 8.94, 10.2, 10.43, 10.73,
                                   11.92, 12.39, 12.63, 13.10, 13.46, 14.77, 15],
                         [0.18, .62, .83, .71, .17, .39, .42, .44, .10, .42, .37, .29, .05, .10, .87, .77, 0])
    return bus * envelope[:, None]


def effects(out, library):
    bus = stereo()
    samples = [
        # Source, picture cue, source offset, tail length, peak dB, pan, low pass.
        (library / "nature/sea_waves_birds.wav", 0.0, 4.0, 15.0, -30, 0.0, 5800),
        (library / "transitions/swoosh_flying.wav", 0.0, 0.18, 0.63, -21, 0.14, 6400),
        (library / "transitions/sweep_fast.wav", 1.32, 0.0, 0.31, -25, -0.28, 7800),
        (out / "assets/mixkit-1536.wav", 1.84, 1.24, 4.40, -21, 0.18, 2700),
        (out / "assets/mixkit-1538.wav", 3.94, 0.0, 2.30, -18, -0.13, 5180),
        (library / "impacts/bass_hit.wav", EVENTS["impact"], 0.00, 0.43, -12, 0.0, 900),
        (library / "impacts/hit_wood.wav", EVENTS["impact"] + .017, 0.036, 0.28, -17, -0.17, 2650),
        (library / "impacts/body_fall_sand.wav", EVENTS["impact"] + .40, 0.0, 0.38, -22, 0.14, 3100),
        (library / "transitions/swoosh_short.wav", 6.81, 0.0, 0.72, -23, 0.20, 4300),
        (library / "pops/bubble_soap.wav", EVENTS["separate"], 0.0, 0.30, -22, -0.10, 6800),
        (library / "pops/pop_dry.wav", EVENTS["seat"], 0.0, 0.23, -13, 0.17, 9200),
        (library / "water/splash_cartoon.wav", EVENTS["splash"], 0.0, 0.63, -14, -0.19, 8100),
        (library / "pops/pop_bubble.wav", EVENTS["drip"], 0.0, 0.16, -22, -0.20, 7700),
        (out / "assets/mixkit-1554.wav", 13.40, 0.12, 1.60, -20, 0.12, 4150),
    ]
    for source, start, skip, length, peak, pan, cutoff in samples:
        origin = read(source)
        clip = origin[round(skip * RATE):round((skip + length) * RATE)].copy()
        filtered = filter_band(clip, cutoff, "lowpass")
        filtered *= gain(peak) / max(1e-6, np.abs(filtered).max())
        tail = min(0.31, length * 0.38)
        place(bus, soften(filtered, min(0.012, length * 0.07), tail), start, pan)
    return bus


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("sfx_library", type=Path)
    args = parser.parse_args()
    voice, music, sfx = narrator(args.output), score(), effects(args.output, args.sfx_library)
    for name, bus in (("narration", voice), ("score", music), ("effects", sfx), ("premix", voice + music + sfx)):
        sf.write(args.output / f"{name}.wav", bus, RATE, subtype="FLOAT")


if __name__ == "__main__":
    main()
