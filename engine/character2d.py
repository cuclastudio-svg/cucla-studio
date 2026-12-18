import math
from PIL import Image, ImageDraw
def character(t, size=360, target=(1,-.3), emotion='curious'):
    im=Image.new('RGBA',(400,400)); d=ImageDraw.Draw(im)
    ink='#171923'
    phase=t%4
    anticipation=math.exp(-((phase-.7)/.22)**2)
    jump=math.exp(-((phase-1.15)/.30)**2)
    bob=12*anticipation-24*jump
    if emotion in ('panic','afraid'): bob+=4*math.sin(t*35)
    y=180+bob
    tail=12*math.sin(t*3-.6)
    pts=[(160,315),(95,320),(50,285+tail),(24,300+tail)]
    d.line(pts,fill=ink,width=32,joint='curve')
    d.line(pts,fill='#FF4D4D',width=24,joint='curve')
    d.ellipse((105,260+bob*.3,295,365),fill='#BFCAD7',outline=ink,width=7)
    d.arc((125,275,275,345),195,320,fill='#F5FAFF',width=8)
    pts=[]
    for k in range(64):
        a=k*math.pi/32
        r=115+(9 if k%2==0 else -4)
        pts.append((200+r*math.cos(a),y+r*math.sin(a)))
    d.polygon(pts,fill='#292A33',outline=ink,width=5)
    blink=abs((t%3.8)-2.8)<.09
    eyeh=8 if blink else (61 if emotion in ('wow','surprised','panic') else 48)
    d.ellipse((142,y-eyeh,258,y+eyeh),fill='#FFF5E5',outline=ink,width=5)
    if not blink:
        gx=200+max(-1,min(1,target[0]))*17
        gy=y+max(-1,min(1,target[1]))*12
        d.ellipse((gx-28,gy-28,gx+28,gy+28),fill='#FFC700',outline=ink,width=3)
        d.ellipse((gx-15,gy-15,gx+15,gy+15),fill=ink)
        d.ellipse((gx-10,gy-12,gx-2,gy-4),fill='white')
    lag=4*math.sin(t*3-.4)
    for x in (153,247):
        d.ellipse((x-45,y-124+lag,x+45,y-65+lag),fill='#D79A31',outline=ink,width=5)
        d.ellipse((x-33,y-115+lag,x+33,y-75+lag),fill='#2D3A7A',outline='#FFC700',width=4)
    return im.resize((size,size),Image.Resampling.LANCZOS)
def place(canvas,t,video_format='long',target=(1,-.3),emotion='curious'):
    w,h=canvas.size
    size=round(h*.29 if video_format=='long' else w*.30)
    sprite=character(t,size,target,emotion)
    x,y=(round(w*.045),h-size-round(h*.07)) if video_format=='long' else (round(w*.12),round(h*.49))
    canvas.paste(sprite,(x,y),sprite)
    return x,y,x+size,y+size
