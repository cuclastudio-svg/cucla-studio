"""Dual-format technical preview; no TTS or paid service. Requires original brand font."""
import os,sys,math,functools,pathlib,subprocess,json,hashlib,concurrent.futures
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import oxygen_pilot as p
import branding as brand
import centered_layout as lay
import mascot_studio as rig
import typography as typo
import story
import wave
import re
import unicodedata
from functools import partial
R=pathlib.Path(__file__).parent

OUT=R/'render'
FORMATS={'short':(1080,1920),'long':(1920,1080)}
PROPS={'air':'magnifier','scope':'flask','pressure':'board','engine':'remote','sky':'binoculars','limits':'book','ending':'earth'}
# Strict approved role fonts, no fallback.
FONT_DIR=pathlib.Path(os.getenv('CUCLA_FONT_DIR', R/'assets/fonts'))
NOTO=os.getenv('CUCLA_NOTO_FONT', str(FONT_DIR/'NotoSans-SemiBold.ttf'))
FONT_PATH={'annotation':str(FONT_DIR/'Nunito-SemiBold.ttf'),'caption':str(FONT_DIR/'Nunito-Bold.ttf'),'emphasis':str(FONT_DIR/'Baloo2-Bold.ttf'),'technical':NOTO}
@functools.lru_cache(None)
def font_weight(path):return TTFont(path)["OS/2"].usWeightClass
@functools.lru_cache(None)
def font(role,size):
    f=ImageFont.truetype(FONT_PATH[role],size)
    expected={'annotation':'Nunito','caption':'Nunito','emphasis':'Baloo 2','technical':'Noto Sans'}[role]
    assert f.getname()[0].startswith(expected), (role,f.getname())
    expected_weight={'annotation':600,'caption':700,'emphasis':700,'technical':600}[role]
    assert font_weight(FONT_PATH[role])==expected_weight, (role, font_weight(FONT_PATH[role]))
    return f
@functools.lru_cache(None)
def glyph(path):return TTFont(path).getBestCmap()
def text(d,s,x,y,n,role,limit,fill='#101C31',stroke=0,lines=2):
    fp=brand.brand_path() if role=='title' else FONT_PATH[role];s=brand.clean(s)
    assert not any(unicodedata.combining(c) for c in s), s
    assert all(ord(c) in glyph(fp) for c in s),s
    getter=brand.display if role=='title' else lambda n:font(role,n)
    while n>=20:
        f=getter(n); ls=['']
        for word in s.split():
            trial=(ls[-1]+' '+word).strip()
            if ls[-1] and d.textlength(trial,font=f)>limit-2*stroke:ls.append(word)
            else:ls[-1]=trial
        if len(ls)<=lines and all(d.textlength(a,font=f)<=limit-2*stroke for a in ls):break
        n-=1
    else:raise ValueError(s)
    msg='\n'.join(ls);spacing=max(4,n//9);bb=d.multiline_textbbox((x,y),msg,font=f,anchor='mm',align='center',spacing=spacing,stroke_width=stroke)
    if stroke:d.multiline_text((x+2,y+4),msg,font=f,fill='#535353',anchor='mm',align='center',spacing=spacing,stroke_width=stroke,stroke_fill='#535353')
    d.multiline_text((x,y),msg,font=f,fill=fill,anchor='mm',align='center',spacing=spacing,stroke_width=stroke,stroke_fill='#101010')
    return bb
@functools.lru_cache(None)
def prop(name):
    im=rig.prop(name);return im.crop(im.getbbox())
@functools.lru_cache(maxsize=48)
def actor_sprite(emo,phase,gaze,action):
    t=phase/15;z=t-action;impact=math.exp(-((z-.15)/.2)**2);anticip=math.exp(-((z+.18)/.16)**2);follow=math.sin(max(0,z)*11)*math.exp(-max(0,z)*4) if z>=0 else 0
    pose={'head_y':5*anticip-12*impact,'tail':-20*impact+14*follow,'squash':1-.10*anticip+.12*impact,'goggle_angle':7*follow,'goggles':4*follow,'eye':1+.12*impact}
    a=rig.mascot(t,emo,gaze,pose);return a.crop(a.getbbox())
@functools.lru_cache(None)
def backdrop(fmt):
    w,h=FORMATS[fmt];im=Image.new('RGB',(w,h),'#ECE9DF');d=ImageDraw.Draw(im)
    for x in range(0,w,32):d.line((x,0,x,h),fill='#C5C1B6' if x%160==0 else '#DEDAD0')
    for y in range(0,h,32):d.line((0,y,w,y),fill='#C5C1B6' if y%160==0 else '#DEDAD0')
    return im
class Subject(lay.SubjectDraw):
    # Subject is rendered into a local bounded canvas, not a fixed visual panel.
    def __init__(self,d,scale,center):self.d=d;self.scale=scale;self.center=center
    def xy(self,xy):return (self.center[0]+(xy[0]-475)*self.scale,self.center[1]+(xy[1]-850)*self.scale)
    def kw(self,k):
        if 'width' in k:k['width']=max(1,round(k['width']*self.scale))
        if 'radius' in k:k['radius']=round(k['radius']*self.scale)
        return k
    def text(self,xy,s,font,**k):self.d.text(self.xy(xy),s,font=font.font_variant(size=max(15,round(font.size*self.scale))),**k)
def frame(s,t,fmt):
    w,h=FORMATS[fmt];short=fmt=='short'; k=s['id'];at=s['events']['beat'];duration=s['end']-s['start'];u=p.ease(t,0,.5)
    # Open-stage composition: original subject drawn on the full canvas, not a card.
    # Grid remains fixed; contextual scenery can extend out of the safe area.
    im=backdrop(fmt).copy()
    cake=k in ('hook','fire','ending','limits')
    if cake:
        # Continuous scene: broad table plane, no dark rectangle, no frame.
        d=ImageDraw.Draw(im)
        ytable=1140 if short else 780
        # Table depth extends beyond the horizontal frame, with no boxed panel.
        d.polygon([(0,ytable),(w,ytable),(w,1290 if short else 975),(0,1290 if short else 975)],fill='#DFD8C7')
        d.line((0,ytable,w,ytable),fill='#B4AA96',width=3)
        # An unobtrusive window frame places the recurring cake in an actual room.
        bx,by,bw,bh=(730,565,300,390) if short else (1580,130,400,430)
        d.rectangle((bx,by,bx+bw,by+bh),fill='#DFE8E7',outline='#B4BDBB',width=5)
        d.line((bx+bw/2,by,bx+bw/2,by+bh),fill='#C2CBC7',width=5)
        d.line((bx,by+bh/2,bx+bw,by+bh/2),fill='#C2CBC7',width=5)
        for j in range(4):
            xx=bx+10+j*bw/4;hh=bh*(.15+.10*(j%3))
            d.rectangle((xx,by+bh-hh,xx+bw/5,by+bh),fill='#B8CDCE')
    # Key paper background; draw full-canvas vector art with shot-specific camera.
    panel=Image.new('RGBA',(w,h),(0,0,0,0)); dark=False
    scale=(.95 if short else 1.00)*(1+.035*p.ease(t,at,at+1.4))
    if k=='blood':scale=(1.0 if short else 1.05)
    center=(505,910) if short else (1285,545)
    shift=8*(1-u)
    lay.SubjectDraw=lambda d:Subject(d,scale,(center[0]+shift,center[1]))
    p.base=lambda kind:(panel,dark)
    lay.overlay=lambda im,*args:im
    # Diagram formulas/numbers use Noto; ordinary in-scene language uses Nunito.
    def role_txt(d,x,y,s,n=40,c='#101C31',anchor='mm',limit=720):
        role='technical' if re.fullmatch(r'[0-9O₂H%≈+−.,\s]+',s) else 'annotation'
        s=brand.clean(s)
        assert all(ord(ch) in glyph(FONT_PATH[role]) for ch in s),s
        while n>17 and d.textlength(s,font=font(role,n))>limit:n-=1
        d.text((x,y),s,font=font(role,n),fill=c,anchor=anchor)
    p.txt=role_txt
    shot=p.frame(s,t)
    im.paste(shot,(0,0),shot)
    d=ImageDraw.Draw(im);brand.watermark(d,108 if short else 90,239 if short else 70,False,34)
    if short:
        titlebb=typo.draw_title(im,s['title'],475,410,70,710,'#101C31'); assert 310<=titlebb[1] and titlebb[3]<510,titlebb
        mx,my,size=(245 if k in PROPS else 255),1190,190
    else:
        titlebb=typo.draw_title(im,s['title'],425,220,76,690,'#101C31');assert titlebb[0]>=80 and titlebb[2]<=790
        mx,my,size=305,655,335
    # Action tracks: eye follows science subject, one-shot reaction, props are attached by a liquid-silver arm.
    emo=lay.EMOTIONS[k][0];gaze=(.65,-.55) if short else (.85,-.15)
    a=actor_sprite(emo,int(t*15),gaze,at);a.thumbnail((size,size),Image.Resampling.LANCZOS)
    z=max(0,t-at);kick=(1-math.exp(-z*12))*math.exp(-z*3.5);mx+=round(8*kick);my-=round(13*kick)
    im.paste(a,(round(mx-a.width/2),round(my-a.height/2)),a)
    if k in PROPS:
        q=prop(PROPS[k]).copy();sz=100 if short else 200;q.thumbnail((sz,sz),Image.Resampling.LANCZOS);q=q.rotate(-6+9*p.ease(t,at,at+.6),Image.Resampling.BICUBIC,expand=True)
        px=mx+size*.56;py=my+size*.20-12*kick;d=ImageDraw.Draw(im)
        start=(mx+size*.19,my+size*.31);end=(px,py+q.height*.22);d.line((start,end),fill='#151522',width=12 if short else 20);d.line((start,end),fill='#e8e8ef',width=7 if short else 12);im.paste(q,(round(px-q.width/2),round(py-q.height/2)),q)
    d=ImageDraw.Draw(im)
    # One clear narrative label, one short takeaway. Do not stack three footers.
    if short:
        bb=text(d,s['story_beat'],475,284,44,'emphasis',710,fill='#2D3A7A',lines=1)
        assert bb[1]>=250 and bb[3]<315,bb
        bb=text(d,s['emphasis'],475,1355,60,'emphasis',710,fill='#101C31');assert 100<=bb[0] and bb[2]<=850 and bb[3]<=1440,bb
    else:
        text(d,s['story_beat'],425,130,40,'emphasis',690,fill='#2D3A7A',lines=1)
        text(d,s['emphasis'],425,887,55,'emphasis',690)
    # Preview marker separated from the content, not a second competing subtitle.
    text(d,'BẢN THỬ',780 if short else 1795,240 if short else 70,25,'caption',130,fill='#657184',lines=1)
    return im

def run_task(task):
    fmt,s=task; w,h=FORMATS[fmt];folder=OUT/fmt;folder.mkdir(exist_ok=True);f=folder/(s['id']+'.mp4');tmp=f.with_suffix('.tmp.mp4');n=round((s['end']-s['start'])*30)
    pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-an','-c:v','libx264','-threads','1','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p',str(tmp)],stdin=subprocess.PIPE)
    try:
        for i in range(n):
            im=frame(s,i/30,fmt);pr.stdin.write(im.tobytes())
            if i==n//2: im.thumbnail((320,540));im.save(folder/(s['id']+'.jpg'),quality=90)
        pr.stdin.close();assert pr.wait()==0;tmp.replace(f)
    except BaseException:pr.kill();pr.wait();tmp.unlink(missing_ok=True);raise
    print(fmt,s['id'],n,flush=True)

def finish(fmt,plan):
    folder=OUT/fmt;fs=[folder/(s['id']+'.mp4') for s in plan['shots']];assert all(x.exists() for x in fs)
    concat=folder/'concat.txt';concat.write_text('\n'.join("file '"+str(x.resolve())+"'" for x in fs));final=OUT/f'CUCLA_Oxygen_Open_Preview_{fmt}.mp4'
    audio=str(OUT/'mix.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',audio,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(final)],check=True)
    q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(final)]));v,a=q['streams'];assert (v['width'],v['height'])==FORMATS[fmt] and v['r_frame_rate']=='30/1' and int(v['nb_frames'])==round(plan['shots'][-1]['end']*30) and abs(float(a['duration'])-plan['shots'][-1]['end'])<.1
    dec=subprocess.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(final),'-vf','blackdetect=d=0.04:pix_th=0.10:pic_th=0.98','-f','null','-'],capture_output=True,text=True,check=True);assert 'black_start:' not in dec.stderr
    return dict(file=final.name,resolution=FORMATS[fmt],fps=30,seconds=plan['shots'][-1]['end'],frames=round(plan['shots'][-1]['end']*30),black_frames=False,decode=True,sha256=hashlib.sha256(final.read_bytes()).hexdigest())
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    plan=story.plan(p.plan);(OUT/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));
    if '--sample' in sys.argv:
        for fmt in FORMATS:
            for s in plan['shots']:
                a=frame(s,s['events']['beat']+.5,fmt);a.thumbnail((320,540));a.save(OUT/f'{fmt}-{s["id"]}.jpg')
    elif '--finish' in sys.argv:
        result=[finish(fmt,plan) for fmt in FORMATS];(OUT/'qa.json').write_text(json.dumps(dict(status='HOLD',narration=False,original_title=True,original_watermark=True,fonts=FONT_PATH,files=result),indent=2));print(result,flush=True)
    else:
        p.mix_audio(plan,OUT)
        selected=['short'] if '--short' in sys.argv else list(FORMATS)
        tasks=[(fmt,s) for fmt in selected for s in plan['shots']]
        with concurrent.futures.ProcessPoolExecutor(max_workers=2) as ex:list(ex.map(run_task,tasks))
        result=[finish(fmt,plan) for fmt in selected];(OUT/'qa.json').write_text(json.dumps(dict(status='HOLD',narration=False,original_title=True,original_watermark=True,fonts=FONT_PATH,files=result),indent=2));print(result,flush=True)
