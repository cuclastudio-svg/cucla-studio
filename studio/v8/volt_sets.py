"""Bộ cảnh dùng chung cho chủ đề cá phát điện (cá chình điện, cá trê điện, tế bào phát điện,
cây tiến hóa hội tụ). Vẽ tham số, không ảnh tạo sẵn; nét mực 102639 như fish41/V41.

Thế giới: bờ sông Amazon (bùn, rễ, rừng tầng), bờ sông châu Phi (keo, cỏ khô, nước nâu)
và lán nghiên cứu ven sông có bảng sơ đồ lớn. Cục Lạ luôn đứng trên mặt đất thật
(bờ bùn hoặc sàn gỗ lán) tại y=1248; cá luôn ở trong nước, không bao giờ trên cạn.
Mọi chữ trong cảnh chỉ hiện sau mốc nói tương ứng (reveal theo u, hoặc reveal_frame đo từ giọng).
"""
import math
import cairocffi as ca
from ink import rect, dot, poly, line, src, smooth, glow
from incursion_sets import txt
import palette as P
import kit25 as K
from props25 import ink_poly, ell, _h, win, eel, catfish, small_fish, bolt, zap_ring

W, H = 1080, 1920
D = P.INK          # mực
GY = 1248             # mặt đất chân mascot
Y = P.YELLOW; C = P.CYAN; IV = P.IVORY


# ---------------------------------------------------------------- tiện ích
def _rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def band(c, y0, y1, top, bottom, x0=0, x1=W):
    g = ca.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *_rgb(top)); g.add_color_stop_rgb(1, *_rgb(bottom))
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()


# ---------------------------------------------------------------- môi trường (ghép từ kit25)
HORIZON = 1010


def amazon_back(c, t, night=0.0):
    """Sông Amazon: rừng mưa nhiều tầng, nước đục, bờ đất có mặt cắt xuống nước, rễ, đá, cỏ, lá tiền cảnh."""
    K.sky(c, HORIZON, t, sun=(.78, .2), mode="night" if night else "day")
    K.rainforest(c, HORIZON, t, seed=3)
    K.river_plane(c, HORIZON, t, "night" if night else "murky")
    if not night:
        glow(c, 840, HORIZON + 20, 160, P.SUN_GLOW, .25)
    K.bank(c, [(0, 1150), (240, 1158), (520, 1172), (620, 1200)], [(668, 1240), (690, 1300), (676, 1420), (620, 1560), (560, 1740), (520, 1920)], "soil")
    K.roots(c, 60, 1160, 1.0); K.roots(c, 180, 1162, .7)
    K.stone(c, 600, 1232, 26); K.stone(c, 120, 1340, 34); K.stone(c, 430, 1620, 42)
    for x, y, s in ((90, 1168, .9), (330, 1172, .7), (560, 1190, .8), (40, 1500, 1.2), (300, 1700, 1.1)):
        K.tuft(c, x, y, s)
    K.fronds(c, 1100, 360, 1.0, 1)
    if night:
        rect(c, 0, 0, W, H, P.NIGHT_MID, .55 * night)


def africa_back(c, t):
    """Sông châu Phi: thảo nguyên, keo dù, sông bùn, bờ cát có mặt cắt."""
    K.sky(c, HORIZON, t, sun=(.28, .25))
    K.ridges(c, HORIZON, t, 2, seed=4)
    K.savanna(c, HORIZON, t)
    K.river_plane(c, HORIZON + 50, t, "silt")
    K.bank(c, [(0, 1160), (300, 1168), (560, 1180), (640, 1210)], [(676, 1250), (690, 1310), (660, 1460), (600, 1600), (520, 1760), (480, 1920)], "sand")
    K.stone(c, 600, 1240, 24); K.stone(c, 200, 1430, 30)
    for x, y, s in ((70, 1172, 1.0), (250, 1176, .8), (520, 1188, .9), (80, 1560, 1.3), (330, 1700, 1.0)):
        K.tuft(c, x, y, s, dry=True)


def camp_back(c, t):
    """Lán nghiên cứu ven sông: sông + rừng phía xa, mái bạt có khối, sàn gỗ hội tụ phối cảnh."""
    K.sky(c, 980, t, sun=(.15, .15))
    K.ridges(c, 980, t, 2, seed=2)
    K.rainforest(c, 980, t, seed=7, density=.8)
    K.river_plane(c, 980, t, "murky", bottom=GY)
    K.deck(c, GY - 2, t, vp=640)
    K.tarp_camp(c, 380, GY - 2, t)


def board(c, x=455, y=500, w=600, h=640):
    K.board(c, x, y, w, h, GY - 2)


def bip(c, x, action, u, t, facing=-1, h=175):
    import skin_v3
    skin_v3.draw(c, "bip", action, u, x, GY, h, facing=facing, t=t)


# ---------------------------------------------------------------- sơ đồ trên bảng
def _lbl(c, s, x, y, k, size=34, col=D, lim=560):
    if k > 0:
        c.push_group(); txt(c, s, x, y, size, col, lim); c.pop_group_to_source(); c.paint_with_alpha(k)


def map_panel(c, t, u):
    board(c)
    x0, y0 = 455, 500
    # Lục địa giản lược (không phải bản đồ chính xác): Nam Mỹ trái, châu Phi phải.
    sa = [(150, 170), (230, 150), (300, 200), (320, 280), (280, 360), (240, 470), (205, 560), (185, 470), (160, 360), (130, 260)]
    af = [(380, 150), (500, 140), (560, 200), (590, 300), (540, 400), (500, 500), (450, 520), (430, 400), (400, 300), (360, 220)]
    band(c, y0, y0 + 640, P.GLASS, P.SKY_MID, x0, x0 + 600)
    c.save(); c.translate(x0, y0); c.scale(600 / 640, 1); c.translate(-x0, -y0)
    for pts, col in ((sa, P.MEADOW), (af, P.SAND)):
        ink_poly(c, [(x0 + px, y0 + py) for px, py in pts], col, 4)
    # Sông chính.
    line(c, [(x0 + 175, y0 + 255), (x0 + 230, y0 + 250), (x0 + 300, y0 + 238)], P.RIVER_DEEP, 5)
    line(c, [(x0 + 470, y0 + 255), (x0 + 500, y0 + 300), (x0 + 470, y0 + 360)], P.RIVER_DEEP, 5)
    k1, k2 = win(u, .05, .18), win(u, .3, .45)
    for (px, py), k, f in (((240, 250), k1, "eel"), ((490, 300), k2, "cat")):
        if k > 0:
            dot(c, x0 + px, y0 + py, 18 * k, P.RED); dot(c, x0 + px, y0 + py, 7 * k, P.WHITE)
            c.save(); c.translate(x0 + px, y0 + py - 70); c.scale(k, k)
            (eel(c, 0, 0, 170, t, -1, swim=.6) if f == "eel" else catfish(c, 0, 0, 120, t, -1, swim=.6))
            c.restore()
    c.restore()
    _lbl(c, "AMAZON", x0 + 200, y0 + 600, k1, 30)
    _lbl(c, "CHÂU PHI", x0 + 450, y0 + 600, k2, 30)
    k3 = win(u, .66, .78)
    if k3 > 0:
        # Hai nhánh rẽ rất sớm: không phải họ hàng gần.
        bx, by = x0 + 330, y0 + 470
        line(c, [(bx, by + 50 * k3), (bx, by)], D, 5, k3)
        line(c, [(bx, by), (x0 + 225, y0 + 280)], P.TEXTURE, 4, .8 * k3)
        line(c, [(bx, by), (x0 + 460, y0 + 330)], P.TEXTURE, 4, .8 * k3)
        rect(c, bx - 170, y0 + 512, 340, 52, P.WHITE, .92 * k3)
        _lbl(c, "KHÔNG HỌ HÀNG GẦN", bx, y0 + 540, k3, 26, P.RED, 330)


def tanks_panel(c, t, u):
    """Bàn lán: hai bể kính có khối, mỗi bể một con cá, tia điện nhỏ."""
    K.table(c, 420, 1050, 1030, GY - 2)
    for x0, fish in ((450, "eel"), (760, "cat")):
        box = K.tank(c, x0, 790, 260, 236, t, "murky" if fish == "eel" else "clear")
        if fish == "eel":
            eel(c, x0 + 130, 930, 220, t, -1, swim=.8)
        else:
            catfish(c, x0 + 130, 935, 170, t, -1, swim=.8)
        k = .5 + .5 * math.sin(t * 7 + x0)
        bolt(c, x0 + 50, 880, x0 + 100, 850, x0, t, .55 * k, 3)
        bolt(c, x0 + 180, 990, x0 + 230, 960, x0 + 5, t, .55 * k, 3)
        K.tank_front(c, box)


def eel_panel(c, t, u):
    board(c)
    x0, y0 = 455, 500
    # Đầu cảnh: "không phải lươn" — lươn đồng gạch chéo, rồi cá chình điện (nhóm cá dao).
    k0 = 1 - win(u, .30, .40)
    if k0 > 0:
        c.push_group()
        c.save(); c.translate(x0 + 300, y0 + 200)
        pts = [(-230 + k * 23, 14 * math.sin(k * .8 + t * 2)) for k in range(21)]
        line(c, pts, P.SOIL_FACE, 34); line(c, pts, D, 4, .0)
        line(c, pts, P.SOIL_TOP, 22)
        dot(c, -230, pts[0][1], 18, P.SOIL_FACE)
        line(c, [(-200, -70), (200, 70)], P.RED, 12); line(c, [(-200, 70), (200, -70)], P.RED, 12)
        c.restore()
        txt(c, "LƯƠN", x0 + 300, y0 + 330, 34, D, 560)
        c.pop_group_to_source(); c.paint_with_alpha(k0)
    k1 = win(u, .30, .42)
    org = win(u, .70, .82)
    if k1 > 0:
        c.push_group()
        eel(c, x0 + 300, y0 + 320, 540, t, -1, organ=org, swim=.6)
        c.pop_group_to_source(); c.paint_with_alpha(k1)
    _lbl(c, "NHÓM CÁ DAO", x0 + 300, y0 + 470, win(u, .45, .55), 34)
    _lbl(c, "CƠ QUAN PHÁT ĐIỆN", x0 + 300, y0 + 560, org, 30, P.AMBER_DARK, 520)
    if org > 0:
        line(c, [(x0 + 300, y0 + 525), (x0 + 330, y0 + 372)], P.AMBER_DARK, 4, org)


def catfish_panel(c, t, u):
    board(c)
    x0, y0 = 455, 500
    catfish(c, x0 + 300, y0 + 300, 470, t, -1, organ=win(u, .62, .75), swim=.6)
    _lbl(c, "CÁ TRÊ ĐIỆN", x0 + 300, y0 + 80, win(u, .02, .12), 36)
    _lbl(c, "TẾ BÀO TẠO ĐIỆN", x0 + 300, y0 + 560, win(u, .72, .82), 34, P.AMBER_DARK)


def cells_panel(c, t, u):
    board(c)
    x0, y0 = 455, 500
    m = win(u, .42, .78)
    # Trái: sợi cơ vân (hồng), phải: chồng tế bào phát điện dẹt.
    cx, cy = x0 + 170, y0 + 300
    for k in range(6):
        y = cy - 150 + k * 60
        w = 210 * (1 - m * .1)
        hgt = 48 * (1 - m * .82) + 8
        ink_poly(c, [(cx - w / 2, y - hgt / 2), (cx + w / 2, y - hgt / 2), (cx + w / 2, y + hgt / 2), (cx - w / 2, y + hgt / 2)],
                 P.MUSCLE if m < .5 else P.AMBER, 3)
        if m < .5:
            for j in range(9):
                line(c, [(cx - w / 2 + 12 + j * 22, y - hgt / 2 + 4), (cx - w / 2 + 12 + j * 22, y + hgt / 2 - 4)], P.MUSCLE_LINE, 2, 1 - m * 2)
        else:
            txt(c, "+", cx - w / 2 - 20, y, 26, P.RED, 60); txt(c, "−", cx + w / 2 + 20, y, 26, P.BLUE_LABEL, 60)
    _lbl(c, "TẾ BÀO CƠ", x0 + 170, y0 + 560, 1 - m, 32)
    _lbl(c, "TẾ BÀO PHÁT ĐIỆN", x0 + 170, y0 + 560, m, 30, P.AMBER_DARK)
    # Phải: mũi tên thời gian tiến hóa.
    ax = x0 + 360
    line(c, [(ax, y0 + 300), (ax + 180 * win(u, .3, .55), y0 + 300)], D, 6)
    if win(u, .3, .55) > .9:
        poly(c, [(ax + 180, y0 + 285), (ax + 210, y0 + 300), (ax + 180, y0 + 315)], D)
    _lbl(c, "TIẾN HÓA", ax + 105, y0 + 260, win(u, .4, .52), 28)
    # Chồng tế bào: các lớp xếp nối tiếp.
    sx = x0 + 545
    for k in range(int(12 * m)):
        ink_poly(c, [(sx - 50, y0 + 470 - k * 28), (sx + 50, y0 + 470 - k * 28), (sx + 50, y0 + 485 - k * 28), (sx - 50, y0 + 485 - k * 28)], P.AMBER, 3)


def stack_panel(c, t, u):
    board(c)
    x0, y0 = 455, 500
    one = 1 - win(u, .38, .5)
    many = win(u, .38, .55)
    if one > 0:
        c.push_group()
        ink_poly(c, [(x0 + 220, y0 + 290), (x0 + 420, y0 + 290), (x0 + 420, y0 + 320), (x0 + 220, y0 + 320)], P.AMBER, 4)
        bolt(c, x0 + 430, y0 + 305, x0 + 470, y0 + 298, 3, t, .5, 2)
        txt(c, "1 TẾ BÀO", x0 + 300, y0 + 400, 32, D, 400)
        c.pop_group_to_source(); c.paint_with_alpha(one)
    if many > 0:
        c.push_group()
        for k in range(24):
            for j in range(3):
                rect(c, x0 + 70 + j * 62, y0 + 70 + k * 20, 52, 13, P.AMBER)
                line(c, [(x0 + 70 + j * 62, y0 + 70 + k * 20), (x0 + 122 + j * 62, y0 + 70 + k * 20)], P.AMBER_DARK, 2)
        txt(c, "HÀNG NGHÌN", x0 + 160, y0 + 590, 30, D, 300)
        c.pop_group_to_source(); c.paint_with_alpha(many)
    hit = win(u, .72, .78)
    if many > 0:
        bolt(c, x0 + 270, y0 + 300, x0 + 450, y0 + 300, 9, t, max(.15, hit), 7)
    small_fish(c, x0 + 520, y0 + 300, 1.2, t, -1, twitch=hit)
    if hit > 0:
        zap_ring(c, x0 + 520, y0 + 300, 90, t, hit * (.6 + .4 * math.sin(t * 20)), 5)


def dark_back(c, t, u):
    """Sông đêm: Cục Lạ trên bờ cầm đèn pin; dưới nước tối cá dao phát trường điện yếu
    (đường sức xanh) bao lấy hòn đá và một con cá nhỏ — 'nhìn' bằng điện."""
    amazon_back(c, t, night=1.0)
    rect(c, 640, 1040, 440, 880, P.INK, .45)
    k = win(u, .2, .4)
    fx, fy = 860, 1470
    for r in range(1, 7):
        c.save(); c.translate(fx, fy); c.scale(1, .55)
        c.new_path(); c.arc(0, 0, 60 + r * 46 + 6 * math.sin(t * 3 + r), 0, math.tau); c.restore()
        src(c, C, .55 * k * (1 - r / 8)); c.set_line_width(3); c.set_dash([14, 12], t * 30); c.stroke(); c.set_dash([])
    eel(c, fx, fy, 300, t, -1, swim=.8, glow_k=.4 * k)
    K.stone(c, 760, 1640, 38, depth=.2)
    small_fish(c, 980, 1320, .9, t, -1, P.SMALL_FISH_NIGHT)
    # Đèn pin chỉ chiếu được một vệt mờ trên mặt nước.
    poly(c, [(420, 1080), (700, 1160), (720, 1280)], P.SUN_GLOW, .12)


def revealed(b, u, t):
    if not b.get("protected_reveal"):
        return True
    if b.get("reveal_frame") is not None:
        return t * 30 >= b["reveal_frame"] - .01
    return u >= .85   # bản xem trước chưa có giọng: ước lượng, không phải mốc đo


def tree_panel(c, t, u, all_on=False, reveal=True):
    board(c)
    x0, y0 = 455, 500
    root = (x0 + 300, y0 + 610)
    tips = []
    # Cây phát sinh giản lược: 12 nhánh tận, 6 nhánh có cơ quan điện (vị trí minh họa).
    for k in range(12):
        tx = x0 + 35 + k * 48
        ty = y0 + 80 + 28 * (k % 3)
        tips.append((tx, ty))
    def branch(a, b, col=D, w=5, al=1.0):
        line(c, [a, (a[0], (a[1] + b[1]) / 2), (b[0], (a[1] + b[1]) / 2), b], col, w, al)
    nodes = [((x0 + 130, y0 + 420), [0, 1, 2, 3, 4]), ((x0 + 440, y0 + 380), [5, 6, 7, 8, 9, 10, 11])]
    for (nx, ny), kids in nodes:
        branch(root, (nx, ny))
        for i in kids:
            branch((nx, ny), tips[i], D, 4)
    electric = [1, 3, 5, 7, 9, 11]
    for n, i in enumerate(electric):
        k = 1.0 if all_on else win(u, .30 + n * .085, .36 + n * .085)
        if k > 0:
            nx, ny = nodes[0][0] if i < 5 else nodes[1][0]
            branch((nx, ny), tips[i], Y, 9, k)
            glow(c, tips[i][0], tips[i][1], 34, P.SPARK, .55 * k)
            bolt(c, tips[i][0] - 14, tips[i][1] - 30, tips[i][0] + 10, tips[i][1] - 4, i, t, k, 3)
    for i, (tx, ty) in enumerate(tips):
        small_fish(c, tx, ty - 50, .45, t, 1, P.SMALL_FISH_DIM if i not in electric else P.AMBER)
    if reveal:
        rect(c, x0 + 330, y0 + 520, 240, 80, P.WHITE, .95)
        line(c, [(x0 + 330, y0 + 520), (x0 + 570, y0 + 520), (x0 + 570, y0 + 600), (x0 + 330, y0 + 600), (x0 + 330, y0 + 520)], P.RED, 4)
        _lbl(c, "≥ 6 LẦN", x0 + 450, y0 + 560, 1.0, 46, P.RED, 220)


def twin_panel(c, t, u):
    board(c)
    x0, y0 = 455, 500
    for i, (bg0, bg1, fish) in enumerate(((P.MURKY, P.MURKY_DEEP, "eel"), (P.SILT, P.SILT_DEEP, "cat"))):
        xx = x0 + 15 + i * 290
        band(c, y0 + 60, y0 + 520, bg0, bg1, xx, xx + 280)
        dark = win(u, .55, .8)
        rect(c, xx, y0 + 60, 280, 460, P.INK, .55 * dark)
        if fish == "eel":
            eel(c, xx + 140, y0 + 300, 240, t, -1, swim=.8, glow_k=.3)
        else:
            catfish(c, xx + 140, y0 + 300, 185, t, -1, swim=.8)
        line(c, [(xx, y0 + 60), (xx + 280, y0 + 60), (xx + 280, y0 + 520), (xx, y0 + 520), (xx, y0 + 60)], D, 5)
    _lbl(c, "AMAZON", x0 + 155, y0 + 38, 1, 28); _lbl(c, "CHÂU PHI", x0 + 445, y0 + 38, 1, 28)
    # Không có đường truyền giữa hai bên: gạch chéo trên mũi tên.
    k = win(u, .05, .2) * (1 - win(u, .4, .5))
    if k > 0:
        line(c, [(x0 + 250, y0 + 300), (x0 + 350, y0 + 300)], D, 6, k)
        line(c, [(x0 + 280, y0 + 270), (x0 + 320, y0 + 330)], P.RED, 8, k)
        line(c, [(x0 + 280, y0 + 330), (x0 + 320, y0 + 270)], P.RED, 8, k)
    _lbl(c, "NƯỚC TỐI", x0 + 300, y0 + 590, win(u, .82, .9), 38, P.BLUE_LABEL)


def phone_back(c, t, u):
    """Gag: bờ Amazon, điện thoại trên thùng gỗ, hai dây nhúng xuống vũng nông có hai con cá.
    Màn hình sáng đúng ~1 giây giữa câu, rồi hai con cá bơi khỏi vũng ra sông."""
    amazon_back(c, t)
    # Thùng gỗ + điện thoại trên bờ (đặt trên mặt đất thật).
    K.crate(c, 470, 1110, 140, 90)
    on = win(u, .42, .45) * (1 - win(u, .58, .61))
    ink_poly(c, [(510, 1040), (568, 1040), (568, 1110), (510, 1110)], P.PHONE, 4)
    rect(c, 516, 1048, 46, 54, P.PHONE_ON if on > .5 else P.PHONE_OFF)
    if on > 0:
        glow(c, 539, 1075, 90, P.PHONE_ON, .6 * on)
        txt(c, "1%", 539, 1078, 22, D, 46)
    # Dây xuống nước.
    for k, (ex, ey) in enumerate(((820, 1300), (900, 1340))):
        line(c, [(550 + k * 12, 1110), (650 + k * 30, 1180), (ex, ey - 40), (ex, ey)], P.RED if k == 0 else P.WIRE_BLACK, 4)
    leave = win(u, .66, 1.0)
    eel(c, 860 + 420 * leave, 1360, 300, t, -1 if leave < .01 else 1, swim=1 + leave)
    catfish(c, 900 + 480 * leave, 1480, 200, t, -1 if leave < .01 else 1, swim=1 + leave)
    for k in range(3):
        if 0 < leave < .7:
            dot(c, 780 + 380 * leave - k * 40, 1420 + k * 30, 10 + k * 4, P.FOAM, .5 * (1 - leave))


def sign_back(c, t, u):
    """Bíp ngậm dây kéo tấm bảng cảnh báo (trên ván trượt) từ phải vào, dừng hẳn trên bờ bùn
    (mép nước ở x≈700 tại mặt đất) cạnh Cục Lạ. Bảng không bao giờ đứng trên nước."""
    amazon_back(c, t)
    k = win(u, 0, .28)
    sx = 510 + 570 * (1 - k)          # mép trái ván trượt; dừng ở 510 → ván 510..670 (bờ tới ≈686)
    bx = sx - 55                      # Bíp đi trước, dây căng từ miệng tới ván
    K.sign_post(c, sx, GY, 800, 190, 165, (("CÓ ĐIỆN.", 36), ("KHÔNG HỢP TÁC.", 25)))
    act = "scamper" if k < .99 else "alert"
    bip(c, bx, act, u if k < .99 else (u - .28) / .72, t, facing=1)
    # Dây vẽ sau Bíp để không bị che: từ miệng (phía trước đầu) vòng ra sau tới ván.
    line(c, [(bx - 8, GY - 112), (bx + 40, GY - 70), (sx + 4, GY - 14)], P.ROPE, 4)


# ---------------------------------------------------------------- giao diện set
SHOTS = {
    "amazon": "volt_amazon", "journey": "volt_africa", "map": "volt_map", "tanks": "volt_tanks",
    "eel": "volt_eel", "catfish": "volt_catfish", "cells": "volt_cells", "stack": "volt_stack",
    "dark": "volt_dark", "tree": "volt_tree", "twin": "volt_twin", "converge": "volt_tree",
    "phone": "volt_phone", "sign": "volt_sign",
}
CAMP = {"map": map_panel, "tanks": tanks_panel, "eel": eel_panel, "catfish": catfish_panel,
        "cells": cells_panel, "stack": stack_panel, "tree": tree_panel, "twin": twin_panel}


def prepare(beats, fmt):
    if fmt != "short":
        raise ValueError("Volt sets portrait only")
    for b in beats:
        s = b.get("shot")
        if s not in SHOTS or b.get("scene_ids") != [SHOTS[s]]:
            raise ValueError("HOLD volt scene ID: " + str(s))
        b["bank_background"] = SHOTS[s]
        for key in ("turn_style",):
            if b.get(key):
                b["performance"][key] = b[key]


def back(c, b, u, t):
    s = b["shot"]
    if s == "amazon":
        amazon_back(c, t)
        # Cá chình điện nằm ở chỗ nước nông sát mép bờ, đầu hướng về Cục Lạ.
        eel(c, 880, 1340, 420, t, -1, glow_k=1 - win(u, .25, .6))
        k = 1 - win(u, .30, .62)
        if k > 0:
            bolt(c, 700, 1300, 470, 1060, 1, t, k, 6)
            bolt(c, 710, 1320, 520, 1180, 2, t, k * .8, 4)
            zap_ring(c, 330, 1010, 240, t, k, 3)
    elif s == "journey":
        if u < .40:
            amazon_back(c, t)
            eel(c, 880, 1340, 420, t, -1, swim=.7)
        else:
            africa_back(c, t)
            catfish(c, 880, 1350, 300, t, -1)
            k = win(u, .62, .7) * (1 - win(u, .86, .98))
            if k > 0:
                bolt(c, 760, 1330, 520, 1120, 4, t, k, 6)
                zap_ring(c, 330, 1010, 230, t, k, 6)
        w = 1 - abs(u - .40) / .04
        if w > 0:   # lia nhanh chuyển địa điểm (vài ngày sau)
            rect(c, 0, 0, W, H, P.IVORY, .85 * w)
    elif s == "tree":
        camp_back(c, t)
        # Nhãn "≥ 6 LẦN" chỉ hiện khi Elio bắt đầu nói cụm hé lộ (reveal_frame đo từ giọng).
        tree_panel(c, t, u, reveal=revealed(b, u, t))
    elif s == "converge":
        camp_back(c, t)
        tree_panel(c, t, u, all_on=True, reveal=False)
        k = win(u, .08, .2)
        for i in (1, 7):   # hai nhánh xa nhau cùng sáng: cá chình điện và cá trê điện
            glow(c, 455 + 35 + i * 48, 500 + 80 + 28 * (i % 3) - 50, 80, P.SPARK, .8 * k)
    elif s in CAMP:
        camp_back(c, t)
        CAMP[s](c, t, u)
    elif s == "dark":
        dark_back(c, t, u)
    elif s == "phone":
        phone_back(c, t, u)
    elif s == "sign":
        sign_back(c, t, u)
    return SHOTS[s]


def scene(c, b, u, t):
    s = b["shot"]
    if s == "sign":
        return 190, GY, 450, (560, 880)
    if s in ("amazon", "journey", "phone"):
        return 300, GY, 470, (820, 1250)
    if s == "dark":
        return 300, GY, 460, (860, 1420)
    if s == "tanks":
        return 250, GY, 450, (720, 900)
    return 235, GY, 440, (720, 820)


def shoes(b, u):
    return None


def cover_background(c, t):
    """Bìa: bờ Amazon, cá chình điện lớn phóng tia sáng, chỗ trống cho mascot bên trái."""
    amazon_back(c, t)
    eel(c, 760, 1330, 520, t, -1, glow_k=.8)
    bolt(c, 560, 1300, 420, 1150, 11, t, .9, 7)
    bolt(c, 600, 1360, 470, 1420, 12, t, .8, 5)
    rect(c, 0, 1570, W, 350, P.SOIL)
