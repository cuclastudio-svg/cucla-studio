"""Friction thought experiment. Shared layered sets and props; no new renderer."""
import math
import palette as P
import kit25 as K
import cinematic_bank as CB
from ink import rect,line,dot,src,label
from props25 import friction_bed,friction_cup,friction_car,friction_force_model
GY=1430
HOME={"bed","slip","dry","reveal","run","thanks","pause","gag"}
LAB={"traction","compare","idea","push","glide","danger","restore","answer"}
ROAD={"wheel","moving","brake","curve"}
def _asset(shot):
    return "friction_bedroom" if shot in HOME else "gravity_lab" if shot in LAB else "urban_transit" if shot in ROAD else "kitchen_daylight"
def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.76
def friction_bedroom(c,t):
    K.wash(c,0,1250,[P.GLASS,P.PAPER,P.IVORY],0,1080)
    rect(c,130,460,310,435,P.CANVAS_DARK)
    rect(c,145,475,280,405,P.SKY_MID)
    for xx in (278,):line(c,[(xx,475),(xx,880)],P.PAPER,5)
    line(c,[(145,680),(425,680)],P.PAPER,5)
    K.shape(c,[(0,1080),(1080,1080),(1080,1920),(0,1920)],P.WOOD_LIT,P.WOOD_DARK,3)
    for j in range(10):
        line(c,[(540+(j-5)*52,1080),(540+(j-5)*245,1920)],P.WOOD_DARK,2,.45)
    for yy in (1200,1350,1570,1820):line(c,[(0,yy),(1080,yy)],P.WOOD_EDGE,2,.25)
    friction_bed(c,790,1370,1.45,t)
def prepare(beats,fmt):
    if fmt!="short":raise ValueError("portrait only")
    for b in beats:
        shot=b["shot"];a=_asset(shot)
        if shot not in HOME|LAB|ROAD|{"cup"} or b["scene_ids"]!=[a]:raise ValueError("HOLD friction shot")
        surface="ground" if shot in ROAD else "indoor"
        if b["contact"]["actors"][0]["surface"]!=surface:raise ValueError("HOLD friction footing")
        b["bank_background"]=a;b["wide34"]=True
def _arrow(c,x,y,xx,yy,col):
    line(c,[(x,y),(xx,yy)],col,5)
    a=math.atan2(yy-y,xx-x)
    K.shape(c,[(xx,yy),(xx-22*math.cos(a-.5),yy-22*math.sin(a-.5)),(xx-22*math.cos(a+.5),yy-22*math.sin(a+.5))],col,col,1)
def _wall(c):
    K.shape(c,[(35,650),(135,710),(135,1430),(35,1430)],P.STONE,P.INK,4)
    K.shape(c,[(940,710),(1040,650),(1040,1430),(940,1430)],P.STONE_LIT,P.INK,4)
    for j in range(5):
        line(c,[(38,800+j*126),(132,850+j*116)],P.STONE_DARK,3,.7)
        line(c,[(945,850+j*116),(1037,800+j*126)],P.STONE_DARK,3,.7)
def _x(shot,u):
    if shot=="bed":return 435-145*min(1,u*3)
    if shot=="slip":return 290+85*u
    if shot=="run":return 290+12*math.sin(u*math.tau)
    if shot=="idea":return 235
    if shot=="push":return 235+250*max(0,u-.26)/.74
    if shot=="glide":return 485+160*u
    if shot=="danger":return 645+155*u
    if shot=="restore":return 800+25*(2*u-u*u)
    return 235
def back(c,b,u,t):
    shot=b["shot"];a=_asset(shot);show=_ready(b,u,t)
    if a=="friction_bedroom":friction_bedroom(c,t)
    else:CB.render(c,a,t)
    if shot in {"push","glide","danger","restore","idea"}:_wall(c)
    K.contact_shadow(c,_x(shot,u),GY,100,.24)
    if shot in {"traction","compare","reveal","answer"}:
        K.board(c,420,715,600,515,GY)
        rect(c,445,745,550,450,P.PAPER_GRID)
        if shot!="reveal" or show:
            friction_force_model(c,720,1000,1.28,t,"grip" if shot in {"traction","answer"} else "slip")
        if shot=="compare":
            label(c,"LỰC BÁM",720,1120,32,P.INK,"bold",380,"m")
    if shot=="cup":
        K.table(c,475,1000,1240,GY)
        friction_cup(c,610+150*u,1010+420*u*u,1.4,t)
    if shot in ROAD:
        # Diagram on roadside display keeps mascot off roadway.
        K.board(c,400,690,610,570,GY)
        rect(c,425,720,560,490,P.STONE_DARK)
        for j in range(5):line(c,[(455+j*105,1110),(500+j*105,1110)],P.PAPER,5)
        if shot=="wheel":
            friction_car(c,650,1080,1.25,t,True)
        elif shot=="moving":
            friction_car(c,525+290*u,1080,1.05,t,True)
        elif shot=="brake":
            friction_car(c,525+290*u,1080,1.05,t,False)
            _arrow(c,590,1160,840,1160,P.RED)
        else:
            line(c,[(455,985),(650,985),(650,790)],P.PAPER,5)
            friction_car(c,530+300*u,1050,.88,t,True)
            _arrow(c,620,1150,860,1150,P.RED)
    if shot in {"glide","danger"}:
        for j in range(3):line(c,[(_x(shot,u)-120-j*18,1220+j*50),(_x(shot,u)-185-j*18,1220+j*50)],P.WHITE,3,.7)
    return a
def scene(c,b,u,t):
    shot=b["shot"];return _x(shot,u),GY,410 if shot in {"bed","push","glide","danger","restore","idea"} else 465,(745,1070)
def shoes(b,u):return None
def cover_background(c,t):
    CB.render(c,"urban_transit",t)
    friction_car(c,790,1400,1.5,t,True)
