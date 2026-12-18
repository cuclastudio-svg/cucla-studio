"""Hilbert's hotel: reusable perspective interiors and finite windows onto countable mappings."""
import math
from functools import lru_cache
import cairocffi as ca
import palette as P
import kit25 as K
import cinematic_bank as CB
from ink import rect,line,dot,label,smooth,glow
GY=1430
HALL={"hall","elevator","gag"}
DIAG={"occupied","shift","shiftmap","vacant","double","doublemap","odd","fill","math","fiction","answer"}
LOBBY={"entry","full","offer","question","name","relax","calm"}
def _arrow(c,x,y,xx,yy,col):
    line(c,[(x,y),(xx,yy)],col,4)
    a=math.atan2(yy-y,xx-x)
    K.shape(c,[(xx,yy),(xx-13*math.cos(a-.52),yy-13*math.sin(a-.52)),(xx-13*math.cos(a+.52),yy-13*math.sin(a+.52))],col,col,1)
def _small_label(c,text,x,y,size,col,face,limit):
    # The verified ink.mask API has a 22px floor. Rasterize at 44px
    # then scale the Cairo context, preserving the same verified font.
    scale=size/44
    c.save();c.translate(x,y);c.scale(scale,scale)
    label(c,text,0,0,44,col,face,max(90,math.ceil(limit/scale)),"m")
    c.restore()
def _guest(c,x,y,s,t,col,identity=None):
    c.save();c.translate(x,y);c.scale(s,s)
    K.oval(c,0,0,26,7,P.INK,.2)
    line(c,[(-9,-20),(-12,-1)],P.INK,5)
    line(c,[(9,-20),(12,-1)],P.INK,5)
    K.shape(c,[(-18,-63),(18,-63),(21,-18),(-21,-18)],col,P.INK,3)
    line(c,[(-17,-56),(-27,-30)],P.INK,4);line(c,[(17,-56),(28,-30)],P.INK,4)
    K.oval(c,0,-79,19,20,P.SAND_TOP)
    dot(c,-6,-81,2,P.INK);dot(c,6,-81,2,P.INK)
    if identity is not None:_small_label(c,str(identity),0,-40,17,P.INK,"bold",35)
    c.restore()
def hilbert_reception(c,x,y,s,t,offer=False):
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,320,.22)
    # Staff behind counter; coherent occlusion.
    _guest(c,30,-91,1.15,t,P.CANVAS)
    K.shape(c,[(-155,-122),(136,-122),(162,-102),(-129,-102)],P.WOOD_LIT,P.INK,3)
    K.shape(c,[(-129,-102),(162,-102),(162,0),(-129,0)],P.WOOD,P.INK,4)
    K.shape(c,[(-155,-122),(-129,-102),(-129,0),(-155,-20)],P.WOOD_DARK,P.INK,3)
    for j in range(6):line(c,[(-114+j*44,-93),(-114+j*44,-10)],P.WOOD_DARK,2,.65)
    rect(c,-120,-89,272,10,P.GOLD)
    K.oval(c,105,-127,18,6,P.STONE_DARK);K.oval(c,105,-132,14,10,P.GOLD);dot(c,105,-143,4,P.INK)
    if offer:
        rect(c,-90,-158,54,24,P.PAPER)
        line(c,[(-82,-147),(-46,-147)],P.CANVAS_DARK,2)
    c.restore()
def hilbert_status(c,x,y,s,t,open_one=False):
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-154,-99),(154,-99),(154,99),(-154,99)],P.CANVAS_DARK,P.INK,4)
    rect(c,-143,-88,286,176,P.PAPER_GRID)
    label(c,"CÒN PHÒNG" if open_one else "KÍN PHÒNG",0,-65,32,P.LEAF_DARK if open_one else P.INK,"black",260,"m")
    for j in range(12):
        xx=-113+(j%6)*44;yy=-20+(j//6)*44
        rect(c,xx-17,yy-15,34,32,P.LEAF_LIT if open_one and j==0 else P.CORAL,.90)
        _small_label(c,str(j+1),xx,yy,19,P.INK,"bold",33)
    _small_label(c,"...",125,71,23,P.INK,"black",32);c.restore()
def hilbert_bus(c,x,y,s,t):
    c.save();c.translate(x,y);c.scale(s,s)
    # Cutaway of an imagined countably infinite bus: tail beyond frame, no physical endpoint.
    K.contact_shadow(c,0,0,345,.20)
    K.shape(c,[(-305,-140),(146,-140),(181,-111),(195,-50),(195,-17),(-305,-17)],P.GUEST_BLUE,P.INK,4)
    rect(c,-305,-128,452,62,P.GLASS)
    for j in range(8):
        xx=-280+j*53
        K.oval(c,xx,-101,10,11,P.SAND_TOP)
        K.shape(c,[(xx-12,-89),(xx+12,-89),(xx+15,-67),(xx-15,-67)],P.GOLD if j%2 else P.CANVAS,P.INK,2)
        line(c,[(xx+22,-128),(xx+22,-66)],P.CANVAS_DARK,3)
    K.shape(c,[(149,-128),(174,-104),(185,-65),(149,-65)],P.GLASS,P.INK,3)
    for xx in (-215,100):
        K.oval(c,xx,-19,23,23,P.INK);K.oval(c,xx,-19,12,12,P.STONE_LIT)
    line(c,[(-303,-47),(183,-47)],P.WHITE,3,.75)
    label(c,"...",-270,-46,24,P.INK,"black",55,"m");c.restore()
def hilbert_mapping(c,x,y,s,t,mode="shift",progress=1.):
    """Three numbered sample guests; room windows are not finite hotels."""
    c.save();c.translate(x,y);c.scale(s,s)
    progress=max(0,min(1,progress))
    even=mode in {"double","odd","fill","answer"}
    empty=mode in {"vacant","odd","fill","answer"}
    cols=[P.GUEST_BLUE,P.AMBER,P.LEAF_MID]
    # Room labels remain fixed; the same three guests move to unique destinations.
    for n in range(1,8):
        xx=-144+(n-1)*48
        rect(c,xx-19,36,38,61,P.PAPER)
        rect(c,xx-19,36,38,8,P.LEAF_LIT if empty and ((n%2==1) if even else n==1) else P.STONE)
        line(c,[(xx-19,36),(xx-19,97),(xx+19,97),(xx+19,36)],P.CANVAS_DARK,2)
        _small_label(c,str(n),xx,111,20,P.INK,"bold",38)
    for n in range(1,4):
        xx=-144+(n-1)*48
        dest=_dest(n,even)
        dx=-144+(dest-1)*48
        if mode=="occupied":
            _guest(c,xx,94,.53,t,cols[n-1],n);continue
        _arrow(c,xx,-28,dx,27,P.CANVAS_DARK)
        if not empty:
            xx2=xx+(dx-xx)*progress;yy=-36+130*progress
            _guest(c,xx2,yy,.53,t,cols[n-1],n)
        else:_guest(c,dx,94,.53,t,cols[n-1],n)
    if mode=="occupied":
        for n in range(4,8):_guest(c,-144+(n-1)*48,94,.53,t,P.CANVAS_LIT,n)
    if mode in {"shift","vacant"}:
        # Continuation of the displayed sample: old guests 4..6 also move.
        for n in range(4,7):
            xx=-144+(n-1)*48;dx=xx+48
            if mode=="shift":_guest(c,xx+(dx-xx)*progress,-36+130*progress,.53,t,P.CANVAS_LIT,n)
            else:_guest(c,dx,94,.53,t,P.CANVAS_LIT,n)
    if mode=="fill":
        for n in range(1,8,2):_guest(c,-144+(n-1)*48,94,.53,t,P.GOLD)
    _small_label(c,"...",184,73,27,P.INK,"black",35)
    if mode=="occupied":
        label(c,"1, 2, 3, ...",0,-142,37,P.INK,"black",330,"m")
    else:
        label(c,"n",-92,-142,37,P.INK,"black",80,"m")
        _arrow(c,-55,-142,12,-142,P.CANVAS_DARK)
        label(c,"2n" if even else "n+1",89,-142,37,P.INK,"black",135,"m")
    c.restore()
@lru_cache(maxsize=3)
def _interior(kind):
    s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
    K.wash(c,0,1920,[P.SAND_TOP,P.WOOD_LIT,P.STONE,P.CANVAS_LIT],0,1080)
    # Architecture in a single perspective, continuous floor and ceiling.
    vp=(655,900)
    K.shape(c,[(0,0),(1080,0),(1080,480),vp,(0,480)],P.PAPER,P.WOOD_EDGE,3)
    K.shape(c,[(0,480),vp,(1080,480),(1080,1220),vp,(0,1220)],P.WOOD_LIT,P.WOOD_DARK,3)
    K.shape(c,[(0,1220),vp,(1080,1220),(1080,1920),(0,1920)],P.STONE_LIT,P.STONE_DARK,3)
    for j in range(12):
        xx=-520+j*190
        line(c,[vp,(xx,1920)],P.STONE_DARK,2,.65)
    for y in (1090,1180,1310,1510,1780):line(c,[(0,y),(1080,y)],P.STONE_DARK,2,.40)
    # Warm timber, broad cool accents, and small ceiling fixtures.
    for i in range(9):
        k=.79**i
        xx=vp[0]+(1020-vp[0])*k
        yy=vp[1]+(1220-vp[1])*k
        w=144*k;h=500*k
        K.shape(c,[(xx-w,yy-h),(xx,yy-h*.84),(xx,yy),(xx-w,yy+42*k)],P.WOOD_DARK,P.INK,3)
        K.shape(c,[(xx-w+10*k,yy-h+21*k),(xx-12*k,yy-h*.84+21*k),(xx-12*k,yy-16*k),(xx-w+10*k,yy+22*k)],P.CANVAS,P.WOOD_EDGE,2)
        line(c,[(xx-w+20*k,yy-h+31*k),(xx-23*k,yy-h*.84+31*k)],P.GLASS_EDGE,2,.7)
        dot(c,xx-w*.24,yy-h*.38,max(1.5,5*k),P.GOLD)
        if kind=="hall" and i<5:_small_label(c,str(i+1),xx-w*.5,yy-h*.70,max(14,int(28*k)),P.PAPER,"bold",max(20,int(w*.72)))
        K.oval(c,655-72*k,900-650*k,63*k,15*k,P.IVORY,.90)
        glow(c,655-72*k,900-650*k,70*k,P.IVORY,.13)
    # Left foreground panel, skirting and inlaid floor reflection.
    K.shape(c,[(0,510),(260,650),(260,1190),(0,1300)],P.CANVAS_LIT,P.INK,3)
    line(c,[(17,530),(242,660),(242,1180),(17,1280)],P.GLASS_EDGE,3,.70)
    for j in range(10):line(c,[(34+j*18,545+j*11),(34+j*18,1270-j*8)],P.CANVAS_DARK,2,.25)
    if kind=="hall":
        label(c,"...",660,880,26,P.INK,"black",90,"m")
    if kind=="diagram":
        K.shape(c,[(420,610),(1020,610),(1020,1265),(420,1265)],P.CANVAS_DARK,P.INK,4)
        rect(c,443,634,554,607,P.PAPER_GRID)
        for j in range(11):line(c,[(456,658+j*52),(983,658+j*52)],P.STONE,1,.19)
    s.flush();return s
def infinite_hotel_lobby(c,t):
    c.set_source_surface(_interior("lobby"),0,0);c.paint()
def infinite_hotel_hallway(c,t):
    c.set_source_surface(_interior("hall"),0,0);c.paint()
def infinite_hotel_diagram_room(c,t):
    c.set_source_surface(_interior("diagram"),0,0);c.paint()
def _asset(shot):
    if shot in HALL:return "infinite_hotel_hallway"
    if shot in DIAG:return "infinite_hotel_diagram_room"
    if shot in LOBBY:return "infinite_hotel_lobby"
    if shot=="bus":return "urban_transit"
    raise ValueError("HOLD Hilbert shot")
def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.76
def _dest(n,even):
    return 2*n if even else n+1
def prepare(beats,fmt):
    if fmt!="short":raise ValueError("Hilbert portrait only")
    for b in beats:
        a=_asset(b["shot"])
        if b["scene_ids"]!=[a] or b["contact"]["actors"][0]["surface"]!=("ground" if a=="urban_transit" else "indoor"):
            raise ValueError("HOLD Hilbert location and contact")
        b["bank_background"]=a;b["wide34"]=True
def back(c,b,u,t):
    shot=b["shot"];a=_asset(shot);show=_ready(b,u,t)
    if shot in LOBBY:
        infinite_hotel_lobby(c,t)
        hilbert_reception(c,735,1320,1.55,t,shot=="offer" and show)
        hilbert_status(c,735,805,1.25,t,shot=="offer" and show)
    elif shot in HALL:
        infinite_hotel_hallway(c,t)
        if shot=="elevator":
            K.shape(c,[(550,730),(943,730),(943,1240),(550,1240)],P.STONE,P.INK,4)
            line(c,[(746,741),(746,1230)],P.CANVAS_DARK,3)
            label(c,"THANG MÁY",746,699,33,P.INK,"black",360,"m")
        elif shot=="gag" and show:
            label(c,"VÔ CỰC",720,820,50,P.INK,"black",360,"m");_arrow(c,735,1050,925,1050,P.GOLD)
    elif shot=="bus":
        CB.render(c,a,t)
        hilbert_bus(c,875+90*(1-smooth(u)),1325,1.55,t)
    else:
        infinite_hotel_diagram_room(c,t)
        mode={"occupied":"occupied","shift":"shift","shiftmap":"shift","vacant":"vacant" if show else "shift","double":"double","doublemap":"double","odd":"odd" if show else "double","fill":"fill","math":"answer","fiction":"answer","answer":"answer"}[shot]
        if shot in {"math","fiction","answer"}:
            label(c,"VÔ HẠN ĐẾM ĐƯỢC",720,732,29,P.INK,"black",510,"m")
        hilbert_mapping(c,706,946,1.25,t,mode,smooth(u) if shot in {"shift","double"} else 1)
    K.contact_shadow(c,242,GY,110,.24)
    return a
def scene(c,b,u,t):return 242,GY,430 if b["shot"] in HALL else 465,(740,980)
def shoes(b,u):return None
def cover_background(c,t):
    infinite_hotel_hallway(c,t)
    hilbert_status(c,770,1030,1.38,t,False)
