"""CUCLA V1 episode pipeline. Preview is not a release. No network in rendering."""
import argparse, bisect, difflib, functools, hashlib, json, math, os, re, subprocess, unicodedata, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from articulated import draw_character
from captions import draw_caption, validate_bounds
from director import smooth
from voice import generate, wav_info, cache_hit

ROOT=Path(__file__).resolve().parents[1]
INK="#0B1220"; BLUE="#2D3A7A"; CYAN="#4CC9FF"; YELLOW="#FFC700"; RED="#FF4D4D"; CREAM="#FFF5E5"; PAPER="#ECE9DF"
FPS=30; RATE=24000
def read(path): return json.loads(Path(path).read_text(encoding="utf-8"))
def save(path, obj): Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
def flatten(ep): return [(i,line) for i,s in enumerate(ep["scenes"]) for line in s["lines"]]
def script(ep): return "\n".join(line for _,line in flatten(ep))
def voice_key(ep):
    cfg=read(ROOT/"config/voice.json")
    return hashlib.sha256(json.dumps([cfg,script(ep).strip()],sort_keys=True).encode()).hexdigest()
def tokenise(s):
    s=unicodedata.normalize("NFC",s.lower())
    return re.findall(r"[^\W_]+",s,flags=re.UNICODE)
def validate_episode(ep):
    allowed={"hook","orbit","light","eclipse","distance","aligned","cross","coast","stability","ending"}
    moods={"curiosity","discovery","humor","explanation","danger","mystery","resolution"}
    emotions={"excited","curious","surprised","happy","determined","thinking","skeptical","wow","tired","idea","panic","afraid","dizzy","cold","hot","exhausted","confused","thrilled","calm","satisfied"}
    if not ep.get("title") or not ep.get("sources") or not ep.get("disclaimer"):
        raise ValueError("Missing episode research metadata")
    scenes=ep.get("scenes",[])
    if len(scenes)<3 or scenes[0]["kind"]!="hook" or scenes[-1]["kind"]!="ending":
        raise ValueError("Episode requires opening and ending")
    for scene in scenes:
        if scene["kind"] not in allowed or scene["music"] not in moods or scene["emotion"] not in emotions:
            raise ValueError("Invalid scene metadata")
        if not scene.get("title") or not scene.get("lines") or any(not isinstance(line,str) or not line.strip() for line in scene["lines"]):
            raise ValueError("Invalid narration cues")

def fixture_timing(ep):
    lines=flatten(ep); weights=[max(4,len(tokenise(line))) for _,line in lines]
    total=sum(weights); t=0.; out=[]
    for (i,line),w in zip(lines,weights):
        end=t+76*w/total
        out.append(dict(scene=i,text=line,start=t,end=end)); t=end
    out[-1]["end"]=76.
    return out

def align(ep, wav):
    """One full script request, then independent word-level ASR. Fail closed on mismatch."""
    if not cache_hit(wav,voice_key(ep)): raise ValueError("Unverified narration WAV")
    from faster_whisper import WhisperModel
    model=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=2)
    segments,_=model.transcribe(str(wav),language="vi",word_timestamps=True,beam_size=5,vad_filter=False)
    observed=[]; times=[]
    for seg in segments:
        for word in seg.words or []:
            if word.start is None or word.end is None: continue
            for tok in tokenise(word.word):
                observed.append(tok); times.append((float(word.start),float(word.end)))
    expected=[]; spans=[]
    for i,line in flatten(ep):
        start=len(expected); expected.extend(tokenise(line)); spans.append((i,line,start,len(expected)))
    matcher=difflib.SequenceMatcher(None,expected,observed,autojunk=False)
    pairs={}
    for block in matcher.get_matching_blocks():
        for k in range(block.size): pairs[block.a+k]=block.b+k
    if len(pairs)/max(1,len(expected))<.90:
        raise ValueError("ASR transcript match below 90%; cached narration retained; release blocked")
    out=[]
    for i,line,start,end in spans:
        hits=[pairs[k] for k in range(start,end) if k in pairs]
        if len(hits)/max(1,end-start)<.80 or start not in pairs or end-1 not in pairs:
            raise ValueError("Cue boundaries uncertain: "+line)
        a,b=times[hits[0]][0],times[hits[-1]][1]
        if b<=a: raise ValueError("Invalid word alignment")
        out.append(dict(scene=i,text=line,start=a,end=b))
    for a,b in zip(out,out[1:]):
        if b["start"]<a["end"]-.08: raise ValueError("Overlapping cues")
        a["end"]=min(a["end"],b["start"])
    duration=wav_info(wav)
    if not 60<=duration<=90: raise ValueError(f"Narration duration {duration:.2f}s outside release range")
    return out

def scene_starts(cues,n,duration):
    starts=[next(c["start"] for c in cues if c["scene"]==i) for i in range(n)]
    starts[0]=0.
    if any(b<=a for a,b in zip(starts,starts[1:])) or starts[-1]>=duration:
        raise ValueError("Invalid scene timeline")
    return starts+[duration]

def load_pcm(path):
    with wave.open(str(path),"rb") as w: return np.frombuffer(w.readframes(w.getnframes()),dtype="<i2").astype(np.float32)/32768.

def write_pcm(path,data):
    data=(np.clip(data,-.99,.99)*32767).astype("<i2")
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE","not compressed")); w.writeframes(data.tobytes())

def music(ep,starts,voice=None):
    """Original synthesized plucks, pads, percussion; crossfade and duck under narration."""
    n=round(starts[-1]*RATE); bed=np.zeros(n,dtype=np.float32)
    modes={"curiosity":(0, .44, .12),"discovery":(5,.53,.14),"humor":(7,.38,.16),
           "explanation":(0,.62,.08),"danger":(-5,.35,.17),"mystery":(-2,.65,.10),"resolution":(5,.58,.12)}
    rng=np.random.default_rng(2026)
    def tone(target,at,dur,hz,amp,style):
        a=max(0,round(at*RATE)); b=min(len(target),a+round(dur*RATE))
        if b<=a:return
        t=np.arange(b-a,dtype=np.float32)/RATE
        if style=="pad":
            env=np.minimum(t/.35,1)*np.minimum(np.maximum(dur-t,0)/.5,1)
            y=(np.sin(2*np.pi*hz*t)+.25*np.sin(2*np.pi*hz*2*t))*.65
        else:
            env=np.minimum(t/.014,1)*np.exp(-t*5.6)*np.minimum(np.maximum(dur-t,0)/.04,1)
            y=np.sin(2*np.pi*hz*t)+.30*np.sin(2*np.pi*hz*2*t)+.12*np.sin(2*np.pi*hz*3*t)
        target[a:b]+=amp*env*y
    for i,sc in enumerate(ep["scenes"]):
        start,end=starts[i],starts[i+1]
        key,beat,perc=modes.get(sc["music"],modes["curiosity"])
        a=max(0,round((start-.35)*RATE)); b=min(n,round((end+.35)*RATE))
        seg=np.zeros(b-a,dtype=np.float32); length=len(seg)/RATE
        root=130.8128*2**(key/12)
        for step in range(math.ceil(length/(beat*4))):
            base=step*beat*4
            for sem in (0,7,12):
                tone(seg,base,beat*4+.15,root*2**(sem/12),.035,"pad")
        for k in range(math.ceil(length/beat)):
            hz=root*2**(([12,19,16,24,19,16,14,19][k%8])/12)
            tone(seg,k*beat,.48,hz,.042,"pluck")
            if k%4 in (0,2):
                tone(seg,k*beat,.18,root/2,.05,"pluck")
            if k%2==1:
                j=round(k*beat*RATE); m=min(round(.065*RATE),len(seg)-j)
                if m>0:
                    tt=np.arange(m)/RATE
                    seg[j:j+m]+=rng.normal(0,1,m)*np.exp(-tt*65)*perc*.13
        fade=min(round(.7*RATE),len(seg)//2)
        if fade:
            seg[:fade]*=np.linspace(0,1,fade); seg[-fade:]*=np.linspace(1,0,fade)
        bed[a:b]+=seg
    if voice is None:return bed
    v=load_pcm(voice)
    if len(v)!=n: raise ValueError("Narration length differs from timeline")
    # Speech-envelope ducking; no audio content is synthesized in place of narration.
    block=480; env=np.array([np.sqrt(np.mean(v[i:i+block]**2)) for i in range(0,len(v),block)])
    gain=.70-.40*np.clip(env/.045,0,1)
    g=np.interp(np.arange(n),np.arange(len(gain))*block,gain)
    peak=max(.1,float(np.max(np.abs(v))))
    v=v*min(1,.87/peak)
    return v+bed*g

@functools.lru_cache(maxsize=128)
def font(path,size): return ImageFont.truetype(str(path),int(size))
def label(d,xy,text,fp,size=32,fill=INK,anchor="mm",maxw=None):
    size=int(size)
    while maxw and d.textlength(text,font=font(fp,size))>maxw and size>16: size-=1
    if maxw and d.textlength(text,font=font(fp,size))>maxw: raise ValueError("Label overflow: "+text)
    d.text(xy,text,font=font(fp,size),fill=fill,anchor=anchor,stroke_width=0)
def circle(d,x,y,r,fill,outline=INK,width=5):
    d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=width)
def moon(d,x,y,r,phase=1):
    circle(d,x,y,r,"#DDE3EA",INK,5)
    for px,py,pr in ((-.37,-.30,.15),(.36,.22,.20),(-.12,.48,.09)):
        circle(d,x+r*px,y+r*py,r*pr,"#A9B8CA",None,0)
    if phase<.99:
        # Simple shaded crescent/partial phase illustration, not a phase simulator.
        d.pieslice((x-r,y-r,x+r,y+r),-90,90,fill="#73819B")
def earth(d,x,y,r):
    circle(d,x,y,r,CYAN,INK,6)
    for pts in ([(-.78,-.36),(-.35,-.72),(.12,-.54),(.05,-.18),(.32,.12),(.02,.24),(-.08,.60),(-.34,.45),(-.54,.04)],
                [(.37,-.70),(.71,-.42),(.83,-.10),(.51,.13),(.36,.01),(.31,-.30)],
                [(.40,.37),(.68,.35),(.66,.58),(.43,.68),(.29,.51)]):
        d.polygon([(x+r*a,y+r*b) for a,b in pts],fill="#2D8A87")
    d.arc((x-r*.91,y-r*.91,x+r*.91,y+r*.91),205,290,fill="#D7F6FF",width=6)
def arrow(d,a,b,color=INK,width=7):
    d.line((a,b),fill=color,width=width)
    angle=math.atan2(b[1]-a[1],b[0]-a[0])
    pts=[b,(b[0]-22*math.cos(angle-.5),b[1]-22*math.sin(angle-.5)),(b[0]-22*math.cos(angle+.5),b[1]-22*math.sin(angle+.5))]
    d.polygon(pts,fill=color)
def chip(d,x,y,text,fp,fill=YELLOW,w=180):
    d.rounded_rectangle((x-w/2,y-24,x+w/2,y+24),radius=20,fill=fill,outline=INK,width=3)
    label(d,(x,y),text,fp,22,maxw=w-18)

def diagram(kind,u,fp):
    # Dedicated 760 x 610 diagram; every element remains inside this image.
    im=Image.new("RGB",(760,610),CREAM); d=ImageDraw.Draw(im)
    # Contextual science illustration, not a permanent canvas border.
    d.rounded_rectangle((5,5,754,604),radius=30,fill=CREAM)
    p=smooth(min(1,u*2.7)); phase=(u*2*math.pi)
    if kind in ("hook","light"):
        d.rounded_rectangle((22,22,738,486),radius=24,fill=BLUE,outline=INK,width=3)
        for k in range(25):
            xx=42+(k*137)%668; yy=48+(k*73)%305
            r=2+(k%3==0)
            circle(d,xx,yy,r,"#FFF5E5",None,0)
        if kind=="hook":
            moon(d,235,185,85)
            moon(d,535,192,85*p+2)
            chip(d,380,395,"WHAT IF?",fp,w=220)
        else:
            d.line((380,45,380,455),fill="#B6DDF4",width=4)
            moon(d,194,173,77)
            moon(d,477,160,57); moon(d,635,205,57,.5 if u>.45 else 1)
            label(d,(190,310),"1 TRĂNG",fp,31,CREAM)
            label(d,(570,310),"2 TRĂNG",fp,31,CREAM)
        for k in range(15):
            x=25+k*49; h=32+(k*23)%68
            d.rectangle((x,486-h,x+45,485),fill=INK)
            for j in range(2):
                d.rectangle((x+8+j*16,486-h+12,x+15+j*16,486-h+20),fill=YELLOW)
        label(d,(380,548),"BẦU TRỜI GIẢ ĐỊNH" if kind=="hook" else "CÒN TÙY PHA TRĂNG",fp,35,maxw=690)
    elif kind in ("orbit","stability"):
        cx,cy=380,298
        for rx,ry in ((180,105),(285,175)):
            d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),outline="#9AA5BA",width=4)
        earth(d,cx,cy,100)
        q=phase+1.8
        x1,y1=cx+180*math.cos(q),cy+105*math.sin(q)
        q2=phase*.63+4.6
        x2,y2=cx+285*math.cos(q2),cy+175*math.sin(q2)
        moon(d,x1,y1,43); moon(d,x2,y2,43)
        if kind=="stability":
            arrow(d,(x1,y1),(x1*.68+x2*.32,y1*.68+y2*.32),RED,5)
            arrow(d,(x2,y2),(x2*.68+x1*.32,y2*.68+y1*.32),RED,5)
            chip(d,380,70,"HÚT LẪN NHAU",fp,w=250)
        else: chip(d,380,70,"CÙNG KHỐI LƯỢNG",fp,w=275)
        label(d,(380,548),"QUỸ ĐẠO CHƯA XÁC ĐỊNH" if kind=="orbit" else "CẦN MÔ PHỎNG QUỸ ĐẠO",fp,31,maxw=700)
    elif kind=="eclipse":
        circle(d,135,300,84,YELLOW,INK,5)
        earth(d,615,300,85)
        x=350; y=300+110*(1-p)
        d.polygon([(210,220),(x,y-35),(563,280),(563,320),(x,y+35),(210,380)],fill="#DDCF9D")
        d.polygon([(x,y-33),(615,278),(615,322),(x,y+33)],fill="#68738D")
        moon(d,x,y,42)
        label(d,(135,426),"MẶT TRỜI",fp,23); label(d,(350,426),"VỆ TINH",fp,23); label(d,(615,426),"TRÁI ĐẤT",fp,23)
        chip(d,380,75,"PHẢI ĐÚNG GÓC",fp,w=260)
        label(d,(380,548),"SƠ ĐỒ KHÔNG THEO TỶ LỆ",fp,30,maxw=690)
    elif kind=="distance":
        label(d,(380,73),"LỰC TẠO TRIỀU",fp,36)
        label(d,(380,142),"∝ KHỐI LƯỢNG / r³",fp,46,BLUE,maxw=700)
        base=464
        for x,h,col,txt in [(215,36,CYAN,"1×"),(545,288,YELLOW,"8×")]:
            hh=max(5,h*p)
            d.rounded_rectangle((x-85,base-hh,x+85,base),radius=9,fill=col,outline=INK,width=4)
            label(d,(x,base-hh-30),txt,fp,40,BLUE)
        d.line((78,base,682,base),fill=INK,width=4)
        label(d,(215,510),"r",fp,34); label(d,(545,510),"r / 2",fp,34)
        label(d,(380,570),"CÙNG KHỐI LƯỢNG",fp,27,maxw=680)
    elif kind in ("aligned","cross"):
        cx,cy=380,298
        # Equilibrium tide schematic, not actual sea level prediction.
        if kind=="aligned":
            d.ellipse((cx-210*p-100,cy-118,cx+210*p+100,cy+118),fill="#A0E6FA",outline=BLUE,width=5)
            moon(d,58,cy,35); moon(d,702,cy,35)
            arrow(d,(cx-135,cy),(cx-210,cy),BLUE,6); arrow(d,(cx+135,cy),(cx+210,cy),BLUE,6)
        else:
            d.ellipse((cx-158,cy-158,cx+158,cy+158),fill="#A0E6FA",outline=BLUE,width=5)
            moon(d,676,cy,40); moon(d,cx,66,40)
            arrow(d,(cx+125,cy),(cx+198,cy),BLUE,6); arrow(d,(cx,cy-125),(cx,cy-180),BLUE,6)
        earth(d,cx,cy,105)
        label(d,(380,510),"CỘNG TÁC ĐỘNG" if kind=="aligned" else "BÙ TRỪ MỘT PHẦN",fp,38,maxw=690)
        label(d,(380,568),"MÔ HÌNH ĐƠN GIẢN",fp,24)
    elif kind=="coast":
        d.rounded_rectangle((25,55,735,465),radius=25,fill="#BDE8F9",outline=INK,width=4)
        d.polygon([(25,300),(200,295),(250,255),(335,260),(390,310),(735,310),(735,465),(25,465)],fill="#D7BA78",outline=INK,width=4)
        water=345-56*math.sin(phase)
        pts=[(25,465),(25,water)]+[(x,water+6*math.sin(x/32+phase*2)) for x in range(25,736,10)]+[(735,465)]
        d.polygon(pts,fill=CYAN)
        for x in (100,195,300):
            d.rectangle((x-31,238,x+31,315),fill=CREAM,outline=INK,width=3)
            d.polygon([(x-42,238),(x,202),(x+42,238)],fill=RED,outline=INK,width=3)
        d.line((650,120,650,440),fill=INK,width=5)
        for y in range(150,440,40): d.line((630,y,650,y),fill=INK,width=3)
        d.line((620,water,685,water),fill=RED,width=5)
        label(d,(380,525),"ĐỊA HÌNH + THỦY TRIỀU",fp,34,maxw=690)
        label(d,(380,570),"MINH HỌA, KHÔNG DỰ BÁO",fp,23,maxw=690)
    elif kind=="ending":
        earth(d,380,285,115)
        moon(d,148,180,55); moon(d,612,180,55)
        for j,(txt,col) in enumerate([("ÁNH SÁNG",YELLOW),("THỦY TRIỀU",CYAN),("QUỸ ĐẠO",CREAM)]):
            chip(d,130+250*j,510,txt,fp,fill=col,w=218)
        label(d,(380,70),"CÒN NHIỀU ẨN SỐ!",fp,40,maxw=690)
    else: raise ValueError("Unsupported scene "+kind)
    return im

def grid(w,h):
    im=Image.new("RGB",(w,h),PAPER); d=ImageDraw.Draw(im)
    for x in range(0,w,32):d.line((x,0,x,h),fill="#C5C1B6" if x%160==0 else "#DEDAD0")
    for y in range(0,h,32):d.line((0,y,w,y),fill="#C5C1B6" if y%160==0 else "#DEDAD0")
    return im

def render(ep,cues,starts,audio,fp,out,fmt,preview):
    short=fmt=="short"; w,h=(1080,1920) if short else (1920,1080)
    bg=grid(w,h); out=Path(out); tmp=out.with_suffix(".tmp.mp4")
    proc=subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","30","-i","-","-i",str(audio),"-c:v","libx264","-threads","2","-preset","veryfast" if preview else "fast","-crf","20" if preview else "18","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart","-shortest",str(tmp)],stdin=subprocess.PIPE)
    cue_starts=[c["start"] for c in cues]
    try:
        for k in range(math.ceil(starts[-1]*FPS)):
            t=k/FPS; idx=min(len(ep["scenes"])-1,bisect.bisect_right(starts,t)-1)
            sc=ep["scenes"][idx]; local=t-starts[idx]; dur=starts[idx+1]-starts[idx]; u=local/dur
            im=bg.copy(); d=ImageDraw.Draw(im)
            if short:
                left,top,right=100,220,850; center=475; title_y=325; title_w=730
                panel_x,panel_y,panel_w,panel_h=100,395,750,602
                size=225; mx=116+int(60*smooth(u)) if idx%2 else 116; my=1000
            else:
                left,top,right=80,60,1840; center=1160; title_y=155; title_w=1330
                panel_x,panel_y,panel_w,panel_h=660,235,1000,803
                size=305; mx,my=110,690
            label(d,(left+10,top+22),"cucla.studio",fp,34,anchor="lm",maxw=330)
            label(d,(center,title_y),sc["title"],fp,46 if short else 62,maxw=title_w)
            panel=diagram(sc["kind"],u,fp).resize((panel_w,panel_h),Image.Resampling.BICUBIC)
            # Entry anticipation/action: short slide-in with a static grid.
            offset=round(18*(1-smooth(local/.35)))
            im.paste(panel,(panel_x,panel_y+offset))
            event=starts[idx]+min(.70,dur*.18)
            sprite=draw_character(t,size,(1,-1),sc["emotion"],event)
            if short:
                validate_bounds((panel_x,panel_y+offset,panel_x+panel_w,panel_y+offset+panel_h),w,h)
                validate_bounds((mx,my,mx+size,my+size),w,h)
            im.paste(sprite,(mx,my),sprite)
            d=ImageDraw.Draw(im)
            if preview:
                label(d,((center,1392) if short else (310,1040)),"BẢN THỬ • CHƯA CÓ GIỌNG",fp,24,fill=BLUE,maxw=710 if short else 540)
            cueidx=bisect.bisect_right(cue_starts,t)-1
            if cueidx>=0 and cues[cueidx]["start"]<=t<cues[cueidx]["end"]:
                draw_caption(im,cues[cueidx]["text"],fp,fmt)
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait()!=0: raise RuntimeError("ffmpeg failed")
        tmp.replace(out)
    except BaseException:
        if proc.stdin and not proc.stdin.closed:proc.stdin.close()
        proc.kill();proc.wait();tmp.unlink(missing_ok=True);raise

def qc(path,fmt,duration):
    meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
    v=next(s for s in meta["streams"] if s["codec_type"]=="video")
    a=next(s for s in meta["streams"] if s["codec_type"]=="audio")
    assert (v["width"],v["height"])==((1080,1920) if fmt=="short" else (1920,1080))
    assert v["r_frame_rate"]=="30/1" and v["codec_name"]=="h264" and a["codec_name"]=="aac"
    assert abs(float(v["duration"])-duration)<.15 and abs(float(a["duration"])-duration)<.15
    check=subprocess.run(["ffmpeg","-hide_banner","-nostats","-xerror","-i",str(path),"-vf","blackdetect=d=0.05:pix_th=0.10:pic_th=0.98","-f","null","-"],capture_output=True,text=True,check=True)
    if "black_start:" in check.stderr: raise ValueError("Unexpected black frames")
    return dict(file=path.name,width=v["width"],height=v["height"],fps=v["r_frame_rate"],duration=float(v["duration"]),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--episode",default=str(ROOT/"examples/two_moons_v1.json"))
    p.add_argument("--stage",choices=["voice","render"],required=True)
    p.add_argument("--mode",choices=["preview","release"],default="preview")
    p.add_argument("--output",default="output/v1")
    p.add_argument("--font",default="")
    a=p.parse_args(); ep=read(a.episode); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
    validate_episode(ep)
    wav=out/"narration.wav"; preview=a.mode=="preview"
    if a.stage=="voice":
        if preview: raise ValueError("Preview does not call TTS")
        generate(script(ep),wav); return
    if preview:
        cues=fixture_timing(ep); duration=76.; source="provisional timing, original music only; no narration"
    else:
        approved=ROOT/"assets/fonts/cucla-display-v2.ttf"
        if not approved.is_file() or Path(a.font).resolve()!=approved.resolve():raise ValueError("Approved V2 font missing")
        if not cache_hit(wav,voice_key(ep)):raise ValueError("No valid Elio narration cache")
        cues=align(ep,wav); duration=wav_info(wav); source="ASR-verified word boundaries"
    if not Path(a.font).is_file():raise ValueError("Font missing")
    starts=scene_starts(cues,len(ep["scenes"]),duration)
    save(out/"timeline.json",dict(mode=a.mode,timing_source=source,cues=cues,scene_starts=starts))
    audio=out/"mix.wav"; write_pcm(audio,music(ep,starts,None if preview else wav))
    report=[]
    for fmt in ("short","long"):
        target=out/f"cucla-v1-{a.mode}-{fmt}.mp4"
        render(ep,cues,starts,audio,a.font,target,fmt,preview)
        report.append(qc(target,fmt,duration))
    save(out/"qc.json",dict(mode=a.mode,narration_verified=not preview,approved_font=not preview,visual_review_required=True,files=report))
if __name__=="__main__": main()
