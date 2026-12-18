"""Naica geological environment: non-emissive crystal prisms, wet rock, layered educational reconstructions."""
import math,random
from functools import lru_cache
import cairocffi as ca
import palette as P
import kit25 as K
import cinematic_bank as CB
from incursion_sets import room
from ink import rect,line,dot,label,glow,smooth
GY=1430
CAVE={"hook","scan","scale","heat","alarm","giants","answer"}
PAST={"past","flood","dissolve","seed","grow"}
LAB={"depth","evaporate","humidity","overheat","suit"}
HOME={"ceiling","gag"}
def selenite_crystal(c,x,y,s,t,length=240,width=42,angle=-.42,depth=.0):
    c.save();c.translate(x,y);c.scale(s,s);c.rotate(angle)
    L=length;w=width
    a=(-w*.5,0);b=(-w*.5,-L+w*.24);d=(w*.12,-L);e=(w*.5,-L+w*.14);f=(w*.5,0);g=(w*.12,7)
    light=P.haze(P.mix(P.GLASS,P.WHITE,.32),depth*.42,P.NIGHT_MID)
    mid=P.haze(P.mix(P.STONE_LIT,P.GLASS,.72),depth*.55,P.NIGHT_MID)
    dark=P.haze(P.mix(P.STONE_DARK,P.GLASS_EDGE,.55),depth*.48,P.NIGHT_MID)
    K.shape(c,[a,b,d,g],mid,P.STONE_DARK,3,.96)
    K.shape(c,[g,d,e,f],dark,P.CANVAS_DARK,3,.98)
    K.shape(c,[b,d,e,(w*.02,-L+w*.35)],light,P.GLASS_EDGE,2,.98)
    line(c,[(w*.12,6),(w*.12,-L)],light,4,.95)
    line(c,[(-w*.39,-8),(-w*.39,-L+w*.42)],P.WHITE,2,.58)
    for j in range(7):
        k=(j+1)/8;yy=-L*k;xx=-w*.45+(j*13%23)/25*w*.25
        line(c,[(xx,yy),(w*.08,yy-w*.11)],P.GLASS_EDGE,2,.31)
    for j in range(10):
        xx=-w*.35+(j*17%23)/23*w*.4;yy=-L*(.12+(j*29%83)/100)
        line(c,[(xx,yy),(xx,yy-min(L*.19,30+j*4))],P.WHITE,1,.34)
    c.restore()
def naica_meter(c,x,y,s,t,show=True):
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-86,-120),(80,-120),(88,105),(-82,105)],P.CANVAS_DARK,P.INK,4)
    rect(c,-69,-101,138,116,P.PAPER_GRID)
    line(c,[(-68,-101),(67,-101)],P.WHITE,3)
    if show:
        label(c,"50°C",0,-68,37,P.INK,"black",125,"m")
        label(c,">90%",0,-24,30,P.INK,"bold",126,"m")
    else:label(c,"...",0,-46,36,P.INK,"black",100,"m")
    for i in range(3):K.oval(c,-42+i*41,48,11,11,P.STONE_LIT)
    line(c,[(-50,83),(50,83)],P.GLASS_EDGE,3,.8);c.restore()
def naica_cooling_suit(c,x,y,s,t):
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,150,.22)
    K.shape(c,[(-56,-223),(56,-223),(78,-115),(47,-96),(44,-5),(10,-5),(0,-94),(-10,-5),(-44,-5),(-47,-96),(-78,-115)],P.IVORY,P.CANVAS_DARK,4)
    for xx in (-28,28):K.shape(c,[(xx-20,-13),(xx+17,-13),(xx+22,1),(xx-24,1)],P.CANVAS_DARK,P.INK,3)
    K.oval(c,0,-260,49,49,P.STONE_LIT);K.oval(c,8,-260,36,32,P.CANVAS_DARK)
    line(c,[(-5,-282),(31,-271)],P.GLASS_EDGE,4,.8);rect(c,-37,-190,74,59,P.GLASS_EDGE)
    for j in range(5):line(c,[(-26,-181+j*9),(26,-181+j*9)],P.CANVAS,3)
    line(c,[(-38,-158),(-57,-218),(-37,-246)],P.CANVAS,5)
    line(c,[(36,-158),(53,-218),(35,-246)],P.CANVAS,5);c.restore()
def naica_evaporation(c,x,y,s,t,humid=False):
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-132,25),(132,25),(132,85),(-132,85)],P.MUSCLE,P.MUSCLE_LINE,3)
    for j in range(9):
        xx=-117+j*29;line(c,[(xx,38),(xx+14,68)],P.MUSCLE_LINE,2,.45)
    for j in range(5):
        xx=-102+j*51;K.oval(c,xx,15,9,13,P.RIVER)
        if not humid:
            q=(t*.48+j*.18)%1;dot(c,xx,-8-q*105,4,P.RIVER_LIT,1-q*.7)
            line(c,[(xx,2),(xx,-42)],P.CANVAS,3,.85);line(c,[(xx-6,-33),(xx,-42),(xx+6,-33)],P.CANVAS,3)
        else:
            line(c,[(xx,-20),(xx,6)],P.CORAL_DARK,3);line(c,[(xx-6,-2),(xx,6),(xx+6,-2)],P.CORAL_DARK,3)
    if humid:
        for j in range(37):dot(c,-127+(j*53)%252,-119+(j*31)%106,3.3,P.RIVER_LIT,.58)
    c.restore()
def naica_growth(c,x,y,s,t,growth=.5):
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-155,-145),(155,-145),(155,60),(-155,60)],P.RIVER_DEEP,P.CANVAS_DARK,3,.87)
    K.shape(c,[(-155,43),(-92,26),(-38,45),(36,22),(89,40),(155,29),(155,60),(-155,60)],P.STONE_DARK,P.CANVAS_DARK,3)
    for j in range(30):
        xx=-142+(j*73)%280;yy=-130+(j*29)%150;dot(c,xx,yy+2*math.sin(t+j),2.7,P.GLASS_EDGE,.6)
    for xx,a in [(-102,-.46),(5,.18),(96,.61)]:
        selenite_crystal(c,xx,40,1,t,16+130*growth,9+17*growth,a,.12)
    c.restore()
def naica_bus_scale(c,x,y,s,t):
    c.save();c.translate(x,y);c.scale(s,s);K.contact_shadow(c,0,0,265,.22)
    K.shape(c,[(-142,-82),(129,-82),(145,-59),(145,-13),(-142,-13)],P.GUEST_BLUE,P.INK,4)
    rect(c,-131,-73,255,36,P.GLASS)
    for j in range(5):line(c,[(-88+j*43,-73),(-88+j*43,-37)],P.CANVAS_DARK,3)
    rect(c,97,-34,24,20,P.CANVAS_DARK)
    for xx in (-92,92):K.oval(c,xx,-13,17,17,P.INK);K.oval(c,xx,-13,9,9,P.STONE_LIT)
    line(c,[(-135,-29),(136,-29)],P.WHITE,2,.7);c.restore()
def _asset(shot):
    if shot in CAVE:return "naica_crystal_cavern"
    if shot in PAST:return "naica_flooded_observation"
    if shot in LAB:return "optics_lab"
    if shot in HOME:return "living_room"
    raise ValueError("HOLD unknown Naica shot")
def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.76
@lru_cache(maxsize=3)
def _cave_static(flooded=False,bright=False):
    s=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);c=ca.Context(s)
    # Cover-only reflected fill on mineral surfaces, not an overlay on final art.
    # Preserve geometry, mineral facets and the original low-light video recipe.
    def ambient(col):return P.mix(col,P.GLASS_EDGE,.50) if bright else col
    K.wash(c,0,1920,[ambient(col) for col in (P.NIGHT_TOP,P.NIGHT_MID,P.CANVAS_DARK,P.NIGHT_LOW)],0,1080)
    rnd=random.Random(641)
    for z in range(3):
        left=[(0,0),(410-z*72,0),(350-z*50,240),(228-z*22,425),(310-z*58,620),(210-z*35,810),(242-z*53,1050),(0,1260)]
        right=[(1080,0),(676+z*68,0),(757+z*41,230),(844+z*31,480),(767+z*55,685),(908+z*23,890),(831+z*61,1080),(1080,1320)]
        col=ambient(P.mix(P.STONE_DARK,P.NIGHT_LOW,.68+z/3*.22))
        K.shape(c,left,col,P.NIGHT_MID,3);K.shape(c,right,col,P.NIGHT_MID,3)
    for i in range(50):
        xx=rnd.uniform(0,1080);yy=rnd.uniform(80,1250)
        if 285<xx<780 and yy>340:continue
        w=rnd.uniform(20,120);h=rnd.uniform(10,80)
        K.shape(c,[(xx,yy),(xx+w,yy-h),(xx+w*.8,yy+h*.4),(xx-w*.3,yy+h*.7)],ambient(P.mix(P.STONE_DARK,P.NIGHT_MID,rnd.uniform(.35,.86))),P.NIGHT_MID,3)
    for i in range(28):
        xx=rnd.uniform(80,1050);yy=rnd.uniform(1050,1360)
        selenite_crystal(c,xx,yy,1,0,rnd.uniform(210,680),rnd.uniform(18,68),rnd.uniform(-1.,1.),.65)
    beams=[(1050,1300,1050,126,-.82),(975,1345,875,103,.65),(870,1360,920,112,-.36),(44,1250,1010,107,.80),(121,1320,820,86,-.50),(632,1310,710,85,.83),(1010,1230,560,74,-1.08),(418,1230,520,58,.30)]
    for x,y,L,w,a in beams:selenite_crystal(c,x,y,1,0,L,w,a,.15)
    ground=[(0,1320),(156,1307),(330,1345),(535,1317),(730,1342),(940,1310),(1080,1336),(1080,1920),(0,1920)]
    K.shape(c,ground,ambient(P.mix(P.STONE_DARK,P.NIGHT_MID,.55)),P.NIGHT_MID,3)
    for i in range(77):
        x=rnd.uniform(-20,1080);y=rnd.uniform(1340,1920);k=(y-1320)/600
        w=rnd.uniform(12,95)*(.4+k);h=rnd.uniform(5,20)*(.4+k)
        K.shape(c,[(x-w,y),(x-w*.2,y-h),(x+w*.7,y-h*.25),(x+w,y+h*.5),(x,y+h)],ambient(P.mix(P.STONE_DARK,P.NIGHT_LOW,rnd.uniform(.44,.85))),P.NIGHT_MID,2)
        line(c,[(x-w*.2,y-h),(x+w*.7,y-h*.25)],P.GLASS_EDGE,2,.16)
    for i in range(30):
        x=rnd.uniform(410,1035);y=rnd.uniform(1360,1820)
        K.oval(c,x,y,rnd.uniform(8,35),rnd.uniform(1,4),P.GLASS_EDGE,.18)
    if flooded:rect(c,0,0,1080,1320,P.RIVER_DEEP,.36)
    s.flush();return s
def naica_crystal_cavern(c,t):
    c.set_source_surface(_cave_static(False),0,0);c.paint()
    glow(c,720,860,375,P.IVORY,.10+.025*math.sin(t*1.3))
    for j in range(16):dot(c,430+(j*137)%600,600+(j*89+int(t*23))%690,1.6+(j%2),P.GLASS_EDGE,.38)
def naica_flooded_observation(c,t):
    K.wash(c,0,1920,[P.NIGHT_MID,P.CANVAS_DARK,P.STONE_DARK],0,1080)
    K.shape(c,[(405,625),(1010,625),(1010,1285),(405,1285)],P.CANVAS_DARK,P.INK,4)
    c.save();c.rectangle(425,645,565,618);c.clip();c.translate(425,645);c.scale(565/1080,618/1320)
    c.set_source_surface(_cave_static(True),0,0);c.paint();c.restore()
    rect(c,425,645,565,618,P.RIVER_DEEP,.2)
    for j in range(9):
        yy=680+j*61+4*math.sin(t*1.4+j);line(c,[(445,yy),(610,yy-4),(800,yy+3),(972,yy-5)],P.GLASS_EDGE,2,.22)
    K.shape(c,[(0,1320),(1080,1320),(1080,1920),(0,1920)],P.STONE_DARK,P.INK,3)
    for j in range(10):line(c,[(540+(j-5)*57,1320),(540+(j-5)*228,1920)],P.CANVAS_DARK,2,.7)
def _board(c):
    K.board(c,435,670,565,565,GY);rect(c,458,694,519,514,P.PAPER_GRID)
def _retreat(u):
    return 325-90*smooth(max(0,min(1,(u-.22)/.65)))
def _x(shot,u):
    return _retreat(u) if shot=="hook" else 235 if shot in CAVE else 250
def prepare(beats,fmt):
    if fmt!="short":raise ValueError("Naica portrait only")
    for b in beats:
        a=_asset(b["shot"]);surface="rock" if a=="naica_crystal_cavern" else "indoor"
        if b["scene_ids"]!=[a] or b["contact"]["actors"][0]["surface"]!=surface:raise ValueError("HOLD Naica background / footing mismatch")
        b["bank_background"]=a;b["wide34"]=True
def back(c,b,u,t):
    shot=b["shot"];a=_asset(shot);show=_ready(b,u,t)
    if a=="naica_crystal_cavern":naica_crystal_cavern(c,t)
    elif a=="naica_flooded_observation":naica_flooded_observation(c,t)
    elif a=="living_room":room(c,t)
    else:CB.render(c,a,t)
    K.contact_shadow(c,_x(shot,u),GY,104,.32)
    if shot in {"hook","scan"}:
        x=_x(shot,u)+95;yy=GY-285;target=680+85*math.sin(t*1.2)
        K.shape(c,[(x,yy),(target-130,740),(target+200,1080)],P.IVORY,P.IVORY,1,.09);glow(c,target,945,265,P.IVORY,.13)
    elif shot=="depth":
        _board(c);K.shape(c,[(474,800),(964,800),(964,1188),(474,1188)],P.STONE,P.STONE_DARK,3)
        for j in range(8):line(c,[(485,824+j*47),(953,814+j*47)],P.STONE_DARK,3,.45)
        rect(c,692,799,35,360,P.NIGHT_LOW);K.oval(c,775,1137,150,46,P.NIGHT_MID)
        for j in range(5):selenite_crystal(c,710+j*44,1165,.5,t,100,17,-.5+j*.25,.2)
        line(c,[(515,813),(515,1135)],P.GOLD,4);label(c,"≈ 300 m",625,920,39,P.INK,"black",240,"m")
    elif shot=="scale":
        _board(c);selenite_crystal(c,562,883,1,t,306,48,math.pi/2,.0)
        naica_bus_scale(c,720,1115,1.08,t);label(c,"≈ 11 m",720,1000,42,P.INK,"black",330,"m")
    elif shot=="heat":naica_meter(c,755,1010,1.65,t,show)
    elif shot=="alarm":
        naica_meter(c,755,1010,1.65,t,True)
        for j in range(5):
            q=(t*.4+j*.19)%1;dot(c,390+j*11,1050+90*q,5,P.RIVER_LIT,1-q*.5)
    elif shot in {"evaporate","humidity","overheat"}:
        _board(c);naica_evaporation(c,715,955,1.45,t,shot!="evaporate")
        if shot=="overheat":
            rect(c,510,1130,397,20,P.STONE_DARK,.65);rect(c,510,1130,397*smooth(u),20,P.CORAL_DARK)
    elif shot=="suit":_board(c);naica_cooling_suit(c,725,1175,1.37,t)
    elif shot in PAST:
        if shot in {"dissolve","seed","grow"}:
            rect(c,439,760,536,390,P.NIGHT_MID,.8)
            growth=.02 if shot=="dissolve" else .03+.14*smooth(u) if shot=="seed" else .17+.80*smooth(u)
            naica_growth(c,707,955,1.60,t,growth)
            if shot=="dissolve":
                for j in range(13):
                    q=(u*.72+j*.061)%1;dot(c,520+j*25,1055-115*q,3,P.GLASS_EDGE,.8*(1-q))
    elif shot=="giants":glow(c,745,960,370,P.GLASS,.12)
    elif shot=="answer" and show:
        _board(c);selenite_crystal(c,745,1135,1,t,350,85,-.30,.0)
    elif shot in HOME:
        K.shape(c,[(70,570),(980,570),(895,855),(140,855)],P.IVORY,P.STONE,3)
        for j in range(1,5):line(c,[(70+j*182,570),(140+j*151,855)],P.STONE_LIT,2)
        line(c,[(140,855),(895,855)],P.STONE_DARK,3)
        if shot=="gag" and show:label(c,"m²",740,980,82,P.INK,"black",260,"m")
    return a
def scene(c,b,u,t):return _x(b["shot"],u),GY,405 if b["shot"] in {"hook","scan","giants"} else 465,(735,950)
def shoes(b,u):
    if b["shot"]!="hook":return None
    phase=(325-_retreat(u))/90*2
    steps=[]
    for offset in (0,.5):
        q=(phase+offset)%1
        swing=max(0,2*q-1)
        dx=-90*380/(405*2)*(smooth(swing)-q+.25)
        dy=-17*math.sin(math.pi*swing)**2
        steps.append((dx,dy))
    return dict(move="run",air=0,shoes=steps)
def cover_background(c,t):
    c.set_source_surface(_cave_static(False,True),0,0);c.paint()
    glow(c,750,890,430,P.IVORY,.19)
    selenite_crystal(c,1015,1420,1,t,920,110,.48,.05)
