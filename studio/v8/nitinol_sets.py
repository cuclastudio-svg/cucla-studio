"""Nitinol short: shared props, reversible deformation and temperature cues."""
import palette as P
import kit25 as K
import cinematic_bank as CB
from incursion_sets import room
from ink import rect,line,dot,label,smooth
from props25 import nitinol_wire,nitinol_lattice,nitinol_bath,nitinol_robot,nitinol_stent,nitinol_wrinkled_pants
GY=1430
LAB={"hook","bath","control","alloy","memory","brain","atoms","cold","bent","phase","recover","broken","answer"}
ROBOT={"actuator","robot"}
MED={"stent","expand"}
HOME={"idea","pants","gag"}
SHOTS=LAB|ROBOT|MED|HOME
def _asset(shot):
    if shot in LAB:return "optics_lab"
    if shot in ROBOT:return "robot_workshop"
    if shot in MED:return "hospital_corridor"
    if shot in HOME:return "living_room"
    raise ValueError("HOLD unknown nitinol shot")
def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.76
def _recovery(u):
    return 1-smooth(max(0,min(1,(u-.2)/.65)))
def prepare(beats,fmt):
    if fmt!="short":raise ValueError("portrait only")
    for b in beats:
        a=_asset(b["shot"])
        if b["scene_ids"]!=[a] or b["contact"]["actors"][0]["surface"]!="indoor":raise ValueError("HOLD nitinol scene/contact")
        b["bank_background"]=a;b["wide34"]=True
def _base(c,t,a,table=True):
    if a=="living_room":room(c,t)
    else:CB.render(c,a,t)
    if table:K.table(c,425,1015,1230,GY)
    K.contact_shadow(c,236,GY,105,.25)
def _board(c):
    K.board(c,425,665,580,530,GY)
    rect(c,451,691,528,477,P.PAPER_GRID)
def back(c,b,u,t):
    shot=b["shot"];a=_asset(shot);show=_ready(b,u,t)
    _base(c,t,a,shot not in {"atoms","cold","bent","phase","recover","answer","stent","expand"})
    if shot in {"hook","bath","memory"}:
        v=_recovery(u) if shot!="bath" else .55
        nitinol_bath(c,730,1225,1.85,t,v,True,min(1,u*2))
    elif shot=="control":
        nitinol_bath(c,562,1225,1.05,t,0,True)
        nitinol_bath(c,858,1225,1.05,t,1,True)
        label(c,"NiTi",562,900,33,P.INK,"bold",180,"m")
        label(c,"THÉP",858,900,33,P.INK,"bold",180,"m")
    elif shot=="alloy":
        nitinol_wire(c,720,1050,1.55,t,.35)
        if show:
            label(c,"Ni",600,845,54,P.GUEST_BLUE,"black",160,"m")
            label(c,"Ti",850,845,54,P.AMBER_DARK,"black",160,"m")
    elif shot=="brain":
        nitinol_wire(c,720,1070,1.45,t,.8)
        label(c,"?",730,820,88,P.INK,"black",160,"m")
    elif shot in {"atoms","cold","bent","phase","recover","answer"}:
        _board(c)
        if shot=="cold":k=smooth(u)
        elif shot=="bent":k=1.
        elif shot=="phase":k=_recovery(u)
        else:k=0.
        nitinol_lattice(c,720,865,1.25,t,k)
        nitinol_wire(c,720,1090,1.45,t,k)
        if shot=="phase":label(c,"GIA NHIỆT",720,733,28,P.AMBER_DARK,"bold",430,"m")
        elif shot=="cold":label(c,"MARTENSITE",720,733,30,P.INK,"bold",430,"m")
        elif shot=="recover":label(c,"AUSTENITE",720,733,30,P.INK,"bold",430,"m")
    elif shot in ROBOT:
        nitinol_robot(c,725,1220,1.5,t,smooth(u) if shot=="actuator" else 1.)
        if shot=="robot":label(c,"CO KHI NÓNG",720,800,30,P.INK,"bold",420,"m")
    elif shot in MED:
        _board(c)
        nitinol_stent(c,720,940,1.48,t,.05 if shot=="stent" else smooth(u))
        if shot=="expand":label(c,"GIẢI PHÓNG ỐNG GIỮ",720,1120,26,P.INK,"bold",480,"m")
    elif shot=="broken":
        nitinol_wire(c,720,1080,1.65,t,.9,True)
        label(c,"VƯỢT GIỚI HẠN",720,865,32,P.RED,"bold",450,"m")
    elif shot=="idea":
        nitinol_wrinkled_pants(c,735,1030,1.65,t)
    elif shot in {"pants","gag"}:
        nitinol_bath(c,735,1225,1.8,t,0,True,1)
        if shot=="pants":
            yy=875+155*smooth(u)
            nitinol_wrinkled_pants(c,735,yy,1.1,t,False)
            line(c,[(735,yy-117),(930,730)],P.STONE_DARK,5)
        else:
            nitinol_wrinkled_pants(c,735,990,1.65,t,True)
    return a
def scene(c,b,u,t):return 236,GY,465,(735,980)
def shoes(b,u):return None
def cover_background(c,t):
    _base(c,t,"optics_lab")
    nitinol_bath(c,760,1300,2.05,t,0,True)
    nitinol_wire(c,755,820,1.5,t,1)
