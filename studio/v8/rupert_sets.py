
"""Rupert-drop short. Existing cinematic lab; all experiments are illustrative."""
import math
import cinematic_bank as CB
import kit25 as K
import palette as P
from ink import rect,line,dot,label,src,smooth
from props25 import rupert_drop,rupert_hammer,rupert_fragments
GY=1430
SHOTS={"hammer","phone","press","hot","quench","thermal","stress","crack","identify","tail","fracture","shards","package","gag"}
def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.78
def prepare(beats,fmt):
    if fmt!="short":raise ValueError("portrait only")
    for b in beats:
        if b.get("shot") not in SHOTS or b.get("scene_ids")!=["optics_lab"]:raise ValueError("HOLD Rupert scene")
        if b["contact"]["actors"][0]["surface"]!="indoor":raise ValueError("HOLD Rupert footing")
        b["bank_background"]="optics_lab";b["wide34"]=True
def _base(c,t):
    CB.render(c,"optics_lab",t)
    K.table(c,405,1015,1200,GY)
    K.contact_shadow(c,236,GY,105,.28)
def _chamber(c):
    K.shape(c,[(425,715),(996,715),(996,1197),(425,1197)],P.GLASS,P.GLASS_EDGE,5,.16)
    line(c,[(425,1197),(425,715),(996,715),(996,1197)],P.GLASS_EDGE,6,.8)
    line(c,[(445,736),(445,1030)],P.WHITE,4,.6)
def _phone(c):
    K.shape(c,[(590,754),(837,754),(837,1130),(590,1130)],P.PHONE,P.INK,6)
    rect(c,605,779,217,325,P.PHONE_ON)
    line(c,[(620,813),(792,813)],P.WHITE,4,.6)
def back(c,b,u,t):
    _base(c,t);shot=b["shot"];show=_ready(b,u,t)
    x,y=700,1030
    if shot=="phone":
        _phone(c)
    elif shot in ("package","gag"):
        K.crate(c,620,1000,270,188)
        if shot=="gag" and show:rupert_fragments(c,748,1040,.64,t,.75)
        else:rupert_drop(c,736,1000,.45,t)
    elif shot in ("hot","quench"):
        tank=K.tank(c,495,866,440,315,t)
        dy=730+225*smooth(u) if shot=="quench" else 730
        K.oval(c,704,dy,40,55,P.AMBER)
        K.oval(c,690,dy-17,13,18,P.SPARK_HOT)
        if shot=="quench":
            for j in range(8):
                dot(c,670+j*10,980-70*((u+j*.09)%1),4+j%3,P.FOAM,.75)
        K.tank_front(c,tank)
    else:
        _chamber(c)
        K.shape(c,[(494,1120),(943,1120),(960,1155),(480,1155)],P.STONE_DARK,P.INK,4)
        if shot=="hammer":
            rupert_drop(c,x,y,.85,t,False)
            # Mechanically mounted impactor; its lower face meets the head.
            c.save();c.translate(686,842+88*math.sin(math.pi*min(1,u*1.4)));c.rotate(math.pi);rupert_hammer(c,0,0,.75,t);c.restore()
        elif shot=="press":
            rupert_drop(c,x,y,.85,t,False)
            rect(c,655,755,85,112+73*smooth(u),P.STONE_DARK)
            K.shape(c,[(540,867+73*smooth(u)),(860,867+73*smooth(u)),(860,891+73*smooth(u)),(540,891+73*smooth(u))],P.STONE,P.INK,4)
        elif shot in ("thermal","stress","crack"):
            rupert_drop(c,x,y,1.12,t,False,thermal=1.0 if shot=="thermal" else 0,stress=shot!="thermal",broken=False)
            if shot=="crack":
                line(c,[(589,972),(600,984),(607,977)],P.WHITE,4)
        elif shot=="tail":
            rupert_drop(c,643,y,.94,t,show)
            if show:dot(c,865,1025,9,P.RED,.85)
        elif shot=="fracture":
            rupert_drop(c,643,y,.94,t,True,broken=True)
            line(c,[(865,1025),(805,1031),(770,1019),(710,1035),(650,1010)],P.WHITE,4)
        elif shot=="shards" and show:
            rupert_fragments(c,725,1010,1.0,t,min(1,.18+u))
        elif shot=="shards":
            rupert_fragments(c,725,1010,.75,t,.6)
        else:rupert_drop(c,x,y,.85,t,False)
    return "optics_lab"
def scene(c,b,u,t):return 236,GY,465,(710,980)
def shoes(b,u):return None
def cover_background(c,t):
    _base(c,t);_chamber(c);rupert_drop(c,705,1080,1.25,t,False)
    c.save();c.translate(690,830);c.rotate(math.pi);rupert_hammer(c,0,0,1.2,t);c.restore()
