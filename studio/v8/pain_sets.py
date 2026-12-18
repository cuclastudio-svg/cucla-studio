"""Reusable indoor story environments for the pain episode. Original vector art."""
import math
from ink import rect,dot,poly,line,smooth
from incursion_sets import gradient,card,txt,title
W,H=1080,1920
N='203548';Y='FFC700';WHITE='FFF5E5'
def interior(c,top='B7D5DB',bottom='E8E5D5',floor='8C9AA0'):
    gradient(c,top,bottom)
    rect(c,0,1210,W,710,floor)
    rect(c,0,1196,W,18,'657D86')
    for i in range(-4,8):
        line(c,[(540+i*103,1210),(540+i*255,1920)],'CBD1C9',2,.45)
    for y in (1265,1340,1450,1600,1810):
        line(c,[(0,y),(1080,y)],'CBD1C9',2,.45)
def window(c,x=90,y=485,w=290,h=310):
    rect(c,x-12,y-12,w+24,h+24,'F2F2E6')
    rect(c,x,y,w,h,'8EC3D6')
    for j in range(4):
        rect(c,x+j*w/4,y+h*.59,w/4-6,h*.41,'719DAE')
    line(c,[(x+w/2,y),(x+w/2,y+h)],'F2F2E6',8)
    line(c,[(x,y+h*.55),(x+w,y+h*.55)],'F2F2E6',8)
def xray(c,x,y,w,h,swollen=False):
    card(c,x,y,w,h,'203A50')
    # Schematic ankle radiograph: paired shin bones, foot and one fracture line.
    sx=x+w*.45; sy=y+h*.17
    for off in (-27,22):
        line(c,[(sx+off,sy),(sx+off-3,sy+h*.41),(sx+off+6,sy+h*.55)],'BEDCE5',23,.85)
    line(c,[(sx-20,sy+h*.55),(sx+15,sy+h*.67),(sx+w*.27,sy+h*.69)],'D9EAF0',30,.88)
    for j in range(4):
        line(c,[(sx+10,sy+h*.65),(sx+w*.29,sy+h*.65+j*12)],'BEDCE5',5,.78)
    line(c,[(sx-48,sy+h*.40),(sx-21,sy+h*.44),(sx-34,sy+h*.48),(sx-9,sy+h*.51)],'FFCC68',5)
    txt(c,'X-QUANG',x+w/2,y+h-48,34,'E0EFF0',w-30)
def clinic(c,t):
    interior(c,'B9DAE0','E9EDE4','91A9AD')
    window(c,55,425,275,310)
    rect(c,55,965,252,220,'D9E4DD');rect(c,65,957,245,26,'638D98')
    for j in range(3):
        line(c,[(86,1005+j*55),(270,1005+j*55)],'A2B8B5',3)
    xray(c,440,435,560,535)
    rect(c,700,1045,280,100,'DDE8E5');rect(c,726,1145,26,65,'658991')
    rect(c,924,1145,26,65,'658991')
def stairs(c,t):
    interior(c,'B4C9CE','EADDC6','8B999D')
    # A flight ending on the same landing used by the mascot, not floating steps.
    for j in range(7):
        x=440+j*88;y=1150-j*94
        poly(c,[(x,y),(1080,y-40),(1080,y+48),(x,y+88)],'8A8C87')
        poly(c,[(x,y),(x+88,y-94),(1080,y-94-40),(1080,y-40)],'D7CDB7')
        line(c,[(x,y),(1080,y-40)],'52636B',5)
    for j in range(6):
        x=465+j*99;y=1130-j*94
        line(c,[(x,y),(x,y-180)],'59727D',12)
    line(c,[(430,960),(1030,397)],'48616F',17)
# The same coordinates define the painted treads and actor's path.
STAIR_TREADS=((190,390,920),(390,565,1020),(565,740,1125),(740,1080,1248))
def stairs_v2(c,t):
    interior(c,'B4C9CE','EADDC6','8B999D')
    for left,right,y in STAIR_TREADS:
        poly(c,[(left,y),(right,y),(right-60,y-44),(left-60,y-44)],'D8D2BD')
        if y<1248:
            poly(c,[(left,y),(right,y),(right,y+100),(left,y+100)],'8E9690')
            line(c,[(left,y),(right,y)],'53656C',5)
            line(c,[(left+8,y+12),(right-8,y+12)],'B2B8AA',3)
    for left,right,y in STAIR_TREADS:
        x=left+18
        line(c,[(x-60,y-44),(x-60,y-215)],'526F79',11)
    line(c,[(148,705),(940,1035)],'48616F',15)

def stair_path(u):
    # Walk from upper tread to second tread, then lose balance and descend
    # across lower tread before settling on the landing.
    if u<.20:
        return 290+57*smooth(u/.20),920
    if u<.39:
        k=smooth((u-.20)/.19)
        return 347+111*k,920+100*k
    if u<.52:
        k=smooth((u-.39)/.13)
        return 458+92*k,1020
    if u<.77:
        k=(u-.52)/.25
        return 550+250*k,1020+228*k*k
    return 800+22*smooth((u-.77)/.23),1248

def office(c,t):
    interior(c,'B9D1D8','EFE2CF','879A9C');window(c,430,425,550,360)
    rect(c,530,945,460,28,'8C674B')
    for x in (560,930):rect(c,x,972,30,238,'54666C')
    card(c,650,725,285,200,'314B65');rect(c,665,740,255,165,'9CC6CF')
    rect(c,778,925,30,20,'354E5C')
    rect(c,575,925,65,20,'E8DBB5')
def home(c,t):
    interior(c,'C9D8D5','F2E1C7','A5A49A');window(c,80,435)
    rect(c,490,450,430,455,'E8F0EB');rect(c,510,470,390,415,'AECAD0')
    line(c,[(530,600),(670,480)],'E9F5F0',9,.45)
    rect(c,455,938,520,36,'F4F1DF');rect(c,490,974,450,236,'88A9A5')
    for j in range(3):line(c,[(520,1040+j*52),(900,1040+j*52)],'C1D5C9',4)
    rect(c,728,848,45,90,'6B8C99')
    line(c,[(750,855),(750,814),(802,814),(802,840)],'6B8C99',10)
def gym(c,t):
    interior(c,'A5C3CF','D9D9CA','687B83')
    rect(c,440,430,550,555,'D4E2E2');rect(c,455,445,520,525,'91B0BA')
    for x in (620,800):line(c,[(x,445),(x,970)],'D6E4E4',5)
    # Rack, bar, plates and bench aligned on floor.
    for x in (555,936):
        line(c,[(x,1210),(x,620)],'334B58',20)
        line(c,[(x-65,1210),(x+65,1210)],'334B58',20)
        for y in range(720,1050,58):dot(c,x,y,5,'C6D8D7')
    y=825+12*math.sin(t*2)
    line(c,[(495,y),(1000,y)],'DEE4DB',14)
    for x in (525,555,936,966):rect(c,x-12,y-50,24,100,'293D4A')
    rect(c,630,1040,220,36,'273C4B')
    for x in (653,820):line(c,[(x,1076),(x,1210)],'465B68',18)
    for x in (650,850):
        line(c,[(x,1160),(x+58,1160)],'A2B6BF',12)
        for xx in (x,x+58):dot(c,xx,1160,25,'314A57')
def hero(c,t):
    gradient(c,'4C7FA5','E7D5A7')
    for j in range(16):
        a=j*math.tau/16+t*.06
        poly(c,[(560,780),(560+1500*math.cos(a),780+1500*math.sin(a)),(560+1500*math.cos(a+.07),780+1500*math.sin(a+.07))],'FFEDAD',.15)
    rect(c,0,1210,W,710,'6E8697')
    dot(c,730,780,180,'F5CF65',.55)
    title(c,'?',730,775,130,N,260)
def alarm(c,t):
    interior(c,'C5C9CA','EAD8BC','96958A')
    rect(c,605,535,300,480,'B7A390');rect(c,625,555,260,460,'536C74')
    # Smoke/flame is metaphorical, no hazardous instruction.
    for j in range(7):
        x=650+j*32;y=990+10*math.sin(t*2+j)
        poly(c,[(x-28,y),(x-21,y-70),(x+4,y-140-28*math.sin(t*4+j)),(x+22,y-63),(x+35,y)],'DA754A',.92)
        poly(c,[(x-10,y),(x+2,y-60),(x+15,y-35),(x+22,y)],'FFD374',.9)
    for j in range(7):
        dot(c,715+45*math.sin(t*.8+j),665-j*39,25+j*6,'81909A',.13)
    dot(c,480,510,57,'F5EEE0');dot(c,480,510,44,'A6B9BA')
    dot(c,480,510,10,'ED7859',.7+.22*math.sin(t*5))
def nerve(c,t):
    gradient(c,'12384C','305C6D')
    # Schematic sensory pathway and interrupted signal (not anatomical scale).
    card(c,440,445,560,595,'203D55')
    nodes=[(530,870),(620,810),(700,700),(800,635),(900,560)]
    line(c,nodes,'719DAE',26,.65);line(c,nodes,'D7E9DF',8,.85)
    for x,y in nodes:dot(c,x,y,17,'C3E8DC')
    for j in range(4):
        q=(t*.85+j*.25)%1
        if q>.57:continue
        z=q*4;idx=min(3,int(z));k=z-idx
        x,y=nodes[idx];xx,yy=nodes[idx+1]
        dot(c,x+(xx-x)*k,y+(yy-y)*k,9,'FFC700',.9)
    dot(c,736,678,24,'D86D59');line(c,[(721,664),(750,693)],'FFF5E5',5)
    line(c,[(750,664),(721,693)],'FFF5E5',5)
    txt(c,'TÍN HIỆU ĐAU',720,980,38,'E3F1EB',490)
    rect(c,0,1210,W,710,'385465')
def injury(c,t):
    interior(c,'B6D2D6','EBE2D0','8D9D9D')
    # Three non-graphic evidence cards; no demonstration of deliberate injury.
    for j,(caption,col) in enumerate([('BỎNG','DB9565'),('GÃY XƯƠNG','9DBFCB'),('TỔN THƯƠNG','C1A5BC')]):
        y=470+j*205;card(c,450,y,550,177,'345369')
        dot(c,520,y+78,43,col);txt(c,caption,758,y+83,35,'FFF5E5',365)
        if j==1:line(c,[(501,y+55),(540,y+100)],'EDF4E8',14)
        elif j==0:line(c,[(504,y+103),(520,y+49),(536,y+103)],'FFF3C2',7)
        else:line(c,[(500,y+78),(540,y+78)],'FFF3E8',7)
def checkout(c,t):
    interior(c,'BDD7D8','E9E4D2','90A4A6')
    rect(c,510,920,570,290,'86A9A9');rect(c,480,905,600,42,'E2E8DA')
    card(c,700,670,270,210,'334D5F')
    rect(c,720,690,230,146,'A3CEC9')
    rect(c,520,570,240,300,'FFF5E5')
    for j in range(6):line(c,[(550,635+j*28),(730-(j%3)*38,635+j*28)],'81949B',4)
    title(c,'HÓA ĐƠN',640,603,33,N,218)
    title(c,'₫₫₫',640,825,55,'9C563D',185)
SETS={'clinic':clinic,'stairs':stairs,'office':office,'home':home,'gym':gym,'hero':hero,'alarm':alarm,'nerve':nerve,'injury':injury,'checkout':checkout}
def prepare(beats,fmt):
    if fmt!='short':raise ValueError('Pain environments are portrait-only')
    for b in beats:
        if b.get('shot') not in SETS:raise ValueError('Unknown pain scene')
        if b.get('scene_ids')!=['pain_'+b['shot']]:raise ValueError('HOLD scene ID mismatch')
        b['bank_background']='pain_'+b['shot']
        for k in ('turn_style','stair_style'):
            if b.get(k):b['performance'][k]=b[k]
def back(c,b,u,t):
    if b.get('stair_style')=='descent_v2':stairs_v2(c,t)
    else:SETS[b['shot']](c,t)
    return 'pain_'+b['shot']
def scene(c,b,u,t):
    s=b['shot']
    # Keep feet on common dry landing; vary composition without duplicating mascot.
    if s=='stairs':
        if b.get('stair_style')=='descent_v2':
            x,y=stair_path(u)
            return x,y,380,(min(x+135,930),min(y+75,1248))
        return 275,1248,450,(650,990)
    if s=='hero':return 460,1248,530,(730,780)
    if s=='nerve':return 260,1248,440,(740,700)
    if s=='checkout':return 315,1248,520,(640,720)
    if s=='home':return 260,1248,470,(760,800)
    if s=='office':return 300,1248,485,(750,850)
    if s=='gym':return 245,1248,450,(775,850)
    if s=='alarm':return 275,1248,480,(700,760)
    return 280,1248,490,(715,735)
def shoes(b,u):return None
def cover_background(c,t):
    gradient(c,'A4D5DB','F2DFC0')
    xray(c,485,690,520,660)
    rect(c,0,1570,1080,350,'A0B9BD')
