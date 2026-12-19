"""Ảnh bìa 16:9 theo style kênh (chủ kênh chọn 18/12/2026: như video "2 Trái Đất"): hoàng hôn bến cảng, Cục Lạ to góc trái, hai dòng chữ trắng ngà + cam, một mảng lớn phát sáng bên phải, người phụ nhìn lên.
T..json: "thumb": {"title": ["DÒNG 1", "DÒNG 2"], "stone": "CHỮ KHẮC"} hoặc {"hero": "tên_cận_cảnh", "at": [giây, tiến độ]}, "people": [["tin","worry","surprise",715,1290,1.75,1], ...].
Thử: python -m longform.thumb series/tan_so_47/phim/T02.json ra.jpg"""
import json, random, sys
from math import cos, pi, sin
from pathlib import Path

import cairocffi as ca
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(ROOT), str(ROOT / "studio/v8")) if p not in sys.path]
from longform import cover as C, inserts as I  # noqa: E402
from longform.cover import L, cast41, mask, wordmark  # noqa: E402
from visual_v22.engine import fill, oval, rgb, stroke  # noqa: E402

W, H = 1920, 1080
INK = rgb("#0B1020")
PEOPLE = [["lam", "surprise", "surprise", 925, 1250, 1.65, 1], ["tin", "worry", "surprise", 715, 1290, 1.75, 1]]



def ink_rows(text, size, width):
    """Hàng trên/dưới có nét chữ thật trong mask (Unbounded có lề trên dưới rộng)."""
    m = mask(text, size, 'black', width)[0]
    a = np.frombuffer(m.get_data(), np.uint8).reshape(m.get_height(), m.get_stride())
    r = np.where(a.max(1) > 40)[0]
    return int(r[0]), int(r[-1])

def title_rows(lines, x=60, top=60, width=745, gap=.30):
    """Xếp các dòng tiêu đề theo chiều cao chữ thật: khoảng hở = gap × chiều cao dòng trên."""
    rows, y = [], top
    for i, t in enumerate(lines):
        size = (180, 200)[min(i, 1)]
        a, b = ink_rows(t, size, width)
        rows.append(dict(text=t, x=x, y=y - a, width=width, size=size, tone=('ivory', 'amber')[min(i, 1)]))
        y += int((b - a) * (1 + gap))
    return rows

def make(spec, path):
    src=cv2.imread(str(ROOT / 'longform/releases/incursion48/thumb.jpg')).astype(np.float32)
    # --- bầu trời: dựng lại, bỏ hai Trái Đất và chữ cũ
    ky=[0,120,250,400,520,600,690,735,790,840,875,H]
    def px(x,y):return np.median(src[max(0,y-4):y+5,x-6:x+7].reshape(-1,3),0)
    kc=[px(700,8),px(900,30),px(1000,60)*.97+px(640,500)*.03,px(620,420),px(640,520),px(680,600),px(1230,735),px(1200,752),px(1215,790),px(1215,825),px(1215,842),px(1215,842)]
    ys=np.arange(H);g=np.stack([np.interp(ys,ky,[k[i] for k in kc]) for i in range(3)],1)
    g=cv2.GaussianBlur(g[:,None,:].astype(np.float32),(1,61),0)
    bg=np.repeat(g,W,1)
    m=np.zeros((H,W),np.float32)
    m[735:,1185:]=1;m[:70,:60]=1;m[:75,60:420]=1;m[60:,:34]=1
    m=cv2.GaussianBlur(m,(31,31),0);m[860:,1190:]=1;m[735:,1180:]=np.minimum(m[735:,1180:],np.clip((np.arange(W-1180)-6)/70,0,1))
    # núi + mặt nước phía sau nhân vật
    mt=src[830:908,1302:1405];row=np.hstack([mt[:,::-1],mt]*6)[:,:720]
    bg[830:908,540:1260]=row
    wt=src[925:1080,1690:1910];wr=np.hstack([wt[:,::-1],wt]*4)[:,:720];bg[925:1080,540:1260]=wr
    bg[900:930,540:1260]=np.hstack([src[900:930,1700:1750]]*15)[:,:720]
    f=np.linspace(0,1,40)[:,None,None];bg[830:870,540:1260]=bg[830:870,540:1260]*f+np.repeat(g[830:870],720,1)*(1-f)
    bg[830:,0:540]=bg[830:,540:1080][:,::-1]  # bỏ hẳn nhân vật cũ trong ảnh nền: nối núi, nước sang trái
    out=bg*(1-m[...,None])+src*m[...,None]
    # mây: lấy đúng nét mây gốc
    def cloud(x0,y0,x1,y1,X,Y,s=1,flip=False):
        p=src[y0:y1,x0:x1];b=cv2.GaussianBlur(p,(0,0),40);base=np.repeat(np.median(p,1,keepdims=True),p.shape[1],1)
        a=np.clip((np.abs(p-base).sum(2)-26)/50,0,1)
        if flip:p,a=p[:,::-1],a[:,::-1]
        e=np.ones(a.shape,np.float32);e[:6]=e[-6:]=0;e[:,:14]=e[:,-14:]=0;a=a.astype(np.float32)*cv2.GaussianBlur(e,(0,0),5)
        p=cv2.resize(p,None,fx=s,fy=s);a=cv2.resize(a,None,fx=s,fy=s)[...,None];h,w=a.shape[:2]
        x2,y2=min(W,X+w),min(H,Y+h);out[Y:y2,X:x2]=out[Y:y2,X:x2]*(1-a[:y2-Y,:x2-X])+p[:y2-Y,:x2-X]*a[:y2-Y,:x2-X]
    cloud(110,0,385,80,960,8,1.25,True)

    im=ca.ImageSurface(ca.FORMAT_RGB24,W,H)
    buf=np.frombuffer(im.get_data(),np.uint8).reshape(H,W,4);buf[...,:3]=np.clip(out,0,255).astype(np.uint8);im.mark_dirty()
    c=ca.Context(im);c.set_line_cap(1);c.set_line_join(1)
    # --- tia hải đăng quét lên mảng tường
    lx,ly=1780,752
    c.save();b=ca.LinearGradient(lx,ly,1250,560);b.add_color_stop_rgba(0,1,.9,.55,.95);b.add_color_stop_rgba(1,1,.8,.4,.1)
    c.move_to(lx,ly);c.line_to(900,700);c.line_to(1500,250);c.close_path();c.set_source(b);c.fill();c.restore()
    # --- mảng tường đá khắc tên
    I.glow(c,1370,420,760,(1,.50,.14),.62)
    r=random.Random(5)
    c.save();c.translate(1372,425);c.rotate(-.045)
    P=[(-505,-165),(-420,-262),(-250,-236),(-140,-285),(60,-246),(210,-292),(395,-240),(488,-165),(470,-20),(512,95),(440,215),(270,236),(150,282),(-40,240),(-210,276),(-372,228),(-492,150),(-462,10)]
    fill(c,[(x*1.0+16,y+22) for x,y in P],rgb('#141B30'),16)
    stroke(c,P+[P[0]],(1,.62,.2),34);fill(c,P,rgb('#5E6C84'),13)
    c.save();c.move_to(*P[0]);[c.line_to(*p) for p in P[1:]];c.close_path();c.clip()
    stone = spec.get('stone')
    if stone:
        rows=[-300,-190,-70,60,180,300];cols=['#6C7A92','#5A6880','#74829A','#63718A','#525F78']
        for j in range(5):
            x=-560-(j%2)*110
            while x<560:
                w=r.choice([190,230,260]);a,b0=rows[j],rows[j+1]
                fill(c,[(x,a),(x+w,a),(x+w,b0),(x,b0)],rgb(r.choice(cols)),0)
                c.move_to(x,a);c.line_to(x+w,a);c.line_to(x+w-14,a+13);c.line_to(x+13,a+13);c.line_to(x+13,b0-8);c.line_to(x,b0);c.close_path();c.set_source_rgba(.78,.86,.96,.33);c.fill()
                c.move_to(x+w,a);c.line_to(x+w,b0);c.line_to(x,b0);c.line_to(x+22,b0-16);c.line_to(x+w-16,b0-16);c.close_path();c.set_source_rgba(.06,.09,.18,.38);c.fill()
                for _ in range(3):
                    q,e=x+30+r.random()*(w-70),a+25+r.random()*(b0-a-50);stroke(c,[(q,e),(q+18+r.random()*22,e+r.random()*10-5)],rgb('#3A465E'),4)
                stroke(c,[(x,a),(x+w,a),(x+w,b0)],INK,7);x+=w
        q=ca.LinearGradient(0,-290,0,290);q.add_color_stop_rgba(0,.05,.08,.22,.42);q.add_color_stop_rgba(.5,1,.55,.15,.10);q.add_color_stop_rgba(1,1,.42,.10,.40);c.set_source(q);c.paint()
    else:
        s_ = 1.0
        c.save(); c.translate(-560, -315); c.scale(1120 / W, 1120 / W); I.REG[spec['hero']](c, *spec.get('at', [2.0, .6]), spec['hero']); c.restore()
    for K in ([(-140,-285),(-118,-225),(-150,-190),(-122,-150)],[(210,-292),(190,-230),(226,-195),(205,-150)],[(150,282),(172,225),(138,200),(160,160)],[(-372,228),(-340,190),(-362,160)],[(512,95),(450,110),(436,140)],[(-505,-165),(-440,-150),(-424,-120)]):
        stroke(c,K,INK,17);stroke(c,K,(1,.70,.25),8)
    c.restore()
    if stone:
        k,w,h,_=mask(stone,580,'black',1760);x,y=80,80
        I.glow(c,0,0,520,(1,.62,.18),.5)
        ls=ca.ImageSurface(ca.FORMAT_ARGB32,w+160,h+160);q=ca.Context(ls)
        q.set_source_rgba(1,.86,.62,.9);[q.mask_surface(k,x+d,y+d+4) for d in range(12,27)]
        q.set_source_rgb(*INK)
        for d in (19,12):[q.mask_surface(k,round(x+d*cos(a*pi/10)),round(y+d*sin(a*pi/10))) for a in range(20)]
        q.set_source_rgb(.50,.15,.04);q.mask_surface(k,x,y)
        q.push_group();g2=ca.LinearGradient(0,y,0,y+h);g2.add_color_stop_rgb(0,1,.74,.22);g2.add_color_stop_rgb(.5,1,.94,.62);g2.add_color_stop_rgb(1,1,.60,.16);q.set_source(g2);q.mask_surface(k,x+16,y+24)
        q.set_operator(ca.OPERATOR_DEST_IN);q.set_source_rgb(0,0,0);q.mask_surface(k,x,y);q.pop_group_to_source();q.paint()
        c.save();c.scale(.5,.5);c.set_source_surface(ls,-w/2-80,-h/2-52);c.get_source().set_filter(ca.FILTER_BEST);c.paint();c.restore()
    c.restore()
    for (x,y,s) in ((884,118,22),(868,640,34),(1010,722,20),(1240,742,24),(1600,716,28),(1890,300,20),(1180,118,18)):
        Q=[(x+s*(.8+.4*r.random())*cos(i*pi/3+.3),y+s*(.8+.4*r.random())*sin(i*pi/3+.3)) for i in range(6)];stroke(c,Q+[Q[0]],(1,.6,.2),13);fill(c,Q,rgb('#5E6C84'),7);fill(c,[Q[3],Q[4],Q[5],(x,y)],rgb('#8F9DB5'),0)
    for _ in range(34):
        a=r.random()*2*pi;d=1+r.random()*.16;x,y=1372+560*d*cos(a),425+325*d*sin(a);l=12+r.random()*38;ux,uy=cos(a),sin(a)
        if x<860 and y<400:continue
        c.move_to(x+l*ux,y+l*uy);c.line_to(x-uy*4,y+ux*4);c.line_to(x-l*.4*ux,y-l*.4*uy);c.line_to(x+uy*4,y-ux*4);c.close_path();c.set_source_rgb(1,.72+.2*r.random(),.3);c.fill()
    I.glow(c,lx,ly,150,(1,.93,.6),.95);oval(c,lx,ly,11,11,(1,1,.9))
    # --- cầu gỗ
    pl=[(560,1010),(1225,1000),(1262,1080),(560,1080)]
    fill(c,pl,rgb('#7A4A2C'),9)
    for i in range(9):
        x=600+i*78;stroke(c,[(x,1008),(x+16+i*3,1080)],INK,6);stroke(c,[(x+20,1022),(x+34,1070)],rgb('#A86B3D'),5)
    stroke(c,[(560,1011),(1225,1001)],rgb('#E08A46'),6)
    for who, po, fa, x, y, u, f in spec.get('people', PEOPLE):
        C.paint_lit(c, lambda: I.person(c, who, po, fa, x, y, u, f), .45)
    C.paint_lit(c, lambda: I.actor(c, 'bip', 'bip_look_up', 1130, 1066, 205), .30)
    C.paint_lit(c, lambda: I.actor(c, 'cucla', spec.get('pose', 'three'), spec.get('cx', 365), spec.get('cy', 1230), spec.get('ch', 820), shadow=False), .42)  # nét V2.2
    C.paint_titles(c, title_rows(spec['title']))
    b = L['brand']; wordmark.draw(c, b['x'], b['y'], b['width'], fixed_black=True)
    cv2.imwrite(str(path), np.frombuffer(im.get_data(), np.uint8).reshape(H, W, 4)[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 93])



# ---------- Hệ ảnh bìa mới (19/12/2026): mỗi tập một cảnh riêng, chung một bố cục
# "thumb": {"art": "thumb_t3", "title": ["CÙNG MỘT", "CHIẾC?"], "accent": "#FFC400", "ep": 3, "pose": "surprise"}
def accent_title(c, lines, accent, x1=1880, top=120, width=1000, left=False):
    """Chữ góc phải trên: dòng 1 trắng ngà, dòng 2 màu nhấn; viền đen dày + bóng đổ để đọc được ở cỡ nhỏ."""
    ac = rgb(accent); y = top
    for i, t in enumerate(lines):
        k, w, h, _ = mask(t, 190 if i else 165, 'black', width); a, b = ink_rows(t, 190 if i else 165, width); x = 60 if left else x1 - w; yy = y - a
        c.set_source_rgba(0, 0, 0, .45); c.mask_surface(k, x + 6, yy + 9)
        c.set_source_rgb(*INK); [c.mask_surface(k, x + 6 * cos(q * pi / 8), yy + 6 * sin(q * pi / 8)) for q in range(16)]
        g = ca.LinearGradient(0, yy + a, 0, yy + b); top_, bot = ((1, .98, .9), (.9, .82, .7)) if i == 0 else (tuple(min(1, v * 1.15 + .1) for v in ac), ac)
        g.add_color_stop_rgb(0, *top_); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.mask_surface(k, x, yy)
        y += int((b - a) * 1.28)


def badge(c, ep, accent):
    """Nhãn bộ phim góc trái dưới: TẦN SỐ 47 · TẬP n."""
    k, w, h, _ = mask(f"TẦN SỐ 47 · TẬP {ep}", 58, 'black', 900); a, b = ink_rows(f"TẦN SỐ 47 · TẬP {ep}", 58, 900)
    x, y = 48, 1080 - 48 - (b - a) - 36
    c.set_source_rgb(*INK); c.rectangle(x - 6, y - 6, w + 60, b - a + 48); c.fill(); c.set_source_rgb(*rgb(accent)); c.rectangle(x, y, w + 48, b - a + 36); c.fill()
    c.set_source_rgb(*INK); c.mask_surface(k, x + 24, y + 18 - a)


def make_art(spec, path):
    import longform.thumb_art  # noqa: F401  (đăng ký tranh nền)
    im = ca.ImageSurface(ca.FORMAT_RGB24, W, H); c = ca.Context(im); c.set_line_cap(1); c.set_line_join(1)
    c.save(); c.translate(spec.get('art_dx', 0), 0); I.REG[spec['art']](c, 2.0, .6, spec['art']); c.restore()
    v = ca.RadialGradient(1100, 560, 500, 1100, 560, 1250); v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, spec.get('vignette', .6)); c.set_source(v); c.paint()
    ac = rgb(spec.get('accent', '#FFC400'))
    gx = spec.get('cx', 400); g = ca.LinearGradient(gx, 0, gx + (900 if gx < 960 else -900), 0); g.add_color_stop_rgba(0, 0, 0, 0, spec.get('shade', .45)); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.set_source(g); c.paint()
    I.glow(c, gx, 520, 620, ac, .35)
    C.paint_lit(c, lambda: I.actor(c, 'cucla', spec.get('pose', 'surprise'), spec.get('cx', 400), spec.get('cy', 1500), spec.get('ch', 1450), spec.get('flip', False), shadow=False), .35)
    if spec.get('dissolve'):
        import random as _r
        r = _r.Random(9)
        for _ in range(90):
            x, y = spec['cx'] - 380 + r.gauss(0, 120), 160 + r.random() * 700; s_ = 10 + r.random() * 34
            c.save(); c.translate(x, y); c.rotate(r.random()); c.rectangle(-s_ / 2, -s_ / 2, s_, s_); c.restore(); c.set_source_rgba(1, 1, 1, .35 + .55 * r.random()); c.fill()
    accent_title(c, spec['title'], spec.get('accent', '#FFC400'), left=spec.get('title_side') == 'left')
    badge(c, spec.get('ep', 1), spec.get('accent', '#FFC400'))
    b = L['brand']; wordmark.draw(c, b['x'], b['y'], b['width'], fixed_black=True)
    cv2.imwrite(str(path), np.frombuffer(im.get_data(), np.uint8).reshape(H, W, 4)[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 93])


_old_make = make


def make(spec, path):  # noqa: F811
    return make_art(spec, path) if spec.get('art') else _old_make(spec, path)


if __name__ == '__main__':
    make(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))['thumb'], sys.argv[2])
