"""Three imaginary teams in one continuous sky."""
from .cast_v3 import guest,text,names,N,W,G,ca,sin,cos,tau,dot,glow,line,oval
from .bridges import ramp,earth,wash,random
def draw(c,t):
    c.save()
    f=ramp(t,15.5,16.42)
    c.new_path();c.arc(1286,640,f*1470,0,tau);c.clip()
    wash(c,0,1080,['061632','123C5F','28628A'])
    rng=random.Random(49)
    for i in range(290):
        x,y=rng.randrange(1920),rng.randrange(1080)
        dot(c,x,y,rng.uniform(.6,2.4),'D4FAFF',.55+.24*sin(i+t))
    a=ramp(t,24.3,25.56)
    for d in [-1,1]:
        x,y=960+d*(501-11*(t-16)),416
        r=345+4*(t-16)
        glow(c,x,y,r*1.32,'4AC5FF',.56);dot(c,x,y,r+5,'83DBFF')
        c.save();c.translate(x,y);c.scale(r/earth.R,r/earth.R)
        earth._globe(c,t*.14+(d+1)*4);c.restore()
    glow(c,960,425,420,'FF792F',.42+.48*a)
    glow(c,960,425,172,'FFDE86',.38+.55*a)
    for i in range(48):
        p=(t*.48+rng.random())%1;ang=i*2.4
        x,y=cos(ang),sin(ang)
        line(c,[(960+x*(48+p*900),418+y*(48+p*900)),(960+x*(51+p*932),418+y*(51+p*932))],'FFC573',2,sin(p*3.14)*.79)
    for j,group in enumerate([(0,2,1),(3,4,7),(5,6,8)]):
        start=15.8+j*2.87
        for i,k in enumerate(group):
            dt=t-start-i*.085
            u=ramp(dt,0,.61);v=ramp(dt,2.36,2.87)
            if u==0 or v==1:continue
            x=673+473*i+114*(1-u-v)
            y=466+850*(1-u)-900*v+11*sin(t*3+i)
            glow(c,x,y,290,N,.68)
            guest(c,k,x,y,1.23,t)
            text(c,names[k],x,y+352,39,414,W,6)
    if a:
        for k,x,y,s in [(1,527,402,1.42),(7,1372,451,1.28),(2,282,593,1.80),(4,1654,641,1.50)]:
            guest(c,k,x,y+(1-a)*900,s,t)
        text(c,'CÒN 48 GIỜ',960,130-380*(1-a),168,1240,G,15)
    c.restore()
