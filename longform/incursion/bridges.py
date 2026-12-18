"""Clock and orbital cutaway. Keep mascot and channel mark on their own planes."""
from longform.fullframe import W,H,ca,poly,rect,line,dot,glow,oval,wash,smooth,rgb
from .harbor import earth
from .physics import countdown
from ink import label
from math import sin,cos,pi
import random

def ramp(x,a,b):
    return smooth(max(0,min(1,(x-a)/(b-a))))

def space(c,t):
    wash(c,0,H,['081932','142C52','254364'])
    rng=random.Random(718)
    for j in range(295):
        x,y=rng.uniform(0,W),rng.uniform(0,H)
        dot(c,x,y,rng.uniform(.45,2.15),'C7EFFA',.48+.24*sin(t+j))
    glow(c,1310,462,485,'287EC6',.44)
    q=ramp(t,12,15)
    for sign in (-1,1):
        x,y=1310+sign*(303-39*q),457+sign*35
        r=162
        glow(c,x,y,r*1.44,'4FB6D8',.52)
        dot(c,x,y,r+3,'84CBE9')
        c.save();c.translate(x,y);c.scale(r/earth.R,r/earth.R)
        earth._globe(c,t*.15+(sign+1)*4)
        c.restore()
    line(c,[(1210,458),(1410,458)],'95C9E2',2)
    for j in range(2):
        x=1205+((t*110+j*106)%210)
        dot(c,x,458,4,'FFE883')
    label(c,'CÒN 48 GIỜ',1084,747,66,'FFCA36','black',632)
    label(c,'Tình huống giả tưởng',1087,818,33,'D8E8F4','medium',620)

def cutaway(c,t):
    # Circular match to the amber radio tuner. The aperture expands through
    # the sky and away from the mascot, then closes on the same physical dial.
    k=ramp(t,11.44,12.30)*(1-ramp(t,14.47,15.29))
    if not k:return
    c.save()
    x,y=1286,639
    r=2520*k
    c.arc(x,y,r,0,2*pi);c.clip()
    space(c,t)
    c.restore()
    if k<.79:
        c.arc(x,y,r,0,2*pi);c.set_source_rgba(1,.78,.33,.85)
        c.set_line_width(5);c.stroke()

def details(c,t):
    # Rope spirals, moored vessel reflections, scalloped wake and ceramic inlay.
    for i in range(10):
        x=1410+i*10+4*t+3*sin(i+t*2)
        y=700+i*3
        rect(c,x-74,y,47+17*cos(2*t+i),2,'FFF1C2',.31)
    for x in (440,1550,1810):
        for j in range(6):
            line(c,[(x-26+j*10,743-j*1.4),(x-20+j*10,759-j*1.4)],'653F36',1.6,.7)
    for i in range(16):
        x=45+i*21
        poly(c,[(x,188),(x+7,182),(x+14,188),(x+7,194)],'DBAE6C',.81)
    for x in [154,167,182]:
        line(c,[(x,542),(x+2,571),(x-2,603)],'F5A469',1.6,.5)
