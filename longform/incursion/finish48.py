"""Frame-locked output. Keep review transport independent of the archive master."""
from pathlib import Path
import json,subprocess,sys,math
from longform.delivery import verify
def ff(*args):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
def info(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
def assemble():
    reels=Path('reels');base=Path('output');base.mkdir(exist_ok=True)
    paths=[reels/str(i) for i in range(7)]
    tracks=[];frames=0;subs=[];clock=[]
    def code(i):
        msec=round(i*1000/30)
        return f'{msec//3600000:02}:{msec//60000%60:02}:{msec//1000%60:02},{msec%1000:03}'
    with open('join.pcm','wb') as out:
        for p in paths:
            meta=json.loads((p/'timing.json').read_text());n=meta['frames']
            assert int(info(p/'picture.mp4')[0]['nb_frames'])==n
            tracks.append("file '"+str(p/'picture.mp4')+"'")
            tracks.append(f"duration {n/30:.9f}")
            raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(p/'mix.wav'),'-f','f32le','-ac','2','-ar','48000','-'])
            assert len(raw)==n*1600*8
            for section in meta['parts']:
                a=section['at'];b=a+section['card']
                if b>a:
                    assert not raw[12800*a:12800*b].strip(b'\0')
                    clock.append([section['k'],frames+a,b-a])
                for f,g,s in section['subs']:
                    subs.append(f'{len(subs)+1}\n{code(frames+b+f)} --> {code(frames+b+g)}\n{s}\n')
            out.write(raw);frames+=n
    assert len(clock)==12
    (base/'Cucla_48h.srt').write_text('\n'.join(subs),encoding='utf-8-sig')
    Path('files.txt').write_text('\n'.join(tracks)+'\n')
    dest=base/'Cucla_48h.mp4'
    ff('-f','concat','-safe',0,'-i','files.txt','-f','f32le','-ac',2,'-ar',48000,'-i','join.pcm','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.7:LRA=9','-ar',48000,'-c:a','aac','-b:a','192k','-movflags','+faststart',dest)
    result=verify(dest)
    assert result['frames']==frames
    result.update(cards=clock,seconds=frames/30,public=False)
    (base/'review.json').write_text(json.dumps(result))
    print(result,flush=True)
def mobile():
    base=Path('output');src=base/'Cucla_48h.mp4';dest=base/'Cucla_48h_Telegram.mp4'
    sec=float(info(src)[0]['duration'])
    b=math.floor(46000000*8/sec/1000)-98
    for rate in [b,int(.87*b)]:
        ff('-i',src,'-vf','scale=960:540:flags=lanczos,setsar=1','-c:v','libx264','-b:v',f'{rate}k','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-preset','veryfast','-threads',4,'-pix_fmt','yuv420p','-g',90,'-c:a','aac','-b:a','96k','-movflags','+faststart',dest)
        if dest.stat().st_size<48900000:break
    v,a=info(dest)
    assert dest.stat().st_size<48900000 and v['display_aspect_ratio']=='16:9' and v['sample_aspect_ratio']=='1:1'
    assert v['nb_frames']==info(src)[0]['nb_frames'] and abs(sec-float(a['duration']))<.1
    ff('-ss',6,'-i',src,'-frames:v',1,'-vf','scale=320:180,setsar=1','-q:v',2,base/'thumb.jpg')
    print(dest.stat().st_size,v['width'],v['height'],v['nb_frames'])
if __name__=='__main__':
    if 'mobile' in sys.argv:mobile()
    else:assemble()
