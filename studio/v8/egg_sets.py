
"""Approved egg-refolding story: grounded kitchen/lab, distinct animated protein models."""
import math
import cinematic_bank as CB
import kit25 as K
import palette as P
from ink import rect,line,dot,label,src,smooth
from props25 import egg_specimen,egg_fridge,egg_ice_bowl,protein_chains,protein_vial,protein_vfd,egg_carton,egg_invoice
GY=1430
KITCHEN={"egg","fridge","ice"}
SHOTS=KITCHEN|{"lab","egg_lab","fold","heat","aggregate","white","dissolve","unfold","spin","refold","activity","identify","limits","industry","bill","gag"}
def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.78
def prepare(beats,fmt):
    if fmt!="short":raise ValueError("portrait only")
    for b in beats:
        shot=b.get("shot")
        if shot not in SHOTS:raise ValueError("HOLD egg shot")
        scene="kitchen_daylight" if shot in KITCHEN else "optics_lab"
        if b.get("scene_ids")!=[scene]:raise ValueError("HOLD egg scene")
        if b["contact"]["actors"][0]["surface"]!="indoor":raise ValueError("HOLD egg footing")
        b["bank_background"]=scene;b["wide34"]=True
def _base(c,t,scene,table=True):
    CB.render(c,scene,t)
    if table:K.table(c,405,1015,1200,GY)
    K.contact_shadow(c,236,GY,105,.28)
def _plate(c,x,y):
    K.oval(c,x,y,144,30,P.STONE_DARK,.45)
    K.oval(c,x,y-9,140,28,P.GLASS)
    K.oval(c,x,y-10,118,19,P.IVORY)
def _model(c,t,state,u=1.):
    K.board(c,415,628,580,525,GY)
    rect(c,443,657,524,468,P.PAPER_GRID)
    for x in range(463,960,62):line(c,[(x,680),(x,1099)],P.GLASS_EDGE,1,.38)
    for y in range(680,1100,54):line(c,[(460,y),(948,y)],P.GLASS_EDGE,1,.38)
    protein_chains(c,706,883,1.48,t,state,u)
def _assay(c,t,show):
    protein_vial(c,555,1194,1.4,t,True)
    protein_vial(c,675,1194,1.4,t,True)
    K.board(c,758,730,229,390,GY)
    rect(c,779,755,185,308,P.PAPER_GRID)
    for y in (805,860,915,970):line(c,[(792,y),(953,y)],P.GLASS_EDGE,1,.55)
    if show:
        line(c,[(796,962),(824,933),(850,919),(879,875),(914,850),(949,815)],P.LEAF_DARK,4)
        dot(c,949,815,8,P.LEAF_DARK)
        line(c,[(824,1010),(847,1031),(898,980)],P.LEAF_DARK,5)
    else:
        for i in range(3):dot(c,829+i*36,950,5,P.STONE_DARK,.45+.25*math.sin(t*3+i))
def back(c,b,u,t):
    shot=b["shot"];scene="kitchen_daylight" if shot in KITCHEN else "optics_lab";show=_ready(b,u,t)
    _base(c,t,scene,shot!="fridge")
    if shot in ("egg","egg_lab"):
        _plate(c,725,1187);egg_specimen(c,725,1061,1.15,t,"half")
    elif shot=="fridge":
        egg_fridge(c,680,GY,1.18,t)
    elif shot=="ice":
        egg_ice_bowl(c,720,1117,1.36,t)
    elif shot=="lab":
        _plate(c,530,1188);egg_specimen(c,530,1115,.62,t,"half")
        protein_vial(c,740,1196,1.15,t);protein_vfd(c,875,1195,.78,t,False)
    elif shot in ("fold","heat","aggregate","unfold","refold"):
        state="extended" if shot=="unfold" else shot
        _model(c,t,state,u)
    elif shot=="white":
        _plate(c,555,1187);_plate(c,855,1187)
        egg_specimen(c,555,1149,.95,t,"raw")
        egg_specimen(c,855,1094,.87,t,"half")
    elif shot=="dissolve":
        protein_vial(c,552,1196,1.6,t,False)
        protein_vial(c,866,1196,1.6,t,True)
        K.board(c,440,665,530,323,GY)
        rect(c,460,684,490,282,P.PAPER_GRID)
        protein_chains(c,705,821,1.34,t,"dissolve",u)
    elif shot=="spin":
        protein_vfd(c,713,1198,1.65,t,True)
    elif shot=="activity":
        _assay(c,t,show)
    elif shot=="identify":
        _model(c,t,"target")
        if show:label(c,"LYSOZYME",704,1056,41,P.INK,"black",465,"m")
    elif shot=="limits":
        _plate(c,520,1188);egg_specimen(c,520,1119,.60,t,"half")
        protein_vial(c,909,1196,1.08,t,True)
        K.board(c,610,678,352,354,GY)
        rect(c,633,700,307,307,P.PAPER_GRID)
        protein_chains(c,785,844,.86,t,"target")
    elif shot=="industry":
        for j in range(2):
            for i in range(3):
                xx=560+i*145;yy=1114+j*82
                protein_vial(c,xx,yy,.95,t,True)
        protein_vfd(c,774,1035,.95,t,True)
    elif shot in ("bill","gag"):
        egg_invoice(c,705,1007,1.45,t)
        if shot=="gag" and show:egg_carton(c,827,1151,1.15,t)
        else:
            _plate(c,916,1186);egg_specimen(c,916,1129,.50,t,"half")
    return scene
def scene(c,b,u,t):return 236,GY,465,(704,970)
def shoes(b,u):return None
def cover_background(c,t):
    _base(c,t,"kitchen_daylight")
    _plate(c,732,1210);egg_specimen(c,732,1048,1.46,t,"half")
    # A question, not a photograph claiming a whole egg was restored.
    c.new_path();c.arc(763,1030,228,-1.28,-.26);src(c,P.GOLD);c.set_line_width(5);c.stroke()
    line(c,[(979,939),(983,971),(954,960)],P.GOLD,5)
