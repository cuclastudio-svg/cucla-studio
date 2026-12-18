import json
from pathlib import Path
from PIL import ImageFont, ImageDraw
CONFIG=json.loads((Path(__file__).resolve().parents[1]/'config/layout.json').read_text())
def safe_rect(width,height):
    s=CONFIG['short']['safe']
    return tuple(round(s[k]*(width/1080 if k in ('left','right') else height/1920)) for k in ('left','top','right','bottom'))
def validate_bounds(bounds,width,height):
    l,t,r,b=safe_rect(width,height)
    if not (l<=bounds[0]<=bounds[2]<=r and t<=bounds[1]<=bounds[3]<=b):
        raise ValueError(f'Outside safe zone: {bounds}')
def draw_caption(image,text,font_path,video_format='short'):
    if video_format!='short' or not text.strip(): return
    if not Path(font_path).is_file(): raise FileNotFoundError('Approved CUCLA font required')
    w,h=image.size
    c=CONFIG['short']['caption']; l,t,r,b=safe_rect(w,h)
    d=ImageDraw.Draw(image); stroke=max(2,round(c['stroke_width']*w/1080))
    for size in range(round(c['font_size']*w/1080),round(36*w/1080)-1,-1):
        f=ImageFont.truetype(str(font_path),size)
        lines=[]; line=''
        for word in text.split():
            trial=(line+' '+word).strip()
            if d.textlength(trial,font=f)>r-l-4*stroke and line:
                lines.append(line); line=word
            else: line=trial
        if line: lines.append(line)
        if len(lines)<=2 and all(d.textlength(x,font=f)<=r-l-4*stroke for x in lines): break
    else: raise ValueError('Split caption into shorter timed cues')
    msg='\n'.join(lines); x=round(c['center_x']*w/1080); y=round(c['center_y']*h/1920)
    spacing=max(2,round(size*.08))
    bounds=d.multiline_textbbox((x,y),msg,font=f,anchor='mm',align='center',spacing=spacing,stroke_width=stroke)
    dx=max(1,round(2*w/1080)); dy=max(2,round(4*w/1080))
    validate_bounds((bounds[0],bounds[1],bounds[2]+dx,bounds[3]+dy),w,h)
    d.multiline_text((x+dx,y+dy),msg,font=f,anchor='mm',align='center',spacing=spacing,fill='#555555',stroke_width=stroke,stroke_fill='#555555')
    d.multiline_text((x,y),msg,font=f,anchor='mm',align='center',spacing=spacing,fill=c['fill'],stroke_width=stroke,stroke_fill=c['stroke'])
