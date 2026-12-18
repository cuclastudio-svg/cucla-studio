"""Render one independently checked chapter from the immutable spoken take."""
from .record import chapters,words,lookup
from .clock import card,span,backdrop,surface,ramp,CUES
from .sets48 import scene
from .score import generate
from longform.fullframe import ca,overlay,mask
from pathlib import Path
import json,subprocess,sys,math,os
import autoalign,quiet33
from scipy.io.wavfile import read,write
from scipy.signal import resample_poly
import numpy as np
SR=48000
F=1600
def measured(ch,path):
    sentences=words(ch)
    bounds,report,peaks=autoalign.measure(path,sentences)
    rate,v=read(path)
    assert rate==24000 and v.ndim==1 and v.dtype==np.int16
    v=resample_poly(v.astype(np.float32)/32768,2,1)
    frames=autoalign.frame_bounds(bounds,len(v))
    captions=autoalign.cues(bounds,sentences,peaks,lambda t:len(t)<59)
    pieces=[];p=0;shift=0
    for cue in ch['cues']:
        k=cue['second'];count=len(cue['spoken'])
        start,end=frames[p],frames[p+count]
        seg=dict(k=k,first=start,last=end,card=span(k),at=start+shift,lines=[f-start for f in frames[p:p+count+1]],subs=[[a-start,b-start,s] for a,b,s in captions if start<=a<end])
        shift+=span(k)
        pieces.append(seg);p+=count
    assert p==len(sentences)
    return pieces,report,v
def sound(ch,idx,parts,v,dest):
    length=parts[-1]['last'];n=length*F
    seconds=math.ceil(n/SR)
    generate(idx,dict(ch,seconds=seconds),dest/'score.wav')
    rate,m=read(dest/'score.wav');assert rate==SR
    m=m[:n].astype(np.float32)/32768
    speech=v[np.abs(v)>.023]
    assert len(speech)>SR
    v*=min(4,.134/np.sqrt(np.mean(speech**2)))
    m*=.019/max(.001,np.sqrt(np.mean(m**2)))
    if idx==0:
        m[:SR*4]=0
        m[parts[2]['first']*F:parts[3]['first']*F]*=.08
    if idx==6:
        fade=(parts[-1]['first']+parts[-1]['lines'][-2])*F
        m[fade-SR:fade]*=np.linspace(1,0,SR)[:,None];m[fade:]=0
    for part in parts:
        k=part['k'];a=part['first']*F
        if k in (0,145,385):
            delay={0:2.2,145:2.48,385:.67}[k]
            off={0:1.65,145:part['lines'][2]/30+1.2,385:2.2}[k]
            z=np.arange(7600)/SR
            y=.058*np.sin(2*np.pi*882*z)*np.sin(np.pi*z/z[-1])**2
            for dt in (off,off+delay):quiet33.place(m,a+round(dt*SR),y,-.2 if dt==off else .2)
        if k in (15,37,82,103,358,484):
            quiet33.place(m,a,quiet33.effect('swish',k)*.14,.17)
    mix=[]
    for i,part in enumerate(parts):
        a,b=part['first']*F,part['last']*F
        seg=m[a:b].copy()
        if part['card']:
            mix.append(np.zeros((part['card']*F,2),np.float32))
            seg[:14400]*=np.linspace(0,1,14400)[:,None]
        if i==len(parts)-1 or parts[i+1]['card']:
            seg[-14400:]*=np.linspace(1,0,14400)[:,None]
        voice=v[a:b].copy()
        if part['card']:voice[:240]*=np.linspace(0,1,240)
        if i==len(parts)-1 or parts[i+1]['card']:voice[-240:]*=np.linspace(1,0,240)
        seg[:len(voice)]+=voice[:,None];mix.append(seg)
    if idx==6:mix.append(np.zeros((2*SR,2),np.float32))
    full=np.concatenate(mix)
    for p in parts:assert not np.any(full[p['at']*F:(p['at']+p['card'])*F])
    write(dest/'mix.wav',SR,full.astype(np.float32))
    return len(full)//F
def paint(part,i,prev):
    k=part['k'];n=part['last']-part['first']
    t=i/30;q=i/n
    lines=part['lines']
    li=max(0,sum(i>=x for x in lines)-1)
    li=min(li,len(lines)-2)
    f=min(1,(i-lines[li])/(lines[li+1]-lines[li]))
    sub=next((s for a,b,s in part['subs'] if a<=i<b),'')
    s,tag=scene(k,t,min(1,q),li,f,sub)
    c=ca.Context(s)
    if i<12 and prev:
        c.set_source_surface(prev,0,0);c.paint_with_alpha(1-ramp(i,0,12))
    return s,tag,sub
def render(idx,dest,wav=None,plan_only=False):
    ch=chapters()[idx];dest.mkdir(parents=True,exist_ok=True)
    parts,report,v=measured(ch,wav or lookup(ch))
    frames=sound(ch,idx,parts,v,dest)
    meta=dict(frames=frames,parts=parts,report=report)
    (dest/'timing.json').write_text(json.dumps(meta,ensure_ascii=False))
    print(idx,frames,report['suspicious'],flush=True)
    if plan_only:return
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','bgra','-video_size','1920x1080','-framerate','30','-i','pipe:0','-an','-vf','setsar=1','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','2','-g','90',str(dest/'picture.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        done=0;prev=None
        for j,part in enumerate(parts):
            k=part['k'];dur=part['last']-part['first']
            assert done==part['at']
            if part['card']:
                for i in range(part['card']):
                    s=card(k,i)
                    enc.stdin.write(s.get_data());done+=1
                    if i==30:s.write_to_png(str(dest/f'time-{k}.png'))
                prev=backdrop(k)
            tail=60 if k==548 else 0
            for i in range(dur+tail):
                s,tag,sub=paint(part,i,prev)
                c=ca.Context(s)
                if i==dur-1 and j+1<len(parts) and not parts[j+1]['card']:
                    prev,ctx=surface();ctx.set_source_surface(s,0,0);ctx.paint()
                if i>=dur+tail-10 and k!=548 and (j==len(parts)-1 or parts[j+1]['card']):
                    nextk=parts[j+1]['k'] if j+1<len(parts) else chapters()[idx+1]['start']
                    c.set_source_surface(backdrop(nextk),0,0);c.paint_with_alpha(ramp(i,dur-10,dur))
                overlay(c,s,tag,sub)
                enc.stdin.write(s.get_data());done+=1
                if i==dur//2:s.write_to_png(str(dest/f'scene-{k}.png'))
            print('rendered',k,done,flush=True)
        enc.stdin.close();assert not enc.wait() and done==frames
if __name__=='__main__':
    idx=int(sys.argv[1])
    render(idx,Path('reels')/str(idx),Path(sys.argv[2]) if len(sys.argv)>2 else None,len(sys.argv)>3)
