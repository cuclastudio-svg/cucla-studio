"""Nine stylized guest rigs, adapted from the supplied December 13 reference set."""
from math import pi,sin,cos,tau
from longform.fullframe import ca,line,poly,rect,oval,glow,dot,smooth,rgb
from ink import src,mask
N='0B1427';W='FFF8DE';G='FFC12D';R='E72B3E';B='2763A4';S='F1AA73';M='9DB7CD'
names=['Spider-Man','Thor','Captain America','Giáo sư X','Shang-Chi','Wolverine','Deadpool','Reed Richards','Doctor Strange']
def text(c,txt,x,y,size,limit,col=W,stroke=0,face='black'):
    a,w,h,_=mask(txt,size,face,limit)
    if stroke:
        src(c,N)
        for i in range(20):c.mask_surface(a,x-w/2+stroke*cos(i*pi/10),y-h/2+stroke*sin(i*pi/10))
    src(c,col);c.mask_surface(a,x-w/2,y-h/2)
def P(c,fill,points,edge=5):
    poly(c,points,fill)
    if edge:line(c,points+[points[0]],N,edge)
def ring(c,x,y,r,col,w,sy=1):
    c.save();c.translate(x,y);c.scale(1,sy);c.new_path();c.arc(0,0,r,0,tau)
    src(c,col);c.set_line_width(w);c.stroke();c.restore()
def disk(c,x,y,r,col,w=4):
    dot(c,x,y,r+w,N);dot(c,x,y,r,col)
def star(c,x,y,r,n=5):
    P(c,'FFFFFF',[(x+sin(pi*i/n)*r*(.45 if i%2 else 1),y-cos(pi*i/n)*r*(.45 if i%2 else 1)) for i in range(2*n)],0)
def palm(c,x,y,col,s=1):
    c.save();c.translate(x,y);c.scale(s,s)
    P(c,col,[(-19,-8),(-16,-18),(8,-20),(20,-12),(20,10),(8,19),(-12,16),(-21,7)])
    for k in [-8,1,10]:line(c,[(k,-17),(k+1,-7)],N,2)
    line(c,[(-17,2),(-6,-3),(3,1)],N,3);c.restore()
def shield(c,t):
    c.save();c.translate(-48+12*sin(3*t),124+7*cos(3*t));c.rotate(.15*sin(3*t));c.scale(.95+.05*cos(t*3),1)
    for j,(r,col) in enumerate([(89,N),(84,'B41730'),(79,'F1313E'),(65,'EDF4F5'),(52,'CF172A'),(38,'1554A2')]):dot(c,0,0,r,col)
    star(c,0,0,37);poly(c,[(-75,-32),(-30,-75),(56,53),(22,76)],'FFFFFF',.15)
    ring(c,0,0,81,'FFAE83',2);c.restore()
def hammer(c,t):
    c.save();c.translate(-122,46);c.rotate(-.32+.24*sin(t*3))
    line(c,[(0,45),(0,-82)],N,18);line(c,[(0,45),(0,-82)],'884637',11)
    for i in range(7):line(c,[(-5,32-i*13),(5,37-i*13)],W,2)
    P(c,M,[(-54,-129),(-41,-141),(40,-141),(54,-129),(54,-85),(40,-73),(-40,-73),(-54,-85)])
    poly(c,[(-52,-127),(-39,-137),(36,-137),(44,-127)],'F7FFFF')
    poly(c,[(-50,-88),(50,-90),(38,-77),(-39,-77)],'52667D')
    for x in (-37,37):line(c,[(x,-135),(x,-81)],'405265',3)
    line(c,[(-26,-104),(-12,-117),(4,-98),(26,-118)],'EEF9FF',3)
    palm(c,0,0,S)
    for sign in (-1,1):
        y=10*sin(t*19+sign)
        pts=[(sign*36,-129),(sign*56,-153+y),(sign*39,-152+y),(sign*66,-177-y)]
        line(c,pts,'2FBFE9',7);line(c,pts,'E4FFFF',2.4)
    c.restore()
def orbit(c,t,front):
    for k in range(10):
        ang=k*tau/10+t*.94
        if (sin(ang)>0)!=front:continue
        x,y=136*cos(ang),21+151*sin(ang)
        c.save();c.translate(x,y);c.rotate(ang+.8)
        glow(c,0,0,46,'FF951D',.64)
        ring(c,0,0,22,'AC4409',10,.59);ring(c,0,-3,22,'FFAB0D',8,.59);ring(c,0,-5,22,'FFF3A0',3,.59)
        c.restore()
def wizard(c,t):
    c.save();c.translate(117,82);c.rotate(t*.67)
    glow(c,0,0,106,'FF6515',.58)
    for r in [64,58,46,21]:ring(c,0,0,r,'FFBE39',2.8)
    for k in range(3):
        pts=[(46*cos(i*pi/2+t+k*.53),46*sin(i*pi/2+t+k*.53)) for i in range(4)]
        line(c,pts+[pts[0]],'FFE57B',2)
    for j in range(36):
        a=j*tau/36
        line(c,[(51*cos(a),51*sin(a)),(56*cos(a),56*sin(a))],'FFF2A6',2)
    c.restore()
def elastic(c,t):
    # Two connected cubic arcs. Extend the forearm and transport the open hand.
    e=42*sin(2.5*t)
    for color,w in [(N,38),('186AC1',30),('53AEFE',12)]:
        c.new_path();c.move_to(48,74);c.curve_to(188,120,148,-152-e,36,-125-e)
        c.curve_to(-8,-116-e,-19,-115-e,-73,-119-e);src(c,color);c.set_line_width(w);c.stroke()
    c.save();c.translate(-76,-118-e);c.rotate(.18*sin(4*t))
    for i in range(5):
        a=-1.06+i*.48
        line(c,[(0,0),(-43*cos(a),-43*sin(a))],N,15)
        line(c,[(0,0),(-43*cos(a),-43*sin(a))],'465978',8)
    disk(c,0,0,17,'445978')
    line(c,[(17,-15),(17,14)],W,7);c.restore()
def face(c,k,t):
    if k==1:
        P(c,'B97231',[(-72,-48),(-58,-81),(33,-85),(69,-54),(90,80),(54,69),(39,85),(-73,82),(-92,58)])
    silhouette=[(-75,-18),(-66,-53),(-45,-72),(-12,-82),(28,-78),(59,-59),(74,-29),(71,21),(55,54),(21,72),(-18,72),(-54,53),(-72,20)]
    col=R if k in (0,6) else S if k!=2 else '1A467D'
    P(c,col,silhouette,7)
    poly(c,[(-67,-30),(-47,-64),(-9,-77),(29,-72),(8,-57),(-39,-46),(-58,-19)],'FFF0CE',.29)
    poly(c,[(42,-59),(68,-29),(68,20),(51,50),(17,68),(-21,67),(22,48),(50,26)],'341430',.28)
    if k in (0,6):
        if k==0:
            for i in range(12):
                a=i*tau/12;line(c,[(0,9),(65*cos(a),9+62*sin(a))],'721F37',2)
            for r in (24,43,60):
                line(c,[(r*cos(i*pi/6),9+r*sin(i*pi/6)) for i in range(13)],'7E1832',2)
        for d in [-1,1]:
            c.save();c.scale(d,1)
            if k==6:
                P(c,N,[(7,-12),(32,-47),(54,-52),(65,-21),(59,23),(35,46),(8,19)],2)
                P(c,'F9FBFF',[(13,7),(52,-6),(46,12),(28,17),(17,14)],1)
            else:
                P(c,'F2FCFF',[(7,12),(28,-7),(63,-28),(57,11),(43,28),(22,29),(12,21)],7)
                poly(c,[(13,16),(24,22),(39,23),(55,5),(43,25),(23,27)],'93BAD1')
            c.restore()
        return
    if k==2:
        P(c,S,[(-47,20),(0,32),(48,20),(47,49),(17,68),(-17,68),(-45,49)],2)
        text(c,'A',0,-44,46,54,'FCFAED')
        for d in [-1,1]:
            line(c,[(d*67,-14),(d*81,-28),(d*74,-3)],W,5)
    elif k!=3:
        hair='EFAD42' if k==1 else '172336'
        pts=[(-68,5),(-84,-44),(-63,-82),(-33,-78),(-48,-97),(21,-90),(42,-80),(67,-89),(80,-43),(69,2),(48,-33),(24,-29),(7,-46),(-21,-30),(-49,-33)]
        if k==7:pts=[(-68,6),(-77,-43),(-52,-78),(-10,-89),(34,-84),(66,-64),(72,-26),(66,6),(49,-38),(25,-44),(-7,-40),(-29,-28),(-49,-31)]
        if k==5:pts=[(-65,18),(-95,-86),(-50,-67),(-16,-78),(30,-71),(96,-91),(68,21),(47,-37),(0,-21),(-50,-39)]
        P(c,hair,pts)
        poly(c,[(-64,-53),(-46,-70),(10,-79),(36,-68),(-14,-65)],'FFE492' if k==1 else '435671')
        if k in (7,8):
            for d in [-1,1]:poly(c,[(d*65,1),(d*49,-34),(d*74,-48)],'D8E1DF')
        if k in (1,5):
            P(c,'BC7432' if k==1 else '253046',[(-60,9),(-38,35),(-13,45),(16,45),(39,33),(62,5),(57,52),(18,77),(-20,77),(-54,54)],3)
    else:
        for y in [-36,-27]:line(c,[(-26,y),(0,y+4),(26,y)],'B66B50',2)
    for d in [-1,1]:
        c.save();c.scale(d,1)
        P(c,'FFFAE5',[(9,1),(28,-9),(54,-10),(49,11),(34,19),(16,16)],3)
        disk(c,28,5,10,'3E7296' if k in [1,2,3] else '67413D',2);dot(c,28,5,6,N);dot(c,25,1,3,W)
        line(c,[(8,-4),(30,-15),(55,-17)],N,7)
        c.restore()
    poly(c,[(-3,9),(7,24),(-6,22)],'B86346')
    if k in [7,8]:
        P(c,N,[(-27,36),(-8,26),(9,26),(28,36),(7,32),(-8,33)],2)
        if k==8:P(c,N,[(-14,49),(0,53),(14,49),(6,68),(-7,68)],1)
    line(c,[(-14,41),(1,39),(15,40)],N,3)
def guest(c,k,x,y,size,t):
    c.save();c.translate(x,y);c.scale(size,size);c.set_line_join(1);c.set_line_cap(1)
    t+=k*.43
    col=[R,'344356','22518A','43516A','AE2533','FDB817','B71E35','2182D2','214772'][k]
    if k in [1,8]:
        drift=14*sin(t*3)
        P(c,'B11F36',[(-85,-5),(-41,39),(70,29),(94,-8),(84,91),(131+drift,222),(12,197),(-123+drift,220),(-87,81)])
        poly(c,[(-82,54),(-58,82),(-97+drift,191),(-116+drift,210)],'FB4843')
    if k==3:
        P(c,'384C62',[(-95,42),(-71,2),(61,2),(85,35),(92,175),(65,201),(-85,201)])
        for d in [-1,1]:
            disk(c,d*69,185,52,'40516A',7);disk(c,d*69,185,34,M);disk(c,d*69,185,22,N)
        rect(c,-108,119,216,18,'C6D3D7')
    if k==4:orbit(c,t,False)
    for d in [-1,1]:
        x1=d*(66 if k in (0,4) else 45);y1=226 if k!=3 else 199
        for w,color in [(45,N),(34,B if k in [0,2,7] else col)]:
            line(c,[(d*23,137),(x1,172),(x1,y1)],color,w)
        P(c,N,[(x1-20,y1-13),(x1+19,y1-13),(x1+29,y1+14),(x1-23,y1+14)])
        line(c,[(x1-14,y1+5),(x1+17,y1+5)],'4C617B',4)
    c.translate(0,3*sin(3*t))
    P(c,col,[(-34,33),(-75,57),(-48,122),(-50,158),(48,158),(47,121),(74,57),(30,33)],6)
    poly(c,[(-60,57),(-39,100),(44,78),(62,62),(44,126),(-37,138)],'081225',.23)
    rect(c,-50,135,100,16,N);rect(c,-11,136,22,14,G if k!=6 else R)
    if k in (0,6):line(c,[(-45,52),(43,133)],N,11)
    if k==0:
        for d in (-1,1):
            for i in range(3):line(c,[(0,97),(d*17,80+i*13),(d*28,75+i*20)],N,4)
        oval(c,0,95,8,17,N)
    if k==1:
        for d in (-1,1):
            for j in (0,1):disk(c,d*33,75+35*j,12,M,3)
    if k==2:star(c,0,97,26)
    if k==5:
        for d in [-1,1]:
            for u in [0,20]:poly(c,[(d*55,74+u),(d*18,87+u),(d*47,100+u)],'233C5A')
    if k==7:disk(c,0,99,28,W);text(c,'4',0,99,39,47,B)
    if k==8:disk(c,0,87,17,G);disk(c,0,87,9,'21CAAD',2)
    for d in [-1,1]:
        if k==7 and d==1:continue
        xx=d*(100+6*sin(t*3));yy=112+14*cos(t*3+d)
        if k==1 and d<0:xx,yy=-122,46
        if k==3 and d>0:xx,yy=92,13
        if k==8 and d>0:xx,yy=117,82
        if k==0 and d<0:xx,yy=-141,63-28*sin(3*t)
        if k==6:yy=46+10*sin(t*3)
        if k==3 and d<0:xx,yy=-89,118
        elbow=(d*92,95 if yy>85 else 90)
        for w,clr in [(38,N),(26,col)]:
            line(c,[(d*53,63),elbow,(xx,yy)],clr,w)
        palm(c,xx,yy,S if k in (1,3,4,8) else col if k==0 else '2D405C')
        if k==5:
            for j in [-1,0,1]:
                P(c,'D1E8F3',[(xx+d*(j*11-4),yy-10),(xx+d*(j*16+29),yy-84),(xx+d*(j*11+4),yy-10)],2)
        if k==0 and d<0:
            for j in (-1,0,1):line(c,[(xx,yy),(xx-36,yy-28+j*8),(xx-52,yy-106+j*15)],'F1F8FF',2.7)
    if k==7:elastic(c,t)
    c.save();c.rotate(.062*sin(t*2.9));face(c,k,t);c.restore()
    if k==1:hammer(c,t)
    if k==2:shield(c,t)
    if k==3:
        line(c,[(90,12),(74,-9),(62,-15)],N,12);line(c,[(90,12),(74,-9),(62,-15)],S,7)
        for j in range(3):
            r=14+(j*11+14*t)%36
            c.arc(69,-14,r,-1.48,-.28);src(c,'79E5FF',.84);c.set_line_width(3);c.stroke()
    if k==4:orbit(c,t,True)
    if k==8:wizard(c,t)
    c.restore()
