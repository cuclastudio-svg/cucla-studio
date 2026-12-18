"""Incursion private editorial preview. Reuses approved V41 rig and type.
Timing is provisional, not an independently heard alignment. Never publishes.
"""
import argparse, json, math, os, re, subprocess, sys, hashlib
from pathlib import Path
import numpy as np
import cairocffi as ca

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'renderer/studio/v8'))
from engine.voice_store import read_profile, identity, valid
from ink import rect, dot, poly, line, label, src, smooth
import earth, player14, wordmark

W,H,FPS=1080,1920,30
N='0B1220'; Y='FFC700'; C='4CC9FF'; WHITE='FFF5E5'
def run(*cmd,**kwargs):
    return subprocess.run(cmd,check=True,**kwargs)
def duration(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
def align(wav,beats,total):
    # Silence-assisted preliminary boundaries; never claim verified phoneme sync.
    r=subprocess.run(['ffmpeg','-hide_banner','-i',str(wav),'-af','silencedetect=n=-35dB:d=0.13','-f','null','-'],capture_output=True,text=True)
    starts=[float(x) for x in re.findall(r'silence_start: ([0-9.]+)',r.stderr)]
    ends=[float(x) for x in re.findall(r'silence_end: ([0-9.]+)',r.stderr)]
    mid=[(a+b)/2 for a,b in zip(starts,ends) if b>a and 0<a<b<total]
    weights=[max(2,len(b['spoken'].split())) for b in beats]
    target=np.cumsum(weights)/sum(weights)*total
    out=[0]
    for i,t in enumerate(target[:-1]):
        low=out[-1]/FPS+0.65
        hi=total-(len(beats)-i-1)*0.65
        candidates=[x for x in mid if low<=x<=hi and abs(x-t)<=1.1]
        z=min(candidates,key=lambda x:abs(x-t)) if candidates else min(hi,max(low,t))
        out.append(max(out[-1]+1,round(z*FPS)))
    out.append(math.ceil(total*FPS))
    assert len(out)==len(beats)+1 and all(a<b for a,b in zip(out,out[1:]))
    return out

def gradient(c,top,bottom):
    g=ca.LinearGradient(0,0,0,H)
    for p,col in [(0,top),(1,bottom)]:
        g.add_color_stop_rgb(p,*[int(col[i:i+2],16)/255 for i in (0,2,4)])
    c.set_source(g);c.paint()
def globe(c,x,y,r,t,stretch=1):
    c.save();c.translate(x,y);c.scale(r/earth.R*stretch,r/earth.R)
    earth._globe(c,t)
    c.restore()
def stars(c,t):
    for i in range(55):
        dot(c,80+(i*197)%920,260+(i*149)%820,1.7+i%3,'C4E7FF',.45+.24*math.sin(t*2+i))
def card(c,x,y,w,h,color=N):
    rect(c,x,y,w,h,color,.96)
    line(c,[(x,y+h),(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'4A6488',4)
def txt(c,s,x,y,sz=48,col=WHITE,lim=760):
    return label(c,s,x,y,sz,col,'inter',lim,'m')
def title(c,s,x,y,sz=66,col=Y,lim=820):
    return label(c,s,x,y,sz,col,'black',lim,'m')
def house(c,t,flood=False,u=0):
    gradient(c,'528EB4','F5DBA9')
    # Same coastal house, door and road geography throughout.
    rect(c,0,960,W,960,'8D9A85')
    poly(c,[(0,1110),(1080,1070),(1080,1920),(0,1920)],'43515D')
    for j in range(8):
        x=j*155-20; h=105+(j*67)%190
        rect(c,x,980-h,120,h,'647D83')
        rect(c,x+18,1000-h,22,36,'B2CBD1')
    rect(c,65,800,365,410,'E5CC9F')
    poly(c,[(28,805),(246,640),(476,805)],'7E4D42')
    rect(c,145,940,112,270,'485866')
    rect(c,281,906,108,112,'8AC6DB')
    line(c,[(335,906),(335,1018)],'E5CC9F',7)
    rect(c,52,1204,405,74,'E6D7B8')
    for j in range(5):
        x=480+j*130
        line(c,[(x,1530),(x+60,1530)],'DFD8B5',8,.8)
    if flood:
        level=1320-100*smooth(u)
        c.save();c.rectangle(460,level,620,1920-level);c.clip()
        rect(c,460,level,620,1920-level,'3285A7',.93)
        for j in range(22):
            x=485+(j*147+int(t*32))%580;y=level+10+(j*43)%540
            line(c,[(x,y),(x+35,y-3),(x+77,y)],'9FE3F0',4,.66)
        c.restore()
def room(c,t):
    gradient(c,'C5D6DF','F3D9AE')
    rect(c,0,1170,W,750,'8A7762')
    rect(c,76,520,300,300,'D5EBEE');rect(c,95,540,262,260,'79ABC7')
    line(c,[(225,540),(225,800)],'F6E5C3',9)
    rect(c,670,830,320,380,'665B59')
    rect(c,685,850,290,180,'394A60')
    rect(c,0,1204,W,76,'E2CAA0')
def phone(c,x,y,kind,u,t):
    card(c,x-190,y-270,380,540,'152439')
    rect(c,x-166,y-232,332,458,'E5EAF2')
    dot(c,x,y+244,12,'8595A5')
    if kind=='social':
        for j,(s,col) in enumerate([('TRÁI ĐẤT GỐC?',N),('BÊN TÔI MỚI GỐC!', '2D3A7A'),('ỦA?', 'B54848')]):
            yy=y-150+j*115;dot(c,x-126,yy,20,col)
            txt(c,s,x+15,yy,28,col,260)
    elif kind=='leave':
        title(c,'LỊCH',x,y-135,45,N,270)
        for j in range(21):
            xx=x-116+j%7*38;yy=y-55+j//7*48
            rect(c,xx,yy,29,32,Y if j==11 else 'B5C6D6')
        txt(c,'NGHỈ LÀM?',x,y+145,33,N,285)
    elif kind=='mars':
        dot(c,x,y-110,65,'CE7557');title(c,'SAO HỎA',x,y+2,40,N,280)
        rect(c,x-142,y+68,284,58,'B54848');txt(c,'CHƯA MỞ BÁN',x,y+98,25,WHITE,260)
    else:
        for j in range(3):
            poly(c,[(x-120+j*110,y+100),(x-100+j*110,y-75),(x-67+j*110,y-125),(x-35+j*110,y-75),(x-15+j*110,y+100)],'26374F')
            dot(c,x-67+j*110,y-155,28,'26374F')
        txt(c,'SIÊU ANH HÙNG?',x,y+165,29,N,290)
def screen(c,t,u,mode):
    card(c,410,495,540,525)
    for j in range(2):
        x=440+j*250;rect(c,x,535,230,275,'2D3A7A')
        globe(c,x+115,620,58,t*.35+j)
        for q in range(3):
            dot(c,x+48+q*65,748,21,'D3BD9E')
            rect(c,x+23+q*65,772,50,26,'536B83')
        if mode:
            txt(c,'!',x+115,860,75,Y,100)
    txt(c,'HỌP KHẨN',680,955,40,WHITE,470)
def orbit(c,t,u,i):
    gradient(c,'0B1220','23375D');stars(c,t)
    gap=340
    if i==2: gap=410-90*smooth(u)
    if i==13: gap=270-55*smooth(u)
    if i in (14,17):gap=210-100*smooth(u)
    if i==14 and u>.65:
        k=smooth((u-.65)/.35)
        dot(c,680,740,135+40*k,'ED8054');dot(c,646,711,65,'FFD18B',.85)
        for j in range(24):
            a=j*2.399
            r=160+120*k+10*(j%5)
            dot(c,680+r*math.cos(a),740+r*math.sin(a),3+j%8,'EFA269',1-.5*k)
    else:
        r=108
        stretch=1+.15*smooth(u) if i==13 else 1
        globe(c,680-gap/2,740,r,t*.2,stretch)
        globe(c,680+gap/2,740,r,t*.2+3,stretch)
        if gap>2*r:
            line(c,[(680-gap/2+r,740),(680+gap/2-r,740)],Y,5,.9)
    rect(c,0,1205,W,715,'23344D')
def draw(c,b,i,u,t):
    # Object locations remain fixed within each recurring set.
    if i in (0,1,3,4,5,7):
        house(c,t,i==7,u)
        globe(c,735,535,96+min(i,7)*13+(22*u if i==0 else 0),t*.25)
        if i in (3,4,5):phone(c,746,880,{3:'heroes',4:'social',5:'leave'}[i],u,t)
        if i==7:
            card(c,340,1070,112,110,'BF8A48');line(c,[(372,1070),(372,1048),(420,1048),(420,1070)],N,8)
    elif i in (8,9,10,12,18,19):
        room(c,t)
        if i in (8,9,10):screen(c,t,u,i>8)
        if i==12:phone(c,740,850,'mars',u,t)
        if i in (18,19):
            card(c,605,715,300,220,'273B53')
            txt(c,'07:00' if i==18 else '— — : — —',755,820,70,Y if i==18 else '8799A7',260)
    else:
        orbit(c,t,u,i)
        if i==6:
            # Illustrative same-distance tide comparison, not wave height.
            card(c,380,480,580,575)
            globe(c,520,705,86,t*.2);dot(c,835,705,24,'A9BAC8')
            line(c,[(608,705),(810,705)],WHITE,4)
            if u>.35:
                globe(c,835,705,86,t*.2)
                title(c,'81×',680,900,94,Y,360)
                txt(c,'LỰC GÂY THỦY TRIỀU',680,978,34,WHITE,540)
        if i==11:
            card(c,380,490,570,530)
            title(c,'QUY MÔ NĂNG LƯỢNG',665,560,40,Y,510)
            rect(c,450,670,22,50,C)
            txt(c,'KHO VŨ KHÍ',675,695,31,WHITE,330)
            rect(c,450,810,430*smooth(u),50,'E97559')
            txt(c,'VA CHẠM HÀNH TINH',670,920,32,WHITE,490)
        if i==15:
            txt(c,'…',720,790,100,WHITE,260)
        if i==16:
            c.save();c.translate(730,820);c.rotate(-.58)
            rect(c,-150,-35,270,70,'8DA5BB');rect(c,90,-50,65,100,'4F779A')
            line(c,[(0,35),(0,170),(-95,260),(0,170),(95,260)],'9EB4C6',14);c.restore()
    # Approved V41 mascot; no generated substitute and no second actor.
    x=275 if i not in (15,19) else 365
    # Floor remains dry and fixed at the house doorstep / studio stage.
    pose=b['pose41']
    player14.draw(c,pose,t,u,x,1248,420,0,1,
        acting=dict(fmt='short',role='detail',duration=b['seconds'],hit=.38,energy=.65,seed=i+17,gaze_y=-.55 if i in (0,1,2,13,14,17) else -.08))
    # Fixed safe branding and subtitles; no title read aloud.
    wordmark.draw(c,630,135,298,dark=i in (0,1,3,4,5,7,8,9,10,12,18,19))
    words=b['spoken'].split()
    parts=[];cur=[]
    for word in words:
        if cur and len(' '.join(cur+[word]))>37:
            parts.append(' '.join(cur));cur=[]
        cur.append(word)
    if cur:parts.append(' '.join(cur))
    k=min(len(parts)-1,int(u*len(parts)))
    rect(c,85,1390,870,111,N,.94)
    txt(c,parts[k],520,1445,48,WHITE,820)
    # Editorial preview disclaimer; speech timing is preliminary.
    txt(c,'WHAT IF · BẢN DỰNG THỬ',520,1555,29,WHITE,650)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',default='incursion-output');args=ap.parse_args()
    out=Path(args.out);out.mkdir(exist_ok=True)
    profile=read_profile(ROOT/'approved-voice/incursion')
    key=identity(profile)
    assert key==(ROOT/'approved-voice/incursion/approval.sha256').read_text().strip()
    take=ROOT/'voice-bank/takes'/key
    if not valid(take,profile):raise RuntimeError('HOLD missing or invalid Elio WAV')
    wav=take/'Elio.wav'
    d=json.loads((ROOT/'story-source/studio/v8/preproduction/incursion.json').read_text())
    beats=d['beats']
    for b in beats:b['spoken']=b['spoken'].replace('81 lần','tám mươi mốt lần')
    assert '\n'.join(b['spoken'] for b in beats)==(ROOT/'approved-voice/incursion/transcript.txt').read_text().strip()
    total=duration(wav);bounds=align(wav,beats,total)
    (out/'timing-preview.json').write_text(json.dumps(dict(status='HOLD editorial alignment',voice_key=key,frames=bounds),indent=2))
    silent=out/'picture.mp4'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-threads','2',str(silent)]
    surface=ca.ImageSurface(ca.FORMAT_RGB24,W,H);c=ca.Context(surface)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        try:
            for i,b in enumerate(beats):
                print('Scene',i+1,flush=True)
                n=bounds[i+1]-bounds[i];b['seconds']=n/FPS
                for j in range(n):
                    draw(c,b,i,j/max(1,n-1),(bounds[i]+j)/FPS)
                    surface.flush();enc.stdin.write(surface.get_data())
            enc.stdin.close()
            if enc.wait():raise RuntimeError('encode failed')
        except BaseException:
            enc.kill();raise
    mp4=out/'Incursion-preview.mp4'
    run('ffmpeg','-v','error','-y','-i',str(silent),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5:LRA=11,apad','-ar','48000','-ac','2','-c:a','aac','-b:a','128k','-t',str(bounds[-1]/FPS),'-movflags','+faststart',str(mp4))
    run('ffmpeg','-v','error','-xerror','-i',str(mp4),'-f','null','-')
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(mp4)]))['streams']
    assert probe[0]['width']==W and probe[0]['height']==H and probe[0]['avg_frame_rate']=='30/1'
    assert len(probe)==2 and abs(duration(mp4)-total)<.15
    (out/'preview-qc.json').write_text(json.dumps(dict(status='HOLD',publish=False,decode_ok=True,voice_verified=True,alignment='provisional; not listened',artistic_qc='pending',sha256=hashlib.sha256(mp4.read_bytes()).hexdigest()),indent=2))
    silent.unlink()
if __name__=='__main__':main()
