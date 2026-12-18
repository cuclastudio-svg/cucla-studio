"""Reusable coastal city, science diagrams and original superhero team for Cục Lạ."""
import math
import cairocffi as ca
from ink import rect,dot,poly,line,label,src,smooth
import earth, cast41
W,H=1080,1920
N='0B1220';Y='FFC700';C='4CC9FF';WHITE='FFF5E5'
def gradient(c,top,bottom):
    g=ca.LinearGradient(0,0,0,H)
    for p,col in [(0,top),(1,bottom)]:
        g.add_color_stop_rgb(p,*[int(col[i:i+2],16)/255 for i in (0,2,4)])
    c.set_source(g);c.paint()
def globe(c,x,y,r,t,stretch=1):
    c.save();c.translate(x,y);c.scale(r/earth.R*stretch,r/earth.R)
    earth._globe(c,t)
    c.restore()
def stars(c,t):
    for i in range(55):
        dot(c,80+(i*197)%920,260+(i*149)%820,1.7+i%3,'C4E7FF',.45+.24*math.sin(t*2+i))
def card(c,x,y,w,h,color=N):
    rect(c,x,y,w,h,color,.96)
    line(c,[(x,y+h),(x,y),(x+w,y),(x+w,y+h),(x,y+h)],'4A6488',4)
def txt(c,s,x,y,sz=48,col=WHITE,lim=760,align='m'):
    # Font tiêu đề của kênh cho mọi chữ trong cảnh (phụ đề mới dùng Inter).
    return label(c,s,x,y,sz,col,'black',lim,align)
def title(c,s,x,y,sz=66,col=Y,lim=820):
    return label(c,s,x,y,sz,col,'black',lim,'m')
def house(c,t,flood=False,u=0,rich=False):
    gradient(c,'528EB4','F5DBA9')
    # Same coastal house, door and road geography throughout.
    rect(c,0,960,W,960,'8D9A85')
    poly(c,[(0,1110),(1080,1070),(1080,1920),(0,1920)],'43515D')
    for j in range(8):
        x=j*155-20; h=105+(j*67)%190
        rect(c,x,980-h,120,h,'647D83')
        rect(c,x+18,1000-h,22,36,'B2CBD1')
    rect(c,65,800,365,410,'E5CC9F')
    poly(c,[(28,805),(246,640),(476,805)],'7E4D42')
    rect(c,145,940,112,270,'485866')
    rect(c,281,906,108,112,'8AC6DB')
    line(c,[(335,906),(335,1018)],'E5CC9F',7)
    rect(c,52,1204,405,74,'E6D7B8')
    if rich:
        coastal_road(c)
        if flood:
            coastal_water(c,t,u)
    else:
        for j in range(5):
            x=480+j*130
            line(c,[(x,1530),(x+60,1530)],'DFD8B5',8,.8)
    if flood and not rich:
        level=1320-100*smooth(u)
        c.save();c.rectangle(460,level,620,1920-level);c.clip()
        rect(c,460,level,620,1920-level,'3285A7',.93)
        for j in range(22):
            x=485+(j*147+int(t*32))%580;y=level+10+(j*43)%540
            line(c,[(x,y),(x+35,y-3),(x+77,y)],'9FE3F0',4,.66)
        c.restore()
def coastal_road(c):
    """Layered perspective road: fixed geometry and deterministic asphalt grain."""
    c.save()
    # Keep the house platform untouched. Road begins beyond its doorstep.
    c.rectangle(0,1278,W,H-1278);c.clip()
    g=ca.LinearGradient(0,1278,0,H)
    g.add_color_stop_rgb(0,.30,.34,.37)
    g.add_color_stop_rgb(1,.20,.24,.28)
    c.set_source(g);c.paint()
    # Curb and sidewalk recede towards a vanishing point on the right.
    poly(c,[(0,1278),(1080,1278),(1080,1340),(0,1450)],'A59D8D')
    poly(c,[(0,1440),(1080,1330),(1080,1346),(0,1471)],'77796F')
    line(c,[(0,1450),(1080,1340)],'D7CDB7',5,.9)
    for j in range(11):
        x=j*112
        line(c,[(x,1278),(x-30,1449-x*.102)],'777D76',2,.55)
    # Broken road center line follows perspective, not a horizontal ruler.
    for j in range(7):
        q=j/7; r=(j+.62)/7
        def mid(k): return (1080-1170*k,1394+440*k)
        x,y=mid(q); xx,yy=mid(r)
        line(c,[(x,y),(xx,yy)],'D7C99C',3+9*q,.85)
    # Stable grain, cracks and repair marks; no flickering random texture.
    for j in range(390):
        x=(j*193+37)%1080;y=1478+(j*127)%442
        dot(c,x,y,.6+(j%4)*.33,'B2BAB5' if j%3==0 else '111C25',.20)
    for j in range(8):
        x=80+(j*137)%930;y=1510+(j*89)%350
        line(c,[(x,y),(x+18,y-8),(x+39,y+1),(x+60,y-11)],'202D36',2,.45)
    c.restore()

def coastal_water(c,t,u):
    """Animated advancing flood with curved wave bands and foam; dry mascot platform."""
    # Water advances from the right/foreground toward the doorstep, never
    # crosses the dry platform at x<457,y<1280.
    front=1320-94*smooth(u)
    def edge(x):
        return front+25*math.sin(x*.009-t*2.4)+12*math.sin(x*.021+t*1.6)+max(0,660-x)*.21
    xs=list(range(458,1081,8))+[1080]
    c.save()
    c.move_to(xs[0],edge(xs[0]))
    for x in xs[1:]:c.line_to(x,edge(x))
    c.line_to(1080,H);c.line_to(458,H);c.close_path();c.clip()
    g=ca.LinearGradient(0,front,0,H)
    for p,col in [(0,(.25,.56,.65,.78)),(.28,(.13,.43,.57,.88)),(1,(.06,.26,.40,.96))]:
        g.add_color_stop_rgba(p,*col)
    c.set_source(g);c.paint()
    # Perspective wave ridges: curved trough, broad crest, thin bright edge.
    for j in range(10):
        y0=front+52+j*62+(t*25)%62
        amp=5+j*1.7
        pts=[(x,y0+amp*math.sin(x*.016-t*3+j*.85)+amp*.32*math.sin(x*.036+t*1.8)) for x in range(454,1093,12)]
        poly(c,pts+[(x,y+12+j*1.6) for x,y in reversed(pts)],'145675',.44)
        poly(c,[(x,y-8-j*.7) for x,y in pts]+list(reversed(pts)),'69B7CD',.40)
        line(c,pts,'B1E5E9',2.1+j*.19,.55)
        # Irregular broken foam segments, moving with the waves.
        for k in range(3):
            x=470+((j*137+k*213+t*38)%545)
            y=y0+amp*math.sin(x*.016-t*3+j*.85)+amp*.32*math.sin(x*.036+t*1.8)
            line(c,[(x,y),(x+13,y-2),(x+26,y+1)],'E2F6EE',2,.65)
    # Reflected sky highlights elongated across the surface.
    for j in range(26):
        x=485+((j*113+t*17)%535);y=front+90+(j*71)%530
        line(c,[(x,y),(x+15+j%12,y-2),(x+42+j%22,y)],'D3E6D1',2,.18+.10*math.sin(t*2+j))
    c.restore()
    # Front breaking over the curb: continuous leading edge + scattered foam.
    pts=[(x,edge(x)) for x in xs]
    line(c,pts,'B4E3DE',7,.90)
    line(c,[(x,y+9) for x,y in pts],'E7F6E8',3,.85)
    for j in range(38):
        x=465+((j*83+t*32)%600);y=edge(x)+8+(j*19)%35
        dot(c,x,y,1.8+j%4,'EDF6DE',.52)

def room(c,t):
    gradient(c,'C5D6DF','F3D9AE')
    rect(c,0,1170,W,750,'8A7762')
    rect(c,76,520,300,300,'D5EBEE');rect(c,95,540,262,260,'79ABC7')
    line(c,[(225,540),(225,800)],'F6E5C3',9)
    rect(c,670,830,320,380,'665B59')
    rect(c,685,850,290,180,'394A60')
    rect(c,0,1204,W,76,'E2CAA0')
def phone(c,x,y,kind,u,t):
    card(c,x-190,y-270,380,540,'152439')
    rect(c,x-166,y-232,332,458,'E5EAF2')
    dot(c,x,y+244,12,'8595A5')
    if kind=='social':
        for j,(s,col) in enumerate([('TRÁI ĐẤT GỐC?',N),('BÊN TÔI MỚI GỐC!', '2D3A7A'),('ỦA?', 'B54848')]):
            yy=y-150+j*115;dot(c,x-130,yy,18,col)
            txt(c,s,x-100,yy,27,col,250,'l')
    elif kind=='leave':
        title(c,'LỊCH',x,y-135,45,N,270)
        for j in range(21):
            xx=x-116+j%7*38;yy=y-55+j//7*48
            rect(c,xx,yy,29,32,Y if j==11 else 'B5C6D6')
        txt(c,'NGHỈ LÀM?',x,y+145,33,N,285)
    elif kind=='mars':
        dot(c,x,y-110,65,'CE7557');title(c,'SAO HỎA',x,y+2,40,N,280)
        rect(c,x-142,y+68,284,58,'B54848');txt(c,'CHƯA MỞ BÁN',x,y+98,25,WHITE,260)
    else:
        for j in range(3):
            poly(c,[(x-120+j*110,y+100),(x-100+j*110,y-75),(x-67+j*110,y-125),(x-35+j*110,y-75),(x-15+j*110,y+100)],'26374F')
            dot(c,x-67+j*110,y-155,28,'26374F')
        txt(c,'SIÊU ANH HÙNG?',x,y+165,29,N,290)
def screen(c,t,u,mode):
    card(c,410,495,540,525)
    for j in range(2):
        x=440+j*250;rect(c,x,535,230,275,'2D3A7A')
        globe(c,x+115,620,58,t*.35+j)
        for q in range(3):
            dot(c,x+48+q*65,748,21,'D3BD9E')
            rect(c,x+23+q*65,772,50,26,'536B83')
        if mode:
            txt(c,'!',x+115,860,75,Y,100)
    txt(c,'HỌP KHẨN',680,955,40,WHITE,470)
def orbit(c,t,u,i):
    gradient(c,'0B1220','23375D');stars(c,t)
    gap=340
    if i==2: gap=410-90*smooth(u)
    if i==13: gap=270-55*smooth(u)
    if i in (14,17):gap=210-100*smooth(u)
    if i==14 and u>.70:
        k=smooth((u-.70)/.30)
        # Late cut: cooling remnant, with molten patches and orbiting debris.
        dot(c,680,740,150+25*k,'C85D43')
        for j in range(7):
            a=j*2.399+t*.05
            dot(c,680+92*math.cos(a),740+92*math.sin(a),25+j*3,'FFB66D',.85)
        dot(c,646,711,55,'FFD18B',.65)
        for j in range(24):
            a=j*2.399
            r=160+120*k+10*(j%5)
            dot(c,680+r*math.cos(a),740+r*math.sin(a),3+j%8,'EFA269',1-.5*k)
    else:
        r=108
        stretch=1+.15*smooth(u) if i==13 else 1
        globe(c,680-gap/2,740,r,t*.2,stretch)
        globe(c,680+gap/2,740,r,t*.2+3,stretch)
        if gap>2*r:
            line(c,[(680-gap/2+r,740),(680+gap/2-r,740)],Y,5,.9)
    rect(c,0,1205,W,715,'23344D')

def hero(c,x,y,h,t,kind):
    # Original costumes, distinct shapes and abilities. Feet rest on rooftop.
    c.save();c.translate(x,y);c.scale(h/300,h/300)
    palette=[('344C81','52E6F0'),('6B3159','EBC975'),('376D65','C4F1B5'),('544579','C29BFF'),('895B3D','FFE4A0')]
    base,accent=palette[kind]
    sway=4*math.sin(t*3+kind)
    poly(c,[(-32,-224),(35,-224),(83+sway,-45),(0,-65),(-64,-32)],base,.78)
    for side in (-1,1):
        line(c,[(side*20,-130),(side*32,-62),(side*36,-12)],N,31)
        line(c,[(side*20,-130),(side*32,-62),(side*36,-12)],base,22)
        rect(c,side*36-20,-20,40,20,N)
    poly(c,[(-43,-222),(43,-222),(32,-135),(-32,-135)],N)
    poly(c,[(-35,-216),(35,-216),(25,-140),(-25,-140)],base)
    poly(c,[(0,-204),(17,-185),(0,-166),(-17,-185)],accent)
    for side in (-1,1):
        line(c,[(side*38,-212),(side*65,-174),(side*72,-138+7*math.sin(t*4+kind))],N,24)
        line(c,[(side*38,-212),(side*65,-174),(side*72,-138+7*math.sin(t*4+kind))],base,16)
    dot(c,0,-254,32,N);dot(c,0,-254,26,base)
    poly(c,[(-23,-260),(22,-260),(16,-249),(-18,-249)],accent)
    if kind==0:
        for side in (-1,1):
            dot(c,side*74,-139,21,accent,.20);dot(c,side*74,-139,10,accent)
    elif kind==1:
        # Angular protective energy field, not a branded shield.
        poly(c,[(-96,-210),(-52,-235),(-8,-210),(-8,-145),(-52,-112),(-96,-145)],accent,.60)
        line(c,[(-96,-210),(-52,-235),(-8,-210),(-8,-145),(-52,-112),(-96,-145),(-96,-210)],WHITE,4,.8)
    elif kind==2:
        for k in range(3):line(c,[(58,-149-k*9),(110,-169-k*12)],accent,4,.75)
    elif kind==3:
        for j in range(7):
            a=j*math.tau/7+t;dot(c,72+25*math.cos(a),-139+25*math.sin(a),4,accent)
    else:
        line(c,[(75,-207),(75,-26)],N,12);line(c,[(75,-207),(75,-26)],accent,5)
        poly(c,[(75,-244),(91,-217),(75,-188),(59,-217)],accent)
    c.restore()
def superhero_rooftop(c,u,t):
    gradient(c,'101A39','D59A72')
    for j in range(17):
        x=j*75-40;h=120+(j*131)%340
        rect(c,x,1050-h,68,h,'27354D')
        for k in range(4):
            rect(c,x+13,1060-h+25+k*45,14,12,'E8AD64',.55)
    # Broken sky represented as an original luminous rift, not a film asset.
    for width,col,alpha in [(78,'A0B7FF',.12),(35,'A0B7FF',.30),(9,'F7E7CF',.88)]:
        line(c,[(730,390),(680,460),(760,505),(701,570),(820,650)],col,width,alpha)
    poly(c,[(0,1120),(1080,1060),(1080,1920),(0,1920)],'27364C')
    for j,(x,y,h) in enumerate([(478,1035,265),(620,1050,320),(780,1058,345),(920,1070,285),(835,850,215)]):
        hero(c,x,y- (40+20*math.sin(t*3) if j==4 else 0),h,t,j)
    for j in range(28):
        x=415+(j*73+t*34)%620;y=490+(j*97)%530
        dot(c,x,y,2+j%4,'FFC98B',.55)
    rect(c,0,1245,1080,675,'25374D')
def emergency_news(c,t,u,rich=False):
    house(c,t,rich=rich)
    card(c,420,500,540,505)
    for i,(s,col) in enumerate([('NASA','4666AB'),('LIÊN HỢP QUỐC','438997')]):
        rect(c,448,540+i*175,484,145,col)
        globe(c,505,610+i*175,37,t*.15)
        txt(c,s,720,610+i*175,40,WHITE,340)
    txt(c,'TIN KHẨN',690,952,38,Y,400)
def prepare(beats,fmt):
    if fmt!='short':raise ValueError('Portrait only')
def back(c,b,u,t):
    i=b['shot']
    rich=b.get('environment_style')=='coastal_v2'
    if i=='heroes':superhero_rooftop(c,u,t)
    elif i=='news':
        if u<.48:emergency_news(c,t,u,rich)
        else:
            house(c,t,rich=rich)
            globe(c,745,545,160,t*.16)
            phone(c,744,865,'social',smooth((u-.48)/.52),t)
    elif i in ('wake','reveal','social','leave','flood'):
        house(c,t,i=='flood',u,rich)
        globe(c,745,545,{'wake':105,'reveal':140,'social':160,'leave':170,'flood':185}[i]+12*smooth(u),t*.16)
    elif i in ('meeting','proposal','mirror','mars','clock','end'):
        room(c,t)
    else:orbit(c,t,u,{'approach':2,'tide':6,'energy':11,'deform':13,'impact':14,'reflect':15,'telescope':16,'collision':17}.get(i,14))
def scene(c,b,u,t):
    i=b['shot']
    if i=='social':phone(c,744,865,'social',u,t)
    elif i=='leave':phone(c,744,865,'leave',u,t)
    elif i=='flood':
        card(c,344,1080,112,120,'BF8A48');line(c,[(370,1080),(370,1050),(418,1050),(418,1080)],N,8)
    elif i in ('meeting','proposal','mirror'):screen(c,t,u,i!='meeting')
    elif i=='mars':phone(c,740,850,'mars',u,t)
    elif i=='tide':
        card(c,385,475,560,560)
        globe(c,520,700,85,t*.2)
        line(c,[(608,700),(810,700)],WHITE,4)
        if u<.38:dot(c,835,700,24,'A9BAC8')
        else:
            globe(c,835,700,85,t*.2)
            title(c,'81×',670,875,94,Y,350)
            txt(c,'LỰC GÂY THỦY TRIỀU',670,966,33,WHITE,520)
    elif i=='energy':
        card(c,390,490,555,530)
        title(c,'QUY MÔ NĂNG LƯỢNG',665,560,40,Y,500)
        rect(c,450,670,22,50,C);txt(c,'KHO VŨ KHÍ',665,735,32,WHITE,400)
        rect(c,450,810,430*smooth(u),50,'E97559')
        txt(c,'VA CHẠM HÀNH TINH',670,920,32,WHITE,480)
    elif i=='telescope':
        c.save();c.translate(740,800);c.rotate(-.55)
        rect(c,-145,-40,280,80,'9DB3C5');rect(c,90,-54,64,108,'506981')
        line(c,[(0,40),(0,160),(-90,265),(0,160),(90,265)],'BACAD6',15);c.restore()
    elif i in ('clock','end'):
        card(c,605,715,310,225,'273B53')
        txt(c,'07:00' if i=='clock' else '— — : — —',760,825,70,Y if i=='clock' else '8799A7',270)
    elif i=='reflect':txt(c,'…',730,790,100,WHITE,260)
    # Tiêu đề tự đổi màu theo độ sáng nền (stage14 + road35.ui), không phủ dải nền cố định.
    if b.get('continuity'):
        # New schema: vary the presenter composition in context; legacy geometry unchanged.
        if i in ('reflect','end'): return 455,1248,560,(760,825)
        if i in ('wake','flood','heroes'): return 265,1248,435,(730,545)
        if i in ('impact','collision','deform'): return 335,1275,465,(720,720)
        if i in ('leave','mars','clock'): return 315,1248,520,(740,850)
    return 275,1248,490,(730,720)
def shoes(b,u):return None
def cover_background(c, t):
    gradient(c,'71B3D0','D8B887')
    globe(c,705,1000,310,t*.2)
    globe(c,330,1130,205,t*.2+3)
    rect(c,0,1570,1080,350,'26374D')


def cover_art(c, t):
    # Preserve legacy cover rendering for historical episodes.
    import cast41
    cover_background(c, t)
    cast41.draw(c,'look_back',t,.08,300,1640,540,0,.8,acting={'gaze_y':-.5})
