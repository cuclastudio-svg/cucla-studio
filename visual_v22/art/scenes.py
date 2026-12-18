"""Cảnh nền 9:16 (1080x1920) và đạo cụ rời V2.2. Cảnh mới: thêm hàm + khai báo META, chạy art/build.py."""
from visual_v22.art.kit import *
import random,math
I=K
class S(V):
    def svg(s,w=1080,h=1920):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{"".join(s.defs)}</defs>{"".join(s.o)}</svg>'
    def f(s,p):return list(p)
    def grad(s,id,stops,y0,y1):s.defs.append(f'<linearGradient id="{id}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">'+''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c in stops)+'</linearGradient>');return f'url(#{id})'
    def rc(s,x,y,w,h,c,sw=0):s.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,sw)
def mixc(a,b,k):
    A=[int(a[i:i+2],16) for i in(1,3,5)];B=[int(b[i:i+2],16) for i in(1,3,5)];return '#'+''.join(f'{round(x+(y-x)*k):02X}' for x,y in zip(A,B))
def rock(v,p,base='#8D8580',sw=7,seed=0):
    cx=sum(x for x,_ in p)/len(p);cy=sum(y for _,y in p)/len(p);w=max(x for x,_ in p)-min(x for x,_ in p);h=max(y for _,y in p)-min(y for _,y in p)
    c=v.clip(v.pd(p));hub=(cx-w*.06,cy-h*.12);v.poly(p,base);n=len(p)
    for i in range(n):
        a,b=p[i],p[(i+1)%n];mx,my=(a[0]+b[0])/2-hub[0],(a[1]+b[1])/2-hub[1];L=math.hypot(mx,my) or 1;t=(-mx*.5-my*.87)/L
        v.poly([hub,a,b],mixc(base,'#E9DFD0',.42*t) if t>0 else mixc(base,'#3A3F4E',-.5*t),clip=c)
    v.poly(p,'none',sw)
def cloud(v,x,y,k,op=1):
    p=[(-150,20),(-120,-12),(-84,-16),(-62,-50),(-14,-66),(26,-44),(58,-52),(94,-22),(132,-14),(160,20),(60,28),(-60,26)]
    q=[(x+a*k,y+b*k) for a,b in p];c=v.clip(v.sm(q,.12));v.path(v.sm(q,.12),'#F4F1E6',0,op=op)
    v.poly([(x-170*k,y+2*k),(x+170*k,y-6*k),(x+170*k,y+40*k),(x-170*k,y+40*k)],'#CBD3DA',clip=c);v.path(v.sm(q,.12),'none',5*min(1,k))
def sea(v,y0,y1,seed=1):
    v.rc(0,y0,1080,y1-y0,v.grad('sea',[(0,'#4F8497'),(1,'#7FAFB5')],y0,y1));r=random.Random(seed)
    for i in range(34):
        t=r.random();y=y0+8+(y1-y0-14)*t;w=20+110*t*r.random()+14;x=r.random()*1080
        v.line([(x,y),(x+w*.5,y-5*t-1),(x+w,y)],2+4*t,'#E9F2EF' if r.random()<.55 else '#3F7185')
def headland(v,x,y,k=1,light=True):
    g=lambda p:[(x+a*k,y+b*k) for a,b in p]
    rock(v,g([(0,0),(40,-52),(96,-70),(150,-122),(240,-150),(330,-176),(470,-190),(470,10),(0,10)]),'#8F8983',6)
    for q in([(20,0),(60,-40),(110,-34),(130,4)],[(120,4),(150,-58),(214,-66),(250,4)],[(230,6),(268,-84),(340,-92),(380,6)]):rock(v,g(q),'#857E7A',5)
    for q in([(150,-118),(186,-158),(232,-150),(262,-176),(310,-170),(340,-196),(400,-192),(470,-214),(470,-176),(330,-160),(240,-136)],):v.poly(g(q),'#5F8063',5);v.poly(g([(160,-124),(190,-150),(240,-144),(300,-166),(300,-150),(240,-134)]),'#7C9C75')
    if light:
        for a,b in((300,-196),(356,-212)):v.poly(g([(a,b),(a+42,b),(a+42,b+30),(a,b+30)]),'#EDE6D8',4);v.poly(g([(a-6,b),(a+21,b-20),(a+48,b)]),'#B5674E',4)
        v.poly(g([(416,-206),(422,-330),(452,-330),(458,-206)]),'#F0EADF',4.5);v.poly(g([(419,-262),(421,-296),(453,-296),(455,-262)]),'#B5674E');v.poly(g([(418,-330),(456,-330),(456,-340),(418,-340)]),'#37434C',3);v.poly(g([(424,-340),(450,-340),(450,-366),(424,-366)]),'#FFE08A',4);v.poly(g([(418,-366),(437,-388),(456,-366)]),'#B5674E',4)
def sky(v,y1,seed=2,warm=True):
    v.rc(0,0,1080,y1,v.grad('sky',[(0,'#6F9CC4'),(.55,'#A9C2D2'),(1,'#EBDCC3')] if warm else [(0,'#4E6C8E'),(.6,'#93A3B0'),(1,'#E2B48F')],0,y1))
def sandtex(v,y0,y1,seed,n=46,c='#A9987F'):
    r=random.Random(seed)
    for i in range(n):
        t=r.random()**.8;y=y0+(y1-y0)*t;x=r.random()*1080;w=30+120*t*r.random()
        v.line([(x,y),(x+w*.5,y+3+7*t),(x+w,y)],2+3*t,c if r.random()<.7 else '#E9DCC2')
def beach(dusk=False,close=False):
    v=S();H=820 if not close else 560
    sky(v,H,warm=not dusk)
    if not dusk:v.ell(212,H-30,74,74,'#F6E7BE');
    else:v.ell(250,H-10,92,92,'#F5C98A')
    for x,y,k in((800,470,1.15),(250,560,.8),(520,650,.55)) if not close else((760,430,1.0),(250,480,.7)):cloud(v,x,y,k)
    headland(v,590,H+4,1.0 if not close else .95)
    sea(v,H,H+190)
    y=H+176
    v.poly([(0,y),(180,y+14),(420,y-4),(700,y+16),(920,y+2),(1080,y+12),(1080,1920),(0,1920)],v.grad('sand',[(0,'#C9B798'),(.35,'#D3C2A2'),(1,'#B7A282')],y,1920))
    v.poly([(0,y),(180,y+14),(420,y-4),(700,y+16),(920,y+2),(1080,y+12),(1080,y+50),(760,y+62),(430,y+42),(160,y+64),(0,y+44)],'#A79780');v.line([(0,y),(180,y+14),(420,y-4),(700,y+16),(920,y+2),(1080,y+12)],9,'#F2F4EE');v.line([(0,y+9),(180,y+23),(420,y+5),(700,y+25),(920,y+11),(1080,y+21)],3.5)
    sandtex(v,y+80,1900,5)
    for cx,cy,a,b in((880,y+170,150,26),(150,y+250,130,24)) if not close else():
        v.ell(cx,cy,a,b,'#7FA6AE',5);v.ell(cx-20,cy-5,a*.55,b*.35,'#B9D3D3')
    rock(v,[(0,1560),(60,1500),(170,1520),(230,1600),(250,1700),(0,1720)],'#857C77');rock(v,[(840,1660),(900,1570),(1010,1545),(1080,1580),(1080,1760),(860,1750)],'#8A827C');rock(v,[(0,1700),(130,1650),(300,1690),(360,1800),(320,1920),(0,1920)],'#78706E');rock(v,[(700,1790),(800,1720),(960,1730),(1080,1790),(1080,1920),(680,1920)],'#7C7471')
    return v
def pit_():
    v=beach(close=True)
    for a,b,c in((470,132,'#B49E7C'),(430,112,'#9C8868'),(360,84,'#8B7859')):v.ell(540,1270,a,b,c,6 if a==470 else 0)
    for a in(300,220,390):v.line([(540-a,1262),(540-a*.5,1262+a*.2),(540+a*.2,1262+a*.21)],3.5,'#CDBB98')
    return v
def lab():
    v=S();v.rc(0,0,1080,1920,v.grad('w',[(0,'#8FA5B4'),(.7,'#B7C4C9'),(1,'#A2AFB5')],0,1400))
    for x in range(0,1081,180):v.line([(x,0),(x,1240)],2.5,'#93A5B0')
    v.rc(90,470,380,300,'#DCEBEF',8);v.poly([(98,478),(462,478),(300,762),(98,762)],'#BFDCE6');v.line([(280,470),(280,770)],7);v.line([(90,620),(470,620)],7)
    v.rc(560,520,440,18,'#7C6A5A',6);v.rc(560,720,440,18,'#7C6A5A',6)
    for x,h,c in((590,96,'#D98E5F'),(650,70,'#6FA3B0'),(716,110,'#E5D9BD'),(800,80,'#7E9B77'),(870,104,'#C8B17E'),(934,74,'#6FA3B0')):
        v.rc(x,520-h,44,h,'#EAF2F3',5);v.rc(x+3,520-h*.6,38,h*.6-3,c);v.rc(x-3,520-h-14,50,14,'#4A5560',4)
    for x,w,h,c in((590,36,120,'#B5674E'),(628,30,134,'#5F8063'),(660,40,112,'#4F7F95'),(704,28,128,'#E0B44C'),(850,110,60,'#8C8580')):v.rc(x,720-h,w,h,c,5)
    v.rc(0,1240,1080,680,v.grad('fl',[(0,'#8E8378'),(1,'#6E655E')],1240,1920));v.line([(0,1240),(1080,1240)],7)
    for x in(-200,120,440,760,1080):v.line([(540+(x-440)*.6,1240),(540+(x-440)*1.7,1920)],3,'#7A7068')
    return v
def table():
    v=S();v.poly([(0,40),(1000,40),(1040,100),(-40,100)],'#B08B62',7);v.rc(-30,100,1060,40,'#8B6A48',7)
    for x in(70,880):v.rc(x,140,50,260,'#7A5C3E',7)
    return v
def cinema():
    v=S();v.rc(0,0,1080,1920,v.grad('w',[(0,'#3C4152'),(1,'#23262F')],0,1900))
    for x in range(0,1080,120):v.poly([(x,0),(x+60,0),(x+50,1180),(x+10,1180)],'#484E61')
    v.poly([(0,0),(120,0),(90,600),(130,1230),(0,1230)],'#8E3B3B',7);v.poly([(1080,0),(960,0),(990,600),(950,1230),(1080,1230)],'#8E3B3B',7)
    v.rc(130,470,820,560,'#1B1D24',10);v.rc(150,490,780,520,v.grad('m',[(0,'#E0CFA8'),(1,'#CDB687')],490,820))
    c=v.clip(v.pd([(150,490),(930,490),(930,1010),(150,1010)]))
    for p,col in(([(150,760),(300,640),(420,720),(560,610),(740,740),(930,650),(930,1010),(150,1010)],'#B79D6E'),([(150,830),(930,810),(930,1010),(150,1010)],'#9C8153')):v.poly(p,col,4,clip=c)
    v.ell(540,900,230,56,'#7B6440',5,c);v.ell(540,896,180,38,'#8D7449',0,c);v.ell(540,892,100,18,'#6A5535',4,c)
    for x in(230,520,860):v.line([(x,492),(x,1008)],1.5,'#F3E7C6')
    v.rc(150,490,780,520,'none',8)
    v.rc(0,1230,1080,690,'#2B2E38')
    return v
def seats():
    v=S()
    for r,y,k in((0,20,1),(1,250,1.25)):
        for i in range(-1,6):
            x=i*230*k-60*r;v.path(v.sm([(x,y+260),(x+8,y+40),(x+50,y),(x+150*k,y),(x+196*k,y+40),(x+204*k,y+260)],.1),'#A64545' if r==0 else '#8E3939',7)
    return v
def section():
    v=S();sky(v,880);cloud(v,800,560,1.0);cloud(v,240,640,.7);headland(v,640,884,.95);sea(v,880,1000)
    v.rc(0,1000,1080,920,v.grad('s',[(0,'#CDB892'),(.4,'#B59E79'),(1,'#85705A')],1000,1920));v.line([(0,1000),(270,994),(540,1004),(800,996),(1080,1002)],8)
    r=random.Random(7)
    for i in range(420):
        x,y=r.random()*1080,1026+r.random()*880;a=r.choice([4,5,7]);v.ell(x,y,a,a*.8,r.choice(['#9F8A68','#DAC8A4','#8B775C','#C3AE88']))
    rock(v,[(0,1640),(120,1590),(260,1620),(330,1720),(280,1920),(0,1920)],'#7C726A');rock(v,[(800,1700),(900,1630),(1080,1600),(1080,1920),(760,1920)],'#80766E')
    return v
SC={'v22_beach_flat':beach,'v22_beach_dusk':lambda:beach(True),'v22_quicksand_pit':pit_,'v22_lab':lab,'v22_cinema':cinema,'v22_sand_section':section}
# ---- đạo cụ
def car():
    v=S();v.poly([(30,170),(44,110),(120,96),(176,34),(350,30),(420,96),(500,112),(512,176),(480,186),(40,186)],'#5E8FA8',8)
    c=v.clip(v.pd([(30,170),(44,110),(120,96),(176,34),(350,30),(420,96),(500,112),(512,176),(480,186),(40,186)]));v.poly([(0,146),(540,146),(540,200),(0,200)],'#44697E',clip=c);v.poly([(120,96),(176,34),(350,30),(300,60),(170,100)],'#7FB0C5',clip=c)
    v.poly([(146,96),(186,48),(254,46),(254,98)],'#D4E7EC',6);v.poly([(270,98),(270,46),(340,46),(392,98)],'#D4E7EC',6);v.line([(262,100),(262,182)],4);v.poly([(478,120),(506,124),(506,142),(482,142)],'#FFE08A',4);v.poly([(34,124),(56,122),(54,142),(32,144)],'#D9534A',4)
    for x in(130,410):v.ell(x,188,44,44,'#2A2E38',7);v.ell(x,188,20,20,'#C9CED6',5)
    return v
def hat():
    v=S();v.ell(150,122,140,30,'#8A6238',7);g=v.sm([(70,114),(82,40),(120,22),(150,34),(184,22),(220,42),(232,114),(150,130)],.12);c=v.clip(g);v.path(g,'#A87945');v.poly([(60,84),(240,84),(240,112),(60,112)],'#4A3522',clip=c);v.path(g,'none',7);return v
def buoy():
    v=S();v.ell(110,110,96,96,'#F2EDE2',8);
    for a in range(4):
        t=a*math.pi/2+.4;v.poly([(110+96*math.cos(t+d),110+96*math.sin(t+d)) for d in(0,.2,.4,.6)]+[(110+44*math.cos(t+d),110+44*math.sin(t+d)) for d in(.6,.4,.2,0)],'#E2583E',5)
    v.ell(110,110,44,44,'#8FA3B4',8);return v
def pants():
    v=S();k=2.6;P_=lambda p:[((x-34)*k,(y-164)*k) for x,y in p]
    v.poly(P_([(46,186),(62,174),(90,180),(120,172),(136,184),(132,214),(50,214)]),'#FFC60A',9);c=v.clip(v.pd(P_([(46,186),(62,174),(90,180),(120,172),(136,184),(132,214),(50,214)])))
    v.poly(P_([(90,180),(136,180),(134,216),(96,216)]),SD,clip=c);v.poly(P_([(62,174),(90,180),(120,172),(124,182),(90,191),(58,184)]),'#FFD327',7)
    for a in([(74,186),(78,196),(76,206)],[(108,186),(104,196),(106,206)]):v.line(P_(a),4.5)
    v.poly(P_([(46,186),(62,174),(90,180),(120,172),(136,184),(132,214),(50,214)]),'none',9);return v
def bead():
    v=S();v.ell(40,40,34,34,'#B9BEC9',6);v.ell(30,28,16,14,'#EEF1F6');return v
def tank():
    v=S();v.poly([(10,10),(590,10),(590,470),(10,470)],'#DCECEF',8,op=.35);return v
PR={'car':(car,540,240),'hat':(hat,300,160),'buoy':(buoy,220,220),'pants':(pants,300,160),'bead':(bead,80,80),'table':(table,1000,410),'seats':(seats,1080,600)}

META={
'v22_beach_flat':('Bãi cát ven biển, ngày','bãi biển,bãi cát,hải đăng,beach,tidal flat',['ground','sand'],'shore'),
'v22_beach_dusk':('Bãi cát ven biển, chiều','bãi biển,hoàng hôn,thủy triều,beach,dusk,tide',['ground','sand'],'shore'),
'v22_quicksand_pit':('Hố cát lún, cận','cát lún,hố cát,quicksand,pit',['ground','sand'],'shore'),
'v22_lab':('Phòng thí nghiệm','phòng thí nghiệm,bàn,lab,indoor',['indoor','ground'],'lab'),
'v22_cinema':('Rạp chiếu phim','rạp phim,màn ảnh,cinema,movie',['indoor','ground'],'cinema'),
'v22_sand_section':('Mặt cắt lòng cát','mặt cắt,lòng đất,hạt cát,cross section,underground',['ground','sand'],'shore')}
