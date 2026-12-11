import math
from PIL import Image, ImageDraw
from director import reaction

def draw_character(t,size,gaze=(0,0),emotion='curious',event=None):
    p=reaction(t,event) if event is not None else dict(head_y=0,body_scale_y=1,eye_scale=1,tail_angle=0)
    im=Image.new('RGBA',(400,400)); d=ImageDraw.Draw(im)
    ink='#171923'; y=175+p['head_y']+2*math.sin(t*2)
    angle=math.radians(p['tail_angle']+4*math.sin(t*2-.6))
    pts=[(245,318),(305,322),(345,290),(350+22*math.sin(angle),250-22*math.cos(angle))]
    d.line(pts,fill=ink,width=30,joint='curve')
    d.line(pts,fill='#FF4D4D',width=22,joint='curve')
    sy=p['body_scale_y']; rx=90/math.sqrt(sy)
    d.ellipse((200-rx,365-100*sy,200+rx,365),fill='#BFCAD7',outline=ink,width=6)
    d.arc((150,365-80*sy,250,350),200,320,fill='#F5FAFF',width=7)
    points=[]
    for k in range(80):
        a=k*math.pi/40; r=112+5*math.sin(k*2.7)+(5 if k%2==0 else -3)
        points.append((200+r*math.cos(a),y+r*math.sin(a)))
    d.polygon(points,fill='#292A33',outline=ink,width=4)
    blink=abs(t%4.3-3.7)<.08
    h=4 if blink else min(68,46*p['eye_scale'])
    if emotion=='skeptical': h*=.65
    d.ellipse((140,y-h,260,y+h),fill='#FFF5E5',outline=ink,width=5)
    if not blink:
        gx=200+max(-1,min(1,gaze[0]))*17
        gy=y+max(-1,min(1,gaze[1]))*min(12,h*.2)
        rr=min(27,h*.65)
        d.ellipse((gx-rr,gy-rr,gx+rr,gy+rr),fill='#FFC700',outline=ink,width=3)
        d.ellipse((gx-rr*.55,gy-rr*.55,gx+rr*.55,gy+rr*.55),fill=ink)
        d.ellipse((gx-10,gy-12,gx-3,gy-5),fill='white')
    lag=reaction(t-.08,event)['head_y']-p['head_y'] if event is not None else 0
    for x in (153,247):
        yy=y-95+lag*.45
        d.ellipse((x-44,yy-29,x+44,yy+29),fill='#D79A31',outline=ink,width=5)
        d.ellipse((x-32,yy-19,x+32,yy+19),fill='#2D3A7A',outline='#FFC700',width=3)
    return im.resize((size,size),Image.Resampling.LANCZOS)
