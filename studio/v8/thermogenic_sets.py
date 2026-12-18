"""Thermogenic plant short: uses shared palette, room and lab; real cue protected.
Scientific diagrams are models; no mascot appears literally at cell scale."""
import math
import palette as P
import kit25 as K
import cinematic_bank as CB
from incursion_sets import room
from ink import rect,line,dot,label,src,glow,smooth
from props25 import skunk_cabbage, mitochondrial_model,ell
GY=1430
OUT={"scan","discover","temperature","roots","regulate","bloom","flies"}
HOME={"home","power","many","gag"}
LAB={"cell","normal","bypass","flow","compare"}
SHOTS=OUT|HOME|LAB
def _ready(b,u,t):
    if not b.get("protected_reveal"): return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.72
def snowy_wetland(c,t):
    K.wash(c,0,1430,[P.SKY_MID,P.GLASS,P.RIDGE_FAR],0,1080)
    for depth in range(3):
        for j in range(9):
            x=(j*173+depth*63)%1150-35
            y=1040+depth*95
            col=P.haze(P.TRUNK,.65-.22*depth,P.GLASS)
            w=12+depth*12
            line(c,[(x,y),(x+12,690-depth*155),(x-15,350-depth*40)],col, min(6,w))
            for k in range(3):
                yy=500+145*k+depth*45
                line(c,[(x+5,yy),(x-75-depth*10,yy-110),(x-106,yy-130)],col,4)
                line(c,[(x+5,yy+30),(x+80,yy-50)],col,3)
    K.wash(c,1170,1920,[P.GLASS,P.WHITE,P.RIDGE_FAR],0,1080)
    for j in range(30):
        xx=(j*137+10*math.sin(t*.5+j))%1080; yy=1200+(j*83)%680
        ell(c,xx,yy,18+(j%4)*10,4,P.GLASS_EDGE,.24)
    for j in range(22):
        xx=(j*91+t*9)%1080; yy=(j*151+t*18)%1430
        dot(c,xx,yy,2+j%3,P.WHITE,.76)
def prepare(beats,fmt):
    if fmt!="short": raise ValueError("portrait only")
    for b in beats:
        shot=b["shot"]; asset="snowy_wetland" if shot in OUT else "living_room" if shot in HOME else "optics_lab"
        if shot not in SHOTS or b["scene_ids"]!=[asset]:raise ValueError("HOLD thermogenesis shot")
        if b["contact"]["actors"][0]["surface"]!=("ground" if shot in OUT else "indoor"):raise ValueError("HOLD footing")
        b["bank_background"]=asset;b["wide34"]=True
def _screen(c,t,visible=False):
    K.shape(c,[(505,720),(971,720),(971,1050),(505,1050)],P.PHONE,P.INK,5)
    rect(c,526,742,424,284,P.NIGHT_MID)
    for j in range(7):
        line(c,[(538,775+j*37),(938,775+j*37)],P.GLASS_EDGE,1,.20)
    for j in range(7):
        line(c,[(555+j*58,748),(555+j*58,1018)],P.GLASS_EDGE,1,.20)
    if visible:
        glow(c,745,882,111,P.RED,.85);glow(c,745,882,69,P.AMBER,.95)
    for j in range(4):
        r=25+((t*35+j*29)%100)
        c.arc(745,882,r,0,math.tau);src(c,P.CYAN,.5);c.set_line_width(2);c.stroke()
def _heater(c,x,y):
    K.shape(c,[(x-99,y-176),(x+99,y-176),(x+99,y),(x-99,y)],P.STONE_LIT,P.INK,4)
    for j in range(9):line(c,[(x-75+j*19,y-150),(x-75+j*19,y-26)],P.STONE_DARK,4)
    dot(c,x+64,y-163,5,P.RED)
def _pot(c,x,y,s,t):
    K.shape(c,[(x-50*s,y-70*s),(x+50*s,y-70*s),(x+35*s,y),(x-35*s,y)],P.WOOD,P.INK,3)
    ell(c,x,y-70*s,50*s,12*s,P.SOIL_DARK)
    skunk_cabbage(c,x,y-70*s,s*.65,t)
def _fly(c,x,y,t,phase):
    xx=x+22*math.sin(t*3+phase); yy=y+17*math.cos(t*4+phase)
    ell(c,xx-6,yy-7,8,4,P.GLASS,.85,rot=math.sin(t*18))
    ell(c,xx+6,yy-7,8,4,P.GLASS,.85,rot=-math.sin(t*18))
    ell(c,xx,yy,5,9,P.INK)
def _bars(c,t,mode,show=True):
    # Scientific labels deliberately only after protected cue.
    for x,name,col in [(585,"ATP",P.LEAF_DARK),(825,"NHIỆT",P.AMBER)]:
        if name=="NHIỆT" and not show:continue
        h=(205 if (mode=="normal" and name=="ATP") or (mode!="normal" and name=="NHIỆT") else 82)
        rect(c,x-42,1240-h,84,h,col,.85)
        line(c,[(x-45,1240),(x+45,1240)],P.INK,3)
        label(c,name,x,1270,27,P.INK,"bold",180,"m")
def back(c,b,u,t):
    shot=b["shot"];show=_ready(b,u,t)
    if shot in OUT:
        snowy_wetland(c,t); K.contact_shadow(c,245,GY,100,.25)
        if shot=="scan":
            _screen(c,t,True)
        else:
            # wet soil immediately around the flower; snow remains elsewhere.
            ell(c,760,1346,145,37,P.SOIL_DARK,.78)
            if shot!="discover" or show:
                skunk_cabbage(c,760,1342,1.4,t,False,1 if shot in {"temperature","regulate","bloom"} else 0)
            else:
                ell(c,760,1335,148,42,P.WHITE)
            if shot=="roots":
                K.shape(c,[(530,870),(987,870),(987,1280),(530,1280)],P.PAPER,P.INK,4)
                skunk_cabbage(c,760,1080,.82,t,True)
                if show:
                    for j in range(5):
                        q=(t*.75+j*.17)%1;dot(c,760+12*math.sin(j),1190-q*110,5,P.GOLD,.9)
            if shot=="temperature" and show:
                label(c,"20°C",760,870,62,P.INK,"black",300,"m",0)
                label(c,"CỤM HOA",760,950,25,P.INK,"bold",340,"m")
            if shot=="regulate":
                for j in range(4):
                    q=(t*.7+j*.23)%1
                    dot(c,730+20*j,1210-150*q,7,P.AMBER,1-q)
            if shot=="flies" and show:
                for j in range(8):_fly(c,660+(j*43)%285,985+(j*67)%245,t,j)
        return "snowy_wetland"
    if shot in LAB:
        CB.render(c,"optics_lab",t);K.table(c,438,1010,1240,GY)
        K.contact_shadow(c,245,GY,100,.25)
        K.shape(c,[(470,738),(1010,738),(1010,1285),(470,1285)],P.PAPER,P.INK,4)
        alternate=shot in {"bypass","flow","compare"} and (show or shot=="compare")
        mitochondrial_model(c,745,913,1.04,t,alternate,shot=="compare" and show)
        if shot in {"normal","compare"}:_bars(c,t,shot,show)
        if shot in {"bypass","flow"} and show:label(c,"AOX",745,1120,48,P.INK,"black",240,"m")
        return "optics_lab"
    room(c,t);K.contact_shadow(c,245,GY,100,.25)
    _heater(c,875,1350)
    _pot(c,610,1320,1.25,t)
    if shot=="power" and show:label(c,"0,26 W",710,920,56,P.INK,"black",420,"m")
    if shot=="many" and show:
        for j in range(28):
            _pot(c,510+(j%7)*71,880+(j//7)*90,.28,t)
        label(c,"≈ 4.000",745,730,50,P.INK,"black",430,"m")
    if shot=="gag" and show:
        for j in range(32):_fly(c,460+(j*101)%520,780+(j*43)%550,t,j)
    return "living_room"
def scene(c,b,u,t):return 245,GY,465,(745,1070)
def shoes(b,u):return None
def cover_background(c,t):
    snowy_wetland(c,t);ell(c,750,1340,180,42,P.SOIL_DARK,.8)
    skunk_cabbage(c,750,1340,2.15,t,False,1)
