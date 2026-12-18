"""Incursion backgrounds and articulated props. World coordinates 1920 x 1080."""
from .clock import *
from .harbor import world,box,flowers,window,boat
from .preview_v3 import radio
from .cast_v3 import guest,names
from .bridges import details
from longform.fullframe import presence15,light16,rgb
from .physics import countdown
D='10213A';G='FFCE48';C='80E8FC';F='FFF1D3';R='FD7052'
def write(c,a,x,y,s,w=1010,col=F):
    text(c,a,x,y,s,w,col,4)
def skyroom(c,t):
    c.set_source_surface(sky(),0,0);c.paint()
    glow(c,1200+180*sin(t*.36),458,668,'1577AF',.38)
def wheel(c,x,y,r,t):
    dot(c,x,y,r,D);dot(c,x,y,.68*r,'899CA4');dot(c,x,y,.5*r,'374B5F')
    for j in range(6):
        a=t+j*pi/3;dot(c,x+r*.37*cos(a),y+r*.37*sin(a),.09*r,F)
    dot(c,x,y,.21*r,'C1D4DD')
def coach(c,t,q):
    c.save();c.translate(825+480*(1-ramp(q,0,.32)),515+2*sin(t*4))
    oval(c,405,288,508,35,D,.35)
    poly(c,[(-48,206),(-27,114),(56,-51),(804,-51),(831,-25),(837,222),(-42,222)],D)
    poly(c,[(-37,202),(-16,117),(62,-40),(799,-40),(820,-20),(825,213),(-37,213)],'E59638')
    box(c,60,-44,746,182,'FFF3CC')
    for i in range(5):
        x=86+i*145;box(c,x,-20,129,116,D)
        rect(c,x+7,-12,114,99,'386C83')
        poly(c,[(x+14,83),(x+70,-10),(x+96,-10),(x+40,83)],'81BECA',.4)
        dot(c,x+70,48,26,'293A50');dot(c,x+70,57,22,'DCA06E')
        for dx in [-8,8]:dot(c,x+70+dx,55,3,D)
        rect(c,x+48,77,48,12,['AF4854','50A196'][i%2])
    poly(c,[(-7,89),(51,-15),(51,89)],'204459')
    rect(c,0,148,821,21,'B75038');box(c,-54,194,894,36,'355064')
    box(c,-32,137,32,37,'FFEFB2');box(c,796,114,26,52,'F2513C')
    for x in (113,686):wheel(c,x,223,75,-7*ramp(q,0,.32))
    z=138*ramp(q,.35,.54)*(1-ramp(q,.78,.95))
    rect(c,246,-18,145,225,D);rect(c,250,187,136,9,'ADC6CD')
    box(c,246+z,-17,142,228,'F4BC56');box(c,257+z,-8,118,102,'345970')
    box(c,261+z,129,30,9,D)
    c.restore()
def detector(c,t,x,y,s=1):
    c.save();c.translate(x,y);c.scale(s,s)
    for d in [-1,1]:line(c,[(0,-158),(95*d,0)],'819EAE',20)
    box(c,-135,-12,270,24,'324A61')
    c.translate(0,-218);c.rotate(.54+.22*sin(t*.62))
    oval(c,0,24,178,81,'536E80');oval(c,0,-6,184,82,D);oval(c,0,-8,177,73,'A7CAD6')
    for j in range(6):oval(c,0,-8,164-j*22,61-j*9,'DDF7FF',.21)
    for d in [-1,1]:line(c,[(149*d,4),(0,-172)],'E4F5F5',6)
    dot(c,0,-172,18,R)
    for j in range(3):
        a=(t*.83+j/3)%1;c.new_path();c.arc(0,-170,24+a*130,-2.32,-.81);src(c,G,1-a);c.set_line_width(6);c.stroke()
    c.restore()
def wave(c,x,y,w,t,color=C,amp=1):
    pts=[]
    for i in range(201):
        p=i/200;xx=p*17+t*4
        pts.append((x+w*p,y+amp*sin(pi*p)*(30*sin(3*xx)+18*cos(6*xx)+8*sin(xx*8))))
    line(c,pts,color,5)
def school(c,t):
    wash(c,0,H,['AE825E','EECA91','986040'])
    for j in range(7):box(c,45+320*j,0,15,820,'87523A')
    for x in [52,310,1540]:window(c,x,165,224,448)
    box(c,558,120,1260,630,'653B2C');box(c,578,140,1220,588,'225759')
    for x in range(612,1792,52):rect(c,x,150,1,570,'CCEEE3',.08)
    for y in range(160,726,52):rect(c,590,y,1199,1,'CCEEE3',.08)
    box(c,544,724,1280,27,'D88E56')
    for i in range(3):box(c,1550+i*56,713,44,10,[F,'E7976B',C][i])
    rect(c,0,812,W,268,'AD7046')
    for x in range(-800,2750,190):line(c,[(960+.62*(x-960),812),(x,1080)],'714A3D',4)
    for y in (822,870,943,1051):box(c,0,y,W,8,'714A3D')
    for x in [184,594]:
        box(c,x,665,206,27,'9D512F')
        for j in [11,174]:box(c,x+j,692,18,151,'613724')
    for j in range(21):dot(c,60+(j*119+t*9)%1770,233+22*j+19*sin(t+j),3,F,.3)
def receiver(c,t):
    radio(c,t)
    for j in range(3):
        a=(t*.92+j/3)%1
        c.new_path();c.arc(1176,666,68+a*145,2.54,3.75);src(c,G,1-a);c.set_line_width(6);c.stroke()
def signal(c,t,q,k):
    skyroom(c,t)
    write(c,'BẢN TIN GIẢ TƯỞNG' if k==193 else 'TÍN HIỆU VÔ TUYẾN',1190,185,55,996,G)
    if k==193:
        i=0 if q<.26 else 1 if q<.47 else 2
        write(c,['TOKYO','JAKARTA','VIỆT NAM'][i],1190,332,92)
        for j in range(51):
            x=665+j*21;rect(c,x,465,3,20 if j%5 else 48,C)
        x=736+421*(ramp(q,.21,.26)+ramp(q,.42,.47))
        rect(c,x,443,9,108,R)
        wave(c,681,645,1030,t,C,1.58)
        for j in range(3):
            dot(c,736+j*421,792,35,D);ring(c,736+j*421,792,29,G if j==i else C,5)
            dot(c,736+j*421,792,13,G if j==i else C)
    else:
        for j,(tag,delay) in enumerate([('LÚC ĐẦU',2.48),('CÒN 48 GIỜ',2.2)]):
            if j and q<(.55 if k==145 else .12):continue
            y=407+j*295
            write(c,tag,853,y-88,37,390,C)
            if k!=145 or q>.69:write(c,str(delay).replace('.',',')+' giây',1520,y-88,43,380,G)
            for i in range(31):rect(c,695+i*32,y-48,2,98,C,.15)
            line(c,[(695,y),(1655,y)],C,2)
            for x in [695,695+320*delay]:
                line(c,[(x,y),(x+8,y-59),(x+14,y+44),(x+21,y-26),(x+30,y)],G,6)
            dot(c,695+t%3*320,y,9,F)
def laundry(c,t,reveal):
    line(c,[(789,297),(1068,336),(1314,340),(1764,274)],D,7)
    for x,y in [(1000,323),(1145,335),(1535,303)]:
        c.save();c.translate(x,y);c.rotate(sin(3*t+x)*.12);box(c,0,-15,13,50,'BA7044');c.restore()
    box(c,1280,693,246,148,'B55738');box(c,1264,660,275,46,'E9935E')
    for i in range(4):flowers(c,1290+i*68,621+16*sin(i),.95,80+i)
    if reveal:
        c.save();c.translate(1140,590);c.rotate(-.19+.035*sin(t*3))
        pts=[(-111,-127),(109,-127),(138,35),(14,63),(0,0),(-17,63),(-132,35)]
        poly(c,pts,G);line(c,pts+[pts[0]],D,7);box(c,-111,-127,219,34,'E69C24')
        for i in range(5):dot(c,75+12*cos(i*1.257),-56+12*sin(i*1.257),11,'E14B65')
        dot(c,75,-56,6,F);c.restore()
def team(c,t,u):
    j=min(2,int(u*3));p=u*3-j
    group=[(2,1,0),(3,4,7),(8,5,6)][j]
    for z,k in enumerate(group):
        x=645+491*z;y=439+12*sin(t*3+z)
        a=ramp(p,0,.126)*(1-ramp(p,.90,1))
        c.save();c.translate(x,y+66*(1-a));c.scale(.75+.25*a,.75+.25*a)
        if a<1:c.push_group()
        guest(c,k,0,0,1.21,t)
        write(c,names[k],0,363,40,425)
        if a<1:c.pop_group_to_source();c.paint_with_alpha(a)
        c.restore()
def rock(c,x,y,r,t):
    c.save();c.translate(x,y)
    for j,col in enumerate(['9AC3D9','72433C','CF542A','FFB042','FFE58A']):
        dot(c,0,0,r*[1,.95,.77,.51,.29][j],col)
    for j in range(32):
        a=j*tau/32+.03*t
        line(c,[(r*.80*cos(a),r*.80*sin(a)),(r*.91*cos(a+.11),r*.91*sin(a+.11))],'FFBB60',5,.53)
    c.restore()
def orbit(c,t,q,k):
    skyroom(c,t)
    if k==484:
        glow(c,1200,510,502,'FF6026',.65)
        for layer in [-1,1]:
            if layer==1:rock(c,1200,510,228,t)
            for i in range(124):
                a=t*(.26+.06*(i%3))+i*2.4
                if layer*sin(a)<0:continue
                r=307+i%17*13
                dot(c,1200+r*cos(a),510+.33*r*sin(a)-.16*r*cos(a),3+i%10,['FDB05A','C2573B','FFEFBB'][i%3])
        write(c,'SAU VA CHẠM?',1210,164,67,970,G)
    elif k==358:
        write(c,'VẬN TỐC BAN ĐẦU',1180,175,54,970,G)
        planet(c,1170,551,158,t*.16)
        ring(c,1170,551,290,'468AAB',4)
        a=-pi/2+t*.52
        for i in range(54):dot(c,1170+290*cos(a-i*.023),551+290*sin(a-i*.023),4,C,1-i/55)
        dot(c,1170+290*cos(a),551+290*sin(a),29,'E6E7DF')
        if q>.29:
            line(c,[(1170,261),(1170,387)],G,5)
            dot(c,1170,261+120*((t%2)*.5)**2,18,G)
            write(c,'Rơi thẳng',1530,337,32,304,G)
    elif k==307:
        write(c,'HAI NỬA QUÃNG ĐƯỜNG',1190,215,58,1150,G)
        for j,(hours,txt) in enumerate([(67.4,'67 giờ 24 phút'),(14.75,'14 giờ 45 phút')]):
            z=ramp(q,.07+.10*j,.28+.10*j)
            y=405+246*j;rect(c,713,y,1000,51,'213E60')
            rect(c,713,y,1000*hours/67.4*z,51,C if not j else G)
            if z>.8:write(c,txt,935,y-60,41,450)
        for i in range(11):
            x=698+10*i*i
            dot(c,x,812,6+i*.7,G,.74)
        glow(c,698+1000*((t*.42)%1)**2,812,76,F,.38)
    elif k==285:
        for i in [0,1]:
            x=913+i*583
            box(c,x-265,224,530,532,'25577A');rect(c,x-258,231,516,518,'09192C')
            planet(c,x,491,111 if not i else 111+109*ramp(q,.11,.43),t*.21)
            write(c,['Lúc đầu','Hiện tại'][i],x,827,45,470)
        write(c,'CÙNG TIÊU CỰ',1200,155,56,900,G)
    else:
        h={103:82,410:4.533,434:1,458:1/6}[k]
        d=countdown(h)['distance_km']
        r={103:133,410:181,434:215,458:240}[k]
        gap=(355-24*q if k==103 else 351-31*q if k==410 else 314-20*q if k==434 else 352-112*ramp(q,.17,.47))
        for sign in [-1,1]:
            x=1195+sign*gap
            if k==434:
                c.save();c.translate(x,515);c.scale(1+.19*q,1-.13*q)
                rock(c,0,0,r,t);c.restore()
                ring(c,x,515,r,C,3)
            else:planet(c,x,515,r,t*.17+sign*6)
        if k==458 and q>.47:
            glow(c,1195,515,120+200*ramp(q,.47,.85),'FFAE4D',.87)
            for i in range(56):
                a=i*2.4;r1=(q-.47)*(240+i%9*105)
                dot(c,1195+r1*cos(a),515+r1*sin(a),3+i%6,G)
        write(c,'MÔ HÌNH HAI VẬT' if k==103 else 'MÔ HÌNH LÝ TƯỞNG',1195,175,55,1100,G)
        val={103:'384.400 km',410:'96.000 km',434:'40.000 km',458:'18.700 km'}[k]
        if k==458 and q>.47:val='Tiếp xúc  ·  11 km/s'
        if k==434 and q<.61:val='Biến dạng minh họa'
        write(c,val,1195,847,61,1050)
        if k==103:
            line(c,[(1195,322),(1195,690)],G,3);dot(c,1195,515,10,G)
def interior(c,t,k,q,li):
    school(c,t)
    if k==330:
        write(c,'VÌ SAO MẶT TRĂNG KHÔNG RƠI?',1180,228,54,1100)
        for j in range(3):
            x0=770;y0=330
            if j>0 and q<j*.19:continue
            stop=min(1,(t%3)/1.97)
            pts=[(x0+j*201*(i/50),y0+293*(i/50)**2) for i in range(51)]
            line(c,pts,[F,C,G][j],4,.67)
            dot(c,x0+j*201*stop,y0+293*stop**2,23,[F,C,G][j])
        line(c,[(654,652),(1703,652)],F,4)
    elif k==240:
        box(c,965,191,410,657,D);box(c,984,220,373,571,'E2F2E9')
        box(c,984,218,373,86,'26768B');text(c,'Gia đình',1170,256,38,330)
        for i in range(3):
            if q<.11*i:continue
            y=330+i*125;dot(c,1033,y+30,26,['E9AB5E','C4515A','5E8C97'][i])
            rect(c,1073,y,255,68,'AEDADB')
            for j in range(2):rect(c,1088,y+17+23*j,181-j*51,8,'437E8F')
        if li>=2 and q>.88:text(c,'SpaceX?',1169,728,51,342,D)
        dot(c,1168,820,15,'AABBD2')
    elif k==259:
        if li>=1:write(c,'BAY ĐI ĐÂU?',1190,234,75,1060,G)
        for j,label in enumerate(['Tàu sẵn sàng','Điểm đến','Duy trì sự sống']):
            if j>li:continue
            x=819+j*362
            ring(c,x,440,99,C,5);text(c,'?',x,440,106,160,G)
            text(c,label,x,621,35,334)
        if li>=3:
            c.save();c.translate(635,625);c.scale(.51,.51);coach(c,t,1);c.restore()
    elif k==125:
        write(c,'HAI KHỐI LƯỢNG BẰNG NHAU',1190,220,52,1100)
        line(c,[(1190,333),(1190,689)],F,4)
        for d in [-1,1]:
            x=1190+d*(407-284*smooth((1-cos(.94*t))/2))
            box(c,x-80,426,160,137,'DA9752')
            line(c,[(x-79,426),(x+74,554)],'99612F',11)
            box(c,x-105,563,210,28,'9CB9C2')
            for dx in [-68,68]:wheel(c,x+dx,616,30,t*d)
            line(c,[(x,398),(x-d*83,398)],G,7)
            poly(c,[(x-d*83,380),(x-d*106,398),(x-d*83,416)],G)
    else:
        write(c,'TRẠM TIẾP SÓNG' if k==385 else 'BẢN GHI  •  6 GIỜ TRƯỚC',1180,236,47,1050,G)
        wave(c,685,405,980,t,C,1.34)
        if k==385 and q>.22:write(c,'0,67 giây',1165,566,58,640)
        box(c,838,782,773,57,'754636');box(c,851,837,741,122,'A36B3D')
        c.save();c.translate(-82,34);receiver(c,t);c.restore()
        line(c,[(894,753),(894,591)],D,14);box(c,835,756,119,20,D)
        oval(c,894,588,49,77,D);oval(c,894,583,42,65,'A0BEC0')
        for j in range(-3,4):line(c,[(865,583+12*j),(923,583+12*j)],D,5)
        dot(c,894,681,8,R);glow(c,894,681,31,R,.56+.27*sin(5*t))
def scene(k,t,q,li,f,sub):
    s,c=surface()
    x,y,h=368,884,508
    aim=(1150,419)
    tag=''
    pose='think'
    if k in (0,15,37,50,60,82,217,530):
        x=593;h=520
        if k==15 and li:
            skyroom(c,t);x=254;h=443;pose='look_back'
            team(c,t,(2*f if li==1 else 2+f)/3)
        else:
            world(c,t,3 if k in (217,530) else 1,q)
            details(c,t)
            x=666
            if k in (0,50,60,15):
                receiver(c,t)
                if k==0:
                    pose=['look_back','idea','shock','think'][li]
                    for j in range(2):
                        dot(c,1254+43*j,667,10,D);dot(c,1254+43*j,667,7,'8BF58E' if t%4.2>j*2.2 else '54777B')
                if k==15:pose='look_back';aim=(1043,230)
                if k==50:pose='point'
            if k in (60,530) and (k==530 or li>=3):
                if k==60:
                    world(c,t,1,q);details(c,t)
                laundry(c,t,k==530 and li==3 and f>.64)
                pose='shock' if k==60 else 'look_back'
            if k==37:
                coach(c,t,q);x=473;pose='point'
                if li and (f>.66 or li==2):write(c,'16 CHỖ' if li==1 or f<.53 else '16 CHỖ   /   37 NGƯỜI',1300,302,64,965,G)
            if k==82:
                detector(c,t,1292,807,1.22);pose='look_back';tag='Tiếp sóng đài thiên văn'
            if k==217:
                tag='Bến tàu  •  Giả tưởng'
                box(c,1370,318,111,590,'835236')
                for j in range(16):rect(c,1370,364+j*31,87 if j%4==0 else 44,9,F)
                z=734-203*smooth(q)
                for i in range(4):
                    pts=[(912+j*18,z+54*i+11*sin(.33*j+t*2+i)) for j in range(60)]
                    poly(c,pts+[(1960,934),(912,934)],['4696A5','387687','215976','174565'][i])
                    line(c,pts,'ABDEDC',5)
                if li==1 and f>.55:write(c,'LỰC GÂY TRIỀU  ×81',1226,217,48,907,G)
                pose='brace'
    elif k in (145,168,193):
        signal(c,t,([.05,.32,.61,.83][li]+.14*f) if k==193 else q,k)
        pose='look_back' if k==193 else 'point'
        if k==193:tag=''
        if k==168 and li>=2:
            write(c,'NASA  •  Mô phỏng',1209,876,38,850)
    elif k in (103,285,307,358,410,434,458,484):
        orbit(c,t,q,k)
        pose={103:'point',285:'magnify',307:'idea',358:'point',410:'look_back',434:'shiver',458:'brace',484:'think'}[k]
        if k==410 and li>=2:
            write(c,'Điện   ·   Ăng-ten   ·   Đường truyền',1200,273,36,930)
        if k==458 and q>.44:aim=(1195,515)
    else:
        interior(c,t,k,q,li)
        pose={125:'point',240:'think',259:'idea',330:'point',385:'idea' if li==3 else 'look_back',510:'think',548:'look_back'}[k]
        if k==259:tag='Giả định của Cục Lạ'
        if k in (510,548):x=497;h=590;aim=(893,588)
    # A slow camera push settles at sentence boundaries.
    zoom=1+(.042 if k!=15 else .013)*sin(pi*q)**2
    if zoom>1.0001:
        old=s;s,c=surface();c.save();c.translate(960,540);c.scale(zoom,zoom);c.set_source_surface(old,-960,-540);c.paint();c.restore()
        x=960+(x-960)*zoom;h*=zoom;y=540+(y-540)*zoom
    b=dict(beat_id=f'b{k:03}',pose=pose,place='ridge',performance=dict(fmt='long',layout='longform_full_v1',hit=.38,role='explain',energy=.48,duration=4,intent='explain',seed=19+k,turn_style='grounded_quarter',tilt=.068*sin(t*1.86),blinks=[.18,.77]))
    a=presence15.direct_actor(c,b,t,.5-.5*cos(t*1.16),x,y,h,0,1,target=(aim[0]+86*sin(2*t),aim[1]+84*sin(.94*t)))
    light16.apply(c,a,b,light16.Key((1250,362),rgb('FFF2C1'),.85,.11),0)
    a.paint(c)
    return s,tag
