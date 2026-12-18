"""Cục Lạ • private animation proof, first three lines of the approved Elio take."""
import hashlib,json,sys,subprocess,math
from pathlib import Path
from longform.fullframe import ca, W,H,overlay,presence15,light16,rgb,smooth
from .harbor import world,box,rect,line,oval,dot,poly,D,glow
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import resample_poly
import quiet33,continuity27
from longform.delivery import verify
from longform.archive import need

KEY="cf3ffd23e8d30929dcc5a0ec82badbd33f81f0f9a9f1878fb7b6721d9bdbadad"
TAKE="06a12d7f713e8ea79e5f1e95444a793f10f4d165a116ecea69e090c9dc183b0d"
CUTS=(0,109,199,350,435)
CAPTIONS=[
(0,1.08,"Một buổi sáng,"),
(1.08,2.57,"Cục Lạ thức dậy,"),
(2.57,3.56,"bước ra ngoài"),
(3.56,6.45,"và phát hiện có thêm một Trái Đất trên bầu trời."),
(7.04,8.08,"Tin vui là"),
(8.08,10.37,"nhân loại cuối cùng cũng tìm thấy sự sống ngoài hành tinh."),
(10.66,11.74,"Tin buồn là"),
(11.74,14.15,"hành tinh đó đang lao thẳng về phía chúng ta.")]
def radio(c,t):
    c.save();c.translate(1098,745)
    box(c,-55,0,386,29,'9E5239')
    for x in (-38,264):box(c,x,29,28,117,'6B392B')
    line(c,[(224,-133),(309,-353)],D,7);line(c,[(224,-133),(309,-353)],'F4DEB4',3);dot(c,309,-353,6,D)
    line(c,[(43,-147),(43,-185),(193,-185),(193,-147)],D,12)
    box(c,-6,-160,278,160,'79382A');box(c,0,-157,255,149,'F39B46')
    box(c,9,-140,238,122,'FFE0A0')
    dot(c,78,-80,55,D);dot(c,78,-80,45,'466073')
    for j in range(-6,7):
        w=(45**2-(j*7)**2)**.5;line(c,[(78-w,-80+j*7),(78+w,-80+j*7)],D,4)
    box(c,142,-126,95,37,D)
    for j in range(13):rect(c,148+j*6,-121,2,6+j%3*4,'FFF5B7')
    rect(c,188,-123,3,29,'F75738')
    for x in (165,216):
        dot(c,x,-55,20,D);dot(c,x,-55,14,'D69240');line(c,[(x,-55),(x+6,-65)],'FFEDB9',4)
    glow(c,188,-106,54,'E3FF7F',.55+.35*math.sin(t*10))
    c.restore()

def frame(i):
    t=i/30
    j=next(k for k in range(4) if i<CUTS[k+1])
    n=CUTS[j+1]-CUTS[j];q=(i-CUTS[j])/(n-1)
    s=ca.ImageSurface(ca.FORMAT_RGB24,W,H);c=ca.Context(s)
    c.set_line_join(1);c.set_line_cap(1)
    zoom=(1.34-.085*smooth(q),1.0,1.23+.035*smooth(q),1.02-.02*smooth(q))[j]
    c.save()
    c.translate((1-zoom)*[565,900,905,820][j],(1-zoom)*885)
    c.scale(zoom,zoom)
    world(c,t,j,q)
    radio(c,t)
    x,h,pose=[(763,644,'turn_back'),(651,473,'turn_front'),(799,620,'look_back'),(640,499,'turn_back')][j]
    h=484
    x=715
    step=smooth(min(1,max(0,(q-.56)/.39))) if not j else 1
    x-=88*(1-step)
    u=[smooth(min(1,max(0,(q-.44)*1.58))),q*.67,q,.96*q][j]
    tilt=[.04*math.sin(2*math.pi*q),-.06*math.sin(math.pi*q),.105*math.sin(math.pi*q),-.125*smooth(min(1,q*2.1))][j]
    b=dict(beat_id=f'b{j+1:02}',pose=pose,place='ridge',performance=dict(fmt='long',layout='longform_full_v1',
          hit=.42,role='explain',energy=.5,duration=n/30,intent='explain',seed=19,turn_style='grounded_quarter',
          tilt=tilt,blinks=[.14,.73] if j!=3 else [.12]))
    if not j:
        b['performance']['stride']=step
    target=(1190,610+55*math.sin(q*5)) if j==2 else (1060,198 if j else 590-390*step)
    light=c.user_to_device(1230,432)
    actor=presence15.direct_actor(c,b,t,u,x,885,h,0,1,target=target)
    c.restore()
    light16.apply(c,actor,b,light16.Key(light,rgb('FFF2C1'),.85,.11),0)
    top=ca.ImageSurface(ca.FORMAT_ARGB32,W,H)
    sub=next((v for a,b,v in CAPTIONS if a<=t<b),'')
    overlay(ca.Context(top),s,'',sub)
    proof=actor.inspect(top)
    actor.paint(c);c.set_source_surface(top,0,0);c.paint()
    presence15.verify_composite(actor,s,top)
    return s,proof

def music(wav,dest):
    need(hashlib.sha256(wav.read_bytes()).hexdigest()==TAKE,'unexpected take')
    rate,voice=read(wav);need(rate==24000,'rate')
    n=CUTS[-1]*1600
    v=resample_poly(voice[:n//2].astype(np.float32)/32768,2,1)
    m,_=quiet33.score(n,brisk=False)
    m*=.068/max(.0001,np.max(np.abs(m)))
    for moment,kind,gain in [(.75,'chirp',.5),(2.66,'step',.44),(3.17,'step',.38),(3.59,'swish',.29),(11.62,'swish',.37)]:
        quiet33.place(m,int(moment*48000),quiet33.effect(kind,45)*gain,.18)
    t=np.arange(n)/48000
    low=np.maximum(0,t-11.68)
    m+=((.032*np.sin(2*np.pi*(81*low-5*low**2))*np.exp(-low*.76)*np.minimum(1,low*10))[:,None])
    m*=np.interp(t,[0,.35,6,6.65,7,10,10.6,11.55,11.8,14,14.48],[0,1,1,1.45,1,1,.15,.15,1.4,1,0])[:,None]
    mix=m+v[:,None]*.75
    mix*=np.clip((14.48-t)*3,0,1)[:,None]
    write(dest,48000,mix.astype(np.float32))

def run(wav,out):
    out.mkdir(parents=True,exist_ok=True)
    music(wav,out/'mix.wav')
    raw=out/'scene.mp4';final=out/'Cucla_Incursion_V2.mp4'
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-threads','3','-pix_fmt','yuv420p',str(raw)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        seq=continuity27.Sequence(dict(start_frame=0,end_exclusive=CUTS[-1],beat_id='open'))
        stats=[]
        for i in range(CUTS[-1]):
            surf,qa=frame(i);seq.add(i,surf);stats.append(qa['pixels'])
            p.stdin.write(surf.get_data())
        p.stdin.close();need(p.wait()==0,'encode');seq.finish()
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-i',str(out/'mix.wav'),'-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',str(final)],check=True)
    report=verify(final)
    need(report['frames']==CUTS[-1],'frame count')
    ratios=[min(stats[a:b])/max(stats[a:b]) for a,b in zip(CUTS,CUTS[1:])]
    need(min(ratios)>.80,'silhouette narrowed')
    report.update(area_min_over_max=ratios,voice='Elio stored excerpt',published=False)
    (out/'qc.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
