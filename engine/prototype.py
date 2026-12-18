import math, subprocess, argparse
from PIL import Image, ImageDraw, ImageFont
P=argparse.ArgumentParser()
P.add_argument('--format',choices=['short','long'],default='short')
P.add_argument('--output',default='prototype.mp4')
a=P.parse_args()
W,H=(720,1280) if a.format=='short' else (1280,720)
fps=30
bg=Image.new('RGB',(W,H),'#ECE9DF')
d=ImageDraw.Draw(bg)
for x in range(0,W,24): d.line((x,0,x,H),fill='#C5C1B6' if x%120==0 else '#DEDAD0')
for y in range(0,H,24): d.line((0,y,W,y),fill='#C5C1B6' if y%120==0 else '#DEDAD0')
def font(n): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
f=font(32); small=font(22)
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-pix_fmt','yuv420p',a.output],stdin=subprocess.PIPE)
def circle(d,x,y,r,fill,outline=None): d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=2)
for i in range(30*fps):
 t=i/fps; scene=min(2,int(t/10)); im=bg.copy(); d=ImageDraw.Draw(im)
 d.text((32,40),'cucla.studio',font=small,fill='#0B1220')
 cx,cy=W*.53,H*.43; r=min(W,H)*.13
 d.ellipse((cx-r*2.1,cy-r*.9,cx+r*2.1,cy+r*.9),outline='#8B887B',width=2)
 circle(d,cx,cy,r,'#4CC9FF','#0B1220')
 d.polygon([(cx-r*.7,cy-r*.5),(cx,cy-r*.8),(cx+r*.3,cy-r*.2),(cx-r*.1,cy+r*.5),(cx-r*.6,cy+r*.3)],fill='#2D3A7A')
 for j in range(1 if scene==0 else 2):
  q=t*.7+j*math.pi
  circle(d,cx+r*2.1*math.cos(q),cy+r*.9*math.sin(q),r*.23,'#B9BEC7','#0B1220')
 for j in range(8):
  x=(j*137+t*38)%W; y=H*.23+j*H*.055
  d.arc((x,y,x+42,y+12),180,340,fill='#8B887B',width=2)
 # Placeholder mascot, intentionally not final approved artwork.
 x=W*.22; y=H*.72+7*math.sin(t*3); s=min(W,H)*.075
 d.line([(x+s*.5,y+s),(x+s*1.4,y+s*.8),(x+s*1.7,y+s*.2+8*math.sin(t*5))],fill='#FF4D4D',width=8)
 d.ellipse((x-s*.8,y+s*.5,x+s*.8,y+s*1.5),fill='#A8B2BF',outline='#0B1220')
 circle(d,x,y,s,'#171A21')
 blink=(t%3.7)<.12
 if blink: d.line((x-s*.4,y,x+s*.4,y),fill='#FFC700',width=5)
 else:
  circle(d,x,y,s*.52,'#FFC700'); circle(d,x+s*.12,y,s*.23,'#0B1220')
 for k in [-1,1]: d.rounded_rectangle((x+k*s*.45-s*.35,y-s*1.12,x+k*s*.45+s*.35,y-s*.7),radius=5,fill='#B68B42',outline='#0B1220')
 title=['Nếu Trái Đất có hai Mặt Trăng?','Hai quỹ đạo cùng tồn tại?','Thủy triều có thể thay đổi!'][scene]
 d.text((W/2,H*.14),title,font=f,fill='#0B1220',anchor='mm')
 d.text((W/2,H*.92),'PROTOTYPE — mascot tạm',font=small,fill='#0B1220',anchor='mm')
 p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait(): raise RuntimeError('ffmpeg failed')
