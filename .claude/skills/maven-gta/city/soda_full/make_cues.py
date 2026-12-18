"""Real-sfx cue sheet for One Kick (full) from timeline.json -> out/sound/cues.json."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
EV = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))["events"]
F = lambda f: round((f - 1) / 30, 3)
S = "D:/reels/assets-shared/sfx/"; FO = S + "foley/"
STEPS = "D:/reels/github/cartoon-short-v2/coastal_city/delivery/out/assets/mixkit-542.wav"
ON = [0.19, 0.8, 1.39, 1.98, 2.52, 3.08, 3.66, 4.24, 4.82]
c = lambda f, label, file, role, **k: dict(t=F(f), label=label, file=file, role=role, **k)
cues = [
    c(EV["feed"] - 4, "bill slides in", S + "paper/paper_slide.wav", "paper", gain_db=-8, max_dur=0.5),
    c(EV["eaten"], "machine swallows bill", S + "paper/paper_quick_a.wav", "paper", gain_db=-10),
    c(EV["press1"], "button press 1", FO + "mk-1122_metal_click.wav", "click", slice="first", gain_db=-2),
    c(EV["press2"], "button press 2", FO + "mk-1122_metal_click.wav", "click", slice="first", gain_db=-4, pitch=-1),
    c(EV["palm"], "palm on glass", S + "impacts/slap.wav", "foley", gain_db=-10, highpass=250),
    c(EV["doors"], "arcade doors swing", S + "transitions/whoosh_air.wav", "whoosh", gain_db=-10, highpass=300),
    c(EV["toss"], "wrench toss", S + "transitions/swoosh_short.wav", "whoosh", gain_db=-8),
    c(EV["wrench_land"], "wrench lands", FO + "mk-835_metal_tool_drop.wav", "foley", gain_db=-4),
    c(EV["impact"], "kick on machine", FO + "mk-2980_metal_hit_factory.wav", "hit", gain_db=0,
      layers=[dict(dt=0.0, file=S + "impacts/punch_strong.wav", role="hit", gain_db=-7)]),
    c(EV["gate"] + 1, "cans gush", FO + "mk-396_metal_objects_falling.wav", "foley", gain_db=-11, anchor="start", max_dur=2.0),
    c(EV["gate"] + 6, "cans hit floor", FO + "mk-389_can_fall_empty.wav", "foley", gain_db=-6),
    c(EV["stream_a"] + 6, "cans roll down boardwalk", FO + "mk-785_metal_cans_impacts.wav", "foley", gain_db=-10, max_dur=2.4),
    c(EV["stream_a"] + 40, "cans drop off edge", FO + "mk-393_metal_falling_noisy.wav", "foley", gain_db=-12),
    c(EV["stream_b"] + 10, "cans on jetty planks", FO + "mk-399_can_fall_metal.wav", "foley", gain_db=-10),
    c(EV["stream_b"] + 34, "cans into garage", FO + "mk-3158_thin_metal_plate_drop.wav", "foley", gain_db=-12),
    c(526, "Rami's spanner", FO + "mk-853_wrench_metal_noises.wav", "foley", gain_db=-14, anchor="start", max_dur=1.6),
    c(EV["garage_in"] + 12, "first cans roll in", FO + "mk-820_metal_tool_falling.wav", "foley", gain_db=-14),
    c(576, "buried in cans", FO + "mk-396_metal_objects_falling.wav", "foley", gain_db=-9, anchor="start", max_dur=1.4),
    c(EV["head_can"], "can on Rami's head", FO + "mk-2177_metal_grill_hit.wav", "foley", gain_db=-10, max_dur=0.35),
    c(EV["dollar_out"], "machine spits the dollar", S + "paper/paper_slide.wav", "paper", gain_db=-6, max_dur=0.6),
    c(EV["launch"], "the one can pops out", S + "pops/pop_hard_click.wav", "pop", gain_db=-3),
    c(EV["catch"], "catch", S + "impacts/slap.wav", "foley", gain_db=-10, highpass=200, anchor="peak"),
]
for i, f in enumerate(range(164, 260, 10)):
    o = ON[i % len(ON)]
    cues.append(c(f, "hana step", STEPS, "click", slice=[max(0, o - 0.02), 0.28], gain_db=-16, anchor="start"))
cues.sort(key=lambda x: x["t"])
sheet = {"video": str(HERE / "out" / "sound" / "picture.mp4").replace("\\", "/"), "keep_audio": "auto",
         "base_audio": [{"file": str(HERE / "out" / "sound" / "voice.wav").replace("\\", "/"), "keep_level": True}],
         "cues": cues}
(HERE / "out" / "sound" / "cues.json").write_text(json.dumps(sheet, indent=1), encoding="utf-8")
print(len(cues), "cues")
