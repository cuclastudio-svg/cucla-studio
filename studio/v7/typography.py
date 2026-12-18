"""Optical spacing for the original title font. Watermark deliberately untouched."""
import functools, unicodedata
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import branding as brand
@functools.lru_cache(maxsize=2048)
def glyph_mask(ch,size):
    f=brand.display(size)
    if ch == 'V':
        # Original V2 uppercase V is visually indistinguishable from U. Reconstruct
        # only this glyph at render time, retaining original cap height and weight.
        ref,y=glyph_mask('U',size); w,h=ref.size
        supersample=4; mask=Image.new('L',(w*supersample,h*supersample));d=ImageDraw.Draw(mask)
        r=max(2,round(h*.215*supersample)); points=[(r,r),(round(w*supersample*.5),h*supersample-r),(w*supersample-r,r)]
        d.line(points,fill=255,width=2*r,joint='curve')
        for x,z in points:d.ellipse((x-r,z-r,x+r,z+r),fill=255)
        return mask.resize((w,h),Image.Resampling.LANCZOS),y
    b=f.getbbox(ch,anchor='ls'); im=Image.new('L',(max(1,b[2]-b[0]+8),max(1,b[3]-b[1]+8)))
    ImageDraw.Draw(im).text((4-b[0],4-b[1]),ch,font=f,anchor='ls',fill=255)
    box=im.getbbox(); return (im.crop(box),b[1]+box[1]-4) if box else (im,0)
@functools.lru_cache(maxsize=512)
def line_mask(s,n):
    # NFC precomposed Vietnamese glyphs, uniform minimum ink-to-ink gap.
    s=unicodedata.normalize('NFC',s); gap=max(3,round(n*.055)); space=max(12,round(n*.34)); x=0; glyphs=[]; pending=0
    for c in s:
        if c.isspace():pending=space;continue
        m,y=glyph_mask(c,n)
        if glyphs:x+=pending or gap
        glyphs.append((m,x,y));x+=m.width;pending=0
    top=min(y for _,_,y in glyphs);bot=max(y+m.height for m,_,y in glyphs)
    out=Image.new('L',(x,bot-top))
    for m,x,y in glyphs:out.paste(m,(x,y-top))
    return out
@functools.lru_cache(maxsize=256)
def title_mask(s,n,limit,maxlines=2):
    words=s.split()
    forced=s.splitlines() if "\n" in s else None
    for size in range(n,19,-1):
        ls=['']
        for w in words:
            trial=(ls[-1]+' '+w).strip()
            if ls[-1] and line_mask(trial,size).width>limit:ls.append(w)
            else:ls[-1]=trial
        if forced: ls=forced
        if len(ls)>maxlines or any(line_mask(l,size).width>limit for l in ls):continue
        # Prefer balanced lines when multiple legal splits exist.
        if len(ls)==2 and not forced:
            options=[]
            for i in range(1,len(words)):
                a,b=' '.join(words[:i]),' '.join(words[i:]); wa,wb=line_mask(a,size).width,line_mask(b,size).width
                if max(wa,wb)<=limit:options.append((abs(wa-wb),a,b))
            if options:_,a,b=min(options);ls=[a,b]
        masks=[line_mask(l,size) for l in ls];leading=max(10,round(size*.17)); w=max(m.width for m in masks);h=sum(m.height for m in masks)+leading*(len(masks)-1);out=Image.new('L',(w,h)); y=0
        for m in masks:out.paste(m,((w-m.width)//2,y));y+=m.height+leading
        return out,size,ls
    raise ValueError('Title overflow '+s)
def draw_title(im,s,x,y,n,limit,fill):
    m,_,_=title_mask(s,n,limit);left=round(x-m.width/2);top=round(y-m.height/2);im.paste(fill,(left,top,left+m.width,top+m.height),m);return left,top,left+m.width,top+m.height
