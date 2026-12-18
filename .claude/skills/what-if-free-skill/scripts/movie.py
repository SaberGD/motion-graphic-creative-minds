"""Create a project, render stills or export a film from an authored JSON scene."""
import argparse, json, math, os, pathlib, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def check(ok, message):
    if not ok: raise SystemExit(message)
def run(cmd, capture=False):
    result=subprocess.run(cmd,stdout=subprocess.PIPE if capture else None,stderr=subprocess.STDOUT if capture else None,text=True,errors='replace')
    if result.returncode: raise SystemExit(result.stdout or 'Process failed')
    return result.stdout
def scene_check(scene):
    duration=scene['duration']
    check(0<duration and math.isclose(duration*30,round(duration*30)), 'Use a positive whole number of frames at 30 fps')
    check(scene['shots'] and scene['shots'][0][0]==0,'Start shots at zero')
    check(isinstance(scene['hits'],list),'Supply hits, even if empty')
    def monotone(keys):
        check(all(0<=k[0]<=duration for k in keys) and all(a[0]<b[0] for a,b in zip(keys,keys[1:])), 'Order key times strictly within the scene')
    monotone(scene['shots'])
    for shot in scene['shots']:
        check(len(shot) in (8,9) and min(shot[3],shot[6])>=1 and shot[0]<duration,'Check shot fields, zoom and duration')
    for actor in scene['actors']:
        keys=actor['keys']
        check(keys and len(keys[0])>=4 and keys[0][3], 'First actor key needs a face')
        check(actor['dir'] in (1,-1) and actor['size']>0,'Check actor direction and size')
        monotone(keys)
    return round(duration*30)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['new','preview','film'])
    p.add_argument('project',type=Path)
    p.add_argument('--scene',default='example.json')
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--audio',type=Path,help='Time-aligned effects or mixed stem')
    p.add_argument('--music',type=Path)
    p.add_argument('--offset',type=float,default=0)
    p.add_argument('--music-db',type=float,default=-10)
    a=p.parse_args()
    project=a.project.resolve()
    kit=project/'kit'
    if a.mode=='new':
        project.mkdir(parents=True,exist_ok=False)
        shutil.copytree(ROOT/'assets'/'kit',kit)
        print(kit/'workshop.html')
        return
    check(Path(a.scene).name==a.scene and a.scene.endswith('.json'),'Use a JSON filename inside project/kit')
    scene=json.loads((kit/a.scene).read_text(encoding='utf-8-sig'))
    count=scene_check(scene)
    frames=[sys.executable,str(kit/'render.py'),a.scene]
    name=Path(a.scene).stem
    folder=project/'frames'/name
    if a.mode=='preview':
        picks=a.frames or sorted({0,count//2,count-1})
        check(all(0<=i<count for i in picks),'Frame outside scene')
        run(frames+list(map(str,dict.fromkeys(picks))))
        print(folder)
        return
    check(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg and ffprobe required')
    audio=[]
    if a.audio: audio+=['-i',str(a.audio.resolve(strict=True))]
    if a.music: audio+=['-ss',str(a.offset),'-i',str(a.music.resolve(strict=True))]
    out=project/(name+'.mp4')
    check(not out.exists(),'Output exists. Choose a new scene filename or move the previous export first.')
    run(frames)
    cmd=['ffmpeg','-v','error','-framerate','30','-i',str(folder/'%04d.jpg')]
    with tempfile.TemporaryDirectory(dir=project) as temp:
        if audio:
            length=str(count/30)
            src='[0:a]aresample=48000,aformat=channel_layouts=stereo'
            if a.music and a.audio:
                src+='[fx];[1:a]aresample=48000,aformat=channel_layouts=stereo,volume='+str(a.music_db)+'dB[m];[fx][m]amix=inputs=2:normalize=0'
            src+=',apad,atrim=duration='+length+',afade=t=out:st='+str(max(0,count/30-.22))+':d=0.22'
            stem=Path(temp)/'mix.wav'
            run(['ffmpeg','-v','error',*audio,'-filter_complex',src+'[mix]','-map','[mix]','-c:a','pcm_f32le',str(stem)])
            norm='loudnorm=I=-14:TP=-2:LRA=11'
            log=run(['ffmpeg','-hide_banner','-i',str(stem),'-af',norm+':print_format=json','-f','null','-'],True)
            stats=json.loads(log[log.rfind('{'):log.rfind('}')+1])
            check(math.isfinite(float(stats['input_i'])),'Check for silent audio or invalid music offset')
            for key in ('i','tp','lra','thresh'):
                norm+=':measured_'+key+'='+stats['input_'+key]
            norm+=':offset='+stats['target_offset']+':linear=true'
            cmd+=['-i',str(stem),'-af',norm,'-ar','48000','-c:a','aac','-b:a','320k','-flags:a','+bitexact']
        cmd+=['-t',str(count/30),'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,noise=alls=3:allf=t','-c:v','libx264','-crf','16','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','60000','-map_metadata','-1','-fflags','+bitexact','-bsf:v','filter_units=remove_types=6','-brand','mp42','-movflags','+faststart',str(out)]
        run(cmd)
    info=json.loads(run(['ffprobe','-v','error','-show_streams','-of','json',str(out)],True))
    check(int(info['streams'][0]['nb_frames'])==count,'Unexpected video frame count')
    qc=run(['ffmpeg','-hide_banner','-nostats','-i',str(out),'-vf','blackdetect=d=0.03:pix_th=0.05',*(['-af','ebur128=peak=true:framelog=verbose'] if audio else []),'-f','null','-'],True)
    (project/(name+'.qc.txt')).write_text(qc,encoding='utf8')
    print(out,count,'frames, black intervals',qc.count('black_start:'))
    if audio:print(qc.split('Summary:')[-1][-530:])
if __name__=='__main__':main()
