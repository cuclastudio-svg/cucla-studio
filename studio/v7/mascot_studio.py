"""CUCLA 2D vector rig, research props and silent demo. No network/TTS."""
import argparse, functools, json, math, subprocess, hashlib, pathlib, io
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
import cairosvg
P=pathlib.Path(__file__).resolve().parent
INK='#151522'; FUR='#24242e'; GOLD='#ffc730'; PAPER='#ece9df'; BLUE='#2d3a7a'; CYAN='#4cc9ff'; RED='#ff3b4a'; WHITE='#f7f5f3'
# Editable source shapes, traced interpretation of the approved 2D neutral design.
PARTS={
 'tail':'''<path d="M132 365 C101 367 91 327 61 331 C35 334 22 355 20 377 C42 359 58 368 78 385 C101 408 133 411 164 389 L162 358Z" fill="#ff3b4a" stroke="#151522" stroke-width="8"/><path d="M34 356 Q58 334 81 350 Q119 389 153 375" fill="none" stroke="#ff8590" stroke-width="8" stroke-linecap="round"/>''',
 'body':'''<path d="M140 345 C118 359 108 390 103 415 Q94 440 126 446 Q148 452 170 442 Q196 432 219 451 Q243 464 266 449 Q284 434 312 441 Q343 446 348 421 Q347 397 321 368 Q307 346 284 349Z" fill="#e8e8ef" stroke="#151522" stroke-width="8"/><path d="M124 417 Q134 389 155 379 Q169 375 168 390 Q154 403 151 421 Q146 432 131 430Z M299 380 Q318 390 326 409 Q328 423 314 421 Q300 414 291 396Z" fill="#fff"/><path d="M107 427 Q142 441 170 426 Q195 419 222 440 Q246 449 264 434 Q294 422 345 429 Q340 445 313 441 Q284 434 266 449 Q243 464 219 451 Q196 432 170 442 Q148 452 126 446Z" fill="#bcbfd2" opacity=".8"/>''',
 'head':'''<path d="M84 163 L108 142 L102 123 L131 126 L136 103 L159 109 L173 87 L194 100 L212 82 L229 98 L249 83 L269 101 L291 94 L298 112 L321 109 L328 132 L351 132 L345 153 L374 169 L357 182 L386 204 L366 215 L387 238 L368 249 L378 275 L359 284 L365 305 L343 313 L348 335 L324 339 L315 359 L293 351 L279 372 L260 361 L241 379 L221 367 L201 379 L181 361 L161 370 L148 349 L126 354 L117 335 L94 339 L96 316 L76 309 L85 287 L64 273 L80 251 L60 235 L78 215 L59 198 L83 184Z" fill="#252530" stroke="#151522" stroke-width="8" stroke-linejoin="round"/><path d="M85 190 Q112 161 141 161 L119 182 L150 177 Q131 192 120 210 L91 211Z M100 267 L119 246 L116 276 L135 270 L116 299 L99 309Z M152 326 L177 309 L171 337 L191 347 L174 348Z M263 118 L285 110 L303 130 L279 129 L289 147 L262 138Z M311 311 L343 292 L332 324 L310 335Z" fill="#383843"/><path d="M91 230 L113 220 L99 238 M127 153 L144 143 M162 349 L173 354 M330 286 L345 268" fill="none" stroke="#11111b" stroke-width="5" stroke-linecap="round"/>''',
 'eye':'''<ellipse cx="245" cy="232" rx="88" ry="91" fill="#fffaf4" stroke="#151522" stroke-width="9"/><ellipse cx="245" cy="232" rx="78" ry="81" fill="none" stroke="#e6dce0" stroke-width="5"/>''',
 'pupil':'''<ellipse cx="245" cy="230" rx="44" ry="51" fill="#a65b05" stroke="#151522" stroke-width="5"/><path d="M204 244 Q245 270 286 242 Q279 280 245 281 Q214 280 204 244" fill="#ffd11c"/><path d="M210 252 L222 269 L225 251 M235 260 L245 277 L251 258 M266 252 L270 270 L282 249" fill="#ffab08"/><ellipse cx="245" cy="222" rx="26" ry="34" fill="#151522"/><ellipse cx="227" cy="202" rx="11" ry="12" fill="#fff"/><circle cx="264" cy="213" r="5" fill="#fff"/>''',
 'goggles':'''<path d="M110 139 Q83 161 89 211 L103 221 L118 210 Q110 167 144 143 M281 115 Q321 122 344 156 L329 166 Q310 139 277 137" fill="#805023" stroke="#151522" stroke-width="7"/><path d="M100 174 L110 166 L108 193 L96 200" fill="#d99c43"/><g transform="rotate(-16 148 111)"><ellipse cx="148" cy="119" rx="65" ry="43" fill="#af6e07" stroke="#151522" stroke-width="7"/><ellipse cx="148" cy="108" rx="65" ry="40" fill="#ffc730" stroke="#151522" stroke-width="7"/><ellipse cx="148" cy="108" rx="48" ry="27" fill="#244992" stroke="#9c6508" stroke-width="5"/><path d="M110 104 Q133 83 174 92 L150 99 L125 112Z" fill="#9ed9ff"/><path d="M118 82 Q145 73 175 85" fill="none" stroke="#fff2a4" stroke-width="5" stroke-linecap="round"/></g><g transform="rotate(9 267 94)"><ellipse cx="267" cy="102" rx="57" ry="37" fill="#ad6a09" stroke="#151522" stroke-width="7"/><ellipse cx="267" cy="91" rx="57" ry="36" fill="#ffc730" stroke="#151522" stroke-width="7"/><ellipse cx="267" cy="91" rx="42" ry="23" fill="#244992" stroke="#9c6508" stroke-width="5"/><path d="M234 87 Q251 70 282 78 L263 85 L242 95Z" fill="#a7ddff"/><path d="M243 65 Q269 57 286 70" fill="none" stroke="#fff2a4" stroke-width="5" stroke-linecap="round"/></g><path d="M206 108 Q210 95 215 105" fill="none" stroke="#b0750f" stroke-width="9"/>'''
}
# eye aperture, iris scale, mouth, brow tilt, head tilt, squash
E={
'excited':(1.10,1,'grin',-8,-5,1.05),'curious':(.92,1,'none',-18,5,1),'surprised':(1.18,.53,'o',0,-5,1.08),'happy':(.1,1,'grin',0,-3,1),'determined':(.53,.85,'line',22,-7,1.06),'thinking':(.72,.85,'frown',-22,6,.98),'skeptical':(.42,.85,'line',-24,7,.94),'wow':(1.12,.83,'o',0,-4,1.10),'tired':(.36,.7,'frown',6,8,.86),'idea':(1.02,.92,'grin',-8,-5,1.04),'panic':(1.2,.38,'wave',0,-9,.84),'afraid':(1.1,.42,'wave',-12,7,.88),'dizzy':(.70,.9,'wave',0,0,.92),'cold':(.53,.7,'wave',-9,0,.82),'hot':(.48,.75,'tongue',5,6,.80),'exhausted':(.18,.6,'o',0,10,.73),'confused':(.82,.83,'o',-30,-7,.97),'thrilled':(1.11,1,'grin',0,-5,1.12),'calm':(.1,1,'smile',0,0,1),'satisfied':(.1,1,'smile',0,-4,.97),
'shocked':(1.23,.35,'o',0,-7,1.04),'eureka':(1.05,.95,'grin',-9,-4,1.10),'laughing':(.1,1,'grin',0,-7,1.10),'crying':(.12,1,'wave',10,4,.82),'nervous':(.62,.58,'wave',-13,6,.92),'proud':(.80,.9,'smile',-3,-8,1.08),'angry':(.47,.75,'frown',28,-5,1.02),'embarrassed':(.65,.65,'smile',-7,5,.91),'thinking_hard':(.35,.7,'line',24,8,.88),'sleepy':(.15,.6,'o',0,9,.79)}
PROPS=('magnifier','book','laptop','map','remote','binoculars','telescope','board','flask','earth')
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def svg(s):return '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="480" viewBox="0 0 480 480">'+s+'</svg>'
@functools.lru_cache(maxsize=128)
def raster(s):return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg(s).encode(),output_width=300,output_height=300))).convert('RGBA')
# Independent transform around a registered pivot; composed in full canvas.
def transform(im,pivot,dx=0,dy=0,angle=0,sx=1,sy=1):
 if dx==0 and dy==0 and angle==0 and sx==1 and sy==1:return im.copy()
 ratio=im.width/480; x,y=(pivot[0]*ratio,pivot[1]*ratio);dx*=ratio;dy*=ratio;q=math.radians(angle);c,s=math.cos(q),math.sin(q);a=c*sx;b=-s*sy;d=s*sx;e=c*sy;f=x+dx-a*x-b*y;g=y+dy-d*x-e*y;det=a*e-b*d
 return im.transform(im.size,Image.Transform.AFFINE,(e/det,-b/det,(b*g-e*f)/det,-d/det,a/det,(d*f-a*g)/det),Image.Resampling.BILINEAR)
def face(mouth,brow,ap,emotion):
 s=''; y=232-91*ap-11
 if ap>.18:s+=f'<path d="M180 {y+brow*.45} Q220 {y-6} 278 {y-brow*.45}" fill="none" stroke="#151522" stroke-width="9" stroke-linecap="round"/>'
 if mouth=='grin':s+='<path d="M218 332 Q245 339 267 330 Q260 362 242 363 Q224 361 218 332" fill="#151522"/><path d="M230 352 Q246 341 257 354 Q246 364 235 358" fill="#ff7580"/>'
 elif mouth=='o':s+='<ellipse cx="244" cy="337" rx="13" ry="17" fill="#151522"/><ellipse cx="244" cy="347" rx="7" ry="5" fill="#ff7580"/>'
 elif mouth=='wave':s+='<path d="M221 340 Q229 325 237 340 T253 340 T269 340" fill="none" stroke="#f4e9e5" stroke-width="5" stroke-linecap="round"/>'
 elif mouth=='tongue':s+='<path d="M222 332 Q245 341 265 332 Q263 359 242 359 Q222 355 222 332" fill="#151522"/><path d="M236 344 Q250 337 256 350 Q263 375 246 373 Q233 369 236 344" fill="#ff7580" stroke="#151522" stroke-width="4"/>'
 elif mouth in ('smile','frown','line'):
  yy=350 if mouth=='smile' else 326 if mouth=='frown' else 338
  s+=f'<path d="M225 338 Q245 {yy} 264 338" fill="none" stroke="#151522" stroke-width="6" stroke-linecap="round"/>'
 if emotion=='embarrassed':s+='<ellipse cx="168" cy="308" rx="15" ry="8" fill="#ff7580" opacity=".65"/><ellipse cx="321" cy="308" rx="15" ry="8" fill="#ff7580" opacity=".65"/>'
 if emotion in ('crying','nervous','hot'):s+='<path d="M332 250 Q354 282 338 290 Q321 295 322 278Z" fill="#4cc9ff" stroke="#151522" stroke-width="4"/>'
 return s
@functools.lru_cache(maxsize=256)
def face_img(mouth,brow,ap,emotion):return raster(face(mouth,brow,ap,emotion))
@functools.lru_cache(maxsize=1)
def layers():return {k:raster(v) for k,v in PARTS.items()}
def mascot(t,emotion='curious',gaze=(0,0),pose=None):
 p=pose or {};ap,iris,mouth,brow,lean,sy=E[emotion];L=layers();out=Image.new('RGBA',(300,300));sy=max(.62,min(1.33,sy*p.get('squash',1)))
 dy=p.get('head_y',0)+15*(1-sy)+1.8*math.sin(t*2.2);dx=p.get('head_x',0);a=lean+p.get('lean',0)
 out.alpha_composite(transform(L['tail'],(151,378),angle=p.get('tail',0)+5*math.sin(t*3.1)))
 out.alpha_composite(transform(L['body'],(223,444),sx=1/math.sqrt(sy),sy=sy))
 H=Image.new('RGBA',(300,300));H.alpha_composite(L['head']);blink=math.exp(-((t-2.3)/.065)**2)
 eyeap=max(.06,min(1.15,ap*(1-.95*blink)*p.get('eye',1)))
 if ap<=.15 or eyeap<.13:
  H.alpha_composite(transform(L['eye'],(245,232),sy=.48 if ap<=.15 else .10))
  if ap<=.15:H.alpha_composite(raster('<path d="M200 236 Q245 198 290 236" fill="none" stroke="#151522" stroke-width="10" stroke-linecap="round"/>'))
 else:
  eye=transform(L['eye'],(245,232),sy=eyeap);H.alpha_composite(eye)
  px=max(-1,min(1,gaze[0]))*25;py=max(-1,min(1,gaze[1]))*17
  pup=transform(L['pupil'],(245,230),dx=px,dy=py,sy=iris*min(1,eyeap),sx=iris)
  pup.putalpha(ImageChops.multiply(pup.getchannel('A'),eye.getchannel('A')));H.alpha_composite(pup)
  if emotion=='dizzy':H.alpha_composite(raster('<path d="M245 231 c0 -17 29 -15 29 4 c0 27 -55 31 -59 -3 c-4 -40 76 -46 81 0" fill="none" stroke="#151522" stroke-width="5"/>'))
 H.alpha_composite(face_img(mouth,brow,round(ap,2),emotion));H.alpha_composite(transform(L['goggles'],(215,115),dy=p.get('goggles',0),angle=p.get('goggle_angle',0)))
 out.alpha_composite(transform(H,(220,340),dx=dx,dy=dy,angle=a));return out

def prop(name,t=0):
 S={
 'magnifier':'<g transform="rotate(-29 240 260)"><rect x="220" y="291" width="29" height="120" rx="14" fill="#b37532" stroke="#151522" stroke-width="7"/><circle cx="234" cy="235" r="75" fill="#ffc730" stroke="#151522" stroke-width="8"/><circle cx="234" cy="235" r="59" fill="#b7e9ff" fill-opacity=".58" stroke="#244992" stroke-width="5"/><path d="M191 230 Q194 201 223 191" fill="none" stroke="white" stroke-width="9" stroke-linecap="round"/></g>',
 'book':'<path d="M90 252 Q160 224 240 264 Q315 225 388 251 L388 389 Q315 360 240 403 Q165 365 90 390Z" fill="#3568bf" stroke="#151522" stroke-width="8"/><path d="M103 254 Q169 237 240 272 Q311 238 375 253 L375 368 Q312 354 240 389 Q169 355 103 369Z" fill="#fff5e5" stroke="#151522" stroke-width="4"/><path d="M240 272 V389 M124 278 L213 298 M124 303 L213 322 M264 295 L351 278 M264 321 L351 303" stroke="#70809b" stroke-width="5"/>',
 'laptop':'<path d="M105 212 H365 Q376 212 376 225 V368 H94 V225 Q94 212 105 212Z" fill="#3461a3" stroke="#151522" stroke-width="8"/><rect x="112" y="230" width="246" height="118" rx="8" fill="#bce8fa"/><path d="M130 326 L180 278 L225 301 L302 250 L340 260" fill="none" stroke="#227d74" stroke-width="8"/><path d="M74 369 H398 L414 389 Q411 400 391 400 H85 Q64 400 64 389Z" fill="#b7c5d6" stroke="#151522" stroke-width="7"/>',
 'map':'<path d="M85 240 L180 216 L274 243 L375 215 V386 L274 412 L180 385 L85 409Z" fill="#fff5d1" stroke="#151522" stroke-width="7"/><path d="M180 216 V385 M274 243 V412 M95 289 Q160 260 200 317 T365 294" fill="none" stroke="#49ac91" stroke-width="11"/><path d="M295 267 C272 242 248 276 270 303 L295 333 L320 302 C344 270 311 246 295 267" fill="#ff4d4d" stroke="#151522" stroke-width="5"/><circle cx="295" cy="284" r="10" fill="#fff"/>',
 'remote':'<rect x="177" y="160" width="123" height="233" rx="22" fill="#555b72" stroke="#151522" stroke-width="8"/><path d="M238 160 V108" stroke="#151522" stroke-width="8"/><circle cx="238" cy="101" r="12" fill="#ff4d4d"/><circle cx="238" cy="214" r="29" fill="#ffc730" stroke="#151522" stroke-width="5"/><rect x="202" y="273" width="72" height="23" rx="7" fill="#4cc9ff"/><rect x="202" y="313" width="72" height="23" rx="7" fill="#ff4d4d"/>',
 'binoculars':'<path d="M122 170 H209 L221 222 H259 L271 170 H358 L380 330 H254 L240 272 L226 330 H100Z" fill="#2d3a7a" stroke="#151522" stroke-width="8"/><ellipse cx="164" cy="306" rx="57" ry="50" fill="#ffc730" stroke="#151522" stroke-width="7"/><ellipse cx="316" cy="306" rx="57" ry="50" fill="#ffc730" stroke="#151522" stroke-width="7"/><ellipse cx="164" cy="306" rx="39" ry="33" fill="#4cc9ff" stroke="#151522" stroke-width="5"/><ellipse cx="316" cy="306" rx="39" ry="33" fill="#4cc9ff" stroke="#151522" stroke-width="5"/>',
 'telescope':'<path d="M234 267 L150 420 M234 267 L319 420 M234 267 V425" stroke="#151522" stroke-width="13" stroke-linecap="round"/><g transform="rotate(-25 235 200)"><rect x="106" y="160" width="258" height="83" rx="24" fill="#ffc730" stroke="#151522" stroke-width="8"/><rect x="320" y="145" width="58" height="112" rx="16" fill="#2d3a7a" stroke="#151522" stroke-width="7"/><ellipse cx="374" cy="201" rx="18" ry="45" fill="#4cc9ff" stroke="#151522" stroke-width="5"/><rect x="80" y="179" width="43" height="47" rx="7" fill="#2d3a7a" stroke="#151522" stroke-width="6"/></g>',
 'board':'<path d="M147 345 L115 423 M333 345 L365 423" stroke="#151522" stroke-width="13"/><rect x="72" y="120" width="336" height="234" rx="15" fill="#ad743c" stroke="#151522" stroke-width="8"/><rect x="88" y="136" width="304" height="202" rx="5" fill="#36786a"/><path d="M120 292 L187 227 L238 258 L350 176 M130 176 H225 M130 198 H194" fill="none" stroke="#fff5e5" stroke-width="8" stroke-linecap="round"/>',
 'flask':'<path d="M195 114 H285 L275 135 V234 L344 351 Q366 390 327 404 H153 Q114 390 136 351 L205 234 V135Z" fill="#d0effa" fill-opacity=".9" stroke="#151522" stroke-width="8"/><path d="M157 344 Q200 320 241 343 T323 344 L343 378 Q345 395 323 395 H156 Q135 395 139 378Z" fill="#ab65e1"/><path d="M214 153 V238 L176 307" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/>',
 'earth':'<circle cx="240" cy="260" r="120" fill="#4cc9ff" stroke="#151522" stroke-width="8"/><path d="M162 169 L224 155 L248 187 L216 207 L225 243 L177 260 L152 218Z M250 263 L293 240 L339 264 L311 306 L320 333 L272 359 L250 319Z M290 151 L330 171 L351 207 L317 225 L284 192Z" fill="#43a98c"/><path d="M146 236 Q150 185 203 163" fill="none" stroke="#e5ffff" stroke-width="8" stroke-linecap="round"/>'}
 return raster(S[name])
SCENES=[('research','SOI KÍNH LÚP','curious','magnifier'),('reading','ĐỌC TÀI LIỆU','thinking','book'),('data','PHÂN TÍCH DỮ LIỆU','determined','laptop'),('experiment','THỬ NGHIỆM','eureka','flask'),('space','QUAN SÁT VŨ TRỤ','wow','telescope'),('explain','GIẢI THÍCH','idea','board'),('zero_gravity','MẤT TRỌNG LỰC','thrilled',None),('wind','GIÓ MẠNH','afraid',None),('impact','VA CHẠM','panic',None),('water','DƯỚI NƯỚC','surprised',None),('gravity','TRỌNG LỰC TĂNG','exhausted',None),('ending','KHÁM PHÁ THÀNH CÔNG','proud','earth')]
@functools.lru_cache(maxsize=32)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def text(d,xy,s,n,fill=INK,anchor='mm'):d.text(xy,s,font=font(n),fill=fill,anchor=anchor)
def paste(im,sprite,cx,cy,sz,rotation=0):
 a=sprite.resize((int(sz),int(sz)),Image.Resampling.LANCZOS)
 if rotation:a=a.rotate(rotation,Image.Resampling.BICUBIC,expand=True)
 im.paste(a,(round(cx-a.width/2),round(cy-a.height/2)),a)
def bg(w,h):
 im=Image.new('RGB',(w,h),PAPER);d=ImageDraw.Draw(im)
 for x in range(0,w,24):d.line((x,0,x,h),fill='#c5c1b6' if x%120==0 else '#dedad0')
 for y in range(0,h,24):d.line((0,y,w,y),fill='#c5c1b6' if y%120==0 else '#dedad0')
 return im

def frame(base,i,t,vertical):
 kind,title,emotion,pr=SCENES[i];im=base.copy();d=ImageDraw.Draw(im);w,h=im.size;u=t/3;v=ease(u);pose={};gaze=(.7,0);rot=0
 # Layout in normalized canvas, with action on the right and mascot remaining in the left zone on wide.
 cx,cy=(w*.43,h*.46) if vertical else (w*.29,h*.61); sz=w*.68 if vertical else h*.63
 actionx,actiony=(w*.60,h*.54) if vertical else (w*.68,h*.51)
 text(d,(w*.10,h*.10 if vertical else h*.07),'cucla.studio',int(w*.035 if vertical else w*.021),anchor='lm')
 tn=int(w*.048 if vertical else w*.031); maxw=w*(.68 if vertical else .58)
 while d.textlength(title,font=font(tn))>maxw:tn-=1
 text(d,(w*.44 if vertical else w*.68,h*.19 if vertical else h*.18),title,tn)
 if kind=='research':gaze=(.65+.25*math.sin(t*2),.1);emotion='curious' if t<1.6 else 'eureka';actionx=cx+sz*.09+sz*.05*math.sin(t*2);actiony=cy+sz*.045
 elif kind=='reading':gaze=(.6*math.sin(t*2.5),.8);pose['head_y']=5;actionx=cx+sz*.18 if vertical else cx+sz*.24;actiony=cy+sz*.22
 elif kind=='data':gaze=(.8,.3);emotion='thinking_hard' if t<1.8 else 'idea';actionx=cx+sz*.20 if vertical else actionx;actiony=cy+sz*.21 if vertical else actiony
 elif kind=='experiment':gaze=(.9,.25);actionx=cx+sz*.38;actiony=cy+sz*.17
 elif kind=='space':gaze=(.9,-.9);actionx=cx+sz*.42 if vertical else actionx;actiony=cy+sz*.08 if vertical else actiony
 elif kind=='explain':gaze=(.9,-.2);actionx=cx+sz*.39 if vertical else actionx;actiony=cy+sz*.16 if vertical else actiony
 elif kind=='zero_gravity':cx+=sz*.20*math.sin(t*1.3);cy-=sz*.28*v;rot=18*math.sin(t*1.5);pose['tail']=24*math.sin(t*3);gaze=(.3,-.8)
 elif kind=='wind':k=math.sin(math.pi*u)**.7;cx+=sz*.26*k;rot=-13*k;pose.update(tail=-33*k,head_x=12*k,eye=.8,lean=8*k);gaze=(-.9,0)
 elif kind=='impact':hit=1.22;z=max(0,t-hit);kick=(1-math.exp(-z*13))*math.exp(-z*2.3);cx+=sz*.24*kick;rot=-28*kick;pose.update(squash=1-.32*math.exp(-((t-hit)/.13)**2),goggles=10*kick,tail=30*kick);gaze=(-.8,0)
 elif kind=='water':cy+=sz*.075*math.sin(t*3);rot=8*math.sin(t*2);pose['tail']=14*math.sin(t*3);gaze=(.7,.6)
 elif kind=='gravity':pose.update(squash=1-.30*v,head_y=12*v,tail=-20*v);cy+=sz*.07*v;gaze=(0,.8)
 elif kind=='ending':gaze=(.7,-.1);emotion='proud' if t<1.3 else 'thrilled';actionx=cx+sz*.38 if vertical else actionx;actiony=cy+sz*.06 if vertical else actiony
 # Contextual graphics are attached to the action, not permanent paper decoration.
 if kind=='space' or kind=='zero_gravity':
  for j in range(10):
   x=w*(.15+(j*17%68)/100);y=h*(.28+(j*23%36)/100);r=2+2*(j%2);d.line((x-r,y,x+r,y),fill=BLUE,width=2);d.line((x,y-r,x,y+r),fill=BLUE,width=2)
 if kind=='wind':
  for j in range(12):
   x=w*(.08+((j*.19+t*.65)%.70));y=h*(.30+(j*13%33)/100);d.line((x,y,x+w*.08,y),fill='#78b2d0',width=4)
 if kind=='gravity':
  for j in range(5):
   x=w*(.14+j*.15);y=h*.28;d.line((x,y,x,y+sz*.16*v),fill=BLUE,width=5);d.polygon([(x-8,y+sz*.16*v-10),(x+8,y+sz*.16*v-10),(x,y+sz*.16*v+5)],fill=BLUE)
 if kind=='water':
  yy=cy+sz*.13;d.rectangle((w*.10,yy,w*.82 if vertical else w*.49,h*.69 if vertical else h*.85),fill='#b7e3f1')
  for j in range(9):
   x=w*(.14+(j*13%(66 if vertical else 32))/100);y=yy+((j*37-t*70)%max(25,int(sz*.30)));r=4+j%4*2;d.ellipse((x-r,y-r,x+r,y+r),outline='#3788aa',width=2)
 if kind=='impact':
  x=cx-sz*.63+min(t/1.22,1)*sz*.42;y=cy-sz*.03;d.ellipse((x-26,y-26,x+26,y+26),fill='#8d9db1',outline=INK,width=4)
  if 1.22<t<1.65:
   for j in range(8):
    a=j*math.tau/8;r=sz*(.16+(t-1.22)*.5);d.line((x+r*math.cos(a),y+r*math.sin(a),x+(r+16)*math.cos(a),y+(r+16)*math.sin(a)),fill=GOLD,width=5)
 paste(im,mascot(t,emotion,gaze,pose),cx,cy,sz,rot)
 if pr:
  psize=sz*(.58 if vertical else .82);psize*=.93+.07*ease(t/.45)
  if kind in ('reading','research'):psize=sz*.66
  if kind in ('research','reading','experiment'):
   d=ImageDraw.Draw(im); start=(cx+sz*.10,cy+sz*.34);end=(actionx+psize*.04,actiony+psize*.22)
   d.line((start,end),fill=INK,width=max(5,int(sz*.045)));d.line((start,end),fill='#e8e8ef',width=max(3,int(sz*.029)))
  paste(im,prop(pr),actionx,actiony,psize,(-4+5*math.sin(t*2)) if kind=='research' else 0)
  if kind=='experiment':
   d=ImageDraw.Draw(im)
   for j in range(5):
    r=3+j%3*2;x=actionx+(j-2)*10;y=actiony-psize*.20-((j*15+t*30)%55);d.ellipse((x-r,y-r,x+r,y+r),outline='#a660d1',width=3)
 d=ImageDraw.Draw(im)
 text(d,(w*.44 if vertical else w*.68,h*.76 if vertical else h*.81),emotion.replace('_',' ').upper(),int(w*.035 if vertical else w*.023),BLUE)
 text(d,(w*.44 if vertical else w*.68,h*.80 if vertical else h*.87),'DEMO 2D  •  KHÔNG LỜI',int(w*.026 if vertical else w*.018),BLUE)
 return im

def write_assets(out):
 a=out/'assets';a.mkdir(exist_ok=True);(a/'mascot.svg').write_text(svg(''.join(PARTS.values())),encoding='utf-8')
 for k,s in PARTS.items():(a/(k+'.svg')).write_text(svg(s),encoding='utf-8')
 for name in PROPS:prop(name).save(a/(name+'.png'))
 (a/'rig.json').write_text(json.dumps({'status':'NEW_2D_VECTOR_CANDIDATE','pivots':{'tail':[151,378],'body':[223,444],'head':[220,340],'eye':[245,232],'pupil':[245,230],'goggles':[215,115]},'emotions':list(E),'props':list(PROPS),'scene_modes':[s[0] for s in SCENES]},indent=2))
 sheet=Image.new('RGB',(1500,6*250),PAPER);d=ImageDraw.Draw(sheet)
 for k,e in enumerate(E):
  x=(k%5)*300;y=(k//5)*250;paste(sheet,mascot(.7,e,(.15,-.1)),x+150,y+105,224);text(d,(x+150,y+229),e.replace('_',' '),22)
 sheet.save(out/'expressions_30.jpg',quality=92)
 sh=Image.new('RGB',(1500,2*310),PAPER);d=ImageDraw.Draw(sh)
 for k,p in enumerate(PROPS):
  x=k%5*300;y=k//5*310;paste(sh,mascot(.5,'curious',(.7,.1)),x+124,y+126,245);paste(sh,prop(p),x+190,y+163,165);text(d,(x+150,y+285),p,22)
 sh.save(out/'props_10.jpg',quality=92)

def run(out,fmt):
 vertical=fmt=='short';w,h=(540,960) if vertical else (960,540);target=(1080,1920) if vertical else (1920,1080);base=bg(w,h);f=out/f'cucla_2d_v3_{fmt}.mp4';fps=12
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf',f'scale={target[0]}:{target[1]}:flags=lanczos','-r','30','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(f)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);samples=[];motion=[]
 try:
  for i in range(len(SCENES)):
   prev=None;ds=[]
   for j in range(36):
    im=frame(base,i,j/fps,vertical);proc.stdin.write(im.tobytes())
    if j in (4,16,30):
     sm=im.resize((180,320) if vertical else (320,180));samples.append(sm)
     if prev is not None:ds.append(sum(ImageStat.Stat(ImageChops.difference(sm,prev)).mean)/3)
     prev=sm
   assert max(ds)>.4,(i,ds);motion.append([round(x,2) for x in ds])
  proc.stdin.close();assert proc.wait()==0
 except BaseException:
  if not proc.stdin.closed:proc.stdin.close()
  proc.kill();proc.wait();f.unlink(missing_ok=True);raise
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]));s=info['streams'][0];assert (s['width'],s['height'])==target and s['r_frame_rate']=='30/1' and int(s['nb_frames'])==1080 and len(info['streams'])==1
 dec=subprocess.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(f),'-vf','blackdetect=d=0.04:pix_th=0.10:pic_th=0.98','-f','null','-'],capture_output=True,text=True,check=True)
 assert 'black_start:' not in dec.stderr
 tw,th=samples[0].size;cols=6;sh=Image.new('RGB',(tw*cols,th*math.ceil(len(samples)/cols)),PAPER)
 for k,im in enumerate(samples):sh.paste(im,(k%cols*tw,k//cols*th))
 sh.save(out/f'contact_{fmt}.jpg',quality=88)
 return {'file':f.name,'size':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'resolution':target,'fps':30,'frames':1080,'seconds':36,'silent':True,'motion':motion,'internal_resolution':[w,h],'animation_fps':12}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',default=str(P/'output'));p.add_argument('--format',choices=['short','long','both','assets'],default='both');a=p.parse_args();out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=True);write_assets(out)
 if a.format!='assets':
  result=[run(out,fmt) for fmt in (['short','long'] if a.format=='both' else [a.format])];(out/'qa.json').write_text(json.dumps({'status':'REVIEW_ONLY','emotions':30,'props':10,'files':result},indent=2));print(json.dumps(result))
