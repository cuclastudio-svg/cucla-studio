"""Sunrise at an island fishing port. Depth plates, lighting and moving craft."""
import math as m
from random import Random
from functools import lru_cache
from longform.fullframe import ca, W,H,rect,line,dot,poly,oval,wash,glow,rgb,smooth
import earth

D='193548'
def box(c,x,y,w,h,col):
    rect(c,x,y,w,h,col)
    rect(c,x,y,w,3,'FFF0BB',.7)
    rect(c,x,y+h-4,w,4,D,.36)

def window(c,x,y,w,h):
    rect(c,x-3,y-4,w+6,h+8,'EAC086')
    rect(c,x,y,w,h,'23465A')
    for i in range(2):
        for j in range(3):
            rect(c,x+3+i*w/2,y+4+j*h/3,w/2-6,h/3-6,'679495' if j==0 else '3B6776')
    box(c,x-9,y+h,w+18,10,'97604D')

def leaf(c,x,y,a,s,col):
    c.save();c.translate(x,y);c.rotate(a);c.scale(s,s)
    poly(c,[(0,0),(19,-12),(38,-8),(54,0),(26,8),(11,6)],col)
    line(c,[(0,0),(23,-1),(40,0)],'E8D586',1.4,.45)
    c.restore()

def flowers(c,x,y,s,seed):
    rng=Random(seed)
    for i in range(42):
        a=rng.random()*6.28;r=rng.random()*73*s
        xx=x+r*m.cos(a);yy=y+r*.66*m.sin(a)
        leaf(c,xx,yy,a,s*rng.uniform(.44,1.15),rng.choice(['174352','216065','3B8273','62987A']))
        if i%3==0:
            for j in range(3):
                dot(c,xx+8*s*m.sin(j*2.1),yy+8*s*m.cos(j*2.1),9*s,['D24D59','FD796D','ED5B67'][j])
            dot(c,xx,yy,3*s,'FFE7A9')

def boat(c,x,y,s,col):
    c.save();c.translate(x,y);c.scale(s,s)
    oval(c,0,4,96,8,'155262',.45)
    line(c,[(-49,-23),(-49,-72),(14,-72),(14,-24)],D,4)
    line(c,[(-21,-70),(-21,-135)],D,4)
    line(c,[(-80,-25),(-21,-125),(63,-20)],'49616B',1.8)
    poly(c,[(-21,-133),(15,-126),(-21,-117)],'E2553D')
    box(c,-57,-60,84,47,'FFE8B4')
    for j in range(3):rect(c,-49+j*24,-53,18,18,'245169')
    box(c,-65,-69,102,10,'BE583F')
    poly(c,[(-97,-27),(45,-27),(99,-44),(72,-4),(44,2),(-77,0)],D)
    poly(c,[(-91,-24),(41,-24),(91,-37),(74,-15),(36,-9),(-82,-10)],col)
    line(c,[(-93,-27),(41,-27),(98,-43)],'FFE4AB',4)
    for j in (-56,-11,38):
        dot(c,j,-19,10,D);dot(c,j,-19,5,col)
    c.restore()

@lru_cache(None)
def port():
    s=ca.ImageSurface(ca.FORMAT_ARGB32,W,H);c=ca.Context(s);rng=Random(331)
    for k,(color,level) in enumerate([('A1B7B5',482),('74999B',510),('4F7981',556)]):
        points=[]
        for x in range(-10,1950,12):
            y=level+(66-14*k)*m.sin(x*.005+1.3*k)+16*m.sin(x*.013)+6*m.cos(x*.033+k)+rng.uniform(-4,4)
            points.append((x,y))
        poly(c,points+[(W,660),(0,660)],color)
    for j in range(76):
        x=rng.randrange(0,1920);y=595+rng.randrange(-14,14);w=rng.randrange(15,44);h=rng.randrange(10,32)
        rect(c,x,y-h,w,h+18,rng.choice(['A5B7A1','C8C3A5','EAD6A4']))
        poly(c,[(x-4,y-h),(x+w*.45,y-h-10),(x+w+3,y-h)],'AC715C')
        rect(c,x+4,y-h+4,5,8,'537782')
    # Whitewashed lighthouse, masonry courses, lantern, gallery.
    c.save();c.translate(1510,580)
    poly(c,[(-38,0),(-24,-150),(24,-150),(38,0)],'FFF0C9')
    for i in [0,2]:
        y=-135+i*33;w=26+i*3
        poly(c,[(-w,y),(w,y),(w+3,y+32),(-w-3,y+32)],'DA6044')
    poly(c,[(4,-150),(24,-150),(38,0),(12,0)],'723D3D',.29)
    for i in range(3):rect(c,-10,-122+i*42,9,18,'344759')
    rect(c,-23,-192,46,42,D);rect(c,-18,-186,36,27,'FFCE6A')
    for x in range(-40,41,10):rect(c,x,-168,2,23,D)
    box(c,-44,-150,88,10,D);rect(c,-41,-169,83,3,D)
    poly(c,[(-34,-192),(0,-214),(34,-192)],'994137')
    line(c,[(0,-210),(0,-235)],D,3)
    glow(c,0,-174,64,'FFDE87',.65);c.restore()
    poly(c,[(1340,618),(1420,567),(1510,569),(1550,557),(1640,580),(1750,598),(1920,544),(1920,650)],'345E61')
    for i in range(36):
        x=1400+i*12;y=592+rng.randrange(0,16)
        poly(c,[(x-26,y+16),(x-10,y-10),(x+8,y-14),(x+29,y+22)],rng.choice(['557471','3E6367','668481']))
    wash(c,607,834,['82B8B1','3A929C','1C6676'])
    for i in range(360):
        x=rng.randrange(W);y=rng.randrange(610,820)
        rect(c,x,y,rng.randrange(6,67),rng.uniform(.8,3),'D6ECE0' if i%3 else '125569',rng.uniform(.08,.39))
    return s

@lru_cache(None)
def porch():
    s=ca.ImageSurface(ca.FORMAT_ARGB32,W,H);c=ca.Context(s);rng=Random(71)
    # Boardwalk and foreshortened seams.
    wash(c,795,H,['E9AE74','AC6A52','623E3B'])
    for y in [795,832,882,948,1030]:
        line(c,[(0,y),(W,y)],'552F2D',4,.55)
        rect(c,0,y+3,W,2,'FFE3A0',.6)
    for j in range(-5,6):
        x=985+235*j;line(c,[(x,795),(x+155*j,H)],'683C37',3,.53)
    for _ in range(260):
        x=rng.randrange(W);y=rng.randrange(802,H)
        line(c,[(x,y),(x+rng.randrange(12,120),y)],rng.choice(['673930','FFD590']),rng.uniform(1,3),.28)
    # House facade in shade, sunlit door jamb and tile eaves.
    rect(c,0,0,432,830,'A95940')
    for x in range(0,432,27):
        rect(c,x,0,24,816,'CB7850')
        rect(c,x+3,0,2,816,'F4B972',.55)
    rect(c,0,0,425,831,'361F38',.36)
    window(c,22,268,137,217)
    box(c,194,195,210,637,'6A3833')
    rect(c,210,215,157,589,'1A3342')
    for y in [250,530]:
        box(c,222,y,128,230,'325862');rect(c,232,y+11,107,207,'244551')
    dot(c,334,503,11,'E7A954')
    box(c,378,181,50,655,'ED9954')
    rect(c,410,189,16,633,'FFE09A')
    poly(c,[(0,0),(606,0),(472,184),(0,245)],'422F39')
    for i in range(12):
        x=i*46;y=212-i*6
        poly(c,[(x-20,y),(x+52,y-9),(x+143,0),(x+70,0)],'984636')
        line(c,[(x,y),(x+96,0)],'EE9462',12)
        oval(c,x,y,24,10,'73362F');oval(c,x,y-4,18,5,'D2774A')
    line(c,[(0,235),(497,171)],'F1AD69',7)
    # Reinforced mooring posts and hand-tied ropes.
    for x in (105,440,1550,1810):
        box(c,x-28,704,56,164,'784337');rect(c,x+12,707,14,155,'BA7445')
        oval(c,x,704,28,9,'F0BC79');oval(c,x,704,17,5,'9B573B')
        for j in range(4):line(c,[(x-30,743+j*7),(x+30,735+j*7)],'E4AD71',6)
    for a,b in [(105,440),(1550,1810),(1810,2040)]:
        pts=[(a+(b-a)*i/30,745+48*m.sin(i*m.pi/30)) for i in range(31)]
        line(c,pts,'583C32',13);line(c,pts,'DAA368',7)
    for x,y,k in [(20,110,1.5),(155,70,1.35),(305,15,1.1),(55,204,1),(1880,935,1.75),(1765,1020,1.2),(36,943,1.65),(141,1046,1.55)]:
        flowers(c,x,y,k,x)
    return s

def world(c,t,shot,q,reveal=1):
    wash(c,0,615,['236F98','74BDCC','FFE3AC','FFBD80'])
    glow(c,1230,432,440,'FFE0A0',.54)
    dot(c,1230,432,60,'FFF0BB')
    if shot:
        x,y,r=[None,(1035,246,106),(1035,246,106),(1035,246,106)][shot]
        # Optical emphasis, not a scale diagram.
        if shot==3:r+=96*smooth(q)
        c.push_group()
        glow(c,x,y,r*1.38,'C5F8FB',.72)
        dot(c,x,y,r+3,'D4FCF9');c.save();c.translate(x,y);c.scale(r/earth.R,r/earth.R)
        earth._globe(c,t*.12);dot(c,0,0,earth.R,'89C7D0',.14);c.restore()
        c.pop_group_to_source();c.paint_with_alpha(reveal)
    for j in range(7):
        x=(j*471+t*(4+j))%2470-260;y=153+(j*151)%264
        for k in range(5):
            oval(c,x+k*39,y+7*m.cos(k+j),88-8*k,9+13*m.sin(k+j)**2,'FFF3DB',.38)
    c.set_source_surface(port(),0,0);c.paint()
    for j in range(76):
        x=1220+157*m.sin(3.07*j)+16*m.cos(t+j);y=611+j*2.47
        rect(c,x,y,26+22*m.sin(t*2+j),2.5,'FFF4BC',.48+.32*m.sin(t*2+j))
    for j in range(4):
        x=1320+j*49-29*t;y=313+19*m.sin(j*1.2+t*.5)
        a=10*m.sin(t*4+j)
        line(c,[(x-16,y-a),(x-6,y-4),(x,y+3),(x+6,y-4),(x+17,y-a)],'244759',3,.75)
    boat(c,1380+4*t,687+3*m.sin(2*t),.63,'CD5D3F')
    boat(c,917-3*t,721+3*m.cos(2*t),.44,'11999F')
    boat(c,1850-5*t,751+4*m.sin(2*t),1.07,'D28739')
    c.set_source_surface(porch(),0,0);c.paint()
    # A paper lantern suspended from the eaves.
    c.save();c.translate(474,168);c.rotate(.055*m.sin(t*2.5))
    line(c,[(0,0),(0,258)],'773D2A',4)
    oval(c,0,134,52,70,'B43A29');oval(c,10,132,41,67,'F36B38')
    for j in range(-3,4):
        oval(c,0,134,52*m.cos(j*.44),69,'FFBB60',.09)
        rect(c,-49*m.cos(j*.31),134+j*17,98*m.cos(j*.31),2,'993926',.5)
    for y in (61,198):box(c,-21,y,42,11,'523138')
    for i in range(-3,4):line(c,[(i*2,224),(i*4+4*m.sin(t*3),264)],'C54A28',3)
    c.restore()
