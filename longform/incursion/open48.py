"""Replace only the first visible second, then resume the untouched closed GOP."""
from pathlib import Path
from .finish48 import info,ff
import subprocess,json,re,sys
def head():
    from .film import paint,ca,overlay
    part=json.loads(Path('reels/0/timing.json').read_text())['parts'][0]
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-video_size','1920x1080','-framerate','30','-i','pipe:0','-an','-vf','setsar=1','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','2','-g','90','intro.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i in range(30):
            s,tag,sub=paint(part,i,None)
            overlay(ca.Context(s),s,tag,sub)
            enc.stdin.write(s.get_data())
        enc.stdin.close()
        assert not enc.wait()
def cut(src):
    out=Path('output');out.mkdir(exist_ok=True)
    assert info(src)[0]['nb_frames']=='17247'
    ff('-ss',3,'-i',src,'-an','-c:v','copy','rest.mp4')
    assert info('rest.mp4')[0]['nb_frames']=='17157'
    Path('splice.txt').write_text("file 'intro.mp4'\nduration 1.000000\nfile 'rest.mp4'\n")
    final=out/'Cucla_48h_Final.mp4'
    ff('-f','concat','-safe',0,'-i','splice.txt','-ss',2,'-i',src,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',final)
    v,a=info(final)
    print(v['nb_frames'],v['avg_frame_rate'],v['duration'],a['duration'])
    assert int(v['nb_frames'])==17187 and v['avg_frame_rate']=='30/1' and abs(float(a['duration'])-572.9)<.002
def shift():
    def adjust(m):
        h,mm,s=map(int,m.groups());t=h*3600+mm*60+s-2
        assert t>=0
        return f'{t//3600:02d}:{t//60%60:02d}:{t%60:02d}'
    p=Path('output/Cucla_48h.srt')
    p.with_name('Cucla_48h_Final.srt').write_text(re.sub(r'(\d\d):(\d\d):(\d\d)(?=,\d{3})',adjust,p.read_text()))
if __name__=='__main__':
    if len(sys.argv)>1:cut(sys.argv[1])
    else:head();cut('output/Cucla_48h.mp4');shift()
