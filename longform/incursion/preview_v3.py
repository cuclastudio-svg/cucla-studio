"""Cục Lạ • private animation proof, first four lines of the approved Elio take."""
import hashlib,json,sys,subprocess,math
from pathlib import Path
from longform.fullframe import ca, W,H,overlay,presence15,light16,rgb,smooth
from .harbor import world,box,rect,line,oval,dot,poly,D,glow
from .bridges import cutaway,details,ramp
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import resample_poly
import quiet33,continuity27
from longform.delivery import verify
from longform.archive import need

KEY="cf3ffd23e8d30929dcc5a0ec82badbd33f81f0f9a9f1878fb7b6721d9bdbadad"
TAKE="06a12d7f713e8ea79e5f1e95444a793f10f4d165a116ecea69e090c9dc183b0d"
CUTS=(0,109,199,350,435,840)
CAPTIONS=[
(0,1.08,"Một buổi sáng,"),
(1.08,2.57,"Cục Lạ thức dậy,"),
(2.57,3.56,"bước ra ngoài"),
(3.56,6.45,"và phát hiện có thêm một Trái Đất trên bầu trời."),
(7.04,8.08,"Tin vui là"),
(8.08,10.37,"nhân loại cuối cùng cũng tìm thấy sự sống ngoài hành tinh."),
(10.66,11.74,"Tin buồn là"),
(11.74,14.15,"hành tinh đó đang lao thẳng về phía chúng ta."),
(15.10,17.49,"Nếu đây là Avengers: Doomsday,"),
(17.49,20.07,"nhân loại còn có các siêu anh hùng đứng ra giải cứu.")]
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
    j=next(k for k in range(5) if i<CUTS[k+1])
    n=CUTS[j+1]-CUTS[j];q=(i-CUTS[j])/(n-1)
    s=ca.ImageSurface(ca.FORMAT_RGB24,W,H);c=ca.Context(s)
    c.set_line_join(1);c.set_line_cap(1)
    # Continuous camera, gesture and stance clocks span all shot boundaries.
    zoom=1.32-.32*ramp(t,2.92,4.22)+.18*ramp(t,6.05,7.53)-.18*ramp(t,10.43,11.51)+.12*ramp(t,16.2,19.8)
    c.save()
    c.translate((1-zoom)*720,(1-zoom)*885)
    c.scale(zoom,zoom)
    view=0 if t<3.61 else 1
    world(c,t,view,q,ramp(t,3.61,4.07))
    details(c,t)
    radio(c,t)
    x,h,pose=715,484,'look_back'
    step=ramp(t,2.48,3.52)
    x-=88*(1-step)
    u=.5*ramp(t,1.94,3.88)+.5*ramp(t,4.95,6.94)
    if t>7:u=ramp(t,7,11.43)
    if t>11.44:u=ramp(t,11.44,15.26)
    if t>15.26:u=ramp(t,15.26,27.98)
    tilt=.028*math.sin(t*2)+.103*ramp(t,7,8.5)*(1-ramp(t,9.45,10.65))-.108*ramp(t,11.26,12.56)*(1-ramp(t,14,15.48))
    b=dict(beat_id=f'b{j+1:02}',pose=pose,place='ridge',performance=dict(fmt='long',layout='longform_full_v1',
          hit=.42,role='explain',energy=.5,duration=n/30,intent='explain',seed=19,turn_style='grounded_quarter',
          tilt=tilt,blinks=[.19,.84]))
    if t<3.61:
        b['performance']['stride']=step
    aim=ramp(t,6.18,7.23)*(1-ramp(t,10.4,11.27))
    target=(1060+130*aim,590-390*step+420*aim)
    cutaway(c,t)
    if t>15.5:
        from .ensemble import draw
        c.identity_matrix();draw(c,t)
        move=ramp(t,15.5,16.42);a=ramp(t,24.21,25.56)
        x=715-455*move+700*a;h=484+(zoom-1)*484*(1-move)+185*a
        target=(1110+390*math.sin(t*2),420)
        c.translate(0,60*a)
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
    v=resample_poly(voice[:484800].astype(np.float32)/32768,2,1)
    v=np.pad(v,(0,n-len(v)))
    m,_=quiet33.score(n,brisk=False)
    m*=.068/max(.0001,np.max(np.abs(m)))
    for moment,kind,gain in [(.75,'chirp',.5),(2.66,'step',.44),(3.17,'step',.38),(3.59,'swish',.29),(11.62,'swish',.37)]+[(p,"swish",.29) for p in (15.85,18.72,21.59,24.46)]:
        quiet33.place(m,int(moment*48000),quiet33.effect(kind,45)*gain,.18)
    t=np.arange(n)/48000
    low=np.maximum(0,t-11.68)
    m+=((.032*np.sin(2*np.pi*(81*low-5*low**2))*np.exp(-low*.76)*np.minimum(1,low*10))[:,None])
    m*=np.interp(t,[0,.35,6,6.65,7,10,10.6,11.55,11.8,14,15.14,18,20,20.4,24.5,27,28],[0,1,1,1.45,1,1,.15,.15,1.4,1,.48,.8,.84,1.8,2.2,1.6,0])[:,None]
    mix=m+v[:,None]*.75
    mix*=np.clip((27.99-t)*3,0,1)[:,None]
    write(dest,48000,mix.astype(np.float32))

def run(wav,out):
    out.mkdir(parents=True,exist_ok=True)
    music(wav,out/'mix.wav')
    raw=out/'scene.mp4';final=out/'Cucla_Incursion_V3_Cast.mp4'
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-threads','3','-pix_fmt','yuv420p',str(raw)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        seq=continuity27.Sequence(dict(start_frame=0,end_exclusive=CUTS[-1],beat_id='open'))
        stats=[]
        for i in range(CUTS[-1]):
            surf,qa=frame(i);seq.add(i,surf);stats.append(qa['pixels']/(qa['box'][3]-qa['box'][1])**2)
            if i==796:surf.write_to_png(str(out/"Cucla_Thumbnail_V3.png"))
            p.stdin.write(surf.get_data())
        p.stdin.close();need(p.wait()==0,'encode');seq.finish()
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-i',str(out/'mix.wav'),'-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=8','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',str(final)],check=True)
    report=verify(final)
    need(report['frames']==CUTS[-1],'frame count')
    ratios=[min(stats[a:b])/max(stats[a:b]) for a,b in zip(CUTS,CUTS[1:])]
    need(min(ratios)>.80,'unexpected scale change')
    report.update(normalized_area_min_over_max=ratios,voice='Elio stored excerpt',published=False)
    (out/'qc.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
