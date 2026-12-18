from pathlib import Path
Path('output').mkdir(exist_ok=True)
from longform.incursion.cast_v3 import *
s=ca.ImageSurface(ca.FORMAT_RGB24,1500,1500);c=ca.Context(s)
for k,name in enumerate(names):
 x,y=k%3*500,k//3*500
 rect(c,x,y,500,500,['13293F','1E3951'][(k+k//3)%2])
 glow(c,x+250,y+208,233,'3378B6',.65)
 oval(c,x+250,y+401,111,13,N,.5)
 guest(c,k,x+250,y+156,1,1.08)
 text(c,name,x+250,y+455,32,439,W)
s.write_to_png('output/Cucla_Cast_V3.png')
