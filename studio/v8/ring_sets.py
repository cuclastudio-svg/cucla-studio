"""Original layered 2D environments for the ring hypothesis. Deterministic geometry."""
import math
from functools import lru_cache
import cairocffi as ca
from ink import rect,dot,poly,line,src,smooth
from incursion_sets import gradient,globe,txt,title
W,H=1080,1920
N='0B1220';Y='FFC700';C='4CC9FF';IV='FFF5E5'
def band(c,y0,y1,col0,col1):
    g=ca.LinearGradient(0,y0,0,y1)
    for p,cl in [(0,col0),(1,col1)]:
        g.add_color_stop_rgb(p,*[int(cl[i:i+2],16)/255 for i in (0,2,4)])
    c.rectangle(0,y0,W,y1-y0);c.set_source(g);c.fill()
def cloud(c,x,y,s,alpha=.65):
    c.save();c.translate(x,y);c.scale(s,s)
    for dx,dy,r in [(-90,10,41),(-49,-8,54),(5,-29,69),(65,-2,51),(106,17,37)]:
        c.save();c.translate(dx,dy);c.scale(1,.44);dot(c,0,0,r,'F4F7E9',alpha);c.restore()
    c.restore()
def sky(c,t,night=False):
    gradient(c,'152C50' if night else '438CBF','6E7F9B' if night else 'F6E1AF')
    if night:
        for i in range(52):
            dot(c,25+(i*197)%1030,420+(i*137)%630,1.2+i%3*.4,'E5F1EC',.42+.13*math.sin(t+i))
    else:
        for j in range(6):
            cloud(c,(110+j*235+t*3)%1430-140,560+(j*89)%310,.65+j%3*.24,.48)
def sky_projection(radius,lat,theta):
    # observer at unit Earth radius, camera centred on equatorward azimuth.
    phi=math.radians(lat);east=radius*math.sin(theta)
    south=radius*math.cos(theta)*math.sin(phi)
    up=radius*math.cos(theta)*math.cos(phi)-1
    elev=math.atan2(up,math.hypot(east,south))
    az=math.atan2(east,south)
    return 540+az*505,1065-elev*610,elev
@lru_cache(maxsize=128)
def arcpts(radius,lat):
    return tuple((x,y) for x,y,e in (sky_projection(radius,lat,j*.012) for j in range(-150,151)) if e>=0)
def sky_ring(c,lat,t,night=False):
    c.save();c.rectangle(0,430,W,650);c.clip()
    if lat==0:
        # Edge-on equatorial plane projects as a thin east–zenith line.
        for j in range(5):
            line(c,[(780+j*.9,1045),(660+j*.9,785),(540+j*.9,430)],'EBE5C9' if night else 'FDF2D4',1.8,.68)
    else:
        for j in range(13):
            r1=1.40+j*.066;r2=r1+.052
            a=arcpts(r1,lat);b=arcpts(r2,lat)
            if len(a)>2 and len(b)>2:
                color=('D0D9DD','E7D4AC','C4B8A2','F8E9CE')[j%4]
                poly(c,list(a)+list(reversed(b)),color,.62 if night else .70)
                line(c,a,'FCF1D1',1.6,.65)
        # At night the darkened segment represents Earth's shadow, schematic.
        if night:
            for j in range(7):
                pts=arcpts(1.46+j*.119,lat)
                mid=[p for p in pts if 470<p[0]<605]
                if len(mid)>1:line(c,mid,'34476B',12,.55)
    c.restore()
def skyline(c,t,night=False,near=False):
    for layer in range(2):
        baseline=1050+layer*70
        for j in range(9 if layer==0 else 7):
            w=105+((j*29+layer*17)%55);x=j*(132+layer*32)-27
            h=85+(j*89+layer*37)%230
            top=baseline-h
            col=('718F9D' if not night else '354966') if layer==0 else ('567883' if not night else '263B56')
            rect(c,x,top,w,h,col)
            poly(c,[(x+w,top),(x+w+19,top+12),(x+w+19,baseline),(x+w,baseline)],'3C5969' if not night else '202D47')
            rect(c,x-3,top-5,w+5,8,'B0C6C4' if not night else '70869D')
            for yy in range(int(top+18),baseline-12,30):
                for xx in range(int(x+15),int(x+w-8),25):
                    rect(c,xx,yy,11,16,('D7BB77' if (xx+yy)%4 else '617795') if night else 'A9CFD1',.72)
    if near:
        for x in (65,1005):
            rect(c,x-7,1045,14,225,'766D58')
            for i in range(7):
                dot(c,x+28*math.sin(i*2),1030-17*i,37-i*2,'4F8076' if not night else '315367')
def pavement(c):
    band(c,1190,1920,'A6ADA0','7C9699')
    rect(c,0,1180,1080,17,'DDD5BD')
    for j in range(-5,7):line(c,[(540+j*65,1197),(540+j*205,1920)],'D4D6C9',2,.55)
    for y in (1250,1325,1430,1560,1760):line(c,[(0,y),(1080,y)],'D3D6C8',2,.45)
    for j in range(90):
        dot(c,(j*181)%1080,1210+(j*127)%700,.8,'556C75',.15)
def city(c,t,night=False):
    sky(c,t,night);sky_ring(c,29,t,night);skyline(c,t,night,True)
    pavement(c)
    # Street furniture, curb, rail and perspective details on the same ground.
    for x in (115,920):
        rect(c,x,1030,10,161,'3C5764');line(c,[(x+5,1030),(x+5,1010),(x+50,1010)],'3C5764',8)
        rect(c,x+37,1008,28,9,'F5D88C' if night else 'D7E1D9')
    rect(c,755,1135,212,13,'9E7959')
    for x in (770,947):rect(c,x,1148,11,44,'526D71')
def night(c,t):city(c,t,True)
def window_motion(u):return smooth(u/.40)
def room(c,t,u=1):
    gradient(c,'BBD5DD','F5E4C8')
    # Deep window recess; sky, buildings, glass, sill and a physically sliding sash.
    c.save();c.rectangle(397,472,586,620);c.clip()
    sky(c,t);sky_ring(c,29,t);skyline(c,t,False)
    rect(c,397,1072,586,20,'A5BCC1')
    c.restore()
    for x in (376,986):rect(c,x,449,20,672,'C3AA89')
    rect(c,376,448,630,24,'F0E3C9');rect(c,376,1092,630,28,'BCA181')
    # Movable left glass pane slides to the right on a fixed track.
    shift=135*window_motion(u)
    rect(c,397+shift,474,290,618,'D9EEF1',.17)
    rect(c,397+shift,474,14,618,'E6DCC4');rect(c,673+shift,474,14,618,'D6C6A9')
    rect(c,397+shift,474,290,13,'E7D8BE')
    rect(c,397+shift,1078,290,14,'D6C6A9')
    # Handle motion is shared with actor anchor below.
    rect(c,403+shift,1000,18,45,'5B7884')
    line(c,[(427+shift,530),(539+shift,480)],'F5F7ED',6,.50)
    for x in (380,984):
        for j in range(5):
            xx=x+(-1 if x==380 else 1)*j*13
            poly(c,[(xx,446),(xx+12,450),(xx+24,1085+8*math.sin(t*.9+j)),(xx-10,1086)],'E2C9A5',.68)
    pavement(c)
    poly(c,[(450,1190),(870,1190),(1080,1650),(594,1530)],'FFF1C1',.34)
    for k in range(4):line(c,[(450+k*100,1190),(600+k*115,1535)],'E9D7B4',3,.46)
    rect(c,735,1140,270,21,'956F55');rect(c,755,1161,18,83,'866B59');rect(c,970,1161,18,83,'866B59')
    rect(c,790,1087,62,52,'BC8865')
    for j in range(7):
        x=820+42*math.sin(j*2);y=1087-24-(j%4)*20
        line(c,[(821,1090),(x,y)],'547D64',4);dot(c,x,y,14,'6C9A77',.9)
    rect(c,920,1097,37,42,'B5D1D2',.85);line(c,[(920,1104),(956,1104)],IV,2)
    for j in range(4):
        rect(c,63,580+j*104,224,9,'B29A7C')
        for k in range(3):rect(c,76+k*32,538+j*104,24,42,('799EA4','C1A078','8B9A7D')[k])
def equator(c,t):
    sky(c,t);sky_ring(c,0,t)
    band(c,1030,1200,'6AADB7','83D4D1')
    for j in range(24):
        x=(j*197+t*9)%1090;y=1041+j*6
        line(c,[(x,y),(x+40+j%5*8,y)],'E4F0DA',2,.42)
    poly(c,[(0,1110),(280,1135),(640,1160),(1080,1140),(1080,1920),(0,1920)],'D7C6A1')
    for j in range(8):
        y=1175+j*55
        line(c,[(0,y),(290,y+14),(670,y+8),(1080,y-16)],'F2E5C5',2,.46)
    for j in range(130):
        x=(j*137)%1080;y=1190+(j*211)%730
        dot(c,x,y,.8+j%3*.25,'8B9C86',.25)
    for x,y in [(70,1150),(1020,1160)]:
        line(c,[(x,y),(x-10,y-180),(x+14,y-352)],'897B5D',16)
        for j in range(7):
            theta=j*math.tau/7
            xx=x+14+110*math.cos(theta);yy=y-352+50*math.sin(theta)
            line(c,[(x+14,y-352),(xx,yy)],'437D73',10)
            poly(c,[(x+14,y-352),(xx,yy),(xx-18,yy+19)],'77A786',.8)
def stars(c,t):
    gradient(c,'142A4A','53778F')
    for i in range(100):
        x=15+(i*193)%1050;y=435+(i*139)%780
        dot(c,x,y,.8+i%4*.35,'D6EAF0',.28+.14*math.sin(t*.8+i))
    for i in range(12):
        x=90+(i*221)%950;y=500+(i*107)%650
        dot(c,x,y,7,'97BBD0',.055)
def ellipse_arc(cx,cy,r,start,end,tilt=.32):
    return [(cx+r*math.cos(start+(end-start)*j/70),cy+r*tilt*math.sin(start+(end-start)*j/70)) for j in range(71)]
def rings(c,cx,cy,R,front,opacity=1):
    for j in range(17):
        r=R*(1.40+.051*j)
        pts=ellipse_arc(cx,cy,r,0 if front else math.pi,math.pi if front else math.tau)
        line(c,pts,('D9C7A2','EEE2C1','9DAFB6','D3DDD7')[j%4],max(1.4,R*.038),opacity*(.72 if j%4 else .52))
def ancient_globe(c,x,y,R,t):
    # Schematic ancient ocean/land, explicitly not a paleomap.
    c.save();c.arc(x,y,R,0,math.tau);c.clip()
    g=ca.RadialGradient(x-R*.35,y-R*.4,8,x,y,R*1.17)
    for p,col in [(0,(.35,.67,.75)),(.57,(.18,.43,.58)),(1,(.065,.19,.32))]:g.add_color_stop_rgb(p,*col)
    c.set_source(g);c.paint()
    k=12*math.sin(t*.11)
    poly(c,[(x-R*.8+k,y+R*.45),(x-R*.42+k,y-R*.22),(x+R*.04+k,y-R*.08),(x+R*.36+k,y+R*.55),(x+R*.14+k,y+R*.98),(x-R*.6+k,y+R*.9)],'B5BA82')
    poly(c,[(x+R*.10,y-R*.72),(x+R*.52,y-R*.5),(x+R*.34,y-R*.22),(x+R*.04,y-R*.37)],'91B098')
    for j in range(9):
        cloud(c,x+R*.68*math.sin(j*2+t*.04),y-R*.66+j*R*.15,R/420,.15)
    c.restore()
    c.arc(x,y,R+2,0,math.tau);src(c,'A5D8E7',.72);c.set_line_width(4);c.stroke()
def platform(c):
    # Clearly framed exhibit platform, mascot not floating in vacuum.
    band(c,1248,1920,'6B889C','344F68')
    line(c,[(0,1248),(1080,1248)],'A9C9D2',5)
    for j in range(-4,6):line(c,[(540+j*72,1253),(540+j*220,1920)],'A0B6C0',2,.28)
def orbital(c,t,ring=True,old=False,shadow=False,platform_on=True):
    stars(c,t);x,y,R=652,814,185
    if ring:rings(c,x,y,R,False)
    if old:ancient_globe(c,x,y,R,t)
    else:globe(c,x,y,R,t*.34)
    if shadow:
        c.save();c.arc(x,y,R,0,math.tau);c.clip()
        poly(c,[(x-R,y-35),(x+R,y+25),(x+R,y+80),(x-R,y+20)],'15283E',.64)
        c.restore()
    if ring:rings(c,x,y,R,True)
    if platform_on:platform(c)
def orbit(c,t):orbital(c,t)
def shadow(c,t):orbital(c,t,shadow=True)
def ancient(c,t):orbital(c,t,old=True)
def craters(c,t,show=True):
    stars(c,t);rect(c,382,510,642,520,'233F57',.92)
    rect(c,412,645,582,246,'698C96',.60)
    for j in range(5):line(c,[(412,585+j*91),(994,585+j*91)],'B5D6D9',2,.53)
    for j in range(7):line(c,[(412+j*97,575),(412+j*97,955)],'B5D6D9',2,.34)
    if show:
        # Count schematic: 21 marks, not fabricated crater coordinates.
        for j in range(21):
            x=440+(j%7)*84;y=679+(j//7)*77+9*math.sin(j*1.8)
            dot(c,x,y,10,'F8D18A');dot(c,x,y,4,'AC8265')
        txt(c,'21 HỐ ĐƯỢC KHẢO SÁT',703,980,30,IV,620)
        txt(c,'SƠ ĐỒ ±30° VĨ ĐỘ CỔ',703,1021,25,'CBDCD8',620)
    platform(c)
def rock(c,x,y,r,stretch=1):
    pts=[(x+r*stretch*(1+.10*math.sin(j*4))*math.cos(j*math.tau/9),y+r*(1+.12*math.cos(j*5))*math.sin(j*math.tau/9)) for j in range(9)]
    poly(c,pts,'A68D77');poly(c,[pts[4],pts[5],pts[6],(x,y)],'D4BA94')
    line(c,[pts[6],(x,y),pts[1]],'7C6F68',2,.75)
def asteroid(c,t,u=.3,breakup=False):
    stars(c,t);cx,cy,R=735,850,164
    k=smooth(u)
    if breakup:
        # Illustrative compressed orbital evolution, not a numerical simulation.
        spread=smooth((u-.28)/.58)
        if spread>.15:rings(c,cx,cy,R,False,spread)
        ancient_globe(c,cx,cy,R,t)
        theta=-2.6+1.8*k
        x=cx+R*1.76*math.cos(theta);y=cy+R*.65*math.sin(theta)
        if spread<.06:rock(c,x,y,42,1+2*smooth(u/.28))
        for j in range(44):
            q=theta+spread*((j*2.399)%math.tau)
            radius=R*(1.45+(j%12)*.057)
            xx=cx+radius*math.cos(q);yy=cy+radius*.32*math.sin(q)
            if spread>.03:rock(c,x+(xx-x)*spread,y+(yy-y)*spread,2.4+(j%4)*1.2)
        if spread>.15:rings(c,cx,cy,R,True,spread)
    else:
        ancient_globe(c,cx,cy,R,t)
        theta=-2.95+.55*k;rock(c,cx+380*math.cos(theta),cy+210*math.sin(theta),39,1+.32*k)
    txt(c,'MÔ PHỎNG GIẢ THUYẾT',700,1115,29,IV,610);platform(c)
def breakup(c,t):asteroid(c,t,.72,True)
def calendar(c,t,show=True):
    room(c,t,1)
    rect(c,691,610,250,345,'F1E5CB')
    rect(c,691,610,250,52,'72919C')
    for j in range(20):
        rect(c,708+j%5*44,695+j//5*45,27,17,'B0B9AA')
    if show:txt(c,'466 TRIỆU NĂM?',816,920,29,'304C63',238)
SETS={'room':room,'city':city,'equator':equator,'night':night,'orbit':orbit,'shadow':shadow,'ancient':ancient,'craters':craters,'asteroid':asteroid,'breakup':breakup,'calendar':calendar}
def revealed(b,u,t):
    if not b.get('protected_reveal'):return True
    if 'reveal_frame' in b:return t*30>=b['reveal_frame']-.01
    return u>=.70 # silent storyboard, never presented as measured timing
def prepare(beats,fmt):
    if fmt!='short':raise ValueError('Ring sets portrait only')
    for b in beats:
        s=b.get('shot')
        if s not in SETS or b['scene_ids']!=['ring_'+s]:raise ValueError('HOLD ring scene ID')
        b['bank_background']='ring_'+s
        for key in ('turn_style','window_action'):
            if b.get(key):b['performance'][key]=b[key]
def back(c,b,u,t):
    s=b['shot'];show=revealed(b,u,t)
    if s=='room':room(c,t,u if b.get('window_action') else 1)
    elif s=='orbit':orbital(c,t,ring=show)
    elif s=='ancient':orbital(c,t,ring=show,old=show)
    elif s=='craters':craters(c,t,show)
    elif s=='asteroid':asteroid(c,t,u)
    elif s=='breakup':asteroid(c,t,u,True)
    elif s=='calendar':calendar(c,t,show)
    else:SETS[s](c,t)
    return 'ring_'+s
def scene(c,b,u,t):
    s=b['shot']
    if b.get('window_action'):
        # Hand at rig-local x=305,y=236, scaled by 420/380; follows sash handle.
        x=270+135*window_motion(u)
        return x,1248,420,(650,650)
    if s=='equator':return 310,1248,475,(630,550)
    if s=='city':return 315,1248,480,(730,665)
    if s=='night':return 330,1248,480,(700,630)
    if s=='room':return 285,1248,470,(690,665)
    if s=='calendar':return 345,1248,515,(810,800)
    return 263,1248,450,(690,770)
def shoes(b,u):return None
def cover_background(c,t):
    sky(c,t);sky_ring(c,29,t);skyline(c,t,False)
    # Big clearly recognizable ringed Earth, depth-separated from fixed mascot.
    x,y,R=720,1140,235
    rings(c,x,y,R,False);globe(c,x,y,R,t*.34);rings(c,x,y,R,True)
    rect(c,0,1570,W,350,'79969C')
