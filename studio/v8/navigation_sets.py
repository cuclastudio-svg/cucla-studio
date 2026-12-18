"""Marine navigation story, layered 2D assets and grounded deck/pier.
All map graphics are illustrative, not chart data. The actor never stands on water.
"""
import math
import cinematic_bank as CB
import kit25 as K
import palette as P
from ink import rect,line,dot,label,src,smooth

GY=1430
SHOTS={"depart":"nav_ship_deck","wrong":"nav_wrong_port","deck":"nav_ship_deck","clock":"nav_chart_table","gap":"nav_chart_table","globe":"nav_chart_table","rotation":"nav_chart_table","degree":"nav_chart_table","distance":"nav_chart_table","stars":"nav_night_deck","reference":"nav_chart_table","hero":"nav_chart_table","return":"nav_wrong_port","repair":"nav_wrong_port"}
SURFACES={"nav_ship_deck":"vehicle","nav_wrong_port":"ground","nav_chart_table":"vehicle","nav_night_deck":"vehicle"}

def _clock(c,x,y,s,t,minute=0):
    # Independent brass-rimmed chronometer face in a wooden gimbal box.
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-160,-115),(140,-115),(165,-88),(165,133),(-160,133)],P.WOOD_DARK,P.INK,4)
    K.shape(c,[(-160,-115),(140,-115),(140,110),(-160,110)],P.WOOD,P.INK,4)
    K.oval(c,0,0,109,109,P.INK)
    K.oval(c,0,-2,104,104,P.AMBER_DARK)
    K.oval(c,-2,-5,94,94,P.IVORY)
    for i in range(60):
        a=i*math.tau/60
        r=75 if i%5==0 else 84
        line(c,[(r*math.sin(a),-r*math.cos(a)),(88*math.sin(a),-88*math.cos(a))],P.INK,3 if i%5==0 else 1)
    for i,txt in ((0,"12"),(3,"3"),(6,"6"),(9,"9")):
        a=i*math.tau/12
        label(c,txt,59*math.sin(a),-59*math.cos(a)+7,23,P.INK,"inter",40,"m")
    a=minute*math.tau/60
    line(c,[(0,0),(66*math.sin(a),-66*math.cos(a))],P.INK,4)
    h=minute*math.tau/720
    line(c,[(0,0),(46*math.sin(h),-46*math.cos(h))],P.INK,5)
    sec=(t*.5)%60*math.tau/60
    line(c,[(0,0),(78*math.sin(sec),-78*math.cos(sec))],P.RED,2)
    dot(c,0,0,6,P.AMBER_DARK)
    c.restore()

def marine_chronometer(c,x,y,s,t):
    _clock(c,x,y,s,t)

def _rail(c,y):
    for x in range(30,1080,128):
        K.shape(c,[(x-8,y-172),(x+9,y-172),(x+10,y),(x-9,y)],P.WOOD_DARK,P.INK,3)
    rect(c,0,y-180,1080,22,P.WOOD_LIT)
    line(c,[(0,y-180),(1080,y-180)],P.WOOD_EDGE,4)

def _deck(c,t,night=False):
    # Moving horizon/sea only; deck, rail and actor share one fixed platform.
    c.save();c.translate(0,8*math.sin(t*1.5))
    K.sky(c,1010,t,mode="night" if night else "day")
    if night:
        for i in range(65):
            x=(i*173+31)%1080;y=280+(i*83)%640
            dot(c,x,y,2+i%3,P.STAR,.65+.25*math.sin(t+i))
    else:
        K.ridges(c,1010,t,2)
    K.river_plane(c,1010,t,"clear")
    c.restore()
    K.deck(c,1270,t)
    _rail(c,1270)
    # Mast, rolled sail, rope, fittings behind actor on the right.
    K.shape(c,[(903,410),(928,410),(938,1270),(898,1270)],P.WOOD,P.INK,4)
    line(c,[(914,420),(560,940)],P.ROPE,3)
    line(c,[(924,450),(1055,1040)],P.ROPE,3)
    K.shape(c,[(925,455),(1052,500),(1052,855),(925,825)],P.IVORY,P.INK,4)
    K.shape(c,[(925,825),(1052,855),(1043,883),(925,851)],P.CLOUD_SHADE,P.INK,3)
    K.crate(c,865,1200,150,92)
    K.contact_shadow(c,240,GY,102,.28)

def _port(c,t):
    CB.render(c,"old_harbor",t)
    K.deck(c,1270,t)
    K.contact_shadow(c,240,GY,102,.28)
    K.crate(c,885,1210,126,84)

def _panel(c,t):
    _deck(c,t)
    K.board(c,415,520,595,670,1320)

def nav_deck_back(c,t):_deck(c,t)
def nav_port_back(c,t):_port(c,t)
def nav_chart_back(c,t):_panel(c,t);_clock(c,712,825,1.18,t)
def nav_night_back(c,t):_deck(c,t,True)

def _ready(b,u,t):
    if not b.get("protected_reveal"):return True
    f=b.get("reveal_frame")
    return t*30>=f if f is not None else u>=.75

def _map(c,t,mode,show):
    x0,y0=464,594
    K.shape(c,[(x0,y0),(960,y0),(960,1123),(x0,1123)],P.PAPER,P.INK,3)
    for x in range(500,960,66):line(c,[(x,y0+20),(x,1103)],P.STONE_DARK,2,.42)
    for y in range(635,1123,68):line(c,[(x0+20,y),(940,y)],P.STONE_DARK,2,.42)
    if mode in ("gap","distance","degree"):
        # Two locations on same illustrative latitude; no numeric result until cue.
        K.shape(c,[(475,655),(520,630),(558,670),(545,765),(475,784)],P.LEAF_MID,P.INK,3)
        K.shape(c,[(876,860),(935,833),(950,880),(941,950),(884,960)],P.LEAF_MID,P.INK,3)
        line(c,[(528,875),(891,875)],P.BLUE_LABEL,3)
        dot(c,528,875,11,P.CYAN);dot(c,891,875,11,P.RED)
        line(c,[(528,925),(891,925)],P.INK,3)
        for x in (528,891):line(c,[(x,911),(x,939)],P.INK,3)
        if mode=="gap":
            label(c,"BẾN DỰ KIẾN",712,730,30,P.INK,"black",420,"m")
            label(c,"BẾN THỰC TẾ",712,1005,30,P.INK,"black",420,"m")
        elif show:
            label(c,"1°" if mode=="degree" else "≈ 111 KM",712,1010,51,P.RED,"black",420,"m")
        if mode=="distance":
            label(c,"GẦN XÍCH ĐẠO",712,660,31,P.INK,"black",430,"m")
    else:
        cx,cy=714,841
        K.oval(c,cx,cy,192,192,P.RIVER_DEEP)
        K.oval(c,cx,cy,183,183,P.RIVER)
        c.save();c.arc(cx,cy,180,0,math.tau);c.clip()
        for j in range(-2,3):
            K.oval(c,cx,cy,abs(j)*43+36,180,P.RIVER_LIT,.12)
            line(c,[(cx-180,cy+j*64),(cx+180,cy+j*64)],P.GLASS,2,.65)
        for j in range(-2,3):
            c.new_path();c.move_to(cx,cy-180);c.curve_to(cx+j*93,cy-90,cx+j*93,cy+90,cx,cy+180);src(c,P.GLASS,.7);c.set_line_width(2);c.stroke()
        shift=22*math.sin(t*.5)
        K.shape(c,[(cx-148+shift,cy-65),(cx-78+shift,cy-115),(cx-20+shift,cy-50),(cx-60+shift,cy+12),(cx-92+shift,cy+75),(cx-144+shift,cy+37)],P.LEAF_MID,P.LEAF_DARK,3)
        K.shape(c,[(cx+15+shift,cy-96),(cx+130+shift,cy-61),(cx+142+shift,cy+33),(cx+70+shift,cy+18),(cx+53+shift,cy+88),(cx+7+shift,cy+39)],P.LEAF_MID,P.LEAF_DARK,3)
        c.restore()
        if mode=="rotation" and show:label(c,"15° / GIỜ",714,1082,40,P.INK,"black",420,"m")
        elif mode=="globe":
            label(c,"TÂY",530,1074,29,P.INK,"black",140,"m");label(c,"ĐÔNG",895,1074,29,P.INK,"black",140,"m")

def prepare(beats,fmt):
    if fmt!="short":raise ValueError("Navigation set is portrait only")
    for b in beats:
        scene=SHOTS.get(b["shot"])
        if b.get("scene_ids")!=[scene]:raise ValueError("HOLD navigation scene")
        if b["contact"]["actors"][0]["surface"]!=SURFACES[scene]:raise ValueError("HOLD navigation footing")
        b["bank_background"]=scene;b["wide34"]=True

def back(c,b,u,t):
    shot=b["shot"];scene=SHOTS[shot];show=_ready(b,u,t)
    if scene=="nav_wrong_port":
        _port(c,t)
        if shot=="repair" and show:
            K.sign_post(c,770,1270,830,460,164,(("TIỆM SỬA",38),("ĐỒNG HỒ",38)))
            _clock(c,780,1128,.55,t)
        elif shot=="wrong":
            K.sign_post(c,770,1270,830,440,150,(("BẾN KHÁC",36),))
    elif scene=="nav_night_deck":
        _deck(c,t,True)
        dot(c,770,630,8,P.GOLD)
        line(c,[(770,630),(770,1020)],P.IVORY,2,.6)
    elif scene=="nav_ship_deck":
        _deck(c,t)
    else:
        _panel(c,t)
        if shot in ("gap","globe","rotation","degree","distance"):_map(c,t,shot,show)
        elif shot=="reference":
            _clock(c,571,817,.69,t,0)
            _clock(c,846,817,.69,t,56 if show else 0)
            label(c,"GIỜ TẠI TÀU",571,1030,24,P.INK,"black",226,"m")
            if show:label(c,"GIỜ CẢNG GỐC",846,1030,23,P.INK,"black",248,"m")
        else:
            _clock(c,715,831,1.31 if shot=="hero" else 1.18,t,4 if shot=="clock" and show else 0)
            if shot=="clock" and show:label(c,"LỆCH 4 PHÚT",715,1080,36,P.RED,"black",470,"m")
    return scene

def scene(c,b,u,t):
    return 238,GY,465,(715,840)

def shoes(b,u):return None

def cover_background(c,t):
    _deck(c,t)
    _clock(c,766,1105,1.48,t,4)
