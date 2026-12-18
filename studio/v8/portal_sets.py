"""Portal experiment: actual reused 2D destination layers, separate original guest/door props.
Cucla always remains inside the room on a raised dry platform, not under water.
"""
import math
import cairocffi as ca
import cinematic_bank as CB
import palette as P
import kit25 as K
import incursion_sets
from ink import rect, line, dot, src, smooth, label
from props25 import ell, doraemon_guest, magic_door, portal_slipper, portal_paper, portal_airflow
GY=1268
SHOTS={"loan":"portal_room","plan":"portal_room","close":"portal_room","safe":"portal_room","gag":"portal_room","return":"portal_room","ocean":"portal_ocean","gauge_ocean":"portal_ocean","flood":"portal_ocean","pressure":"portal_pressure","gauge_room":"portal_pressure","gauge_peak":"portal_pressure","peak":"portal_peak","wind":"portal_peak"}

def _room(c,t):
    # Reuse living-room source; add softly lit wainscot and raised dry platform.
    incursion_sets.room(c,t)
    K.wash(c,1280,1920,[P.WOOD_LIT,P.WOOD,P.WOOD_DARK])
    for j in range(8):
        line(c,[(540+(j-4)*90,1280),(540+(j-4)*260,1920)],P.WOOD_DARK,2,.28)
    K.shape(c,[(65,1220),(415,1220),(455,1268),(45,1268)],P.WOOD_LIT,P.WOOD_DARK,3)
    K.shape(c,[(45,1268),(455,1268),(455,1338),(45,1338)],P.WOOD,P.WOOD_DARK,3)
    K.contact_shadow(c,235,1268,145,.22)

def _destination(c,t,kind,x=720,y=1268,s=1.18):
    # Door aperture is a clipped view, not a physical exterior platform.
    c.save();c.rectangle(x-110*s,y-460*s,220*s,452*s);c.clip()
    c.translate(x-110*s,y-460*s);c.scale(220*s/1080,452*s/1920)
    CB.render(c,"abyss_trench" if kind=="ocean" else "polar_ice_ridge",t)
    if kind=="peak":
        K.shape(c,[(0,1550),(420,550),(780,1490),(1080,1650),(1080,1920),(0,1920)],P.STONE,P.STONE_DARK,3)
        K.shape(c,[(250,960),(420,550),(590,990),(455,920),(380,1020)],P.PAPER,None)
    c.restore()

def _door(c,t,kind,opening,x=720,y=1268,s=1.18):
    if opening>0.01:_destination(c,t,kind,x,y,s)
    magic_door(c,x,y,s,t,opening)

def _cue(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.55

def _gauge(c,x,y,tag,value,fraction):
    K.shape(c,[(x-143,y-75),(x+143,y-75),(x+143,y+75),(x-143,y+75)],P.CANVAS_DARK,P.INK,3)
    label(c,tag,x,y-42,29,P.IVORY,"black",245,"m")
    rect(c,x-111,y-15,222,17,P.INK)
    rect(c,x-111,y-15,222*fraction,17,P.GOLD)
    label(c,value,x,y+37,35,P.WHITE,"black",254,"m")

def _flood(c,t,q):
    # Water enters from right through door, flows LEFT toward a lower floor.
    # Raised platform remains dry; restrict to below its top.
    reach=695-237*smooth(q)
    for j in range(3):
        y=1330+j*74
        c.new_path();c.move_to(reach-j*18,1440+j*28)
        c.curve_to(reach+40,y-55,610,y-80,755,y-35)
        c.curve_to(890,y+15,1000,y-65,1080,y-5)
        c.line_to(1080,1920);c.line_to(reach-j*18,1920);c.close_path()
        src(c,(P.RIVER_DEEP,P.RIVER,P.RIVER_LIT)[j],.90-.14*j);c.fill()
        c.new_path();c.move_to(reach+12,y+16);c.curve_to(640,y-36,880,y+24,1080,y-2)
        src(c,P.FOAM,.78);c.set_line_width(5);c.stroke()
        for k in range(7):
            xx=reach+35+k*60
            dot(c,xx,y+20*math.sin(k+t*3),3+k%3,P.WHITE,.7)
    # Incoming jet stays attached to door bottom and bends down to floor.
    c.new_path();c.move_to(690,1115);c.curve_to(640,1220,590,1290,reach+18,1400)
    c.line_to(790,1460);c.curve_to(820,1320,800,1200,810,1115);c.close_path()
    src(c,P.RIVER,.8);c.fill()

def room_back(c,t):_room(c,t)
def peak_back(c,t):_room(c,t);_door(c,t,"peak",1.)
def ocean_back(c,t):_room(c,t);_door(c,t,"ocean",1.)
def pressure_back(c,t):_room(c,t);_door(c,t,"peak",.65)

def prepare(beats,fmt):
    if fmt!="short":raise ValueError("Portal set currently portrait only")
    for b in beats:
        if b["shot"] not in SHOTS or b.get("scene_ids")!=[SHOTS[b["shot"]]]:raise ValueError("HOLD portal scene")
        b["bank_background"]=SHOTS[b["shot"]];b["wide34"]=True

def back(c,b,u,t):
    shot=b["shot"];_room(c,t)
    cue=_cue(b,u,t)
    kind="ocean" if shot in ("ocean","gauge_ocean","flood") else "peak"
    opening=0. if shot in ("loan","plan","safe","gag","return") else (1-smooth(u) if shot=="close" else 1.)
    if shot=="wind" and b.get("protected_reveal") and not cue:opening=.08+.24*smooth(u)
    if shot=="return":
        doraemon_guest(c,805,1268,1.12,t,"worried")
        k=smooth(u)
        _door(c,t,"peak",0,720+85*k,1268-85*k,1.18*(1-.91*k))
    else:
        _door(c,t,kind,opening)
        if shot in ("loan","safe","gag"):
            doraemon_guest(c,950,1268,.92,t,"worried" if shot=="gag" else "neutral",.55 if shot=="loan" else 0)
        if shot=="wind" and cue:
            portal_airflow(c,600,1155,1.0,t)
            q=(u if not b.get("protected_reveal") else max(0.,(u-.55)/.45))
            portal_slipper(c,420+300*smooth(q),1218-190*smooth(q),.72,t)
            for j in range(3):
                p=(t*.50+j*.27)%1
                portal_paper(c,445+267*p,1060-j*66+18*math.sin(t*3+j),.75,t+j)
        if shot=="gauge_room":_gauge(c,720,625,"PHÒNG","101 kPa",1.)
        if shot=="gauge_peak":_gauge(c,720,625,"EVEREST","≈ 34 kPa",.335)
        if shot=="gauge_ocean":_gauge(c,720,625,"ĐÁY BIỂN","ÁP SUẤT CAO",1.)
        if shot=="flood" and cue:_flood(c,t,max(.15,u))
        if shot=="safe" and cue:
            # Proposed barrier remains schematic; do not imply canon technology.
            c.save();c.rectangle(590,730,260,510);c.clip()
            rect(c,590,730,260,510,P.GLASS,.23)
            for j in range(9):line(c,[(590,760+j*55),(850,760+j*55)],P.CYAN,2,.4)
            c.restore()
        if shot=="gag":_flood(c,t,.55)
    return SHOTS[shot]

def scene(c,b,u,t):
    return 245,GY,405,(720,960)
def shoes(b,u):return None
def cover_background(c,t):
    _room(c,t);_door(c,t,"ocean",1.,745,1268,1.23)
    _flood(c,t,.42)
    doraemon_guest(c,890,1280,1.0,t,"worried")
