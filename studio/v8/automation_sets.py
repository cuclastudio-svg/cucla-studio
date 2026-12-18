"""Shared rig-compatible future automation sets. All scenes are speculative."""
import math,random
from functools import lru_cache
import cairocffi as ca
import palette as P
import kit25 as K
import cinematic_bank as CB
from ink import rect,line,dot,label,glow,smooth
GY=1430
def _arrow(c,x,y,xx,yy,col):
    line(c,[(x,y),(xx,yy)],col,4);a=math.atan2(yy-y,xx-x)
    K.shape(c,[(xx,yy),(xx-16*math.cos(a-.5),yy-16*math.sin(a-.5)),(xx-16*math.cos(a+.5),yy-16*math.sin(a+.5))],col,col,1)
def _metal(c,x,y,w,h,col=P.STONE):
    K.shape(c,[(x,y),(x+w-12,y),(x+w,y+12),(x+w,y+h),(x,y+h)],col,P.INK,3)
    line(c,[(x+5,y+6),(x+w-14,y+6)],P.GLASS_EDGE,3)
    line(c,[(x+w-5,y+17),(x+w-5,y+h-5)],P.CANVAS_DARK,3)
def automation_robot(c,x,y,s,t,running=False,abs_plate=False):
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,115,.23)
    # Jointed shell, not the Cục Lạ rig. Alternating legs plant on the belt.
    for i,phase in enumerate((0,.5)):
        q=(t*1.8+phase)%1
        hip=(-23 if i==0 else 23,-108)
        if running:
            foot=(52-208*q,0) if q<.5 else (-52+208*(q-.5),-24*math.sin(math.pi*(q-.5)*2))
            knee=((hip[0]+foot[0])*.5+15,-55+foot[1]*.35)
        else:foot=(hip[0],0);knee=(hip[0],-53)
        line(c,[hip,knee,foot],P.INK,6);line(c,[hip,knee,foot],P.STONE,4)
        K.oval(c,*knee,11,11,P.CANVAS_DARK);K.oval(c,foot[0]+6,foot[1]-5,20,7,P.CANVAS)
    _metal(c,-51,-214,102,110,P.STONE_LIT)
    rect(c,-39,-201,78,22,P.CANVAS_DARK)
    dot(c,28,-190,5,P.CYAN)
    for i,sign in enumerate((-1,1)):
        q=math.sin(t*math.tau*1.8+i*math.pi) if running else .2*math.sin(t*2+i)
        shoulder=(sign*56,-194);elbow=(sign*76+q*12,-155);hand=(sign*55-q*32,-123)
        line(c,[shoulder,elbow,hand],P.INK,6);line(c,[shoulder,elbow,hand],P.STONE,4)
        K.oval(c,*shoulder,12,12,P.CANVAS_DARK);K.oval(c,*elbow,9,9,P.CANVAS_DARK);K.oval(c,*hand,12,11,P.STONE_LIT)
    if abs_plate:
        for row in range(3):
            for col in range(2):
                _metal(c,-27+col*29,-171+row*19,25,17,P.AMBER)
    else:
        for j in range(3):line(c,[(-33,-159+j*13),(33,-159+j*13)],P.STONE_DARK,2)
    rect(c,-15,-238,30,26,P.CANVAS_DARK)
    _metal(c,-48,-302,96,71,P.STONE_LIT)
    rect(c,-40,-287,80,31,P.NIGHT_MID);dot(c,-20,-272,8,P.CYAN);dot(c,20,-272,8,P.CYAN)
    line(c,[(0,-302),(0,-325)],P.CANVAS_DARK,3);dot(c,0,-327,5,P.GOLD)
    c.restore()
def automation_arm(c,x,y,s,t):
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,140,.24);_metal(c,-52,-32,104,32,P.CANVAS)
    a=.55+.28*math.sin(t*1.9);b=-.8+.42*math.sin(t*1.9+1)
    elbow=(88*math.sin(a),-32-88*math.cos(a));tip=(elbow[0]+74*math.cos(b),elbow[1]+74*math.sin(b))
    line(c,[(0,-30),elbow,tip],P.INK,6)
    # Actual arm thickness from polygons/ellipses, not oversized strokes.
    for (xx,yy),(zz,ww) in [((0,-30),elbow),(elbow,tip)]:
        ang=math.atan2(ww-yy,zz-xx)+math.pi/2;dx=12*math.cos(ang);dy=12*math.sin(ang)
        K.shape(c,[(xx+dx,yy+dy),(zz+dx,ww+dy),(zz-dx,ww-dy),(xx-dx,yy-dy)],P.AMBER,P.INK,3)
        line(c,[(xx+dx*.55,yy+dy*.55),(zz+dx*.55,ww+dy*.55)],P.SUN_CORE,3)
    for xx,yy in ((0,-30),elbow,tip):
        K.oval(c,xx,yy,17,17,P.CANVAS_DARK);K.oval(c,xx,yy,8,8,P.STONE_LIT)
    line(c,[tip,(tip[0]+22,tip[1]+18),(tip[0]+33,tip[1]+15)],P.INK,4)
    line(c,[tip,(tip[0]+12,tip[1]+30),(tip[0]+25,tip[1]+31)],P.INK,4);c.restore()
def automation_checkout(c,x,y,s,t,declined=False):
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,220,.25);_metal(c,-95,-124,190,124,P.CANVAS_LIT)
    K.shape(c,[(-112,-140),(89,-140),(110,-124),(-95,-124)],P.STONE_LIT,P.INK,3)
    _metal(c,-53,-244,106,90,P.CANVAS_DARK);rect(c,-43,-234,86,67,P.PAPER_GRID)
    col=P.CORAL_DARK if declined else P.LEAF_DARK
    K.oval(c,0,-207,25,25,col)
    if declined:
        line(c,[(-11,-218),(11,-196)],P.WHITE,5);line(c,[(11,-218),(-11,-196)],P.WHITE,5)
    else:line(c,[(-12,-207),(-3,-198),(13,-217)],P.WHITE,5)
    rect(c,44,-158,43,21,P.INK);rect(c,48,-155,35,9,P.CYAN)
    c.restore()
def automation_treadmill(c,x,y,s,t):
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,12,280,.26)
    K.shape(c,[(-140,-18),(91,-18),(140,16),(-98,16)],P.CANVAS_DARK,P.INK,4)
    K.shape(c,[(-128,-13),(83,-13),(124,6),(-93,6)],P.INK,P.CANVAS_LIT,2)
    for j in range(9):
        xx=-130+(j*32+t*110)%240;line(c,[(xx,-12),(xx+19,5)],P.STONE_DARK,2)
    line(c,[(100,6),(105,-132),(73,-152)],P.INK,6);_metal(c,51,-170,83,25,P.CANVAS)
    c.restore()
def _coin(c,x,y,r):
    K.oval(c,x+3,y+3,r,r,P.AMBER_DARK);K.oval(c,x,y,r,r,P.GOLD)
    K.oval(c,x,y,r*.73,r*.73,P.AMBER)
    line(c,[(x,y-r*.38),(x,y+r*.38)],P.WOOD_EDGE,3)
def automation_flow(c,x,y,s,t,shared=False):
    c.save();c.translate(x,y);c.scale(s,s)
    _metal(c,-82,-128,164,78,P.CANVAS)
    for j in range(4):rect(c,-65+j*34,-110,22,29,P.GLASS)
    # Equal quantities of output, contrasting recipient patterns, no fake statistics.
    recipients=(-110,0,110)
    for j,xx in enumerate(recipients):
        _arrow(c,0,-40,xx,37,P.LEAF_DARK if shared else P.CANVAS_DARK if j==1 else P.STONE)
        active=shared or j==1
        if active:
            q=(t*.8+j*.23)%1;_coin(c,xx*q,-40+70*q,10)
        K.shape(c,[(xx-37,69),(xx,40),(xx+37,69),(xx+37,119),(xx-37,119)],P.WOOD_LIT if active else P.STONE_LIT,P.INK,3)
        rect(c,xx-10,88,20,31,P.CANVAS_DARK)
        rect(c,xx-27,75,15,16,P.GLASS)
    c.restore()
def _crate(c,x,y,w=70,h=48,col=P.WOOD):
    K.shape(c,[(x,y),(x+w,y),(x+w+16,y-13),(x+16,y-13)],P.WOOD_LIT,P.INK,2)
    K.shape(c,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],col,P.INK,3)
    K.shape(c,[(x+w,y),(x+w+16,y-13),(x+w+16,y+h-13),(x+w,y+h)],P.WOOD_DARK,P.INK,2)
    line(c,[(x+8,y+13),(x+w-8,y+13)],P.WOOD_EDGE,2)
@lru_cache(maxsize=6)
def _room(kind):
    surf=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(surf)
    K.wash(c,0,1920,[P.SKY_MID,P.GLASS,P.STONE_LIT,P.CANVAS_LIT],0,1080)
    vp=(680,870);K.shape(c,[(0,0),(1080,0),(1080,390),vp,(0,390)],P.PAPER_GRID,P.CANVAS_DARK,3)
    K.shape(c,[(0,390),vp,(1080,390),(1080,1240),vp,(0,1240)],P.CANVAS_LIT,P.CANVAS_DARK,3)
    K.shape(c,[(0,1240),vp,(1080,1240),(1080,1920),(0,1920)],P.STONE_LIT,P.STONE_DARK,3)
    for j in range(11):line(c,[vp,(-490+j*190,1920)],P.STONE_DARK,2,.6)
    for yy in (1070,1200,1340,1520,1770):line(c,[(0,yy),(1080,yy)],P.STONE_DARK,2,.45)
    for j in range(5):
        k=.78**j;xx=680+(250-680)*k;yy=870-560*k
        K.oval(c,xx,yy,90*k,18*k,P.IVORY);glow(c,xx,yy,110*k,P.IVORY,.12)
    if kind in ("office","gym"):
        rect(c,550,460,505,570,P.CANVAS_DARK);rect(c,564,474,477,542,P.SKY_MID)
        rnd=random.Random(751)
        for j in range(13):
            xx=565+j*37;h=rnd.uniform(70,340);yy=1016-h;w=rnd.uniform(24,35)
            rect(c,xx,yy,w,h,P.haze(P.CANVAS_DARK,.46))
            for z in range(4):rect(c,xx+4,yy+14+z*h*.19,w-8,6,P.GLASS,.7)
        for j in (724,885):line(c,[(j,475),(j,1015)],P.CANVAS_DARK,4)
        line(c,[(564,735),(1041,735)],P.CANVAS_DARK,4)
    if kind=="office":
        for j in range(3):
            xx=530+j*155;yy=1210-j*32
            K.shape(c,[(xx,yy-94),(xx+118,yy-94),(xx+145,yy-75),(xx+18,yy-75)],P.WOOD_LIT,P.INK,3)
            line(c,[(xx+24,yy-75),(xx+24,yy+50)],P.CANVAS_DARK,4);line(c,[(xx+125,yy-75),(xx+125,yy+50)],P.CANVAS_DARK,4)
            _metal(c,xx+30,yy-177,85,68,P.CANVAS_DARK);rect(c,xx+38,yy-168,67,48,P.GLASS)
    elif kind=="factory":
        for j in range(7):
            xx=530+j*75;h=420-j*30;yy=1020
            _metal(c,xx,yy-h,55,h,P.CANVAS_DARK)
            for k in range(6):line(c,[(xx+8,yy-h+20+k*25),(xx+47,yy-h+20+k*25)],P.GLASS_EDGE,2)
        K.shape(c,[(450,1160),(1015,1160),(1075,1260),(480,1260)],P.INK,P.CANVAS_DARK,4)
        for j in range(15):line(c,[(465+j*38,1165),(495+j*38,1250)],P.STONE_DARK,3)
        for xx in (520,985):line(c,[(xx,1260),(xx,1380)],P.CANVAS_DARK,5)
    elif kind=="market":
        for row in range(4):
            y=660+row*140;rect(c,444,y,604,124,P.CANVAS_DARK);rect(c,450,y+7,591,107,P.PAPER_GRID)
            for j in range(10):
                x=462+j*57;h=63+(j*19+row*13)%35
                col=[P.LEAF_MID,P.AMBER,P.CORAL,P.GUEST_BLUE][(row+j)%4]
                _metal(c,x,y+108-h,43,h,col);rect(c,x+5,y+78-h*.4,33,13,P.PAPER)
            rect(c,442,y+116,610,11,P.WOOD_LIT)
    elif kind=="distribution":
        K.shape(c,[(425,570),(1020,570),(1020,1260),(425,1260)],P.CANVAS_DARK,P.INK,4)
        rect(c,445,592,554,646,P.PAPER_GRID)
        for j in range(11):line(c,[(455,620+j*53),(989,620+j*53)],P.STONE,1,.22)
    elif kind=="gym":
        for j in range(3):
            x=490+j*176;K.oval(c,x,1160,51,18,P.INK)
            line(c,[(x-48,1150),(x+48,1150)],P.CANVAS_DARK,6)
            for k in (-1,1):K.oval(c,x+k*46,1150,13,37,P.CANVAS)
        rect(c,460,1080,585,12,P.WOOD_LIT)
    surf.flush();return surf
def automation_office(c,t):
    c.set_source_surface(_room("office"),0,0);c.paint()
def automation_factory(c,t):
    c.set_source_surface(_room("factory"),0,0);c.paint()
def automation_market(c,t):
    c.set_source_surface(_room("market"),0,0);c.paint()
def automation_distribution(c,t):
    c.set_source_surface(_room("distribution"),0,0);c.paint()
def automation_gym(c,t):
    c.set_source_surface(_room("gym"),0,0);c.paint()
_ASSETS={"fired":"automation_office","party":"automation_office","city":"future_city","network":"automation_factory","factory":"automation_factory","leisure":"living_room","shop":"automation_market","payment":"automation_market","wages":"automation_market","owner":"automation_distribution","concentrated":"automation_distribution","shared":"automation_distribution","income":"automation_distribution","clock":"automation_office","culture":"future_city","answer":"automation_distribution","chores":"living_room","gym":"automation_gym","gag":"automation_gym"}
def _asset(shot):return _ASSETS[shot]
def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.76
def prepare(beats,fmt):
    if fmt!="short":raise ValueError("Automation portrait only")
    for b in beats:
        a=_asset(b["shot"])
        if b["scene_ids"]!=[a] or b["contact"]["actors"][0]["surface"]!=("ground" if a=="future_city" else "indoor"):
            raise ValueError("HOLD automation scene/contact")
        b["bank_background"]=a;b["wide34"]=True
def _paint(c,a,t):
    if a.startswith("automation_"):globals()[a](c,t)
    elif a=="future_city":
        # Use the verified cinematic urban scene recipe for existing city asset.
        import bank_sets
        bank_sets.future_city(c,t)
    else:
        import incursion_sets
        incursion_sets.room(c,t)
def _industry_cards(c,t):
    # Small independent illustrations of the four jobs, with clear objects.
    for i in range(4):
        x=475+(i%2)*275;y=650+(i//2)*165
        rect(c,x,y,248,146,P.PAPER_GRID,.96)
        line(c,[(x,y),(x+248,y),(x+248,y+146),(x,y+146),(x,y)],P.CANVAS_DARK,3)
        if i==0:
            K.shape(c,[(x+19,y+115),(x+19,y+60),(x+122,y+14),(x+229,y+60),(x+229,y+115)],P.GLASS,P.CANVAS_DARK,3)
            for j in range(4):
                xx=x+46+j*48
                rect(c,xx-13,y+100,26,22,P.SOIL)
                line(c,[(xx,y+100),(xx,y+77)],P.LEAF_DARK,3)
                K.oval(c,xx-8,y+81,10,5,P.LEAF_MID);K.oval(c,xx+8,y+77,10,5,P.LEAF_LIT)
        elif i==1:
            K.shape(c,[(x+25,y+77),(x+87,y+25),(x+149,y+77)],P.WOOD_DARK,P.INK,3)
            rect(c,x+39,y+77,96,52,P.WOOD_LIT);rect(c,x+77,y+99,25,30,P.CANVAS_DARK)
            line(c,[(x+180,y+126),(x+180,y+22),(x+235,y+22)],P.AMBER_DARK,5)
            line(c,[(x+219,y+24),(x+219,y+80)],P.INK,2);_crate(c,x+203,y+80,28,20)
        elif i==2:
            K.shape(c,[(x+75,y+26),(x+104,y+16),(x+144,y+16),(x+173,y+26),(x+213,y+67),(x+176,y+90),(x+164,y+72),(x+164,y+130),(x+84,y+130),(x+84,y+72),(x+72,y+90),(x+35,y+67)],P.GUEST_BLUE,P.INK,3)
            line(c,[(x+104,y+18),(x+124,y+32),(x+144,y+18)],P.GLASS_EDGE,3)
        else:
            _metal(c,x+24,y+49,135,64,P.WOOD_LIT)
            K.shape(c,[(x+159,y+67),(x+200,y+67),(x+224,y+92),(x+224,y+113),(x+159,y+113)],P.CANVAS,P.INK,3)
            rect(c,x+173,y+75,26,19,P.GLASS)
            for xx in (x+54,x+192):
                K.oval(c,xx,y+114,14,14,P.INK);K.oval(c,xx,y+114,6,6,P.STONE)
def back(c,b,u,t):
    shot=b["shot"];a=_asset(shot);show=_ready(b,u,t)
    _paint(c,a,t)
    if shot in ("fired","party"):
        K.shape(c,[(565,705),(899,705),(899,1035),(565,1035)],P.PAPER,P.INK,3)
        label(c,"THÔI VIỆC",732,755,39,P.INK,"black",300,"m")
        for j in range(5):line(c,[(590,823+j*31),(869,823+j*31)],P.STONE_DARK,2)
        if shot=="party":
            for j in range(36):
                q=(u*1.15+j*.043)%1;xx=435+(j*137)%600;yy=650+660*q
                rect(c,xx,yy,8,12,[P.GOLD,P.CORAL,P.CYAN][j%3])
    elif shot in ("city","culture"):
        automation_robot(c,790,1370,1.25,t)
        if shot=="culture":
            K.shape(c,[(595,1125),(688,1125),(719,1295),(566,1295)],P.PAPER,P.WOOD_EDGE,3)
            line(c,[(603,1200),(640,1145),(688,1215)],P.LEAF_DARK,4)
    elif shot in ("network","factory"):
        for j in range(3):automation_arm(c,520+j*182,1155,1.0,t+j*.56)
        for j in range(4):_crate(c,473+(j*150+t*60)%510,1166,54,48)
        if shot=="factory":_industry_cards(c,t)
        if shot=="network":
            for j in range(5):
                xx=520+j*115;dot(c,xx,845+35*math.sin(t+j),6,P.CYAN)
                line(c,[(740,730),(xx,845+35*math.sin(t+j))],P.GLASS_EDGE,3,.7)
    elif shot in ("shop","payment","wages"):
        automation_checkout(c,760,1375,1.5,t,shot=="payment" and show or shot=="wages")
        for j in range(3):_crate(c,510+j*91,1290,65,46,P.LEAF_MID)
        if shot=="wages":label(c,"LƯƠNG",733,620,44,P.INK,"black",300,"m")
    elif shot in ("owner","concentrated","shared","income","answer"):
        automation_flow(c,722,920,1.70,t,shot in ("shared","income") or shot=="answer" and show)
        label(c,"SỞ HỮU" if shot in ("owner","concentrated") else "PHÂN PHỐI",725,655,34,P.INK,"black",500,"m")
    elif shot=="clock":
        K.oval(c,740,940,115,115,P.PAPER);K.oval(c,740,940,104,104,P.GLASS)
        line(c,[(740,940),(740,875)],P.INK,5);line(c,[(740,940),(785,958)],P.INK,5)
    elif shot in ("leisure","chores"):
        automation_robot(c,745,1370,1.35,t)
        if shot=="chores":_crate(c,790,1280,90,75,P.GLASS_EDGE)
    elif shot in ("gym","gag"):
        automation_treadmill(c,745,1370,1.55,t)
        automation_robot(c,715,1348,1.55,t,shot=="gym",shot=="gag" and show)
    K.contact_shadow(c,242,GY,112,.24)
    return a
def scene(c,b,u,t):return 242,GY,430 if b["shot"] in ("city","culture","factory") else 465,(745,990)
def shoes(b,u):return None
def cover_background(c,t):
    automation_factory(c,t)
    automation_robot(c,790,1425,1.75,t)
    automation_arm(c,990,1180,1.10,t)
