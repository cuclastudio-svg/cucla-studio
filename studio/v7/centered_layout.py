"""Portrait layout: centered safe bands, native subject drawing, no pasted panels."""
from PIL import ImageFont, ImageDraw
from fontTools.ttLib import TTFont
import branding as brand
import functools, math, subprocess
from pathlib import Path
CX=540
SAFE=(230,220,850,1450)
EMOTIONS={'hook':('surprised',210),'air':('curious',165),'scope':('thinking',180),'pressure':('thinking',190),'lungs':('afraid',170),'blood':('skeptical',160),'fire':('wow',190),'engine':('confused',180),'sky':('curious',170),'water':('happy',200),'return':('excited',165),'limits':('skeptical',180),'ending':('happy',230)}
FOOT={'hook':'GIẢ ĐỊNH KHOA HỌC','air':'GẦN 21% LÀ OXY','scope':'CHỈ MẤT OXY TRONG KHÍ','pressure':'GIỮ NHIỆT ĐỘ VÀ THỂ TÍCH','lungs':'KHÔNG CÓ THÊM OXY','blood':'OXY TRONG MÁU VẪN CÒN','fire':'MẤT CHẤT OXY HÓA','engine':'QUÁ TRÌNH CHÁY GIÁN ĐOẠN','sky':'NITƠ VẪN TÁN XẠ ÁNH SÁNG','water':'LIÊN KẾT TRONG NƯỚC GIỮ NGUYÊN','return':'CHƯA CHẮC PHỤC HỒI NGAY','limits':'HỆ QUẢ TÙY GIẢ ĐỊNH','ending':'BẠN CÒN TÒ MÒ ĐIỀU GÌ?'}
@functools.lru_cache(None)
def font(n):
    for weight in ('SemiBold','Bold','Regular'):
        p=Path('/usr/share/fonts/truetype/noto')/f'NotoSans-{weight}.ttf'
        if p.is_file():return ImageFont.truetype(str(p),n)
    p=subprocess.check_output(['fc-match','-f','%{file}','Noto Sans:style=Bold'],text=True)
    return ImageFont.truetype(p,n)
class SubjectDraw:
    """Apply uniform layout transform to vector primitives, not a raster panel."""
    def __init__(self,d):self.d=d
    def xy(self,xy):return (540+(xy[0]-475)*.82,775+(xy[1]-850)*.82)
    def box(self,b):return (*self.xy(b[:2]),*self.xy(b[2:]))
    def points(self,p):
        if isinstance(p[0],(tuple,list)):return [self.xy(x) for x in p]
        return [self.xy(p[i:i+2]) for i in range(0,len(p),2)]
    def kw(self,k):
        if 'width' in k:k['width']=max(1,round(k['width']*.82))
        if 'radius' in k:k['radius']=round(k['radius']*.82)
        return k
    def ellipse(self,b,**k):self.d.ellipse(self.box(b),**self.kw(k))
    def arc(self,b,*a,**k):self.d.arc(self.box(b),*a,**self.kw(k))
    def rectangle(self,b,**k):self.d.rectangle(self.box(b),**self.kw(k))
    def rounded_rectangle(self,b,**k):self.d.rounded_rectangle(self.box(b),**self.kw(k))
    def line(self,p,**k):self.d.line(self.points(p),**self.kw(k))
    def polygon(self,p,**k):self.d.polygon(self.points(p),**self.kw(k))
    def textlength(self,s,font):return self.d.textlength(s,font=font)
    def text(self,xy,s,font,**k):self.d.text(self.xy(xy),s,font=font.font_variant(size=max(15,round(font.size*.82))),**k)
@functools.lru_cache(None)
def glyphs():return TTFont(brand.brand_path()).getBestCmap()
def brand_lines(d,s,y,n,fg,maxwidth=620,leading=59,stroke=None):
    assert all(ord(c) in glyphs() for c in s),s
    words=s.split();lines=[''];f=brand.display(n)
    for w in words:
        candidate=(lines[-1]+' '+w).strip()
        if lines[-1] and d.textlength(candidate,font=f)>maxwidth:lines.append(w)
        else:lines[-1]=candidate
    assert len(lines)<=3,(s,lines)
    for i,line in enumerate(lines):
        yy=y+(i-(len(lines)-1)/2)*leading
        while d.textlength(line,font=f)>maxwidth and f.size>20:f=brand.display(f.size-1)
        bb=d.textbbox((CX,yy),line,font=f,anchor='mm',stroke_width=1 if stroke else 0)
        assert SAFE[0]<=bb[0]<bb[2]<=SAFE[2] and SAFE[1]<=bb[1]<bb[3]<=SAFE[3],(line,bb)
        d.text((CX,yy),line,font=f,fill=fg,anchor='mm',stroke_width=1 if stroke else 0,stroke_fill=stroke)
    return lines

def overlay(im,k,title,t,at,mascot,dark):
    emo,size=EMOTIONS[k];mascot(im,t,emo,CX,1200,size,at)
    d=ImageDraw.Draw(im);brand.watermark(d,108,239,dark,34)
    brand_lines(d,title,395,66,'#FFF5E5' if dark else '#101C31',leading=70)
    fg='#FFF5E5' if dark or k=='water' else '#192847'
    brand_lines(d,FOOT[k],1380,46,fg,leading=48,stroke='#192847' if k=='water' else None)
    return im
