"""Props25 · kho đồ vật & sinh vật dùng chung (đăng ký trong library/objects.json).

Nét chuẩn Cục Lạ: viền mực palette.INK dày 3–5 px (ở khung 1080 px), khối 3 sắc sáng trên-trái,
màu chỉ từ palette.py, bóng tiếp xúc khi đặt trên đất (kit25.contact_shadow). Mọi hàm vẽ quanh
tâm (cx, cy) với kích thước L/s, hướng facing ±1 và thời gian t để chuyển động liên tục.
Thêm vật mới: viết hàm ở đây → đăng ký objects.json → chạy library/atlas.py.
"""
import math
import cairocffi as ca
from ink import rect, dot, poly, line, src, smooth, glow
from incursion_sets import txt
import palette as P

D = P.INK
Y = P.YELLOW; C = P.CYAN


def ink_poly(c, pts, fill, width=5, a=1.0, edge=D):
    c.new_path()
    for p in pts:
        c.line_to(*p)
    c.close_path()
    src(c, fill, a)
    if edge:
        c.fill_preserve(); src(c, edge, a); c.set_line_width(width)
        c.set_line_join(ca.LINE_JOIN_ROUND); c.stroke()
    else:
        c.fill()


def ell(c, x, y, rx, ry, fill, a=1.0, edge=None, width=4, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry)
    c.new_path(); c.arc(0, 0, 1, 0, math.tau); c.restore()
    src(c, fill, a)
    if edge:
        c.fill_preserve(); src(c, edge, a); c.set_line_width(width); c.stroke()
    else:
        c.fill()


def _h(i, k=1.0):
    """Số giả ngẫu nhiên xác định (0..1)."""
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def win(u, a, b):
    return smooth(max(0.0, min(1.0, (u - a) / max(1e-6, b - a))))


# ---------------------------------------------------------------- sinh vật
def _body(cx, cy, L, facing, widths, wave, t, n=40):
    """Trục thân + nửa bề dày → (lưng, bụng, trục). widths(s) trả nửa bề dày (×L)."""
    top, bot, axis = [], [], []
    for i in range(n + 1):
        s = i / n
        x = cx + facing * (s - .5) * L
        y = cy + wave * L * math.sin(6.0 * s - t * 4.0) * s * s
        w = widths(s) * L
        axis.append((x, y)); top.append((x, y - w)); bot.append((x, y + w))
    return top, bot, axis


def eel(c, cx, cy, L, t, facing=-1, organ=0.0, glow_k=0.0, swim=1.0):
    """Cá chình điện (Electrophorus): thân dài trụ tròn, đầu dẹt, không vây lưng,
    vây hậu môn dài gợn sóng dưới bụng; lưng nâu ô liu, bụng vàng cam. Đầu hướng 'facing'."""
    # s=0 ở đầu, s=1 ở đuôi
    def width(s):
        if s < .06: return .022 + .45 * s * .07 / .06 * 1.0
        if s < .2: return .052 + .012 * (s - .06) / .14
        return .064 * (1 - (s - .2) / .8) ** 1.25 + .004
    top, bot, axis = [], [], []
    n = 60
    for i in range(n + 1):
        s = i / n
        x = cx - facing * (s - .5) * L
        y = cy + .012 * L * swim * math.sin(5.5 * s - t * 3.2) * s
        w = width(s) * L
        axis.append((x, y)); top.append((x, y - w)); bot.append((x, y + w))
    # Vây hậu môn: dải gợn sóng từ s=.18 đến đuôi, dưới bụng.
    fin = []
    for i in range(10, n + 1):
        s = i / n
        x, y = bot[i]
        f = (.02 + .012 * math.sin(14 * s - t * 9 * swim)) * L * (1 - s * .55)
        fin.append((x, y + f))
    ink_poly(c, [bot[10]] + fin + list(reversed(bot[10:])), P.EEL_FIN, 3, .9)
    for i in range(12, n, 3):
        x, y = bot[i]; fx, fy = fin[i - 10]
        line(c, [(x, y), (fx, fy)], P.EEL_FIN_RAY, 1.5, .7)
    outline = top + list(reversed(bot))
    ink_poly(c, outline, P.EEL_BACK, 5)
    # Bụng vàng cam: nửa dưới thân.
    belly = [((a[0]), (a[1] + b[1]) / 2 + (b[1] - a[1]) * .08) for a, b in zip(top, bot)]
    ink_poly(c, belly[3:] + list(reversed(bot[3:])), P.EEL_BELLY, 0, edge=None)
    line(c, [((a[0]), a[1] + (b[1] - a[1]) * .22) for a, b in zip(top[4:], bot[4:])], P.EEL_LINE, 4, .6)
    # Đốm/lỗ đường bên nhỏ dọc đầu.
    for k in range(8):
        i = 2 + k
        x, y = axis[i]; dot(c, x, y - width(i / n) * L * .4, 2.4, P.EEL_DOT, .8)
    # Cơ quan phát điện: dải chiếm ~80% thân sau đầu, nửa dưới.
    if organ > 0:
        org = [(a[0], a[1] + (b[1] - a[1]) * .38) for a, b in zip(top[11:n - 1], bot[11:n - 1])]
        ink_poly(c, org + list(reversed(bot[11:n - 1])), Y, 0, a=.85 * organ, edge=None)
        for i in range(12, n - 2, 2):
            a_, b_ = top[i], bot[i]
            line(c, [(a_[0], a_[1] + (b_[1] - a_[1]) * .42), (b_[0], b_[1] - 2)], P.AMBER_DARK, 2, .7 * organ)
    outline_line = top + list(reversed(bot)) + [top[0]]
    line(c, outline_line, D, 5)
    # Đầu: mắt nhỏ, miệng rộng.
    hx, hy = axis[0]
    ex, ey = axis[3]
    dot(c, ex, ey - width(.05) * L * .45, 6.5, P.EYE_WHITE); dot(c, ex - facing * 1.5, ey - width(.05) * L * .45, 3.4, D)
    line(c, [(hx, hy + 4), (axis[4][0], axis[4][1] + width(.07) * L * .35)], D, 3)
    if glow_k > 0:
        for i in range(8, n - 4, 4):
            x, y = axis[i]
            glow(c, x, y, 40, P.SPARK, .18 * glow_k)


def catfish(c, cx, cy, L, t, facing=-1, organ=0.0, swim=1.0):
    """Cá trê điện (Malapterurus): thân trụ mập, đầu tròn, 3 đôi râu, không vây lưng tia,
    vây mỡ gần đuôi, đuôi tròn; xám nâu có đốm sẫm. Cơ quan điện là lớp bao dưới da."""
    def width(s):
        if s < .12: return .07 + .7 * s
        if s < .55: return .155 - .02 * (s - .12) / .43
        return max(.035, .135 - .2 * (s - .55))
    n = 40
    top, bot, axis = [], [], []
    for i in range(n + 1):
        s = i / n
        x = cx - facing * (s - .5) * L * .86
        y = cy + .02 * L * swim * math.sin(4.5 * s - t * 3.0) * s
        w = width(s) * L
        axis.append((x, y)); top.append((x, y - w)); bot.append((x, y + w * .92))
    # Đuôi tròn.
    tx, ty = axis[-1]
    tail = [(tx - facing * L * .14 * math.cos(a), ty + L * .11 * math.sin(a)) for a in [k * math.pi / 10 - math.pi / 2 for k in range(11)]]
    ink_poly(c, [top[-1]] + tail + [bot[-1]], P.CAT_TAIL, 4)
    # Vây mỡ.
    i = int(n * .72)
    x, y = top[i]
    ink_poly(c, [(x + facing * 30, y + 4), (x, y - L * .05), (x - facing * 34, y + 6)], P.CAT_FIN, 3)
    # Vây ngực, vây bụng.
    x, y = bot[int(n * .18)]
    ink_poly(c, [(x, y - 6), (x - facing * 40, y + 28), (x - facing * 10, y + 10)], P.CAT_FIN, 3)
    x, y = bot[int(n * .55)]
    ink_poly(c, [(x, y - 6), (x - facing * 34, y + 22), (x - facing * 6, y + 6)], P.CAT_FIN, 3)
    outline = top + list(reversed(bot))
    ink_poly(c, outline, P.CAT_BODY, 5)
    ink_poly(c, [((a[0]), a[1] + (b[1] - a[1]) * .62) for a, b in zip(top[2:], bot[2:])] + list(reversed(bot[2:])), P.CAT_BELLY, 0, edge=None)
    for k in range(14):
        s = .18 + .72 * _h(k, 5)
        i = int(s * n)
        a_, b_ = top[i], bot[i]
        yy = a_[1] + (b_[1] - a_[1]) * (.15 + .4 * _h(k, 9))
        ell(c, a_[0], yy, 9 + 10 * _h(k, 3), 7 + 6 * _h(k, 4), P.CAT_SPOT, .85)
    if organ > 0:
        # Lớp bao điện ngay dưới da quanh thân (vẽ như viền phát sáng bên trong).
        inner = [(a[0], a[1] + 9) for a in top[3:n - 3]] + [(b[0], b[1] - 9) for b in reversed(bot[3:n - 3])]
        line(c, inner + [inner[0]], Y, 14, .75 * organ)
        line(c, inner + [inner[0]], P.SPARK_HOT, 4, .9 * organ)
    line(c, outline + [outline[0]], D, 5)
    # Đầu: mắt nhỏ, miệng, 3 đôi râu.
    hx, hy = axis[0]
    ex, ey = axis[3]
    dot(c, ex, ey - width(.08) * L * .35, 7, P.EYE_WHITE); dot(c, ex - facing * 1.5, ey - width(.08) * L * .35, 3.6, D)
    mx, my = hx - facing * 6, hy + width(.02) * L * .4
    line(c, [(mx, my), (axis[3][0], my + 6)], D, 3)
    for k, (dy, ln, cv) in enumerate(((-.3, .2, -.06), (.25, .24, .08), (.45, .17, .12))):
        sw = 6 * math.sin(t * 2 + k)
        line(c, [(mx, my + dy * 20), (mx - facing * ln * L * .5, my + dy * 40 + cv * L + sw),
                 (mx - facing * ln * L, my + dy * 70 + cv * L * 1.6 + sw)], P.CAT_BARBEL, 3.5)


def small_fish(c, x, y, s, t, facing=1, col=P.SMALL_FISH, twitch=0.0):
    j = twitch * 10 * math.sin(t * 60)
    c.save(); c.translate(x + j, y); c.rotate(twitch * .3 * math.sin(t * 47)); c.scale(facing * s, s)
    ink_poly(c, [(40, 0), (10, -18), (-30, -12), (-42, 0), (-30, 12), (10, 18)], col, 3)
    ink_poly(c, [(-38, 0), (-62, -18), (-56, 0), (-62, 18)], col, 3)
    dot(c, 24, -4, 4, P.EYE_WHITE); dot(c, 25, -4, 2, D)
    c.restore()


def bolt(c, x1, y1, x2, y2, seed, t, a=1.0, width=5, col=P.SPARK):
    """Tia điện gấp khúc, nháy theo khung (xác định)."""
    q = int(t * 15)
    pts = [(x1, y1)]
    n = 7
    for k in range(1, n):
        s = k / n
        off = (_h(k + seed * 13, q) - .5) * 60
        nx, ny = -(y2 - y1), (x2 - x1)
        d = math.hypot(nx, ny) or 1
        pts.append((x1 + (x2 - x1) * s + nx / d * off, y1 + (y2 - y1) * s + ny / d * off))
    pts.append((x2, y2))
    line(c, pts, P.SPARK_HOT, width * 4, .18 * a)
    line(c, pts, col, width, .95 * a)
    line(c, pts, P.WHITE, width * .4, a)


def zap_ring(c, x, y, r, t, k, seed=1):
    if k <= 0:
        return
    glow(c, x, y, r * 1.3, P.SPARK_HOT, .28 * k)
    for j in range(7):
        a = j * math.tau / 7 + .4 * math.sin(t * 9 + j)
        a2 = a + .5
        bolt(c, x + r * .55 * math.cos(a), y + r * .55 * math.sin(a), x + r * math.cos(a2), y + r * math.sin(a2), seed + j, t, k, 4)




def arthropleura(c, x, y, s, t, facing=-1, walk=0.0):
    """Arthropleura: giant Carboniferous millipede, reusable 2.5D prop."""
    c.save()
    c.translate(x, y)
    c.scale(facing * s, s)
    ell(c, 0, 42, 250, 22, P.INK, 0.24)
    for i in range(12):
        q = i / 11
        xx = -235 + 430 * q
        yy = -8 + 5 * math.sin(t * 3.0 + i * 0.55)
        col = P.SOIL if i % 3 else P.SOIL_TOP
        ell(c, xx, yy, 42, 27, col, 1.0, P.INK, 4)
        ell(c, xx - 8, yy - 9, 28, 10, P.SOIL_TOP, 0.8, None)
        for side in (-1, 1):
            phase = t * 7.0 + i * 0.7 + (side > 0) * math.pi
            lift = 9 * math.sin(phase + walk * 5.0)
            knee_x = xx + (10 if side > 0 else -10)
            knee_y = yy + side * (32 + lift)
            foot_x = knee_x + (18 if i % 2 else -18)
            foot_y = yy + side * (62 + lift)
            line(c, [(xx, yy + side * 12), (knee_x, knee_y), (foot_x, foot_y)], P.INK, 9)
            line(c, [(xx, yy + side * 12), (knee_x, knee_y), (foot_x, foot_y)], P.SOIL_DARK, 5)
    ell(c, 220, -10, 52, 34, P.SOIL_FACE, 1.0, P.INK, 5)
    ell(c, 238, -18, 26, 12, P.SOIL_TOP, 0.8, None)
    for side in (-1, 1):
        line(c, [(255, -20), (314, side * 45), (350, side * 52)], P.INK, 6)
        line(c, [(255, -20), (314, side * 45), (350, side * 52)], P.AMBER, 3)
    dot(c, 245, -18, 7, P.INK)
    c.restore()

# L047 Paleo Realism. Local coordinates: head at +x, foot plane y=0.
# 19 displayed trunk plates are an illustrative adult reconstruction, not a fossil count.
def _paleo_profile(i, n=19):
    q=i/(n-1)
    # Broad flattened middle, taper at head/tail. Head itself lies beneath the collum.
    return -285+540*q, 23+18*math.sin(math.pi*q)**.7

def _paleo_foot(t, i, side, pair, speed):
    # Travel speed is world pixels/s divided by scale, in +local x.
    # During stance foot cancels that translation; swing returns it forward.
    period=.83
    phase=(t/period+i*.115+pair*.18+(0.50 if side<0 else 0))%1
    duty=.64
    stride=speed*period*duty
    if phase<duty:
        return stride*(.5-phase/duty),0.
    q=(phase-duty)/(1-duty)
    return stride*(-.5+smooth(q)), -13*math.sin(math.pi*q)

def arthropleura_paleo(c, x, ground, s, t, facing=-1, speed=38.0, detail=1.0):
    """Original articulated 2.5D reconstruction; unverified pigmentation and gait.
    x is body center, ground is near foot plane; speed is local px/s.
    Distinct overlapping broad tergites with lateral lobes; small head under collum.
    """
    c.save(); c.translate(x,ground); c.scale(facing*s,s)
    n=19
    ell(c,-8,-9,322,27,P.INK,.20)
    ell(c,-3,-7,280,14,P.INK,.19)
    # Far and near limbs use different projection planes; each trunk unit has paired limbs.
    for side in (-1,1):
        for i in range(n):
            px,w=_paleo_profile(i,n)
            for pair in (0,1):
                root=px+(pair-.5)*12
                dx,lift=_paleo_foot(t,i,side,pair,speed)
                base_y=-55+(0 if side>0 else -22)
                foot_y=lift+(0 if side>0 else -37)
                knee=(root-9+dx*.30,base_y+18)
                ankle=(root+11+dx*.75,foot_y-10)
                foot=(root+18+dx,foot_y)
                pts=[(root,base_y),knee,ankle,foot]
                col=P.PALEO_JOINT if side>0 else P.shade(P.PALEO_JOINT,-.26)
                line(c,pts,P.INK,5,.98)
                line(c,pts,col,3.3)
                line(c,[knee,ankle],P.shade(col,.29),1.4,.8)
                ell(c,*knee,2.8,2.8,P.shade(col,.20))
                if side>0 and abs(lift)<.01:
                    ell(c,foot[0],foot_y+1,6,2.5,P.INK,.22)
    # Continuous ventral body, under overlapping tergites.
    ell(c,-9,-76,296,40,P.shade(P.PALEO_JOINT,-.18),1,P.INK,4)
    # small head underneath first collar, not a large round cartoon head.
    ell(c,279,-64,26,25,P.PALEO_JOINT,1,P.INK,3)
    for side in (-1,1):
        ey=-75+side*9
        line(c,[(291,ey),(302,ey-7)],P.PALEO_JOINT,4)
        ell(c,304,ey-8,5,4,P.INK)
        ell(c,305,ey-9,1.5,1.2,P.IVORY,.85)
        # segmented gently curved antenna, two separate paths
        pts=[]
        for j in range(8):
            q=j/7
            pts.append((290+63*q,-68+side*(9+26*q)-17*math.sin(q*math.pi/2)+3*math.sin(t*2+q*3)*q))
        line(c,pts,P.INK,4)
        line(c,pts,P.PALEO_RIM,2.3)
        for ax,ay in pts[1:-1]:
            ell(c,ax,ay,2,1.8,P.PALEO_JOINT)
    # Tail -> head: overlapping plates, visible center and paired lateral lobes.
    for i in range(n):
        px,w=_paleo_profile(i,n)
        h=26+w*.43
        y=-82
        col=P.shade(P.PALEO_SHELL, .05+.10*_h(i,7))
        outer=[(px-22,y-h*.75),(px-10,y-h-8),(px+17,y-h-4),(px+23,y-15),(px+25,y+10),(px+10,y+h*.52+12),(px-16,y+h*.55+9),(px-24,y+8)]
        ink_poly(c,outer,P.shade(col,-.19),3)
        far=[(px-20,y-h*.73),(px-10,y-h-8),(px+16,y-h-4),(px+18,y-h*.45),(px-6,y-h*.25)]
        ink_poly(c,far,P.shade(col,.34),1.8,edge=P.shade(P.PALEO_JOINT,-.15))
        central=[(px-17,y-h*.63),(px+9,y-h*.78),(px+18,y-14),(px+17,y+5),(px-9,y+13),(px-17,y-4)]
        ink_poly(c,central,col,2.0,edge=P.PALEO_JOINT)
        lobe=[(px-17,y+2),(px+16,y+1),(px+25,y+10),(px+10,y+h*.52+12),(px-16,y+h*.55+9)]
        ink_poly(c,lobe,P.shade(col,-.09),2,edge=P.PALEO_JOINT)
        line(c,[(px-15,y-h*.63),(px+7,y-h*.71),(px+14,y-14)],P.shade(P.PALEO_RIM,.18),2.1,.85)
        line(c,[(px-14,y+4),(px+14,y+4),(px+21,y+11)],P.PALEO_RIM,1.7,.85)
        if detail>.5:
            # Fine deterministically placed sculptural tubercles, not random sparkle.
            for k in range(5):
                xx=px-11+(k%3)*9+2*_h(i*7+k,2)
                yy=y-25+(k//3)*13+5*_h(i*9+k,4)
                ell(c,xx,yy,2.0,1.5,P.shade(col,-.20),.7)
                ell(c,xx-.4,yy-.7,1.1,.75,P.PALEO_FLECK,.72)
            line(c,[(px-12,y+17),(px+2,y+20),(px+14,y+14)],P.shade(col,-.32),1.4,.75)
    c.restore()


# Reusable fictional-guest and portal assets. Original 2D drawings for commentary.
def doraemon_guest(c,x,y,s,t,expression="neutral",arm=0.):
    """Anchor at soles, s scales independent guest rig, no borrowed footage."""
    c.save();c.translate(x,y);c.scale(s,s)
    bob=2*math.sin(t*3)
    ell(c,0,-4,100,14,P.INK,.20)
    ell(c,-43,-12,48,23,P.IVORY,1,P.INK,4);ell(c,43,-12,48,23,P.IVORY,1,P.INK,4)
    ell(c,0,-87,94,83,P.GUEST_BLUE,1,P.INK,4)
    ell(c,0,-74,70,64,P.IVORY,1,P.INK,2.5)
    for side in (-1,1):
        xx=side*(91+18*arm);yy=-98-side*20*arm+bob
        line(c,[(side*65,-111),(xx,yy)],P.INK,22)
        line(c,[(side*65,-111),(xx,yy)],P.GUEST_BLUE,15)
        ell(c,xx,yy,21,21,P.IVORY,1,P.INK,3)
    # Pocket and collar.
    c.new_path();c.move_to(-37,-81);c.line_to(37,-81);c.curve_to(36,-32,-36,-32,-37,-81);c.close_path()
    src(c,P.IVORY);c.fill_preserve();src(c,P.INK);c.set_line_width(3);c.stroke()
    ell(c,0,-153,86,16,P.RED,1,P.INK,3)
    ell(c,0,-143,15,15,P.GOLD,1,P.INK,3);line(c,[(-9,-143),(9,-143)],P.INK,2)
    ell(c,0,-235+bob,115,108,P.GUEST_BLUE,1,P.INK,4)
    ell(c,-5,-222+bob,98,87,P.IVORY,1,P.INK,3)
    ell(c,-65,-306+bob,26,10,P.GLASS,.65)
    for side in (-1,1):
        xx=side*24
        ell(c,xx,-272+bob,24,36,P.WHITE,1,P.INK,3)
        ell(c,xx+(4 if expression=="worried" else -3),-266+bob,6,11,P.INK)
        for j in range(3):
            yy=-235+j*19+bob
            line(c,[(side*29,yy),(side*83,yy+(j-1)*8)],P.INK,2.3)
    ell(c,0,-235+bob,14,14,P.RED,1,P.INK,2)
    ell(c,-4,-239+bob,4,4,P.WHITE,.9)
    line(c,[(0,-222+bob),(0,-188+bob)],P.INK,2)
    if expression=="worried":
        line(c,[(-28,-177+bob),(0,-187+bob),(28,-177+bob)],P.INK,3)
    else:
        c.new_path();c.move_to(-42,-196+bob);c.curve_to(-25,-156+bob,25,-156+bob,42,-196+bob)
        src(c,P.INK);c.set_line_width(3);c.stroke()
    c.restore()

def magic_door(c,x,y,s,t,opening=0.):
    """Standalone pink door/frame; caller clips destination into aperture."""
    c.save();c.translate(x,y);c.scale(s,s)
    ell(c,0,1,144,14,P.INK,.18)
    # door frame front, clear aperture, bevels.
    for xx in (-130,110):
        rect(c,xx,-470,20,470,P.PORTAL_PINK)
        rect(c,xx,-470,6,470,P.shade(P.PORTAL_PINK,.34))
    rect(c,-130,-480,260,20,P.PORTAL_PINK)
    line(c,[(-130,0),(-130,-480),(130,-480),(130,0)],P.INK,4)
    k=max(0.,min(1.,opening))
    w=220*(1-k*.91)
    ink_poly(c,[(-110,-460),(-110+w,-460+26*k),(-110+w,-8-25*k),(-110,-8)],P.PORTAL_PINK,3)
    ink_poly(c,[(-98,-446),(-122+w,-446+25*k),(-122+w,-22-25*k),(-98,-22)],P.shade(P.PORTAL_PINK,.18),2,edge=P.PORTAL_PINK)
    if w>35:
        ell(c,-122+w,-205,10,10,P.GOLD,1,P.INK,2)
        ell(c,-125+w,-208,3,3,P.IVORY,.8)
    c.restore()

def portal_slipper(c,x,y,s,t):
    c.save();c.translate(x,y);c.rotate(.5*math.sin(t*5));c.scale(s,s)
    ell(c,0,8,44,16,P.INK,.20)
    ell(c,0,0,46,16,P.WOOD_DARK,1,P.INK,2.5)
    ell(c,-12,-9,26,17,P.AMBER,1,P.INK,2)
    line(c,[(-30,-13),(-14,-23),(9,-12)],P.IVORY,2,.7)
    c.restore()

def portal_paper(c,x,y,s,t):
    c.save();c.translate(x,y);c.rotate(.55*math.sin(t*4));c.scale(s,s)
    ink_poly(c,[(-20,-30),(25,-24),(19,27),(-26,24)],P.PAPER,2)
    for k in range(3):line(c,[(-12,-13+k*9),(13,-10+k*9)],P.STONE_DARK,1.6,.65)
    c.restore()

def portal_airflow(c,x,y,s,t):
    c.save();c.translate(x,y);c.scale(s,s)
    for i in range(7):
        q=(t*.8+i*.173)%1
        xx=-255+q*290; yy=-210+i*53
        c.new_path();c.move_to(xx-55,yy+13);c.curve_to(xx-25,yy-15,xx+30,yy-17,xx+70,yy)
        src(c,P.GLASS,.4+.35*math.sin(math.pi*q));c.set_line_width(3);c.stroke()
        line(c,[(xx+52,yy-8),(xx+70,yy),(xx+53,yy+7)],P.GLASS_EDGE,2,.66)
    c.restore()


# Rupert drop: reusable layered illustration; normalized dimensions, not scale data.
def rupert_drop(c,x,y,s,t,tail=True,thermal=0.0,stress=False,broken=False):
    c.save();c.translate(x,y);c.scale(s,s)
    c.new_path();c.move_to(-120,0);c.curve_to(-118,-89,-32,-117,42,-77)
    c.curve_to(87,-50,92,-13,104,-6)
    if tail:
        c.curve_to(160,14,195,-30,265,-7)
        c.curve_to(210,-10,163,29,100,12)
    else:
        c.line_to(104,12)
    c.curve_to(81,32,72,66,32,82);c.curve_to(-50,115,-123,68,-120,0);c.close_path()
    c.save();c.clip()
    import kit25 as K
    K.wash(c,-120,120,[P.GLASS,P.RIVER_LIT,P.RIVER_DEEP],-130,410)
    if thermal or stress:
        ell(c,-17,0,81,61,P.AMBER if thermal else P.CORAL,.85)
    c.restore();src(c,P.GLASS_EDGE);c.set_line_width(4);c.stroke()
    c.new_path();c.move_to(-96,-13);c.curve_to(-102,-55,-65,-81,-28,-86);src(c,P.WHITE,.9);c.set_line_width(5);c.stroke()
    c.new_path();c.move_to(-79,48);c.curve_to(-43,76,4,77,39,58);src(c,P.GLASS,.8);c.set_line_width(4);c.stroke()
    if stress:
        for a in (0,math.pi/2,math.pi,3*math.pi/2):
            dx,dy=math.cos(a),math.sin(a)
            line(c,[(-17+dx*102,dy*77),(-17+dx*85,dy*62)],P.BLUE_LABEL,4)
            line(c,[(-17+dx*15,dy*15),(-17+dx*58,dy*43)],P.RED,4)
    if broken:
        line(c,[(95,-6),(86,12),(69,-9),(40,14),(-3,-16),(-28,5)],P.WHITE,4)
    c.restore()

def rupert_hammer(c,x,y,s,t):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-12,-135),(12,-135),(15,30),(-15,30)],P.WOOD,P.INK,4)
    K.shape(c,[(-75,-168),(75,-168),(75,-115),(-75,-115)],P.STONE_DARK,P.INK,4)
    K.shape(c,[(-75,-168),(-55,-183),(91,-183),(75,-168)],P.STONE_LIT,P.INK,3)
    K.shape(c,[(75,-168),(91,-183),(91,-130),(75,-115)],P.BLUE_LABEL,P.INK,3)
    c.restore()

def rupert_fragments(c,x,y,s,t,amount=1.0):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    for i in range(95):
        a=i*2.399963;d=(20+(i*71)%175)*amount
        dx=math.cos(a)*d;dy=math.sin(a)*d*.65
        w=3+(i*13)%12
        K.shape(c,[(dx-w,dy),(dx+w,dy-w/2),(dx+2,dy+w)],P.GLASS if i%3 else P.RIVER_LIT,P.GLASS_EDGE,1,.8)
    c.restore()

# Thermogenic aroid and mitochondrion: layered reusable scientific illustrations.
def skunk_cabbage(c,x,y,s,t,cutaway=False,heat=0.0):
    """Symplocarpus foetidus: mottled maroon spathe, knobbly spadix; no cartoon face."""
    c.save(); c.translate(x,y); c.scale(s,s)
    ell(c,0,2,95,18,P.SOIL_DARK,.27)
    if heat:
        glow(c,0,-70,155,P.AMBER,.17*heat)
    maroon=P.mix(P.SOIL_DARK,P.CORAL_DARK,.33)
    c.new_path(); c.move_to(-45,0); c.curve_to(-114,-42,-91,-142,-28,-196)
    c.curve_to(3,-222,39,-239,45,-257); c.curve_to(38,-197,88,-164,96,-113)
    c.curve_to(115,-47,72,0,22,4); c.close_path()
    src(c,maroon); c.fill_preserve(); src(c,P.SOIL_DARK); c.set_line_width(4); c.stroke()
    c.new_path(); c.move_to(-46,-4); c.curve_to(-85,-57,-58,-151,3,-211)
    c.curve_to(-32,-135,-23,-55,8,-4); c.close_path()
    src(c,P.shade(maroon,.26)); c.fill()
    c.new_path(); c.move_to(4,-13); c.curve_to(-24,-58,-14,-128,20,-151)
    c.curve_to(73,-143,94,-69,43,-15); c.close_path()
    src(c,P.SOIL_DARK); c.fill_preserve(); src(c,P.INK); c.set_line_width(3); c.stroke()
    ell(c,30,-68,28,44,P.PALEO_RIM,1,P.SOIL_DARK,3)
    for j in range(6):
        for k in range(4):
            xx=12+k*11+3*math.sin(j); yy=-99+j*12
            if ((xx-30)/28)**2+((yy+68)/44)**2<.85:
                ell(c,xx,yy,5.2,5.2,P.mix(P.PALEO_RIM,P.GOLD,.3),1,P.PALEO_JOINT,1.2)
    for j in range(26):
        xx=-63+100*_h(j,2); yy=-20-177*_h(j,3)
        if xx<2 and abs(xx+26)<43*(1-max(0,-yy-115)/140):
            ell(c,xx,yy,3+4*_h(j,4),5+6*_h(j,5),P.PALEO_FLECK,.63,rot=.45)
    if cutaway:
        for j in range(8):
            dx=(j-3.5)*15
            c.new_path(); c.move_to(0,0); c.curve_to(dx,30,dx*1.8,70,dx*1.4,112+8*(j%3))
            src(c,P.WOOD_LIT); c.set_line_width(4); c.stroke()
            dot(c,dx*1.4,112+8*(j%3),4,P.GOLD,.9)
    c.restore()

def mitochondrial_model(c,x,y,s,t,alternate=False,heat=False):
    """Two respiration paths on an illustrative mitochondrial membrane, not quantitative."""
    c.save(); c.translate(x,y); c.scale(s,s)
    ell(c,0,0,210,122,P.CORAL_DARK,1,P.INK,4)
    ell(c,0,0,197,109,P.MUSCLE,1,P.SOIL_DARK,3)
    for j in range(6):
        xx=-144+j*56
        c.new_path(); c.move_to(xx,-90); c.curve_to(xx+47,-53,xx-23,17,xx+22,69)
        src(c,P.CORAL_DARK); c.set_line_width(5); c.stroke()
    for j in range(3):
        xx=-108+j*108
        ell(c,xx,-4,22,24,P.LEAF_DARK,1,P.INK,3)
    if alternate:
        c.new_path(); c.move_to(-150,-6); c.curve_to(-95,-78,91,-78,150,-6)
        src(c,P.GOLD); c.set_line_width(5); c.stroke()
        ell(c,0,-58,35,22,P.AMBER,1,P.INK,3)
    for j in range(5):
        q=(t*.6+j*.2)%1
        xx=-150+300*q; yy=-6-52*math.sin(math.pi*q) if alternate else -6
        dot(c,xx,yy,6,P.SPARK_CORE,.92)
    if heat:
        glow(c,0,0,230,P.AMBER,.22)
    c.restore()


# Egg / protein reusable props. Stylized 2D; no molecular-scale or experimental data.
def egg_specimen(c,x,y,s,t,mode="half"):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    if mode=="raw":
        K.oval(c,0,29,111,33,P.GLASS,.85)
        K.oval(c,3,26,98,23,P.GLASS_EDGE,.22)
        K.oval(c,4,11,40,29,P.AMBER_DARK)
        K.oval(c,2,5,38,26,P.GOLD)
        K.oval(c,-12,-5,13,7,P.IVORY,.8)
        c.restore();return
    c.new_path();c.move_to(0,-104);c.curve_to(-41,-103,-79,-34,-76,24);c.curve_to(-73,76,-39,103,0,103);c.curve_to(45,103,80,72,77,25);c.curve_to(74,-34,42,-102,0,-104);c.close_path()
    c.save();c.clip()
    K.wash(c,-105,105,[P.WHITE,P.IVORY,P.STONE_LIT],-85,85)
    c.restore();src(c,P.STONE_DARK);c.set_line_width(3);c.stroke()
    c.new_path();c.move_to(-25,-81);c.curve_to(-53,-54,-65,-12,-61,25);src(c,P.WHITE,.85);c.set_line_width(5);c.stroke()
    if mode=="half":
        K.oval(c,1,19,45,48,P.AMBER_DARK)
        K.oval(c,0,15,42,45,P.GOLD)
        K.oval(c,-12,1,16,12,P.SPARK_HOT,.45)
        for i in range(22):
            a=i*2.39996;r=4+((i*17)%28)
            dot(c,math.cos(a)*r,15+math.sin(a)*r,1.5,P.AMBER_DARK,.6)
    c.restore()

def egg_fridge(c,x,y,s,t):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,250,.25)
    K.shape(c,[(-140,-580),(112,-580),(150,-552),(150,0),(-140,0)],P.STONE,P.INK,4)
    K.shape(c,[(-132,-570),(104,-570),(104,-18),(-132,-18)],P.GLASS,P.INK,4)
    rect(c,-112,-548,196,480,P.RIVER_DEEP,.38)
    K.shape(c,[(-112,-548),(84,-548),(84,-69),(-112,-69)],P.CANVAS_DARK,P.INK,3,.45)
    for yy in (-390,-250,-110):
        rect(c,-110,yy,192,12,P.GLASS)
        line(c,[(-110,yy),(82,yy)],P.WHITE,3,.85)
    egg_specimen(c,-13,-450,.58,t,"half")
    K.shape(c,[(112,-576),(256,-520),(256,-12),(112,0)],P.STONE_LIT,P.INK,4)
    K.shape(c,[(128,-552),(240,-509),(240,-36),(128,-24)],P.PAPER_GRID,P.GLASS_EDGE,3)
    rect(c,136,-305,14,82,P.BLUE_LABEL)
    K.oval(c,-13,-507,24,24,P.IVORY)
    a=t*2.8
    line(c,[(-13,-507),(-13+17*math.cos(a),-507+17*math.sin(a))],P.INK,3)
    c.restore()

def egg_ice_bowl(c,x,y,s,t):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,57,182,.20)
    K.oval(c,0,-16,124,37,P.GLASS,.9)
    K.oval(c,0,-10,116,28,P.RIVER,.72)
    egg_specimen(c,0,-30,.54,t,"half")
    for i in range(5):
        xx=-91+44*i;yy=-8+3*math.sin(t*2+i)
        K.shape(c,[(xx-15,yy-15),(xx+9,yy-20),(xx+19,yy+2),(xx-6,yy+11)],P.GLASS,P.GLASS_EDGE,2,.84)
        line(c,[(xx-10,yy-11),(xx+6,yy-14)],P.WHITE,2,.8)
    c.new_path();c.move_to(-124,-16);c.curve_to(-110,37,-61,55,0,57);c.curve_to(61,55,110,37,124,-16);c.curve_to(60,22,-60,22,-124,-16);c.close_path()
    src(c,P.RIVER_LIT,.33);c.fill_preserve();src(c,P.GLASS_EDGE,.94);c.set_line_width(3);c.stroke()
    c.new_path();c.move_to(-110,2);c.curve_to(-88,35,-60,43,-33,44);src(c,P.WHITE,.8);c.set_line_width(4);c.stroke()
    c.restore()

def protein_chains(c,x,y,s,t,state="fold",u=1.0):
    """Schematic chains; interpolate configurations, not a simulation of molecular dynamics."""
    c.save();c.translate(x,y);c.scale(s,s)
    colors=(P.RIVER_DEEP,P.AMBER_DARK,P.CORAL_DARK,P.LEAF_DARK)
    for j,col in enumerate(colors):
        center=(-92+62*j,(-1)**j*40)
        points=[]
        for i in range(27):
            q=i/26;a=q*math.tau*2.1+j*1.1
            folded=(center[0]+26*math.sin(a)+8*math.sin(a*2.7),center[1]+34*math.cos(a*1.2))
            extended=(-150+q*300,(-61+j*40)+19*math.sin(q*math.tau*2+j))
            tangled=(-142+q*284,45*math.sin(q*math.tau*2+j*1.5)+30*math.sin(q*math.tau*3.5+j))
            if state=="fold":pt=folded
            elif state=="heat":pt=tuple(a+(b-a)*smooth(u) for a,b in zip(folded,tangled))
            elif state=="aggregate":pt=tangled
            elif state=="dissolve":pt=tuple(a+(b-a)*smooth(u) for a,b in zip(tangled,extended))
            elif state=="refold" and j==0:pt=tuple(a+(b-a)*smooth(u) for a,b in zip(extended,folded))
            elif state=="target" and j==0:pt=folded
            else:pt=extended
            points.append((pt[0],pt[1]+1.6*math.sin(t*2+i*.4+j)))
        c.new_path();c.move_to(*points[0])
        for i in range(1,len(points)-1):
            a=points[i];b=points[i+1];c.curve_to(a[0],a[1],a[0],a[1],(a[0]+b[0])/2,(a[1]+b[1])/2)
        c.line_to(*points[-1]);src(c,P.INK,.16);c.set_line_width(5);c.stroke_preserve()
        src(c,col,.92 if j==0 or state not in ("refold","target") else .48);c.set_line_width(4);c.set_line_cap(ca.LINE_CAP_ROUND);c.stroke()
    c.restore()

def protein_vial(c,x,y,s,t,clear=False):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,88,.24)
    K.shape(c,[(-38,-140),(38,-140),(38,-21),(30,-4),(-30,-4),(-38,-21)],P.GLASS,P.GLASS_EDGE,3,.9)
    rect(c,-34,-89,68,62,P.RIVER_LIT if clear else P.IVORY,.72)
    K.oval(c,0,-89,34,8,P.RIVER if clear else P.PAPER,.55)
    K.oval(c,0,-27,33,11,P.RIVER_LIT if clear else P.STONE_LIT,.75)
    if not clear:
        for i in range(10):
            dot(c,-23+(i*13)%46,-77+(i*19)%43,2.5,P.STONE_DARK,.24)
    rect(c,-41,-156,82,18,P.CANVAS_DARK)
    line(c,[(-26,-131),(-26,-36)],P.WHITE,3,.8)
    c.restore()

def protein_vfd(c,x,y,s,t,spinning=True):
    """Tilted tube, visible liquid film and base, illustrative laboratory device."""
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,260,.25)
    K.shape(c,[(-142,-36),(132,-36),(152,-13),(152,0),(-142,0)],P.STONE_DARK,P.INK,4)
    K.shape(c,[(-142,-36),(132,-36),(152,-13),(-122,-13)],P.STONE_LIT,P.INK,3)
    K.shape(c,[(-90,-36),(-52,-36),(-25,-181),(-51,-192)],P.CANVAS,P.INK,4)
    c.save();c.translate(-36,-103);c.rotate(math.pi/4)
    rect(c,-32,-248,64,237,P.GLASS,.74)
    line(c,[(-32,-248),(-32,-15),(32,-15),(32,-248)],P.GLASS_EDGE,4)
    K.oval(c,0,-248,32,9,P.GLASS,.8)
    K.oval(c,0,-15,31,9,P.STONE_LIT,.85)
    rect(c,-29,-190,9,174,P.RIVER,.68)
    rect(c,20,-190,9,174,P.RIVER_LIT,.7)
    K.oval(c,0,-20,27,9,P.RIVER,.62)
    for i in range(7):
        yy=-26-((i*26+(t*98 if spinning else 0))%164)
        line(c,[(-27,yy),(-20,yy-11)],P.WHITE,3,.82)
        line(c,[(20,yy-8),(27,yy-19)],P.WHITE,2,.6)
    line(c,[(-14,-235),(-14,-42)],P.WHITE,3,.7)
    rect(c,-37,-259,74,12,P.BLUE_LABEL)
    c.restore()
    K.oval(c,-37,-103,27,28,P.CANVAS_DARK)
    K.oval(c,-37,-103,16,17,P.STONE)
    dot(c,92,-23,6,P.LEAF_LIT if spinning else P.STONE_LIT)
    c.restore()

def egg_carton(c,x,y,s,t):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,22,230,.22)
    K.shape(c,[(-128,-65),(126,-65),(145,13),(-145,13)],P.PAPER,P.STONE_DARK,4)
    for j in range(2):
        for i in range(3):
            xx=-79+i*80;yy=-67+j*35
            K.oval(c,xx,yy+13,37,16,P.STONE,.5)
            K.oval(c,xx,yy,29,39,P.IVORY)
            K.oval(c,xx-7,yy-12,9,13,P.WHITE,.7)
    K.shape(c,[(-145,0),(145,0),(131,29),(-131,29)],P.SAND_FACE,P.STONE_DARK,3)
    line(c,[(-131,8),(131,8)],P.PAPER,3)
    c.restore()

def egg_invoice(c,x,y,s,t):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-86,-164),(86,-164),(86,116),(65,106),(43,116),(22,106),(0,116),(-22,106),(-43,116),(-65,106),(-86,116)],P.PAPER,P.STONE_DARK,3)
    for i in range(6):
        yy=-94+i*27
        line(c,[(-63,yy),(18+(i*13)%20,yy)],P.STONE_DARK,2,.65)
        line(c,[(50,yy),(67,yy)],P.INK,2,.78)
    line(c,[(-64,77),(64,77)],P.INK,3,.75)
    c.restore()


# Shared friction experiment props — palette and alpha, local origin at contact.
def friction_bed(c,x,y,s,t):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,325,.24)
    K.shape(c,[(-175,-90),(130,-90),(176,-52),(-130,-52)],P.WOOD_LIT,P.INK,4)
    K.shape(c,[(-130,-52),(176,-52),(176,-20),(-130,-20)],P.WOOD,P.INK,4)
    for xx in (-111,142):rect(c,xx,-21,17,21,P.WOOD_DARK)
    K.shape(c,[(-175,-145),(-150,-164),(-150,-92),(-175,-90)],P.WOOD_DARK,P.INK,3)
    K.shape(c,[(-172,-127),(127,-127),(176,-90),(-130,-90)],P.IVORY,P.INK,3)
    K.shape(c,[(-55,-123),(126,-123),(173,-91),(-13,-91)],P.CANVAS_LIT,P.CANVAS_DARK,3)
    for j in range(5):line(c,[(-37+j*34,-122),(3+j*34,-95)],P.GLASS_EDGE,2,.52)
    K.oval(c,-123,-118,44,13,P.WHITE,.95)
    c.restore()

def friction_cup(c,x,y,s,t):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.shape(c,[(-36,-90),(36,-90),(28,-4),(-28,-4)],P.GLASS,P.CANVAS_DARK,3,.92)
    K.oval(c,0,-90,36,10,P.GLASS_EDGE)
    K.oval(c,0,-90,28,6,P.RIVER_DEEP,.65)
    line(c,[(-26,-78),(-20,-18)],P.WHITE,4,.85)
    c.new_path();c.arc(34,-52,23,-1.2,1.2);src(c,P.CANVAS_DARK);c.set_line_width(5);c.stroke()
    c.restore()

def friction_car(c,x,y,s,t,spin=True):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,255,.24)
    K.shape(c,[(-138,-39),(-120,-80),(-65,-86),(-37,-127),(54,-127),(100,-81),(135,-72),(146,-38),(133,-22),(-134,-22)],P.GUEST_BLUE,P.INK,4)
    K.shape(c,[(-27,-118),(14,-118),(14,-87),(-49,-87)],P.GLASS,P.INK,3)
    K.shape(c,[(23,-118),(48,-118),(86,-87),(23,-87)],P.GLASS,P.INK,3)
    line(c,[(-115,-65),(123,-65)],P.WHITE,3,.55)
    rect(c,123,-62,14,13,P.GOLD);rect(c,-135,-57,10,12,P.RED)
    for xx in (-83,88):
        K.oval(c,xx,-26,26,26,P.INK);K.oval(c,xx,-26,15,15,P.STONE_LIT)
        ang=t*10 if spin else 0
        for k in range(5):
            a=ang+k*math.tau/5;line(c,[(xx,-26),(xx+13*math.cos(a),-26+13*math.sin(a))],P.STONE_DARK,3)
    c.restore()

def friction_force_model(c,x,y,s,t,mode="grip"):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    rect(c,-175,0,350,33,P.STONE)
    for j in range(12):line(c,[(-169+j*29,25),(-150+j*29,4)],P.STONE_DARK,2,.5)
    dx=0 if mode=="grip" else -95*min(1,t*.45)
    K.shape(c,[(-55+dx,-112),(-13+dx,-112),(-10+dx,-55),(64+dx,-39),(82+dx,-17),(78+dx,0),(-58+dx,0)],P.GOLD,P.INK,4)
    line(c,[(-53+dx,-13),(72+dx,-13)],P.CANVAS_DARK,5)
    col=P.LEAF_DARK if mode=="grip" else P.RED
    a,b=(-62,132) if mode=="grip" else (112,-96)
    line(c,[(a,62),(b,62)],col,5)
    sign=1 if b>a else -1
    K.shape(c,[(b,62),(b-sign*20,50),(b-sign*20,74)],col,col,1)
    c.restore()


# Nitinol experiment / shape-memory shared assets; dimensions are illustrative.
def nitinol_wire(c,x,y,s,t,bend=1.,broken=False):
    c.save();c.translate(x,y);c.scale(s,s)
    bend=max(0,min(1,bend))
    def draw_path(a,b):
        c.new_path()
        for i in range(a,b+1):
            q=i/100
            xx=-136+272*q; yy=53*bend*math.sin(q*math.tau)
            if i==a:c.move_to(xx,yy)
            else:c.line_to(xx,yy)
        src(c,P.INK);c.set_line_width(6);c.set_line_cap(ca.LINE_CAP_ROUND);c.stroke_preserve()
        src(c,P.STONE_LIT);c.set_line_width(4);c.stroke_preserve()
        src(c,P.WHITE,.62);c.set_line_width(1);c.stroke()
    if broken:
        draw_path(0,46);draw_path(54,100)
    else:draw_path(0,100)
    c.restore()

def nitinol_lattice(c,x,y,s,t,shear=0.):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    shear=max(0,min(1,shear))
    def pt(i,j):
        return (-100+i*42+(j-2)*15*shear,-95+j*42)
    for j in range(5):
        for i in range(5):
            if i<4:line(c,[pt(i,j),pt(i+1,j)],P.STONE_DARK,2,.70)
            if j<4:line(c,[pt(i,j),pt(i,j+1)],P.STONE_DARK,2,.70)
    for j in range(5):
        for i in range(5):
            xx,yy=pt(i,j);col=P.GOLD if (i+j)%2 else P.GUEST_BLUE
            K.oval(c,xx,yy,12,12,P.INK)
            K.oval(c,xx,yy,10,10,col)
            dot(c,xx-3,yy-3,3,P.WHITE,.64)
    c.restore()

def nitinol_bath(c,x,y,s,t,bend=1.,hot=True,depth=1.):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    K.contact_shadow(c,0,0,255,.22)
    K.shape(c,[(-126,-180),(126,-180),(111,-12),(-111,-12)],P.GLASS,P.GLASS_EDGE,4,.88)
    K.oval(c,0,-180,126,16,P.GLASS_EDGE,.75)
    K.shape(c,[(-121,-137),(121,-137),(110,-16),(-110,-16)],P.RIVER,P.GLASS_EDGE,2,.50)
    K.oval(c,0,-137,121,14,P.RIVER_LIT,.7)
    c.save();c.rectangle(-122,-177,244,161);c.clip()
    nitinol_wire(c,0,-164+50*depth,.72,t,bend)
    c.restore()
    line(c,[(-114,-168),(-103,-28)],P.WHITE,4,.75)
    for j in range(4):
        xx=-70+j*43; yy=-137+3*math.sin(t*2+j)
        line(c,[(xx-17,yy),(xx+15,yy+1)],P.GLASS,2,.70)
    if hot:
        for j in range(3):
            xx=-65+j*60; lift=(t*23+j*14)%62
            line(c,[(xx,-194-lift),(xx+8,-208-lift),(xx-6,-222-lift)],P.WHITE,3,.46*(1-lift/75))
    c.restore()

def nitinol_robot(c,x,y,s,t,contract=0.):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    k=max(0,min(1,contract));a=-.63*k
    K.contact_shadow(c,0,0,260,.24)
    K.shape(c,[(-145,-28),(140,-28),(158,0),(-158,0)],P.STONE_DARK,P.INK,3)
    K.shape(c,[(-100,-28),(-46,-28),(-46,-207),(-100,-207)],P.STONE,P.INK,4)
    K.shape(c,[(-96,-197),(-82,-197),(-82,-37),(-96,-37)],P.STONE_LIT,P.STONE_DARK,2)
    xx=-73+156*math.cos(a);yy=-191+156*math.sin(a)
    K.oval(c,-73,-191,27,27,P.INK)
    c.save();c.translate(-73,-191);c.rotate(a)
    K.shape(c,[(0,-21),(152,-19),(152,19),(0,21)],P.CANVAS_LIT,P.INK,4)
    K.shape(c,[(10,-16),(143,-14),(143,-3),(10,-5)],P.GLASS_EDGE,P.CANVAS,2)
    for j in range(2):
        yj=-12+j*24;line(c,[(154,yj),(182,yj*(1-.4*k)),(194,yj*(1-.4*k))],P.STONE_LIT,5)
    c.restore()
    K.oval(c,-73,-191,17,17,P.STONE_LIT)
    K.oval(c,xx,yy,18,18,P.STONE_LIT)
    # Thermal wire contracts between fixed anchor and moving lever; no motor.
    line(c,[(-49,-60),(xx-12,yy+10)],P.GOLD,5)
    line(c,[(-47,-60),(xx-10,yy+9)],P.WHITE,1,.8)
    dot(c,-49,-60,5,P.AMBER);dot(c,xx-12,yy+10,5,P.AMBER)
    c.restore()

def nitinol_stent(c,x,y,s,t,expand=1.):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    e=max(0,min(1,expand));r=20+39*e
    # Longitudinal cutaway only, not a clinical procedure.
    K.shape(c,[(-155,-78),(155,-78),(155,78),(-155,78)],P.MUSCLE_LINE,P.INK,4)
    rect(c,-155,-60,310,120,P.CORAL_DARK)
    for j in range(5):
        line(c,[(-155,-76+j*4),(155,-76+j*4)],P.MUSCLE,2,.6)
        line(c,[(-155,60+j*4),(155,60+j*4)],P.MUSCLE,2,.6)
    for i in range(9):
        xx=-124+i*27
        line(c,[(xx,-r),(xx+13,0),(xx,r),(xx+26,0),(xx+13,-r)],P.GLASS,3)
        line(c,[(xx,-r),(xx+26,-r)],P.STONE_LIT,3)
        line(c,[(xx,r),(xx+26,r)],P.STONE_LIT,3)
    if e<.99:
        rect(c,-146,-r-8,292*(1-e),2*r+16,P.GLASS_EDGE,.42)
    c.restore()

def nitinol_wrinkled_pants(c,x,y,s,t,wet=False):
    import kit25 as K
    c.save();c.translate(x,y);c.scale(s,s)
    outline=[(-82,-106),(82,-106),(88,-43),(74,72),(16,72),(0,-13),(-16,72),(-74,72),(-88,-43)]
    K.shape(c,outline,P.CANVAS_LIT,P.INK,4)
    K.shape(c,[(-82,-106),(82,-106),(84,-88),(-84,-88)],P.CANVAS_DARK,P.INK,3)
    for j in range(6):
        xx=-60+(j%2)*104;yy=-70+(j//2)*41
        line(c,[(xx-14,yy+8),(xx,yy-4),(xx+16,yy+7)],P.CANVAS_DARK,3)
    if wet:
        for j in range(3):dot(c,-55+j*53,85+(t*27+j*9)%25,3,P.RIVER,.75)
    c.restore()
