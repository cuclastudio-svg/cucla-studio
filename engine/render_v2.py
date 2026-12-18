import argparse, json, subprocess, math, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from rig import composite
from captions import draw_caption, safe_rect, validate_bounds
p=argparse.ArgumentParser()
for name in ['mascot','font','audio','cues','output']: p.add_argument('--'+name,required=True)
p.add_argument('--format',choices=['short','long'],default='short')
a=p.parse_args()
W,H=(1080,1920) if a.format=='short' else (1920,1080)
short=a.format=='short'
l,t,r,b=safe_rect(W,H) if short else (80,60,W-80,H-60)
asset=Image.open(a.mascot).convert('RGBA')
if asset.getchannel('A').getextrema()[0]==255: raise ValueError('Transparent mascot required')
cues=json.loads(Path(a.cues).read_text())
with wave.open(a.audio) as wav: duration=wav.getnframes()/wav.getframerate()
if not cues or any(not 0<=c['start']<c['end']<=duration+.1 for c in cues): raise ValueError('Invalid caption timing')
bg=Image.new('RGB',(W,H),'#ECE9DF'); d=ImageDraw.Draw(bg)
for x in range(0,W,32): d.line((x,0,x,H),fill='#C5C1B6' if x%160==0 else '#DEDAD0')
for y in range(0,H,32): d.line((0,y,W,y),fill='#C5C1B6' if y%160==0 else '#DEDAD0')
font=ImageFont.truetype(a.font,36)
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',a.audio,'-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',a.output],stdin=subprocess.PIPE)
try:
 for i in range(math.ceil(duration*30)):
    sec=i/30; im=bg.copy(); d=ImageDraw.Draw(im)
    d.text((l+12,t+12),'cucla.studio',font=font,fill='#0B1220')
    cue=next((c for c in cues if c['start']<=sec<c['end']),{})
    cx=(l+r)/2; cy=t+(b-t)*.30; radius=min(r-l,b-t)*.15
    d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill='#4CC9FF',outline='#2D3A7A',width=4)
    for j in range(2):
        q=sec*.8+j*math.pi
        x=cx+radius*1.65*math.cos(q); y=cy+radius*.55*math.sin(q)
        rr=radius*.17
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill='#B9BEC7',outline='#0B1220',width=2)
    bounds=composite(im,asset,sec,(cx,t+(b-t)*.63),min(r-l,b-t)*.30,cue.get('emotion','curious'),cue.get('physics'))
    if short: validate_bounds(bounds,W,H)
    draw_caption(im,cue.get('text',''),a.font,a.format)
    proc.stdin.write(im.tobytes())
finally:
 proc.stdin.close()
 if proc.wait(): raise RuntimeError('Render failed')
