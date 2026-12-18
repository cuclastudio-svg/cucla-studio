"""Reusable fossil fieldwork and prehistoric-forest reconstruction backgrounds."""
import math
from ink import rect, line, dot, smooth, label
import palette as P
import kit25 as K
from props25 import ell, arthropleura, arthropleura_paleo, win

GY = 1248
SHOTS = {"site": "fossil_site", "gag": "fossil_site", "forest": "fossil_forest", "creature": "fossil_forest"}

def _ground(c, t):
    K.wash(c, 990, 1920, [P.SOIL_TOP, P.SOIL, P.SOIL_FACE])
    for i in range(28):
        x = (i*137+30)%1080
        y = 1275+(i*83)%520
        K.stone(c,x,y,12+i%5*4)
    K.contact_shadow(c, 240, GY, 160, .24)

def site_back(c, t):
    K.sky(c, 990, t)
    K.ridges(c, 990, t, 3)
    _ground(c,t)
    # Layered outcrop and flat sample slab with an illustrated segmented impression.
    K.shape(c, [(425,1110),(460,615),(605,530),(1000,560),(1080,690),(1080,1195),(500,1195)], P.STONE_DARK)
    for i in range(6):
        y=645+i*90
        K.shape(c,[(460,y),(740,y-45),(1080,y+20),(1080,y+65),(500,y+55)], P.STONE if i%2 else P.STONE_LIT, P.STONE_DARK,3)
    K.shape(c,[(430,1040),(545,800),(1010,860),(1070,1105),(890,1190),(480,1170)],P.STONE_LIT)
    K.shape(c,[(480,1170),(890,1190),(1070,1105),(1060,1145),(900,1222),(485,1202)],P.STONE_DARK)
    for x in (50,120,340):
        K.tuft(c,x,1200,.7)

def _impression(c,u,close=False):
    # Diagrammatic exoskeleton marks, never a dinosaur footprint.
    c.save()
    c.rectangle(450,800,605,360); c.clip()
    for i in range(15):
        x=505+i*48
        y=1020-60*math.sin(i*.22)
        ell(c,x,y,31,55 if close else 43,P.STONE_DARK,.74,P.INK,3)
        line(c,[(x-13,y-38),(x+8,y-55)],P.STONE_DARK,4,.8)
        line(c,[(x-13,y+38),(x+8,y+56)],P.STONE_DARK,4,.8)
    c.restore()

def forest_back(c,t):
    K.sky(c,990,t,sun=(.74,.24))
    K.ridges(c,990,t,3,seed=7)
    # Carboniferous-inspired lycopsid trunks, forked crowns, fern understory.
    # Avoid modern flowering crowns and grass-like carpet.
    for layer in range(3):
        for j in range(5):
            x=(j*239+layer*109+35)%1200-60
            y=970+layer*62
            h=420+layer*95+(j%3)*35
            w=18+layer*12
            col=P.haze(P.TRUNK,.60-layer*.23)
            K.shape(c,[(x-w,y),(x-w*.6,y-h),(x+w*.5,y-h),(x+w,y)],col,P.shade(col,-.22),2)
            for k in range(10+layer*2):
                yy=y-25-k*(h-40)/(10+layer*2)
                line(c,[(x-w*.65,yy-9),(x,yy-17),(x+w*.6,yy-9),(x,yy)],P.shade(col,-.20),1.3,.66)
            for side in (-1,1):
                line(c,[(x,y-h+40),(x+side*43,y-h-35),(x+side*75,y-h-85)],P.haze(P.TRUNK,.45-layer*.15),6)
                for k in range(7):
                    q=k/7
                    xx=x+side*(38+q*74); yy=y-h-15-q*77
                    line(c,[(xx,yy),(xx+side*38,yy-24),(xx+side*54,yy-27)],P.haze(P.LEAF_DARK,.48-layer*.17),4,.92)
    _ground(c,t)
    for x,y,s in [(40,1205,1.1),(510,1180,.8),(1030,1260,1.3)]:
        K.fronds(c,x,y,s,1 if x<600 else -1)
    for i in range(12):
        xx=(i*167+80)%1080
        yy=1310+(i*77)%420
        line(c,[(xx,yy),(xx+16,yy-8),(xx+30,yy-3)],P.shade(P.SOIL_DARK,.16),2,.52)
    K.fronds(c,1100,430,1.0,1)

def prepare(beats,fmt):
    if fmt != "short":
        raise ValueError("Fossil sets currently portrait only")
    for b in beats:
        shot=b.get("shot")
        if shot not in SHOTS or b.get("scene_ids") != [SHOTS[shot]]:
            raise ValueError("HOLD fossil scene ID: "+str(shot))
        b["bank_background"]=SHOTS[shot]
        b["wide34"]=True

def back(c,b,u,t):
    shot=b["shot"]
    if shot in ("site","gag"):
        site_back(c,t)
        n=int(b.get("beat_id","b01")[1:])
        if n>=3:
            _impression(c,u,n in (4,8,16,18))
        if n==1:
            K.stone(c,630+4*math.sin(t*28)*(1-u),1125-90*smooth(u),70)
        if shot=="gag":
            # Visible crevice with a clipped character entrance; no second mascot.
            K.shape(c,[(810,1180),(900,1135),(980,1200),(940,1335),(845,1320)],P.SOIL_DARK)
            import skin_v3
            q=win(u,.55,.96)
            c.save()
            c.rectangle(450,1000,490,310); c.clip()
            skin_v3.draw(c,"bip","follow_vibration",u,630+280*q,GY+95*q,160,facing=1,t=t)
            c.restore()
    else:
        forest_back(c,t)
        if shot=="creature":
            cue=b.get("reveal_frame")
            if not b.get("protected_reveal") or (cue is not None and t*30>=cue) or (cue is None and u>=.55):
                # Keep the living animal on the ground, not on the fossil slab.
                if b.get("paleo_visual") == "arthropleura_paleo_v6":
                    # At rest on the near foot plane, independent of camera.
                    # Beat-local travel and local gait clock use the same speed.
                    duration=(b.get("end_exclusive",120)-b.get("start_frame",0))/30
                    if duration <= 0: duration=4
                    speed=25.0
                    scale=.87 if not b.get("paleo_detail") else 1.05
                    elapsed=duration*u
                    center=785-speed*scale*elapsed
                    if b.get("paleo_scale"):
                        # Static comparison: same projection plane, body length 540 local px.
                        scale=.91; center=760
                        arthropleura_paleo(c,center,1188,scale,0,facing=-1,speed=0)
                        left=center-285*scale; right=center+285*scale
                        # Body length, antenna excluded; ratio indicated, not mascot height.
                        y=1220
                        line(c,[(left,y),(right,y)],P.INK,4)
                        for xx in (left,right):
                            line(c,[(xx,y-12),(xx,y+12)],P.INK,4)
                        rect(c,center-106,y+14,212,45,P.PAPER,.95)
                        label(c,"≈ 2,63 M",center,y+35,29,P.INK,"black",200,"m")
                        meter=(right-left)/2.63
                        line(c,[(left,y+78),(left+meter,y+78)],P.INK,4)
                        label(c,"1 M",left+meter/2,y+100,23,P.INK,"black",100,"m")
                    else:
                        arthropleura_paleo(c,center,1198,scale,elapsed,facing=-1,speed=speed)
                else:
                    arthropleura(c,730-75*smooth(u),1140,1.02,t,facing=-1,walk=u)
    return SHOTS[shot]

def scene(c,b,u,t):
    n=int(b["beat_id"][1:])
    x=250-40*smooth(u) if n==10 else 210 if n==11 else 250
    return x,GY,410,(730,1060)

def shoes(b,u):
    return None

def cover_background(c,t):
    forest_back(c,t)
    arthropleura_paleo(c,680,1185,1.05,t,facing=-1,speed=0)
