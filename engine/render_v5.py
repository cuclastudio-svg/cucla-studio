import argparse,json,math,subprocess,wave
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from director import active_scene,camera,reaction,smooth
from articulated import draw_character
from captions import draw_caption,safe_rect,validate_bounds
p=argparse.ArgumentParser()
for k in ('audio','font','storyboard','cues','output'): p.add_argument('--'+k,required=True)
p.add_argument('--format',choices=['short','long'],default='short')
a=p.parse_args()
short=a.format=='short'
W,H=(1080,1920) if short else (1920,1080)
l,t,r,b=safe_rect(W,H) if short else (80,60,W-80,H-60)
scenes=json.loads(Path(a.storyboard).read_text())['scenes']
cues=json.loads(Path(a.cues).read_text())
with wave.open(a.audio) as f: duration=f.getnframes()/f.getframerate()
if abs(scenes[-1]['end']-duration)>.15: raise ValueError('Storyboard must match audio duration')
bg=Image.new('RGB',(W,H),'#ECE9DF')
d=ImageDraw.Draw(bg)
for x in range(0,W,32): d.line((x,0,x,H),fill='#C5C1B6' if x%160==0 else '#DEDAD0')
for y in range(0,H,32): d.line((0,y,W,y),fill='#C5C1B6' if y%160==0 else '#DEDAD0')
font=ImageFont.truetype(a.font,36)
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',a.audio,'-c:v','libx264','-preset','fast','-crf','18','-movflags','+faststart','-pix_fmt','yuv420p','-c:a','aac','-shortest',a.output],stdin=subprocess.PIPE)
try:
 for i in range(math.ceil(duration*30)):
    sec=i/30; s=active_scene(scenes,sec) or scenes[-1]
    im=bg.copy(); d=ImageDraw.Draw(im)
    d.text((l+10,t+10),'cucla.studio',font=font,fill='#0B1220')
    zoom,dx,dy=camera(sec,s['camera'])
    cx=(l+r)/2+dx; cy=t+(b-t)*.32+dy
    rad=min(r-l,b-t)*.16*zoom
    d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill='#4CC9FF',outline='#171923',width=5)
    d.polygon([(cx-rad*.8,cy-rad*.3),(cx-rad*.3,cy-rad*.8),(cx+rad*.2,cy-rad*.4),(cx-rad*.1,cy+rad*.5)],fill='#2D3A7A')
    # Scene-specific visual storytelling: orbit guide, reveal rays, tide diagram.
    if s['kind']=='hook':
        d.ellipse((cx-rad*1.8,cy-rad*.7,cx+rad*1.8,cy+rad*.7),outline='#8A8F9E',width=3)
    if s['kind']=='reveal':
        u=sec-s['start']
        pulse=max(0,1-abs(u-.45)/.45)
        for k in range(12):
            q=k*math.pi/6
            a1=rad*(1.2+.2*u); a2=a1+rad*.25*pulse
            d.line((cx+a1*math.cos(q),cy+a1*math.sin(q),cx+a2*math.cos(q),cy+a2*math.sin(q)),fill='#FFC700',width=6)
    n=1 if s['kind']=='hook' else 2
    for j in range(n):
        q=sec*.8+j*math.pi
        x=cx+rad*1.8*math.cos(q); y=cy+rad*.7*math.sin(q)
        rr=rad*.2
        if j==1: rr*=min(1,max(.05,(sec-s['start'])*3))
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill='#BFCAD7',outline='#171923',width=3)
    if s['kind']=='explanation':
        for k in range(3):
            rr=rad*(1.15+k*.16+.08*math.sin(sec*4-k))
            d.ellipse((cx-rr,cy-rr*.55,cx+rr,cy+rr*.55),outline='#2D3A7A',width=2)
    pose=reaction(sec,s['reaction_at']) if 'reaction_at' in s else {'head_y':0,'body_scale_y':1,'eye_scale':1,'tail_angle':0}
    size=round(W*.28 if short else H*.28)
    # Freeze periodic jump phase; event track drives whole-sprite reaction.
    sprite=draw_character(sec,size,tuple(s['gaze']),s['emotion'],s.get('reaction_at'))
    x=round(l+20); y=round(t+(b-t)*.50 if short else b-size-20)
    
    if short: validate_bounds((x,y,x+sprite.width,y+sprite.height),W,H)
    im.paste(sprite,(x,y),sprite)
    if s['kind']=='explanation':
        # Schematic tidal bulges, not a quantitative simulation.
        for side in (-1,1):
            xx=cx+side*rad*1.1
            d.arc((xx-rad*.4,cy-rad*.7,xx+rad*.4,cy+rad*.7),-80 if side==1 else 100,80 if side==1 else 260,fill='#4CC9FF',width=9)
    cue=next((c for c in cues if c['start']<=sec<c['end']),{})
    draw_caption(im,cue.get('text',''),a.font,a.format)
    proc.stdin.write(im.tobytes())
finally:
 proc.stdin.close()
 if proc.wait(): raise RuntimeError('ffmpeg failed')
