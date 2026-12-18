"""Brand typography and watermark. The supplied original font is a required local asset."""
import os, pathlib, functools, math, hashlib, unicodedata
from PIL import ImageFont
ROOT=pathlib.Path(__file__).resolve().parent
EXPECTED='1362f7e8f86448e5e1e4559bde71cc24ce2ce0977b84b16ce445efb0707d986d'
@functools.lru_cache(None)
def brand_path():
    candidates=[os.environ.get('CUCLA_BRAND_FONT'),ROOT/'assets/CucLaDisplay-V2.ttf',ROOT.parent.parent/'assets/fonts/CucLaDisplay-V2.ttf']
    for p in candidates:
        if p and pathlib.Path(p).is_file():
            p=pathlib.Path(p)
            if hashlib.sha256(p.read_bytes()).hexdigest()!=EXPECTED:raise RuntimeError('Cục Lạ font hash mismatch')
            return str(p)
    raise RuntimeError('HOLD: supply original CucLaDisplay-V2.ttf through CUCLA_BRAND_FONT or assets/fonts; no substitute')
@functools.lru_cache(None)
def display(n):return ImageFont.truetype(brand_path(),n)
def clean(s):return unicodedata.normalize('NFC',s)
def title(d,x,y,s,n,color,anchor='lm',limit=740):
    s=clean(s)
    while n>20 and d.textlength(s,font=display(n))>limit:n-=1
    if d.textlength(s,font=display(n))>limit:raise ValueError('Title overflow '+s)
    bb=d.textbbox((x,y),s,font=display(n),anchor=anchor)
    d.text((x,y),s,font=display(n),fill=color,anchor=anchor)
    return bb

def watermark(d,x,y,dark=False,n=34):
    # Flat 2D wordmark, no opaque backdrop, restrained dual-color palette.
    f=display(n); fg='#F4E8CF' if dark else '#26344D'; edge='#152039' if dark else '#F5F0E5'; gold='#E9BB58' if dark else '#B78227'
    left='cucla'; right='studio'; w=d.textlength(left,font=f); gap=n*.65
    for xx,s in ((x,left),(x+w+gap,right)):
        d.text((xx,y),s,font=f,fill=fg,anchor='lm',stroke_width=1,stroke_fill=edge)
    cx=x+w+gap*.48;cy=y+n*.16;r=n*.115
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=gold)
    d.arc((cx-r*1.9,cy-r*.70,cx+r*1.9,cy+r*.70),5,175,fill=gold,width=max(1,round(n*.045)))
    sy=cy-r*2.3;s=n*.075
    d.polygon([(cx,sy-s*1.4),(cx+s*.48,sy),(cx,sy+s*1.4),(cx-s*.48,sy)],fill=gold)
    return (x,y-n,x+w+gap+d.textlength(right,font=f),y+n)
