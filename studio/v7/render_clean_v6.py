"""Single-owner compositing; scene-to-scene transitions, not decorative wires."""
import os,sys,math,json,hashlib,subprocess,functools,bisect
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import oxygen_pilot as p
import centered_layout as lay
import render_next as old
import branding as brand
import typography as typo
import story
R=Path(__file__).resolve().parent; OUT=Path(os.environ.get('CUCLA_OUT',R/'render-v6'))
W,H,FPS=1080,1920,30
PAPER='#ECE9DF';INK='#101C31';NAVY='#223A74';TEAL='#218A86';CREAM='#FFF5E5';RED='#FF4D4D'
# Content positions are independent of the persistent brand and actor layers.
TITLES={'hook':'ĐỪNG VỘI THỔI NẾN','fire':'5 GIÂY MẤT OXY','engine':'ĐỘNG CƠ MẤT LỰC','pressure':'ÁP SUẤT GIẢM','lungs':'HÍT THẬT SÂU…','blood':'OXY TRONG MÁU','sky':'TRỜI VẪN XANH?','water':'NƯỚC VẪN CÒN','return':'OXY QUAY LẠI','limits':'NẾN VẪN TẮT','ending':'CHÂM LẠI NGỌN NẾN'}
TAKE={'hook':'CHƯA KỊP THỔI…','fire':'NGỌN LỬA TẮT','engine':'XĂNG KHÔNG CÒN OXY ĐỂ CHÁY','pressure':'GIẢM KHOẢNG 21%','lungs':'KHÔNG NHẬN THÊM OXY','blood':'CƠ THỂ CÒN OXY DỰ TRỮ','sky':'NITƠ VẪN TÁN XẠ ÁNH SÁNG','water':'OXY LIÊN KẾT KHÔNG MẤT','return':'KHÔNG TỰ PHỤC HỒI','limits':'PHẢI CHÂM LỬA LẠI','ending':'THEO DÕI CỤC LẠ'}
@functools.lru_cache(None)
def static_bg():
    im=old.backdrop('short').copy();d=ImageDraw.Draw(im);brand.watermark(d,110,242,False,34);return im
@functools.lru_cache(None)
def title_layer(k,beat):
    im=Image.new('RGBA',(750,170));d=ImageDraw.Draw(im)
    # Single chapter marker and single title. No duplicate headers or repeated labels.
    f=old.font('annotation',30);d.text((375,10),beat,font=f,fill=TEAL,anchor='mt')
    mask,_,_=typo.title_mask(TITLES[k],51,675,1)
    x=(750-mask.width)//2;y=65
    d.rounded_rectangle((x-24,y-15,x+mask.width+24,y+mask.height+15),radius=9,fill=NAVY)
    im.paste(CREAM,(x,y,x+mask.width,y+mask.height),mask)
    return im
@functools.lru_cache(None)
def takeaway_layer(k):
    im=Image.new('RGBA',(495,155));d=ImageDraw.Draw(im)
    old.text(d,TAKE[k],247,74,48,'emphasis',465,fill=INK,lines=2)
    return im
class Subject(old.Subject):pass

def subject(s,t):
    # p.frame is used strictly as the subject drawer, not a complete composited frame.
    # The old overlay is disabled: no watermark, title, footer or mascot in this layer.
    k=s['id'];at=s['events']['beat'];scale=.90 if k!='blood' else .88
    center=(475,795)
    canvas=Image.new('RGBA',(W,H));p.base=lambda kind:(canvas,False);lay.overlay=lambda im,*args:im
    lay.SubjectDraw=lambda d:Subject(d,scale,center)
    def role_txt(d,x,y,s,n=40,c=INK,anchor='mm',limit=720):
        role='technical' if all(ch in '0123456789O₂H%≈+−., ' for ch in s) else 'annotation'
        while n>17 and d.textlength(s,font=old.font(role,n))>limit:n-=1
        d.text((x,y),s,font=old.font(role,n),fill=c,anchor=anchor)
    p.txt=lambda d,x,y,text,*args,**kwargs: None if k=='return' and text=='O₂ QUAY LẠI' else role_txt(d,x,y,text,*args,**kwargs)
    im=p.frame(s,t)
    # Bound subject above actor/caption, intentional blood vessel crop at sides.
    return im.crop((100,470,850,1085))

def ease(x):return p.smooth(x)
def render_scene_layer(s,t):
    k=s['id'];at=s['events']['beat'];dur=s['end']-s['start'];im=Image.new('RGBA',(750,1120))
    title=title_layer(k,s['story_beat']);im.alpha_composite(title,(0,0))
    su=subject(s,t)
    # Only the narrative object enters. Background and watermark never travel.
    u=ease(t/.38);scale=.94+.06*u
    sz=(round(su.width*scale),round(su.height*scale));su=su.resize(sz,Image.Resampling.BILINEAR)
    im.alpha_composite(su,((750-su.width)//2,170+round(12*(1-u))))
    reveal=at+(.95 if k in ('fire','pressure','ending') else .12)
    if t>=reveal:
        q=takeaway_layer(k);r=ease((t-reveal)/.26);q=q.copy();q.putalpha(q.getchannel('A').point(lambda v:round(v*r)))
        im.alpha_composite(q,(230,835+round(10*(1-r))))
    return im

def layer_place(im,layer,dx,dy,opacity=1,blur=0):
    if opacity<1:
        layer=layer.copy();layer.putalpha(layer.getchannel('A').point(lambda v:round(v*opacity)))
    if blur:layer=layer.filter(ImageFilter.GaussianBlur(blur))
    # Clip to the portrait safe box during transitions, not only at the endpoints.
    # A temporary canvas prevents objects from entering the TikTok UI region.
    crop=Image.new('RGBA',(750,1160));crop.alpha_composite(layer,(dx,dy));im.paste(crop,(100,300),crop)

@functools.lru_cache(maxsize=96)
def actor(emo,phase,event):
    a=old.actor_sprite(emo,phase,(.6,-.65),event).copy();a.thumbnail((188,188),Image.Resampling.LANCZOS);return a

def frame(shots,starts,t):
    i=min(len(shots)-1,bisect.bisect_right(starts,t)-1);s=shots[i];local=t-s['start'];im=static_bg().copy()
    tr=.38
    if i>0 and local<tr and not (s['id']=='fire' and shots[i-1]['id']=='hook'):
        u=ease(local/tr);prev=shots[i-1];old_layer=render_scene_layer(prev,prev['end']-prev['start']-.03)
        new_layer=render_scene_layer(s,local)
        # Sequential hand-off; outgoing content slides off with light motion blur, incoming slides in.
        # Never two mascots: actors aren't part of either content layer.
        layer_place(im,old_layer,-round(750*u),0,1-u,2*u)
        layer_place(im,new_layer,round(750*(1-u)),0,u,2*(1-u))
    else:layer_place(im,render_scene_layer(s,local),0,0)
    # One persistent actor at a fixed anchor. No actor in the incoming/outgoing layers.
    emo=lay.EMOTIONS[s['id']][0];a=actor(emo,int(local*15),s['events']['beat']);x=136;y=1102
    assert x>=100 and y>=220 and x+a.width<=850 and y+a.height<=1450
    im.paste(a,(x,y),a)
    # Keep the watermark in its own safe region; preview notice is small and not a second header.
    d=ImageDraw.Draw(im);d.text((850,242),'BẢN THỬ',font=old.font('annotation',23),fill='#657184',anchor='rm')
    return im

def main():
    full=story.plan(p.plan);shots=full['shots'];
    if '--sample' in sys.argv:
        for s in shots:
            for j in (0,1):
                t=s['start']+(.15 if j==0 else s['events']['beat']+.7);im=frame(shots,[x['start'] for x in shots],t);im.thumbnail((270,480));im.save(OUT/f'{s["id"]}-{j}.jpg')
        return
    if '--full' not in sys.argv:
        shots=[dict(s) for s in shots[:4]];cursor=0
        for s in shots:s['start']=cursor;s['end']=cursor+4;cursor+=4
        full['shots']=shots;full['audio']['music']=[dict(start=0,end=8,mood='curiosity',kind='music',license='original'),dict(start=8,end=16,mood='tension',kind='music',license='original')]
    starts=[s['start'] for s in shots];dur=shots[-1]['end'];n=round(dur*FPS)
    p.mix_audio(full,OUT)
    target=OUT/('CUCLA_V6_70s_preview.mp4' if '--full' in sys.argv else 'CUCLA_V6_transition_preview.mp4');temp=target.with_suffix('.tmp.mp4')
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(OUT/'mix.wav'),'-c:v','libx264','-threads','2','-preset','ultrafast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(temp)],stdin=subprocess.PIPE)
    try:
        for i in range(n):proc.stdin.write(frame(shots,starts,i/FPS).tobytes())
        proc.stdin.close();assert proc.wait()==0;temp.replace(target)
    except BaseException:
        if proc.stdin and not proc.stdin.closed:proc.stdin.close()
        proc.kill();proc.wait();temp.unlink(missing_ok=True);raise
    q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(target)]));v=next(x for x in q['streams'] if x['codec_type']=='video');a=next(x for x in q['streams'] if x['codec_type']=='audio')
    assert (v['width'],v['height'])==(W,H) and v['r_frame_rate']=='30/1' and int(v['nb_frames'])==n and abs(float(a['duration'])-dur)<.1
    dec=subprocess.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(target),'-vf','blackdetect=d=0.04:pix_th=0.10:pic_th=0.98','-f','null','-'],capture_output=True,text=True,check=True);assert 'black_start:' not in dec.stderr
    (OUT/'qa.json').write_text(json.dumps(dict(status='HOLD',file=target.name,seconds=dur,frames=n,width=W,height=H,fps=FPS,narration=False,decode=True,black_frames=False,sha256=hashlib.sha256(target.read_bytes()).hexdigest()),indent=2));print(target,flush=True)
if __name__=='__main__':main()
