"""Original 2D oxygen pilot. Offline native portrait; plan review is not publication approval."""
import os,sys,math,json,hashlib,subprocess,wave,pathlib,functools,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageChops,ImageStat
import branding as brand
import centered_layout as layout
import mascot_studio as rig
from fontTools.ttLib import TTFont
ROOT=pathlib.Path(__file__).resolve().parent
W,H,FPS=1080,1920,30
INK='#101C31';NAVY='#192847';CREAM='#FFF5E5';PAPER='#ECE9DF';GOLD='#FFC700';BLUE='#2D6DA6';TEAL='#68BBAA';RED='#E96A59';CYAN='#86D9ED'
ROWS=[
('hook',3,'5 GIÂY MẤT OXY?','Nếu oxy trong không khí biến mất trong 5 giây?','hook','space','earth','wide','hit',.65,[]),
('air',5,'21% KHÔNG KHÍ','Không khí khô có gần 21% oxy phân tử, còn chủ yếu là nitơ.','explain','paper','gas particles','macro','tick',1.2,['noaa']),
('scope',5,'CHỈ OXY PHÂN TỬ','Giả sử chỉ O₂ trong khí quyển biến mất; nước và vật liệu giữ nguyên.','explain','paper','molecules','close','reveal',1.1,['noaa','water']),
('pressure',5,'ÁP SUẤT GIẢM','Nếu thể tích và nhiệt độ chưa đổi, áp suất ngay lúc đó giảm khoảng 21%.','explain','lab','pressure gauge','medium','click',1.1,['ideal','noaa']),
('lungs',6,'KHÔNG CÒN OXY ĐỂ THỞ','Phổi không nhận thêm oxy từ không khí; trao đổi khí bị ảnh hưởng ngay.','explain','anatomy','lungs','cutaway','air',1.1,['gas']),
('blood',5,'CƠ THỂ CÒN OXY','Oxy sẵn có trong máu không biến mất theo giả định. Không thể nói ai cũng chết sau 5 giây.','explain','anatomy','blood vessel','macro','pulse',1.0,['gas','faa']),
('fire',5,'NGỌN LỬA TẮT','Lửa thông thường phụ thuộc vào oxy không khí sẽ mất nguồn chất oxy hóa.','explain','night','candle','close','hush',1.3,['noaa']),
('engine',5,'ĐỘNG CƠ BỊ GIÁN ĐOẠN','Động cơ đốt trong lấy oxy từ không khí sẽ mất điều kiện cháy bình thường.','explain','lab','engine piston','cutaway','clank',1.3,['engine','noaa']),
('sky',5,'BẦU TRỜI KHÔNG BIẾN MẤT','Nitơ vẫn còn tán xạ ánh sáng. Không thể kết luận bầu trời chuyển đen.','explain','outdoor','sky scattering','wide','air',1.0,['sky','noaa']),
('water',5,'NƯỚC VẪN LÀ NƯỚC','Oxy liên kết trong phân tử nước không thuộc phạm vi giả định.','explain','ocean','water drop','macro','water',1.1,['water']),
('return',5,'SAU 5 GIÂY','Giả sử oxy khí quyển quay lại; điều đó không đảm bảo mọi hệ thống tự phục hồi.','explain','city','return particles','wide','reveal',1.1,['gas','noaa']),
('limits',5,'ĐỪNG ĐOÁN QUÁ XA','Hệ quả thực tế còn tùy cơ chế biến mất và quay lại; đây là mô hình tư duy.','resolution','paper','research notes','medium','tick',1.2,[]),
('ending',4,'CỤC LẠ HỎI TIẾP','Một thay đổi nhỏ trong không khí có thể kéo theo nhiều hệ quả.','conclusion','space','mascot question','close','chime',1.2,[])]
SOURCES={'ideal':'https://openstax.org/books/chemistry-2e/pages/9-2-relating-pressure-volume-amount-and-temperature-the-ideal-gas-law','water':'https://www.usgs.gov/water-science-school/science/water-universal-solvent','engine':'https://www.energy.gov/cmei/vehicles/articles/internal-combustion-engine-basics','noaa':'https://www.noaa.gov/jetstream/atmosphere','gas':'https://openstax.org/books/anatomy-and-physiology-2e/pages/22-4-gas-exchange','faa':'https://www.faa.gov/pilots/training/airman_education/topics_of_interest/hypoxia','sky':'https://www.nesdis.noaa.gov/about/k-12-education/atmosphere/why-the-sky-blue'}
# Essential regions (normalized canvas), not full-scene backgrounds. Only portrait renderer implemented.
ACTOR={r[0] for r in ROWS}
def plan():
    out=[];start=0
    for k,d,title,line,purpose,world,subject,framing,sfx,at,refs in ROWS:
        has=k in ACTOR
        boxes={'watermark':[.09,.11,.31,.145],'title':[.21,.16,.79,.255],'subject':[.21,.27,.79,.575],'footer':[.21,.69,.79,.755]}
        if has:boxes['mascot']=[.37,.58,.63,.685]
        long={'watermark':[.05,.04,.21,.09],'title':[.06,.13,.48,.27],'subject':[.51,.14,.94,.83],'footer':[.06,.85,.94,.94]}
        if has:long['mascot']=[.07,.35,.44,.81]
        out.append(dict(id=k,start=start,end=start+d,purpose=purpose,narration=line,claim_refs=refs,title=title,visual=dict(world=world,subject=subject,framing=framing,layout=k,background='single',template=k,mascot='full' if has else 'none',boxes={'short':boxes,'long':long}),motion=dict(mode='action',keys=[0,at,min(d-.1,at+1.7)],curve='smoothstep',settle=True,actor_action='reaction' if has else None),events={'beat':at},sfx=[dict(event='beat',at=at,duration=.4,kind=sfx,license='original')]))
        start+=d
    return dict(title='Nếu oxy trong khí quyển biến mất trong 5 giây?',sources=SOURCES,assumptions='Chỉ oxy phân tử trong khí quyển biến mất 5 giây; oxy đã hòa tan hoặc liên kết giữ nguyên; tại thời điểm ban đầu nhiệt độ và thể tích chưa đổi. Không dự đoán thiệt hại định lượng.',shots=out,audio=dict(target_lufs=-15,true_peak_max=-1.5,separate_stems=True,narration=False,ducking=False,music=[dict(start=0,end=14,kind='music',mood='curiosity',license='original'),dict(start=14,end=44,kind='music',mood='tension',license='original'),dict(start=44,end=start,kind='music',mood='resolution',license='original')]))
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def ease(t,a,b):return smooth((t-a)/(b-a))
@functools.lru_cache(None)
def font(n):return layout.font(n)
def txt(d,x,y,s,n=40,c=INK,anchor='mm',limit=720):
    while d.textlength(s,font=font(n))>limit and n>17:n-=1
    if d.textlength(s,font=font(n))>limit:raise ValueError(s)
    d.text((x,y),s,font=font(n),fill=c,anchor=anchor)
def circ(d,x,y,r,c,o=None,w=1):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=o,width=w)
def arrow(d,x,y,X,Y,c=BLUE,w=7):
    d.line((x,y,X,Y),fill=c,width=w);a=math.atan2(Y-y,X-x);d.polygon([(X,Y),(X-23*math.cos(a-.55),Y-23*math.sin(a-.55)),(X-23*math.cos(a+.55),Y-23*math.sin(a+.55))],fill=c)
def wrap(s,maxchar=23):
    lines=['']
    for word in s.split():
        z=(lines[-1]+' '+word).strip()
        if len(z)>maxchar and lines[-1]:lines.append(word)
        else:lines[-1]=z
    return lines
@functools.lru_cache(None)
def base(k):
    dark=k in ('hook','fire','ending','blood');im=Image.new('RGB',(W,H),NAVY if dark else PAPER);d=ImageDraw.Draw(im)
    if k in ('hook','ending'):
        for i in range(70):circ(d,(i*173+39)%W,(i*263+29)%H,1+i%3,'#637B9C')
        d.ellipse((-320,420,1370,1540),outline='#30496F',width=3)
    elif k in ('air','scope','limits','pressure','engine','lungs'):
        for x in range(0,W,48):d.line((x,0,x,H),fill='#D7D4C8',width=1)
        for y in range(0,H,48):d.line((0,y,W,y),fill='#D7D4C8',width=1)
    elif k=='sky':
        d.rectangle((0,0,W,H),fill='#C5E5EF');d.polygon([(0,1240),(180,1080),(340,1190),(570,1020),(800,1120),(1080,980),(1080,H),(0,H)],fill='#8EB9B1')
    elif k=='water':
        d.rectangle((0,0,W,H),fill='#C6E6E7');d.polygon([(0,1220),(1080,1150),(1080,H),(0,H)],fill='#4C9EB2')
    elif k=='return':
        d.rectangle((0,0,W,H),fill='#D0E4E5')
        for i in range(8):
            x=i*148-30;hh=150+(i*71)%250;y=1220;d.rectangle((x,y-hh,x+112,y),fill='#7897A9',outline='#648292',width=3)
            for xx in range(x+15,x+100,29):
                for yy in range(y-hh+20,y-25,40):d.rectangle((xx,yy,xx+12,yy+20),fill='#DDEDED')
        d.rectangle((0,1220,W,H),fill='#C9BEA4')
    return im,dark
def molecule(d,x,y,r,c,label):
    circ(d,x-r*.48,y,r,c,INK,4);circ(d,x+r*.48,y,r,c,INK,4);circ(d,x+r*.25,y-r*.28,r*.18,CREAM);txt(d,x,y,label,round(r*.72),CREAM,limit=2*r)
@functools.lru_cache(None)
def sprite(emo,size):
    a=rig.mascot(0,emo,(.15,-.55),{'head_y':0,'tail':0});a=a.crop(a.getbbox());a.thumbnail((size,size),Image.Resampling.LANCZOS);return a
def mascot(im,t,emo,x,y,size,at):
    a=sprite(emo,size);k=math.sin(math.pi*ease(t,at,at+.7));a=a.rotate(-5*k,Image.Resampling.BICUBIC,expand=True);xx=round(x-a.width/2);yy=round(y-a.height/2-9*k)
    assert 100<=xx and xx+a.width<=850 and 220<=yy and yy+a.height<=1450
    im.paste(a,(xx,yy),a)
FOOT={'hook':'Giả định khoa học • không phải dự báo','air':'Thành phần khí quyển khô (NOAA)','scope':'Không xóa oxy liên kết trong vật chất','pressure':'Ước tính ban đầu: nhiệt độ, thể tích không đổi','lungs':'Không có thêm oxy từ không khí','blood':'Không suy ra tử vong đồng loạt sau 5 giây','fire':'Lửa thông thường cần chất oxy hóa','engine':'Động cơ đốt trong lấy oxy từ không khí','sky':'Nitơ vẫn tán xạ ánh sáng','water':'Liên kết hóa học trong nước giữ nguyên','return':'Khôi phục oxy không đồng nghĩa khôi phục tức thì','limits':'Cơ chế giả định quyết định hệ quả','ending':'Còn điều gì khiến bạn tò mò?'}
def frame(s,t):
    k=s['id']
    im0,dark=base(k)
    im=im0.copy()
    draw_subject(s,t,layout.SubjectDraw(ImageDraw.Draw(im)),txt)
    return layout.overlay(im,k,s['title'],t,s['events']['beat'],mascot,dark)

def draw_subject(s,t,d,txt):
    """Draw only this shot's vector subject, with an explicit transform and text renderer."""
    k=s['id']
    at=s['events']['beat']
    u=ease(t,at,at+1.3)
    if k in ('hook','ending','fire','limits'):
        # The same birthday cake is the recurring visual anchor. Light goes out, then returns only on re-lighting.
        d.ellipse((140,1085,810,1205),fill='#344563',outline='#91B2C3',width=5)
        d.rounded_rectangle((205,880,745,1115),radius=55,fill='#E8C2A2',outline='#101C31',width=7)
        d.ellipse((205,815,745,955),fill='#FFF5E5',outline='#101C31',width=6)
        for i in range(7):
            x=240+i*72;y=917+20*math.sin(i*1.6);d.rounded_rectangle((x,y,x+32,y+54),radius=14,fill='#E8A0A1')
        d.rounded_rectangle((455,645,495,849),radius=10,fill='#4CC9FF',outline='#0B1220',width=5)
        for j in range(5):d.line((458,675+j*33,491,657+j*33),fill='#FFF5E5',width=6)
        d.line((475,645,475,614),fill='#101C31',width=7)
        # World time keeps the moving tip continuous across hook and fire.
        clock=s.get('start',0)+t
        flicker=1+.042*math.sin(clock*6)+.022*math.sin(clock*11)
        flame={'limits':0,'fire':1-u,'ending':ease(t,at,at+.66),'hook':1}[k]
        wish=s['events'].get('wish',4.4)
        gust=0
        if k=='ending':
            gust=ease(t,wish,wish+.31)
            flame*=1-gust
            # Three breath strokes reach the wick just before the flame folds.
            for j in range(3):
                progress=(t-wish-.046*j)/.51
                if 0<progress<1:
                    x=235+progress*325
                    y=524+j*25
                    span=math.sin(progress*math.pi)*90
                    d.line((x,y,x+span,y+span*.12),fill='#7297AC',width=5)
        if flame>.015:
            r=flame*85*flicker
            tip=475+gust*122+flame*(9*math.sin(clock*4)+4*math.sin(clock*9))
            d.polygon([(tip,614-r*1.95),(475-r*.66,614-r*.6),(475-r*.5,614),
                       (475+r*.50,614),(475+r*.6,614-r*.5)],fill='#FF9E42')
            d.polygon([(475,614-r*1.1),(475-r*.24,614-r*.36),(475-r*.18,614),(475+r*.24,614)],fill='#FFC700')
        elif k in ('fire','ending'):
            # Smoke rises from the wick once, and dissipates before returning to the cake.
            for i in range(3):
                v=(t-(at+1.2 if k=='fire' else wish+.26)-.25*i)/1.65
                if 0<v<1:
                    x=475+18*math.sin(v*5+i)
                    y=605-132*v
                    r=5+22*v
                    d.arc((x-r,y-r,x+r,y+r),35+110*v,235+110*v,fill='#94A7B6',width=max(1,round(6*math.sin(math.pi*v))))
        if k=='ending':
            reach=ease(t,.24,at)*(1-ease(t,at+.17,at+.95))
            if reach>0:
                x=475+217*(1-reach)
                y=614-69*(1-reach)
                scale=ease(reach,0,.27)
                d.line((x,y,x+147*scale,y+61*scale),fill='#A36B35',width=max(1,round(19*scale)))
                d.line((x,y,x+147*scale,y+61*scale),fill='#E1BA78',width=max(1,round(12*scale)))
                circ(d,x,y,13*scale,'#A84732')
                r=scale*(22+2*math.sin(t*15))
                d.polygon([(x-r,y-9*scale),(x-5*scale,y-2.7*r),(x+r,y-9*scale),(x,y)],fill='#FF9536')
                circ(d,x,y-15*scale,10*scale,GOLD)
    elif k=='air':
        # 100 gas particles, exactly 21 oxygen dots. Representative rounded composition.
        for i in range(100):
            x=160+(i%10)*70;y=600+(i//10)*62;c=RED if (i*37)%100<21 else BLUE
            r=19+(2*math.sin(t*2+i) if c==RED else 0);circ(d,x,y,r,c,CREAM,2)
    elif k=='scope':
        molecule(d,475,690,105,RED,'O₂');d.line((305,850,645,850),fill='#B3B0A4',width=5)
        circ(d,475,1080,82,BLUE,INK,5);circ(d,365,1160,58,CREAM,INK,5);circ(d,585,1160,58,CREAM,INK,5);txt(d,475,1080,'O',56,CREAM);txt(d,365,1160,'H',41);txt(d,585,1160,'H',41)
        if u>.2:d.line((310,605,640,775),fill=RED,width=round(12*u));d.line((640,605,310,775),fill=RED,width=round(12*u))
    elif k=='pressure':
        cx,cy,r=475,805,248;circ(d,cx,cy,r,'#E2E0D6',INK,8);circ(d,cx,cy,r-22,CREAM,'#8396A0',4)
        for i in range(11):
            a=math.radians(140+i*26);d.line((cx+(r-48)*math.cos(a),cy+(r-48)*math.sin(a),cx+(r-72)*math.cos(a),cy+(r-72)*math.sin(a)),fill=INK,width=5)
        val=100-21*u;a=math.radians(140+2.6*val);arrow(d,cx,cy,cx+(r-114)*math.cos(a),cy+(r-114)*math.sin(a),RED,10);circ(d,cx,cy,14,INK);txt(d,cx,cy+161,f'{val:.0f}%',46,BLUE)
        txt(d,cx,cy+111,'ÁP SUẤT CÒN LẠI',23,INK,limit=308)
    elif k=='lungs':
        # Schematic inhalation. Particles follow the two actual branch paths.
        breath=math.sin(math.pi*ease(t,at-.3,at+4.9))
        for side in (-1,1):
            x=475+side*(155+8*breath)
            rx=143+8*breath
            d.ellipse((x-rx,690,x+rx,1115+18*breath),fill='#E7A69C',outline='#995C65',width=7)
            for j in range(5):
                yy=790+j*55
                d.line((475+side*75,765,x+side*85,yy),fill='#B97577',width=8)
            d.line((475,700,475+side*75,765),fill='#769AA9',width=25)
        d.line((475,560,475,710),fill='#769AA9',width=40)
        for i in range(9):
            v=(t-.14-i*.49)/1.76
            if 0<v<1:
                side=(-1,1)[i%2]
                j=(3*i)%5
                a=min(1,v/.4)
                b=max(0,min(1,(v-.4)/.26))
                c=max(0,(v-.66)/.34)
                xx=475+side*(75*b+(165+8*breath)*c)
                yy=568+132*a+65*b+(25+j*55)*c
                size=10*min(ease(v,0,.07),1-ease(v,.82,1))
                circ(d,xx,yy,size,'#DBEEF2',BLUE,2)
    elif k=='blood':
        # Keep the complete contour visible. Cells recede at the edges of the cutaway.
        d.rounded_rectangle((36,610,914,1090),radius=205,fill='#783D53',outline='#B66B74',width=12)
        for i in range(10):
            v=((i//2)*.2+.1*(i%2)+t*(.082+.01*(i%2)))%1
            x=105+740*v
            y=762+175*(i%2)+25*math.sin(i*2+t*1.5)
            r=min(ease(v,0,.115),1-ease(v,.885,1))
            if r<.04:continue
            d.ellipse((x-66*r,y-43*r,x+66*r,y+43*r),fill='#DD746C',outline='#F2B3A0',width=4)
            d.ellipse((x-27*r,y-13*r,x+27*r,y+13*r),fill='#9E4956')
            if i%3!=1:circ(d,x+46*r,y-43*r,14*r,CYAN,CREAM,2)
    elif k=='engine':
        d.rounded_rectangle((265,630,685,1160),radius=45,fill='#BAC6CB',outline=INK,width=8);d.rectangle((326,690,624,1030),fill='#E5E8E5',outline=INK,width=5)
        # Integrate a linear angular slowdown. Clearance remains above the piston.
        z=min(1.7,max(0,t-at))
        angle=6*(min(t,at)+z-z*z/3.4)
        y=875+63*math.sin(angle)
        d.rounded_rectangle((338,y,612,y+82),radius=12,fill='#8095A6',outline=INK,width=5)
        d.line((475,y+82,475,1120),fill=INK,width=25)
        if t<at:
            d.polygon([(475,706),(445,765),(510,760),(485,797),(535,725),(475,747)],fill=GOLD)
        else:txt(d,475,748,'MẤT OXY',42,'#AD3D37')
    elif k=='sky':
        circ(d,230,700,78,GOLD,'#F9E7A0',5)
        for i in range(8):
            a=i*math.tau/8
            r=138+11*math.sin(3*t+i)
            arrow(d,230+90*math.cos(a),700+90*math.sin(a),230+r*math.cos(a),700+r*math.sin(a),GOLD,5)
        # Sunlight reaches each molecule before the scattered ray travels out.
        sites=[(524,557,-1.1),(721,659,.24),(479,818,-.45),
               (679,918,1.25),(342,1038,2.65),(546,1084,.58)]
        for i,(x,y,a) in enumerate(sites):
            age=t-at-.45*i
            for sign in (-1,1):circ(d,x+sign*9,y,15,BLUE,INK,2)
            if -.62<age<0:
                v=ease(age,-.62,0)
                circ(d,230+(x-230)*v,700+(y-700)*v,10,GOLD)
            if age>=0:
                r=58+62*ease(age,0,.48)
                arrow(d,x+27*math.cos(a),y+27*math.sin(a),x+r*math.cos(a),y+r*math.sin(a),BLUE,6)
                pulse=(age-.46)/1.24
                if 0<pulse<1:
                    r=28+83*pulse
                    circ(d,x+r*math.cos(a),y+r*math.sin(a),9,CYAN,BLUE,2)
    elif k=='water':
        d.polygon([(290,620),(660,620),(610,1110),(340,1110)],fill='#F7FAF7',outline=BLUE,width=8)
        d.polygon([(305,780),(645,780),(610,1110),(340,1110)],fill='#79C8E1',outline=BLUE,width=4)
        d.ellipse((290,587,660,650),outline=BLUE,width=7)
        d.arc((340,1040,610,1115),0,180,fill=CREAM,width=6)
        for i in range(4):circ(d,370+i*60,930+14*math.sin(t*2+i),12,'#AEE5EE',BLUE,2)
        txt(d,475,850,'H₂O',75,INK)
    elif k=='return':
        # Air is still present. Distinct red pairs return at the story beat.
        for i in range(14):
            a=i*math.tau/14+.26+.055*math.sin(i*5)
            distance=270+39*math.sin(i*2.7)
            x=475+distance*math.cos(a)+15*math.sin(t+i)
            y=850+distance*math.sin(a)+14*math.cos(t*1.25+i)
            pair=i%2==0
            v=ease(t,at+.125*i,at+.125*i+.65) if pair else 1
            r=(32 if pair else 17)*v
            if r<1:continue
            tilt=.42*t+a
            for side in (-1,1):
                xx=x+side*r*.77*math.cos(tilt)
                yy=y+side*r*.77*math.sin(tilt)
                circ(d,xx,yy,r,RED if pair else '#8BABBF',INK if pair else BLUE,3)
                circ(d,xx-.25*r,yy-.33*r,.19*r,CREAM)
        if u>.015:
            r=76*u
            for sign in (-1,1):
                circ(d,475+sign*r*.63,850,r,INK)
            if r>5:
                for sign in (-1,1):
                    circ(d,475+sign*r*.63,850,r-5,RED)
            if u>.9:txt(d,475,850,'O₂',66,INK)
    else:
        for i in range(5):
            a=i*math.tau/5;circ(d,475+230*math.cos(a),800+160*math.sin(a),23,CYAN)
        txt(d,475,800,'?',200,GOLD)

def mix_audio(p,out):
    rate=48000;n=round(p['shots'][-1]['end']*rate);music=np.zeros(n,np.float32);sfx=np.zeros(n,np.float32);rng=np.random.default_rng(71)
    for seg in p['audio']['music']:
        a=round(seg['start']*rate);b=round(seg['end']*rate);t=np.arange(b-a)/rate;root={'curiosity':164.81,'tension':110,'resolution':146.83}[seg['mood']];fade=np.minimum(t/.5,1)*np.minimum((t[-1]-t)/.5,1);music[a:b]=.018*fade*sum(np.sin(2*np.pi*root*2**(j/12)*t) for j in (0,7,12))
        for beat in np.arange(.2,t[-1]-.1,.55):
            j=round(beat*rate);m=min(round(.35*rate),b-a-j);tt=np.arange(m)/rate;music[a+j:a+j+m]+=.035*np.sin(2*np.pi*root*2**([12,19,16,24][int(beat/.55)%4]/12)*tt)*np.minimum(tt/.02,1)*np.exp(-tt*10)
    for s in p['shots']:
        for c in s['sfx']:
            a=round((s['start']+c['at'])*rate);t=np.arange(round(c['duration']*rate))/rate;k=c['kind'];env=np.minimum(t/.012,1)*np.exp(-t*10)
            if k in ('air','hush','water'):y=.16*np.convolve(rng.normal(0,1,len(t)),np.ones(9)/9,'same')*np.sin(np.pi*t/c['duration'])**2
            else:y=.11*np.sin(2*np.pi*{'hit':110,'tick':800,'reveal':580,'click':440,'pulse':95,'clank':210,'chime':880}.get(k,540)*t)*env
            sfx[a:a+len(y)]+=y
    def write(name,x):
        with wave.open(str(out/name),'wb') as f:f.setparams((1,2,rate,0,'NONE',''));f.writeframes((np.clip(x,-.99,.99)*32767).astype('<i2').tobytes())
    write('music.wav',music);write('sfx.wav',sfx);write('raw.wav',music*(1-.35*np.minimum(abs(sfx)/.10,1))+sfx)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'raw.wav'),'-af','loudnorm=I=-15:TP=-2.5:LRA=11','-ar','48000','-ac','1',str(out/'mix.wav')],check=True)

def run():
    out=ROOT/'render';out.mkdir(exist_ok=True);p=plan();(out/'plan.json').write_text(json.dumps(p,ensure_ascii=False,indent=2))
    cmap=TTFont(brand.brand_path()).getBestCmap();assert all(ord(c) in cmap for s in p['shots'] for c in s['title'])
    # External official director report must match exact plan before any render.
    if '--samples' not in sys.argv:
        from director_team import chief,digest
        rep=chief(p);assert rep['status']!='REVISE',rep; (out/'preflight.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2))
    samples=[]
    for s in p['shots']:
        for t in (0,s['events']['beat'],s['end']-s['start']-.04):frame(s,t)
        im=frame(s,s['events']['beat']+1.4);f=out/(s['id']+'.jpg');im.resize((270,480),Image.Resampling.LANCZOS).save(f,quality=92);samples.append(f)
    sheet=Image.new('RGB',(270*5,480*3),PAPER)
    for i,f in enumerate(samples):sheet.paste(Image.open(f),(i%5*270,i//5*480))
    sheet.save(out/'storyboard.jpg',quality=93)
    if '--samples' in sys.argv:return
    silent=out/'silent.mp4';pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-threads','3','-preset','ultrafast','-crf','19','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
    try:
        for s in p['shots']:
            for j in range(round((s['end']-s['start'])*FPS)):pr.stdin.write(frame(s,j/FPS).tobytes())
            print('Rendered',s['id'],flush=True)
        pr.stdin.close();assert pr.wait()==0
    except BaseException:pr.kill();pr.wait();raise
    mix_audio(p,out);final=out/'CUCLA_Oxygen_V2_short.mp4';subprocess.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(out/'mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(final)],check=True)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(final)]));v=meta['streams'][0];a=meta['streams'][1];assert int(v['nb_frames'])==round(p['shots'][-1]['end']*FPS);assert abs(float(v['duration'])-float(a['duration']))<.1
    q=subprocess.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(final),'-vf','blackdetect=d=0.04:pix_th=0.10:pic_th=0.98','-af','loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True);import re
    assert 'black_start:' not in q.stderr; loud=json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}',q.stderr,re.S)[-1]);assert abs(float(loud['input_i'])+15)<1.5 and float(loud['input_tp'])<=-1.5,loud
    from anti_repeat_frames import compare
    repeat=compare(samples);(out/'anti-repeat.json').write_text(json.dumps(repeat,indent=2));h=hashlib.sha256(final.read_bytes()).hexdigest();post=chief(p,{'plan_sha256':digest(p),'video_sha256':h,'decode_ok':True,'brand_ok':True,'reviews':{}})
    (out/'postflight.json').write_text(json.dumps(post,ensure_ascii=False,indent=2));report=dict(status='REVIEW_ONLY',duration=float(v['duration']),frames=int(v['nb_frames']),fps=v['r_frame_rate'],width=v['width'],height=v['height'],sha256=h,decode=True,lufs=float(loud['input_i']),true_peak=float(loud['input_tp']),similarity_flags=repeat['flags'],chief=post['status'],narration=False)
    (out/'qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(report,flush=True)
if __name__=='__main__':run()
