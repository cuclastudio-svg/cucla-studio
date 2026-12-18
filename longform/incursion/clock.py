"""Title planes occupy separate silent frame intervals, outside character shots."""
from longform.fullframe import ca,W,H,rect,dot,glow,line,oval,wash,overlay,poly,mask,src,smooth
from .cast_v3 import text,ring
from .harbor import earth
from .bridges import ramp
from functools import lru_cache
from math import tau,cos,sin,pi
from random import Random
CUES={0:('CÒN 48 GIỜ','GIẢ TƯỞNG'),60:('CÒN KHOẢNG 82 GIỜ','34 GIỜ TRƯỚC'),145:('CÒN 48 GIỜ',''),193:('CÒN 36 GIỜ',''),240:('CÒN 24 GIỜ',''),285:('CÒN 14 GIỜ 45 PHÚT',''),330:('CÒN 12 GIỜ',''),385:('CÒN 6 GIỜ',''),410:('CÒN 4 GIỜ 32 PHÚT',''),434:('CÒN 1 GIỜ','MÔ HÌNH'),458:('CÒN 10 PHÚT','MÔ HÌNH'),510:('CÒN 6 GIỜ','BẢN GHI TRƯỚC VA CHẠM DỰ KIẾN')}
def span(k):
    if k not in CUES:return 0
    return 78 if len(CUES[k][0])>14 or k==510 else 60
def surface():
    s=ca.ImageSurface(ca.FORMAT_RGB24,W,H)
    c=ca.Context(s);c.set_line_join(1);c.set_line_cap(1)
    return s,c
@lru_cache(maxsize=3)
def sky():
    s,c=surface()
    wash(c,0,H,['030D20','102F53','09132B'])
    rng=Random(184)
    for j in range(740):
        dot(c,rng.randrange(W),rng.randrange(H),rng.uniform(.5,2.1),'BAE7FC',rng.uniform(.15,.85))
    for x,y in [(110,830),(1370,76),(1680,765)]:glow(c,x,y,530,'397DA8',.19)
    return s
@lru_cache(maxsize=350)
def globe(i):
    s=ca.ImageSurface(ca.FORMAT_ARGB32,552,552)
    c=ca.Context(s);c.translate(276,276)
    earth._globe(c,i*.021)
    return s
def planet(c,x,y,r,t):
    glow(c,x,y,r*1.34,'47C8FF',.46)
    dot(c,x,y,r+3,'ABF3FF')
    c.save();c.translate(x,y);c.scale(r/earth.R,r/earth.R)
    f=t/.021;i=int(f)
    c.set_source_surface(globe(i),-276,-276);c.paint()
    c.set_source_surface(globe(i+1),-276,-276);c.paint_with_alpha(f-i)
    c.restore()
@lru_cache(maxsize=3)
def backdrop(k):
    s,c=surface();c.set_source_surface(sky(),0,0);c.paint()
    n=list(CUES).index(k)
    for d in [-1,1]:
        planet(c,960+d*(1170-n*13),540+d*537,475,k*.003+d)
    rect(c,0,0,W,H,'051328',.56)
    for r in [675,689,743]:ring(c,960,540,r,'152F48',2,.7)
    for i in range(120):
        a=i*pi/60
        if abs(sin(a))>.56:
            line(c,[(960+660*cos(a),540+462*sin(a)),(960+679*cos(a),540+475*sin(a))],'A2C7DC',3,.32 if i%5==0 else .13)
    return s
def card(k,i):
    s,c=surface();n=span(k);u=i/n
    a,b=CUES[k]
    c.save();c.translate(960,540);c.scale(1+.045*u,1+.045*u)
    c.set_source_surface(backdrop(k),-960,-540);c.paint();c.restore()
    for d in [-1,1]:
        p=.89+d*.38*(u-.5)
        x=960+d*680*cos(p);y=540+d*476*sin(p)
        glow(c,x,y,40,'FEBD56',.54);dot(c,x,y,5,'FFCB59')
    g=ramp(i,0,8)*(1-ramp(i,n-9,n))
    c.push_group()
    if b:text(c,b,960,336,41,1140,'CEE6FA')
    text(c,a,960,540,162,1580,'FFCC49')
    for d in [-1,1]:
        line(c,[(960+d*28,716),(960+d*(124+110*g),716)],'F9C864',3)
    poly(c,[(948,716),(960,704),(972,716),(960,728)],'FFCF54')
    c.pop_group_to_source();c.paint_with_alpha(g)
    c.save();c.rectangle(1647,0,273,130);c.clip();overlay(c,s,'','');c.restore()
    return s
