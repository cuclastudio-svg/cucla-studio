import math
from PIL import Image
EXPRESSIONS = dict(zip(
['excited','curious','surprised','happy','determined','thinking','skeptical','wow','tired','idea','panic','afraid','dizzy','cold','hot','exhausted','confused','thrilled','calm','satisfied'],
[(8,1.05,1),(12,1,0.7),(-8,1.12,2),(5,1.04,1.4),(-5,1,0.5),(15,1,0.3),(-12,.96,.3),(-5,1.15,2), (8,.85,.2),(-10,1.08,1.5),(15,.9,3),(-8,.85,2),(25,1,2),(0,.92,2),(0,.85,.4),(8,.7,.1),(18,1,.8),(0,1.12,3),(0,1,.4),(4,1,.6)]))
PHYSICS=['zero_gravity','gravity','wind','water','impact','acceleration','earthquake','fall','heat','pressure']
def pose(t,emotion='calm',physics=None):
    tilt,sy,energy=EXPRESSIONS[emotion]
    x=0; y=math.sin(t*3)*6*energy; sx=1
    angle=tilt*math.sin(t*2)
    if physics=='zero_gravity': y+=20*math.sin(t); angle+=12*math.sin(t*.7)
    elif physics=='gravity': sy*=.75
    elif physics=='wind': angle+=15; x+=8*math.sin(t*7)
    elif physics=='water': y+=12*math.sin(t*2)
    elif physics=='impact': sy*=1-.25*math.exp(-8*(t%2))
    elif physics=='acceleration': angle-=18
    elif physics=='earthquake': x+=8*math.sin(t*30)
    elif physics=='fall': sy*=1.2; y+=20*math.sin(t*4)
    elif physics=='heat': sy*=.8
    elif physics=='pressure': sy*=.65; sx*=1.1
    return x,y,angle,sx,sy
def composite(canvas,asset,t,center,size,emotion='calm',physics=None):
    x,y,angle,sx,sy=pose(t,emotion,physics)
    im=asset.convert('RGBA')
    scale=size/max(im.size)
    im=im.resize((max(1,round(im.width*scale*sx)),max(1,round(im.height*scale*sy))),Image.Resampling.LANCZOS)
    im=im.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    pos=(round(center[0]+x-im.width/2),round(center[1]+y-im.height/2))
    canvas.paste(im,pos,im)
    return (pos[0],pos[1],pos[0]+im.width,pos[1]+im.height)
