"""Edit Adam's narration against the mission clock and mix the recorded effects."""

import argparse
import json
from pathlib import Path
import sys

import soundfile as sf

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from delivery.mix_delivery import RATE,filter_band,mix_fx,score,voice_and_captions

SEQ=json.loads((HERE/"sequence.json").read_text(encoding="utf-8"))
SCRIPT=json.loads((HERE/"narration.json").read_text(encoding="utf-8"))


def radio_filter(slug, samples):
    return filter_band(samples,(340,3200),"bandpass") if slug=="reply" else samples


def mission_fx(library, vehicles, length):
    e=SEQ["events"]
    cues=[
        (library/"water/sea_waves_loop.wav",0,4,30,-32,.12,5100),
        (library/"transitions/whoosh_fast.wav",.05,.19,.58,-23,.12,6500),
        (library/"electric/static_crackles.wav",e["blackout"],.04,.38,-17,-.16,5900),
        (vehicles/"mixkit-1536.wav",e["engine"],1.35,3.0,-18,.08,2900),
        (library/"impacts/metal_hammer.wav",e["gate"]+.26,.03,.31,-16,-.23,4000),
        (library/"water/splash_sea.wav",e["flood"],.16,1.06,-20,-.13,4800),
        (vehicles/"mixkit-1538.wav",e["detour"]+.54,.03,2.55,-17,-.15,5150),
        (library/"transitions/swoosh_accent.wav",e["mirror"]+.20,.21,.33,-22,.24,7100),
        (library/"impacts/body_fall_sand.wav",14.71,.06,.44,-23,-.14,4700),
        (vehicles/"mixkit-1536.wav",15.33,3.58,4.32,-22,.12,2300),
        (library/"electric/buzz_glitch.wav",e["radio"],.10,.37,-18,.09,5400),
        (library/"transitions/sweep_fast.wav",19.18,.05,.49,-23,.17,7800),
        (library/"impacts/hit_wood.wav",e["arrival"]-.17,.033,.23,-23,-.12,3600),
        (library/"pops/pop_hard_click.wav",e["plug"],.02,.22,-14,.13,7600),
        (library/"success/ding_bells.wav",e["power"]+.08,.08,1.07,-17,.16,6100),
        (library/"electric/static_crackles.wav",e["reply"]-.075,.21,.16,-23,-.08,5000),
        (library/"water/windy_sea.wav",e["return"],4.0,2.67,-24,-.02,4700),
    ]
    return mix_fx(cues,length)


def mission_labels(path):
    header=path.read_text(encoding="utf-8")
    styles=("Style: Task,Arial,53,&H00B9F3FA,&H00B9F3FA,&H0036262C,&H880E081B,-1,0,0,0,100,100,3,0,1,6,1,7,86,86,205,1\n"
            "Style: TaskSmall,Arial,29,&H00E5F8FF,&H00E5F8FF,&H0036262C,&H880E081B,-1,0,0,0,100,100,1,0,1,4,1,7,87,86,275,1\n")
    labels=("Dialogue: 1,0:00:00.22,0:00:02.50,Task,,0,0,0,,SIGNAL RUN\n"
            "Dialogue: 1,0:00:00.34,0:00:02.50,TaskSmall,,0,0,0,,DELIVER THE RELAY BATTERY\n"
            "Dialogue: 1,0:00:23.90,0:00:25.54,Task,,0,0,0,,RELAY ONLINE\n"
            "Dialogue: 1,0:00:27.40,0:00:29.83,TaskSmall,,0,0,0,,NEW OBJECTIVE   RETURN THE TRUCK\n")
    path.write_text(header.replace("\n[Events]","\n"+styles+"\n[Events]")+labels,encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("sfx_library",type=Path)
    parser.add_argument("vehicle_recordings",type=Path)
    args=parser.parse_args()
    out=args.output
    voice=voice_and_captions(out,SEQ,SCRIPT,title="Signal Run",filtering=radio_filter)
    mission_labels(out/"captions.ass")
    shape=([0,.15,4.05,5.90,6.30,6.72,7.15,10.10,11.95,15.22,17.82,18.35,19.4,21.04,21.45,22.09,22.44,23.89,25.3,25.87,27.17,29.45,30],
           [.51,.75,.88,.92,.47,.15,.48,.63,.97,1,.63,.23,.68,.89,.36,.08,.71,.96,.44,.23,.62,.77,0])
    music=score(voice,tempo=146,shape_points=shape)
    fx=mission_fx(args.sfx_library,args.vehicle_recordings,len(voice))
    for name,track in (("voice",voice),("music",music),("effects",fx),("premix",voice+music+fx)):
        sf.write(out/f"{name}.wav",track,RATE,subtype="FLOAT")


if __name__=="__main__":
    main()
