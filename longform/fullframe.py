"""Native landscape layout sample; no portrait artwork scaled or cropped.
Original vector sets, shared mascot, typography and optical checks.
"""
import json,math,sys
from functools import lru_cache
from pathlib import Path
import cairocffi as ca
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"studio/v8"))
from ink import rect,poly,line,dot,glow,src,rgb,mask,label,smooth
import presence15,light16,wordmark
L=json.loads(Path(__file__).with_name("layout.json").read_text())
W,H=1920,1080

def wash(c,y0,y1,colors):
    g=ca.LinearGradient(0,y0,0,y1)
    for i,col in enumerate(colors):g.add_color_stop_rgb(i/(len(colors)-1),*rgb(col))
    c.rectangle(0,y0,W,y1-y0);c.set_source(g);c.fill()
def oval(c,x,y,rx,ry,col,a=1):
    c.save();c.translate(x,y);c.scale(rx,ry);dot(c,0,0,1,col,a);c.restore()
def pine(c,x,y,h,col):
    rect(c,x-h*.022,y-h*.78,h*.044,h*.78,'61756B')
    for j in range(4):
        yy=y-h*(.15+j*.17);ww=h*(.27-j*.048)
        poly(c,[(x,yy-h*.43),(x-ww,yy),(x+ww,yy)],col)
def fern(c,x,y,h,col):
    for j in range(7):
        a=-math.pi*.96+j*math.pi*.15
        pts=[(x+h*q*math.cos(a),y+h*q*math.sin(a)-.20*h*q*(1-q)) for q in (0,.25,.5,.75,1)]
        line(c,pts,col,3)
        for k in range(1,4):
            xx,yy=pts[k];length=h*.16*(1-k*.14)
            line(c,[(xx,yy),(xx-length*math.sin(a),yy+length*math.cos(a))],col,4)
            line(c,[(xx,yy),(xx+length*math.sin(a),yy-length*math.cos(a))],col,4)
@lru_cache(maxsize=2)
def base(scene):
    s=ca.ImageSurface(ca.FORMAT_RGB24,W,H);c=ca.Context(s)
    cold=scene=="tundra"
    wash(c,0,H,["447FA8","B8D8DB","F2E1B9"] if not cold else ["4F749C","B5D0DD","DDE7E5"])
    glow(c,305,272,300,'FFF2CE',.35)
    dot(c,305,272,55,'FFF3D0',.88)
    # Three distinct depth layers spanning the entire canvas.
    for layer,col in enumerate(("8BAFB0","658F91","507E7C") if not cold else ("9DB7C8","789AB3","6088A3")):
        base_y=590+layer*65
        pts=[(x,base_y-(82+layer*19)*(1+math.sin(x*.006+layer*1.8))-(28+layer*9)*math.sin(x*.019+layer)) for x in range(-20,W+21,24)]
        poly(c,pts+[(W,H),(0,H)],col)
        if cold:
            for x in range(0,W,192):
                y=base_y-(82+layer*19)*(1+math.sin(x*.006+layer*1.8))-(28+layer*9)*math.sin(x*.019+layer)
                poly(c,[(x-50,y+50),(x,y),(x+56,y+55),(x+12,y+40),(x-5,y+45)],'D8E7E8',.63)
    if not cold:
        for i in range(32):
            x=(i*127+19)%W;y=690+(i*53)%77
            pine(c,x,y,70+(i*29)%112,'3F7268')
        wash(c,735,H,['9BAF80','B4B68C','879E80'])
        # River curves from the distant valley toward the lower-left edge.
        poly(c,[(805,688),(952,697),(900,746),(730,790),(650,845),(720,918),(490,1080),(0,1080),(245,948),(410,856),(650,780),(831,727)],'77B3C0')
        line(c,[(805,688),(831,727),(650,780),(410,856),(245,948),(0,1080)],'D4E4C8',5,.78)
        for j in range(22):
            x=20+(j*173)%690;y=865+(j*63)%210
            if x<480:line(c,[(x,y),(x+35,y-2),(x+82,y)],'E0EBDC',2,.45)
        for i in range(27):
            x=(i*197+40)%W;y=870+(i*53)%203
            if x<140 or x>1780 or (840<x<1040):fern(c,x,y,50+i%4*21,'457963')
    else:
        wash(c,724,H,['C3D5DB','E5E8DF','A7C1CA'])
        poly(c,[(0,920),(340,774),(680,742),(1080,792),(1510,748),(1920,808),(1920,1080),(0,1080)],'D8E4E4')
        for i in range(37):
            x=(i*173+23)%W;y=775+(i*73)%293
            line(c,[(x,y),(x+22,y-9),(x+51,y-5)],'91B0C0',2,.48)
            if i%4==0:
                poly(c,[(x,y),(x+10,y-23),(x+31,y-34),(x+48,y-9),(x+40,y)],'91AAB5')
    # Stable texture; no per-frame random flicker.
    for j in range(210):
        x=(j*193+71)%W;y=824+(j*131)%255
        dot(c,x,y,.9+j%3*.45,'6C898B',.19)
    return s
def cloud(c,x,y,s):
    c.save();c.translate(x,y);c.scale(s,s)
    for dx,dy,r in [(-90,8,31),(-52,-4,45),(0,-26,61),(55,-6,48),(104,15,32)]:
        oval(c,dx,dy,r,r*.44,'EEF5ED',.47)
    c.restore()
def overlay(c,surface,annotation,subtitle):
    # Always composite the same wordmark above the final scene.
    a=L["brand"];x,y,w=a["x"],a["y"],a["width"]
    wordmark.draw(c,x,y,w,fixed_black=True)
    boxes=[[x,y,x+w,y+66]]
    if annotation:
        a=L["annotation"]
        m,mw,mh,actual=mask(annotation,a["size"],"black",a["max_width"])
        if actual<32:raise ValueError("HOLD annotation too long")
        # Compact off-white label for legibility without obscuring scenery.
        rect(c,a["x"],a["y"],mw+30,mh+24,'F2E9D0',.89)
        rect(c,a["x"],a["y"],5,mh+24,'FFC700')
        boxes.append(label(c,annotation,a["x"]+15,a["y"]+12+mh/2,a["size"],'203548',"black",a["max_width"]))
    if subtitle:
        a=L["subtitle"]
        words=subtitle.split()
        lines=[subtitle]
        if mask(subtitle,a["size"],"medium",a["max_width"])[3]<a["min_size"]:
            j=min(range(1,len(words)),key=lambda i:abs(len(' '.join(words[:i]))-len(' '.join(words[i:]))))
            lines=[' '.join(words[:j]),' '.join(words[j:])]
        for i,txt in enumerate(lines):
            m,mw,mh,actual=mask(txt,a["size"],"medium",a["max_width"])
            if actual<a["min_size"]:raise ValueError("HOLD split subtitle")
            xx=round(a["x"]-mw/2);yy=round(a["y"]-mh/2+(i-(len(lines)-1)/2)*a["line_spacing"])
            src(c,'102137',.92)
            for dx,dy in [(-3,0),(3,0),(0,-3),(0,3),(-2,-2),(-2,2),(2,-2),(2,2)]:
                c.mask_surface(m,xx+dx,yy+dy)
            src(c,'FFFFFF');c.mask_surface(m,xx,yy)
            boxes.append([xx-3,yy-3,xx+mw+3,yy+mh+3])
    if any(not(0<=x0<x1<=W and 0<=y0<y1<=H) for x0,y0,x1,y1 in boxes):
        raise ValueError("HOLD overlay safe area")
    return boxes
def frame(scene,local_frame,frames,annotation,subtitle,pose="look_back"):
    u=local_frame/frames;t=local_frame/30
    s=ca.ImageSurface(ca.FORMAT_RGB24,W,H);c=ca.Context(s)
    c.set_source_surface(base(scene),0,0);c.paint()
    # Native wide horizon; clouds drift while both ends of the image remain visible.
    for j in range(5):cloud(c,200+j*395+t*(7+j),195+(j*83)%160,.85+j%3*.12)
    b=dict(beat_id="b01",pose=pose,place="ridge",performance=dict(fmt="long",layout=L["id"],hit=.42,role="explain",energy=.5,duration=frames/30,intent="explain",seed=19,turn_style="grounded_quarter"))
    x=1450-28*smooth(u) if scene=="valley" else 510+28*smooth(u)
    y=887
    actor=presence15.direct_actor(c,b,t,u,x,y,510,0,1,target=(880,440))
    optics=light16.apply(c,actor,b,light16.Key((305,272),rgb('FFF2C1'),.85,.13),0)
    top=ca.ImageSurface(ca.FORMAT_ARGB32,W,H);front=ca.Context(top)
    boxes=overlay(front,s,annotation,subtitle)
    proof=actor.inspect(top)
    actor.paint(c);c.set_source_surface(top,0,0);c.paint()
    presence15.verify_composite(actor,s,top)
    return s,dict(grip=actor.grip,boxes=boxes,presence=proof,optics=optics)
