"""Cinematic 2D environment bank. Deterministic original vector art; no mascot/text.
Every recipe supports independent transparent layers and a composite. Grounded
narrator scenes use the existing bank_sets adapter; others are illustration only.
"""
import json, math
from pathlib import Path
import cairocffi as ca
import palette as P
import kit25 as K
from ink import src, line, dot, rect, glow
from props25 import ell
ROOT=Path(__file__).resolve().parents[2]
RECIPES={r["id"]:r for r in json.loads((ROOT/"library/cinematic_recipes.json").read_text())}
LAYERS=("background","midground","foreground","fx")

def _curve(c,points,col,width=3,alpha=1):
    c.new_path();c.move_to(*points[0])
    for p in points[1:]: c.curve_to(*p)
    src(c,col,alpha);c.set_line_width(width);c.set_line_cap(ca.LINE_CAP_ROUND);c.stroke()

def _hill(c,y,amp,seed,col):
    c.new_path();c.move_to(-40,y)
    for j in range(6):
        x=j*220-40;v=y-amp*(.45+.55*K.h01(j,seed))
        c.curve_to(x+55,v,x+155,v,x+220,y-amp*.2)
    c.line_to(1120,1920);c.line_to(-40,1920);c.close_path();src(c,col);c.fill()

def _rock(c,x,y,s,col):
    pts=[(x-s,y),(x-s*.7,y-s*.65),(x+s*.12,y-s*.83),(x+s*.73,y-s*.46),(x+s,y)]
    K.shape(c,pts,P.shade(col,-.15),P.INK,2)
    K.shape(c,[pts[1],pts[2],pts[3],(x+s*.08,y-s*.31)],P.shade(col,.25),None)
    line(c,[pts[1],(x-s*.18,y-s*.22),pts[2]],P.shade(col,-.28),2,.55)
    line(c,[(x-s*.53,y-s*.57),(x-s*.03,y-s*.72)],P.IVORY,2,.55)

def _water(c,y0,t,seed,storm=False):
    K.wash(c,y0,1920,[P.RIVER_LIT,P.RIVER,P.RIVER_DEEP])
    for i in range(19):
        y=y0+((i+1)/19)**1.7*(1900-y0);s=12+(y-y0)*.055
        for j in range(4):
            x=j*330-130+40*math.sin(i*1.2+seed+t*.7)
            h=s*(1.65 if storm else .65)
            _curve(c,[(x,y),(x+90,y-h,x+195,y+h*.18,x+315,y-h*.12)],P.shade(P.RIVER_DEEP,-.08),3+i*.13,.45)
            _curve(c,[(x+12,y-4),(x+90,y-h-4,x+184,y+h*.18-5,x+270,y-h*.1-4)],P.FOAM,2+i*.15,.65)
            if i%3==0:
                for k in range(5):dot(c,x+42+k*9,y-h*.28+(k%2)*4,1.5+i*.1,P.WHITE,.75)

def _tree(c,x,y,s,seed,ancient=False):
    w=22*s;h=380*s
    K.shape(c,[(x-w,y),(x-w*.45,y-h),(x+w*.6,y-h),(x+w*1.6,y)],P.WOOD_DARK,P.INK,3)
    K.shape(c,[(x-w*.4,y),(x-w*.12,y-h),(x+w*.5,y-h),(x+w*.6,y)],P.WOOD,None)
    for i in range(13):
        yy=y-20-i*h/14
        if ancient:line(c,[(x-w*.55,yy),(x,yy-8*s),(x+w*.45,yy),(x,yy+8*s)],P.shade(P.WOOD_DARK,-.18),1.6,.65)
        else:_curve(c,[(x-w*.5,yy),(x-w*.7,yy-12*s,x+w*.2,yy-16*s,x,yy-30*s)],P.WOOD_LIT,2,.45)
    for side in (-1,1):
        _curve(c,[(x,y-h*.7),(x+side*25*s,y-h*.9,x+side*90*s,y-h*1.02,x+side*130*s,y-h*1.09)],P.WOOD_DARK,7*s)
        if ancient:
            for j in range(8):
                q=j/8;xx=x+side*(40+q*100)*s;yy=y-h*(.92+.25*q)
                _curve(c,[(xx,yy),(xx+side*24*s,yy-18*s,xx+side*39*s,yy-28*s,xx+side*53*s,yy-29*s)],P.LEAF_MID,4*s)
        else:
            for j in range(6):
                q=K.h01(j,seed+side+4);xx=x+side*(30+j*19)*s;yy=y-h*(.94+q*.2)
                ell(c,xx,yy,69*s,39*s,P.LEAF_DARK,.92)
                ell(c,xx-11*s,yy-8*s,51*s,26*s,P.LEAF_MID,.94)
                ell(c,xx-16*s,yy-16*s,27*s,9*s,P.LEAF_LIT,.60)

def _architecture(c,x,y,w,h,seed,old=False):
    d=w*.19;front=P.STONE if old else P.CANVAS
    K.shape(c,[(x,y),(x,y-h),(x+w,y-h),(x+w,y)],front,P.INK,3)
    K.shape(c,[(x+w,y-h),(x+w+d,y-h+24),(x+w+d,y+8),(x+w,y)],P.shade(front,-.26),P.INK,2)
    K.shape(c,[(x,y-h),(x+d,y-h-24),(x+w+d,y-h+24),(x+w,y-h)],P.shade(front,.32),P.INK,2)
    for j in range(1,int(h/62)):
        yy=y-h+j*58
        for k in range(2):
            xx=x+12+k*(w*.48)
            rect(c,xx,yy,w*.28,24,P.shade(P.INK,.12),.70)
            rect(c,xx+3,yy+2,w*.26,4,P.GLASS,.68)
    if old:
        for j in range(int(h/48)):line(c,[(x,y-j*48),(x+w,y-j*48)],P.STONE_DARK,2,.45)

def _plate(c,r,layer,t):
    family=r["family"];s=r["seed"];id=r["id"];gy=1268
    ancient=id in ("carboniferous_grove","cretaceous_floodplain","ancient_tidal_flat")
    night=id in ("storm_rooftop","empty_megacity","orbital_nebula")
    if layer=="background":
        if family in ("space","moon"):
            K.wash(c,0,1920,[P.NIGHT_TOP,P.NIGHT_MID,P.NIGHT_LOW])
            for i in range(140):
                x=K.h01(i,s)*1080;y=K.h01(i,s+11)*1350
                dot(c,x,y,1+2*K.h01(i,s+4),P.STAR,.28+.6*K.h01(i,s+6))
            for j in range(4):glow(c,160+j*235,420+j*100,270,P.NIGHT_GLOW,.22)
            ell(c,820,505,235,235,P.RIDGE_MID)
            ell(c,775,460,186,186,P.STONE_LIT,.52)
            if family=="moon":
                _hill(c,1110,220,s,P.STONE_DARK);_hill(c,1350,160,s+3,P.STONE)
        elif family=="micro":
            K.wash(c,0,1920,[P.NIGHT_MID,P.MURKY,P.RIVER_DEEP])
            for i in range(22):
                x=K.h01(i,s)*1080;y=K.h01(i,s+3)*1650
                glow(c,x,y,70+K.h01(i,s+7)*85,P.GLASS,.18)
        elif family=="sea" and not r["surface"]:
            K.wash(c,0,1920,[P.RIVER_DEEP,P.NIGHT_MID,P.NIGHT_TOP])
            for j in range(6):
                K.shape(c,[(j*210-100,0),(j*210-45,0),(j*210+265,1100),(j*210+140,1100)],P.GLASS,None,a=.09)
            _hill(c,1500,210,s,P.RIDGE_NEAR);_hill(c,1730,145,s+2,P.CANVAS_DARK)
        elif family=="interior":
            K.wash(c,0,gy,[P.CANVAS_DARK,P.GLASS_EDGE,P.PAPER])
            K.wash(c,gy,1920,[P.STONE_LIT,P.STONE,P.STONE_DARK])
            for side in (-1,1):
                for j in range(5):
                    x=540+side*(75+j*108);y=1268+j*102
                    line(c,[(540+side*24,850),(x,y),(x+side*140,1920)],P.STONE_DARK,2,.4)
            for j in range(8):
                yy=gy+(j/7)**1.7*650;line(c,[(0,yy),(1080,yy)],P.STONE_DARK,2,.4)
        else:
            K.sky(c,1010,t,sun=(.23+.1*(s%5),.18),mode="night" if night else "day")
            _hill(c,1050,270,s,P.RIDGE_FAR);_hill(c,1150,200,s+4,P.RIDGE_MID)
            K.wash(c,1140,1920,[P.SOIL_TOP,P.SOIL,P.SOIL_FACE] if family not in ("ice","volcano") else [P.GLASS,P.RIDGE_MID,P.STONE_DARK] if family=="ice" else [P.STONE_DARK,P.SOIL_DARK,P.INK])
    elif layer=="midground":
        if family in ("forest","river"):
            for depth in range(2):
                for j in range(5):
                    x=(j*232+depth*111+s*23)%1200-65;y=1100+depth*87
                    _tree(c,x,y,.64+depth*.30,s+j+depth,ancient)
            if family=="river":
                c.save();c.rectangle(0,990,1080,245);c.clip();_water(c,990,t,s);c.restore()
                _hill(c,1240,32,s,P.SOIL)
        elif family=="sea":
            if r["surface"]:
                c.save();c.rectangle(0,880,1080,355);c.clip();_water(c,880,t,s,True);c.restore()
                _hill(c,1248,35,s,P.SOIL_TOP)
            else:
                for j in range(7):
                    x=K.h01(j,s)*1080
                    for k in range(3):
                        _curve(c,[(x,1680),(x-100+k*30,1450,x+100,1200,x+35*math.sin(t+j),950-k*100)],P.LEAF_DARK,12+k*3,.78)
        elif family in ("city","ruins"):
            for j in range(7):
                x=j*170-75;y=1150;h=230+K.h01(j,s)*530
                _architecture(c,x,y,115,h,s+j,family=="ruins")
            if id=="portal_ruins":
                ell(c,780,835,145,215,P.INK);ell(c,780,835,122,189,P.NIGHT_GLOW);ell(c,780,835,94,160,P.CYAN,.55)
            if id=="ancient_market":
                for x in (120,680):K.tarp_camp(c,x,1195,t)
            if id=="impossible_stairscape":
                for j in range(9):
                    K.shape(c,[(110+j*70,1100-j*55),(570+j*35,1100-j*55),(570+j*35,1137-j*55),(110+j*70,1137-j*55)],P.STONE_LIT,P.INK,3)
        elif family=="interior":
            for j in range(3):
                x=90+j*332
                K.shape(c,[(x,410),(x+270,430),(x+270,1020),(x,1050)],P.CANVAS_DARK,P.INK,3)
                K.wash(c,445,850,[P.GLASS,P.RIVER,P.CANVAS_DARK],x+15,x+255)
                line(c,[(x+140,450),(x+140,850)],P.PAPER,5,.65)
                line(c,[(x+15,650),(x+255,650)],P.PAPER,4,.55)
                _curve(c,[(x+36,560),(x+58,510,x+95,490,x+155,465)],P.WHITE,4,.6)
            if id!="infinite_corridor" and id!="hospital_corridor":
                K.table(c,450,1040,1050,1245)
                for j in range(3):
                    x=650+j*100
                    ell(c,x,1007,26,42,P.GLASS,.75,P.INK,2)
                    ell(c,x,1022,23,22,P.AMBER if j%2 else P.RIVER,.75)
                    line(c,[(x-15,988),(x-10,1006)],P.WHITE,3,.8)
        elif family=="micro":
            for j in range(13):
                x=70+K.h01(j,s+5)*940;y=300+K.h01(j,s+12)*1200;rr=34+K.h01(j,s)*100
                ell(c,x,y,rr,rr*.65,P.LEAF_DARK,.45,P.GLASS_EDGE,3)
                ell(c,x-rr*.13,y-rr*.12,rr*.73,rr*.42,P.LEAF_MID,.46)
                ell(c,x+rr*.12,y,rr*.26,rr*.22,P.CANVAS_DARK,.8)
                _curve(c,[(x-rr*.7,y),(x-rr*.6,y-rr*.45,x-rr*.12,y-rr*.55,x+rr*.38,y-rr*.35)],P.GLASS,3,.75)
        elif family=="volcano":
            K.shape(c,[(100,1230),(440,640),(570,570),(690,620),(1020,1230)],P.SOIL_DARK,P.INK,3)
            for j in range(4):
                _curve(c,[(580+j*14,620),(490+j*25,810,810-j*36,960,620+j*80,1220)],P.AMBER,15,.8)
        elif family in ("moon","ice"):
            for j in range(9):
                x=(j*167+s*7)%1100;y=1190+j%3*53
                _rock(c,x,y,48+K.h01(j,s)*90,P.GLASS_EDGE if family=="ice" else P.STONE)
            if id=="mars_habitat":
                ell(c,790,1050,195,112,P.CANVAS_DARK,1,P.INK,4);ell(c,760,1022,141,73,P.GLASS_EDGE,.86);rect(c,680,1100,210,65,P.STONE_DARK)
    elif layer=="foreground":
        if family not in ("space","micro","interior") and not (family=="sea" and not r["surface"]):
            for j in range(16):
                x=(j*151+s*29)%1080;y=1360+(j*73)%510
                _rock(c,x,y,16+K.h01(j,s)*32,P.STONE if family!="ice" else P.GLASS_EDGE)
            if family in ("forest","river","sea"):
                for x,side in ((-35,1),(1100,-1)):
                    K.fronds(c,x,1590,1.15,side)
        elif family=="sea":
            for j in range(7):_rock(c,j*180,1840,65+15*(j%3),P.CANVAS_DARK)
        elif family=="micro":
            for j in range(3):
                x=30+j*510
                ell(c,x,1770,230,160,P.LEAF_DARK,.44,P.GLASS_EDGE,4)
    elif layer=="fx":
        for j in range(24):
            x=(K.h01(j,s)*1080+t*(4+j%3))%1080;y=K.h01(j,s+9)*1600+130
            dot(c,x,y,1.2+j%3*.55,P.IVORY,.18+.20*K.h01(j,s+2))
        if family in ("forest","river","ice","city","ruins"):
            for j in range(3):
                _curve(c,[(0,1030+j*63),(300,1010+j*63,760,1060+j*63,1080,1030+j*63)],P.HAZE,18,.10)
        if family=="volcano":glow(c,590,645,195,P.AMBER,.23)


# Individual transparent props. Positions expressed in local coordinates; use
# these same callables within scene recipes and export independently for reuse.
def _prop(c,kind,x,y,s=1,t=2):
    c.save();c.translate(x,y);c.scale(s,s)
    try:
        if kind=="wave":
            # Filled curved wave profile and distinct foam crest with no rectangular backing.
            c.new_path();c.move_to(-170,36);c.curve_to(-80,30,-42,-136,68,-110)
            c.curve_to(125,-97,134,-38,70,-23);c.curve_to(83,-62,42,-66,21,-24)
            c.curve_to(0,8,75,14,170,25);c.line_to(170,61);c.line_to(-170,61);c.close_path()
            g=ca.LinearGradient(0,-115,0,65)
            for pos,col in ((0,P.RIVER_LIT),(.52,P.RIVER),(1,P.RIVER_DEEP)):
                g.add_color_stop_rgb(pos,*K._rgb(col))
            c.set_source(g);c.fill_preserve();src(c,P.RIVER_DEEP);c.set_line_width(3);c.stroke()
            _curve(c,[(-155,31),(-78,15,-40,-143,68,-106),(112,-96,135,-54,82,-28)],P.FOAM,5,.94)
            for i in range(22):
                xx=-12+i*7;yy=-92+24*math.sin(i*.35);ell(c,xx,yy,2+i%3,2,P.WHITE,.88)
        elif kind in ("rock","ice","lava"):
            col=P.STONE if kind=="rock" else P.GLASS_EDGE if kind=="ice" else P.SOIL_DARK
            for xx,yy,r in ((-65,6,67),(28,1,84),(97,14,42)):
                _rock(c,xx,yy,r,col)
            if kind=="lava":
                _curve(c,[(-85,3),(-35,-15,-5,0,21,-22),(37,-28,68,-4,103,-8)],P.AMBER,6,.9)
        elif kind=="fern":
            _curve(c,[(0,45),(-20,-27,-46,-106,-145,-150)],P.WOOD_DARK,4)
            for j in range(10):
                q=j/10;xx=-145*q;yy=45-195*q
                for sign in (-1,1):
                    length=(1-q)*47+10
                    c.new_path();c.move_to(xx,yy)
                    c.curve_to(xx+sign*length*.5,yy-20,xx+sign*length,yy-26,xx+sign*length,yy-39)
                    c.curve_to(xx+sign*length*.65,yy-18,xx+sign*length*.25,yy+4,xx,yy)
                    src(c,P.LEAF_DARK);c.fill_preserve();src(c,P.LEAF_LIT,.9);c.set_line_width(1.7);c.stroke()
        elif kind=="mist":
            for j in range(4):
                _curve(c,[(-170,-35+j*17),(-70,-56+j*17,80,-15+j*17,170,-35+j*17)],P.HAZE,16+j*3,.12)
        elif kind=="cloud":
            for j in range(6):
                xx=(j-2.5)*48;yy=-25*math.sin(j*.66)
                ell(c,xx,yy+14,70,34,P.CLOUD_SHADE,.76)
                ell(c,xx,yy,66,35,P.CLOUD,.88)
                ell(c,xx-12,yy-13,30,11,P.IVORY,.52)
        elif kind=="vials":
            for j in range(3):
                xx=-85+j*85;hh=92+20*(j%2)
                ell(c,xx,8,38,10,P.INK,.15)
                K.shape(c,[(xx-25,0),(xx-28,-hh+12),(xx-17,-hh),(xx+17,-hh),(xx+28,-hh+12),(xx+25,0)],P.GLASS,None,a=.82)
                ell(c,xx,-hh,17,5,P.GLASS_EDGE,.92,P.INK,2)
                K.shape(c,[(xx-23,-hh*.37),(xx+23,-hh*.37),(xx+24,-6),(xx-24,-6)],P.RIVER if j%2 else P.AMBER,None,a=.75)
                _curve(c,[(xx-17,-hh+14),(xx-20,-hh*.7,xx-19,-hh*.4,xx-16,-15)],P.WHITE,3,.88)
        elif kind=="robot":
            K.contact_shadow(c,0,8,95,.28)
            K.shape(c,[(-62,0),(-62,-25),(55,-25),(75,0)],P.CANVAS_DARK,P.INK,3)
            joints=[(-2,-26),(-25,-126),(66,-201),(122,-156)]
            for a,b in zip(joints,joints[1:]):
                line(c,[a,b],P.INK,25);line(c,[a,b],P.CANVAS,19)
                line(c,[(a[0]-3,a[1]-6),(b[0]-3,b[1]-6)],P.GLASS_EDGE,4,.8)
            for xx,yy in joints:ell(c,xx,yy,19,19,P.STONE_DARK,1,P.INK,3);ell(c,xx-3,yy-3,9,9,P.STONE_LIT)
            line(c,[(122,-156),(142,-146),(154,-160)],P.INK,5);line(c,[(122,-156),(140,-172),(154,-163)],P.INK,5)
        elif kind=="pot":
            c.new_path();c.move_to(-23,-115);c.curve_to(-20,-78,-58,-65,-48,-15);c.curve_to(-35,10,35,10,48,-15);c.curve_to(58,-65,20,-78,23,-115);c.close_path()
            g=ca.LinearGradient(-50,0,50,0)
            for pos,col in ((0,P.SOIL_DARK),(.32,P.SOIL_TOP),(1,P.SOIL_FACE)):g.add_color_stop_rgb(pos,*K._rgb(col))
            c.set_source(g);c.fill_preserve();src(c,P.INK);c.set_line_width(3);c.stroke()
            ell(c,0,-115,26,8,P.SOIL_DARK,1,P.INK,2)
            for side in (-1,1):_curve(c,[(side*18,-98),(side*79,-100,side*75,-47,side*46,-42)],P.SOIL_DARK,6)
            for j in range(3):_curve(c,[(-46,-48+j*11),(-20,-42+j*11,20,-42+j*11,46,-48+j*11)],P.SOIL_DARK,2,.7)
        elif kind=="ship":
            K.shape(c,[(-150,0),(-108,45),(92,45),(155,0)],P.WOOD_DARK,P.INK,3)
            K.shape(c,[(-150,0),(155,0),(117,15),(-121,15)],P.WOOD_LIT,None)
            line(c,[(0,0),(0,-188)],P.WOOD_EDGE,6)
            c.new_path();c.move_to(5,-180);c.curve_to(110,-145,143,-71,6,-28);c.close_path();src(c,P.PAPER);c.fill_preserve();src(c,P.INK);c.set_line_width(3);c.stroke()
            _curve(c,[(12,-171),(55,-131,70,-82,15,-37)],P.STONE,2,.7)
            line(c,[(-112,2),(0,-187),(120,4)],P.WOOD_EDGE,2,.78)
        elif kind=="beam":
            K.shape(c,[(-10,-180),(12,-180),(126,140),(-90,140)],P.IVORY,None,a=.13)
            for i in range(18):dot(c,(K.h01(i)*120-60),-145+K.h01(i,4)*270,2,P.WHITE,.45)
    finally:c.restore()

PROP_RECIPES={p["id"]:p for p in json.loads((ROOT/"library/cinematic_props.json").read_text())}
def _make_prop(id):
    def draw(c,t=2,x=540,y=990,s=1.5):_prop(c,PROP_RECIPES[id]["kind"],x,y,s,t)
    return draw
for _prop_id in PROP_RECIPES:globals()[_prop_id]=_make_prop(_prop_id)

def _details(c,r,t):
    id=r["id"];family=r["family"];s=r["seed"]
    # Deliberate scene-specific silhouettes, not interchangeable title cards.
    if id=="storm_rooftop":
        K.shape(c,[(0,1160),(1080,1160),(1080,1268),(0,1268)],P.CANVAS_DARK,P.INK,4)
        K.shape(c,[(0,1150),(1080,1150),(1080,1170),(0,1170)],P.STONE_LIT,None)
        for x in (710,930):
            K.shape(c,[(x,1148),(x,1030),(x+92,1008),(x+92,1148)],P.STONE_DARK,P.INK,3)
        _curve(c,[(785,420),(812,458,778,486,810,511)],P.WHITE,4,.6)
    if id=="coastal_storm":
        for j in range(4):_prop(c,"wave",170+j*280,1090+(j%2)*30,.95,t)
        for j in range(4):_prop(c,"rock",j*330-35,1197,1.15,t)
    if id in ("carboniferous_grove","cretaceous_floodplain","rainforest_canopy","ancient_tidal_flat","island_shore"):
        for x,side in ((45,1),(1010,-1),(790,-1)):
            c.save();c.translate(x,1185);c.scale(side,1);_prop(c,"fern",0,0,1.5,t);c.restore()
        for j in range(6):
            xx=(j*181+s*13)%1080
            _curve(c,[(xx,1240),(xx-20,1223,xx+12,1195,xx+42,1190)],P.WOOD_DARK,5,.7)
    if id=="volcanic_valley":
        for j in range(5):_prop(c,"lava",(j*219+100)%1080,1250,.85,t)
        for j in range(6):ell(c,600+j*20,480-j*32,80+j*18,40+j*7,P.shade(P.STONE_DARK,-.15),.35)
    if id=="polar_ice_ridge":
        for j in range(4):_prop(c,"ice",190+j*270,1240,.9,t)
        for j in range(3):_curve(c,[(j*350,1330),(j*350+55,1302,j*350+140,1350,j*350+222,1320)],P.WHITE,4,.6)
    if id=="old_harbor":
        for j in range(3):_prop(c,"ship",250+j*340,1050+j%2*40,.65,t)
        K.deck(c,1240,t)
    if id=="ancient_market":
        for j in range(3):
            xx=680+j*125
            _prop(c,"pot",xx,1210,.9,t)
        K.shape(c,[(470,1090),(970,1090),(970,1118),(470,1118)],P.WOOD_LIT,P.INK,3)
        for j in range(4):_prop(c,"pot",540+j*110,1085,.53,t)
    if id=="hospital_corridor":
        for xx in (80,760):
            K.shape(c,[(xx,1100),(xx,545),(xx+220,545),(xx+220,1100)],P.PAPER,P.CANVAS_DARK,4)
            rect(c,xx+40,610,140,88,P.GLASS,.9)
            rect(c,xx+168,845,28,6,P.CANVAS_DARK)
        # Medical wayfinding, no text or real institution brand.
        rect(c,495,485,90,90,P.PAPER);rect(c,530,500,20,60,P.CORAL_DARK);rect(c,510,520,60,20,P.CORAL_DARK)
        K.table(c,665,995,1150,1250)
    if id in ("robot_workshop","gravity_lab","optics_lab"):
        _prop(c,"robot" if id=="robot_workshop" else "vials",820,1045,1.25,t)
        if id=="gravity_lab":
            line(c,[(575,720),(930,720)],P.CANVAS_DARK,5)
            for j in range(3):line(c,[(650+j*110,720),(650+j*110,860+j*44)],P.INK,3);ell(c,650+j*110,873+j*44,21,21,P.GOLD,1,P.INK,3)
        elif id=="optics_lab":
            ell(c,675,935,26,69,P.GLASS,.75,P.GLASS_EDGE,3)
            for j in range(3):line(c,[(505,940+j*9),(820,940-j*28)],P.SUN_GLOW,2,.9)
    if id=="kitchen_daylight":
        for j in range(3):
            xx=580+j*135
            K.shape(c,[(xx,1060),(xx,1158),(xx+119,1158),(xx+119,1060)],P.WOOD_LIT,P.INK,2)
            rect(c,xx+52,1090,20,5,P.WOOD_DARK)
        ell(c,800,1035,72,19,P.STONE_DARK,1,P.INK,3);ell(c,800,1032,59,10,P.STONE_LIT)
    if id=="urban_transit":
        K.shape(c,[(470,1135),(615,1135),(900,1920),(190,1920)],P.CANVAS_DARK,None)
        for j in range(7):rect(c,520-j*4,1200+j*89,38+j*5,20+j*5,P.PAPER,.86)
        for x in (780,1000):line(c,[(x,1230),(x,920)],P.INK,6);rect(c,x-20,900,40,100,P.CANVAS_DARK);dot(c,x,920,11,P.CORAL);dot(c,x,950,11,P.GOLD);dot(c,x,978,11,P.LEAF_LIT)
    if id=="empty_megacity":
        K.shape(c,[(430,1138),(650,1138),(955,1920),(125,1920)],P.CANVAS_DARK,None)
        for j in range(6):_curve(c,[(540,1200+j*105),(540,1220+j*105,540,1230+j*105,540,1250+j*105)],P.GOLD,4,.7)
    if id=="infinite_corridor":
        for j in range(6):
            q=.72**j;w=430*q;h=700*q;yy=1130-250*(1-q)
            line(c,[(540-w,yy),(540-w,yy-h),(540+w,yy-h),(540+w,yy)],P.CANVAS_DARK,4)
    if id=="abyss_trench":
        for x in (45,1025):
            K.shape(c,[(x-160,1900),(x-50,680),(x+70,1020),(x+150,1900)],P.NIGHT_MID,P.INK,4)
    if id=="vascular_cutaway":
        for j in range(12):
            x=100+K.h01(j,s)*880;y=350+K.h01(j,s+1)*1050
            ell(c,x,y,58,33,P.CORAL_DARK,.72);ell(c,x,y,34,15,P.MUSCLE,.6)
    if id=="magnetic_field_chamber":
        for j in range(7):
            ell(c,540,950,110+j*50,70+j*80,P.NIGHT_GLOW,.08,P.GLASS_EDGE,2)
        K.shape(c,[(400,900),(680,900),(680,1020),(400,1020)],P.CANVAS_DARK,P.INK,3)
    if id=="kelp_forest":
        for j in range(7):_prop(c,"fern",90+j*165,1500+j%2*90,1.6,t)
    if id=="lunar_crater":
        for j in range(5):
            x=150+j*225;y=1250+j%2*190
            ell(c,x,y,110,36,P.STONE_DARK,.82);ell(c,x-10,y-5,94,25,P.INK,.5);_curve(c,[(x-100,y-7),(x-70,y-40,x+45,y-42,x+103,y-8)],P.STONE_LIT,3,.8)

def _terrain_detail(c,r,t):
    family=r["family"];s=r["seed"];id=r["id"]
    if family in ("interior","space","micro") or (family=="sea" and not r["surface"]):return
    # Curved contour and grain groups, avoid repeating a mechanical pebble grid.
    for j in range(11):
        y=1340+j*49
        _curve(c,[(0,y),(275,y-25*math.sin(j),760,y+24*math.cos(j),1080,y-8)],P.shade(P.SOIL_DARK if family!="ice" else P.RIDGE_NEAR,.15),1.7,.16)
    for j in range(65):
        x=K.h01(j,s+10)*1080;y=1320+K.h01(j,s+20)*560
        line(c,[(x,y),(x+3+7*K.h01(j,s),y-1)],P.PAPER,1.4,.21)

def render(c,id,t=2.,layers=LAYERS):
    r=RECIPES[id]
    c.save()
    try:
        # All design coordinates are authored in portrait. Other formats require reframing.
        for layer in layers:
            _plate(c,r,layer,t)
            if layer=="midground":_details(c,r,t)
            if layer=="foreground":_terrain_detail(c,r,t)
    finally:c.restore()

def _make(id):
    def draw(c,t):render(c,id,t)
    return draw

for _id in RECIPES:globals()[_id]=_make(_id)

def export_bank(out):
    from PIL import Image,ImageDraw
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    gallery=Image.new("RGB",(6*180,math.ceil(len(RECIPES)/6)*354),"#"+P.INK)
    d=ImageDraw.Draw(gallery)
    for i,id in enumerate(RECIPES):
        folder=out/id;folder.mkdir(exist_ok=True)
        final=ca.ImageSurface(ca.FORMAT_RGB24,1080,1920);render(ca.Context(final),id,2)
        final.write_to_png(str(folder/"composite.png"))
        for layer in LAYERS:
            surface=ca.ImageSurface(ca.FORMAT_ARGB32,1080,1920)
            render(ca.Context(surface),id,2,(layer,))
            surface.write_to_png(str(folder/(layer+".png")))
        with Image.open(folder/"composite.png") as im:pic=im.resize((180,320),Image.Resampling.LANCZOS)
        x=i%6*180;y=i//6*354;gallery.paste(pic,(x,y));d.text((x+3,y+324),id[:25],fill="white")
    gallery.save(out/"atlas.jpg",quality=88)
    propdir=out/"transparent-props";propdir.mkdir(exist_ok=True)
    for id,p in PROP_RECIPES.items():
        s=ca.ImageSurface(ca.FORMAT_ARGB32,600,600)
        _prop(ca.Context(s),p["kind"],300,345,1.6,2.)
        s.write_to_png(str(propdir/(id+".png")))

if __name__=="__main__":
    import sys
    export_bank(sys.argv[1])
