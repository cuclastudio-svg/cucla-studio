"""Tranh nền ảnh bìa Tần Số 47 (mỗi tập một cảnh, chung một hệ: Cục Lạ to bên trái, tiêu điểm phát sáng bên phải, chữ góc phải trên).
Đăng ký như cận cảnh (REG) để thumb.py gọi theo T0X.json: "thumb": {"art": "thumb_t1", ...}."""
import random
from math import cos, pi, sin

import cairocffi as ca

from longform.inserts import GOLD, back, glow, hand, insert, rect, text
from longform.inserts_b import INK, team_pic
from longform.inserts_c import DAWN, hull, photo, scene_wedge, sand, sky
from visual_v22.engine import fill, oval, rgb, stroke

W, H = 1920, 1080


def stars(c, n=140, top=560, seed=3):
    r = random.Random(seed)
    for _ in range(n):
        c.arc(r.random() * W, r.random() ** 1.4 * top, .8 + r.random() * 2.2, 0, 2 * pi); c.set_source_rgba(.88, .93, 1, .3 + .6 * r.random()); c.fill()


@insert("thumb_t1")
def thumb_t1(c, t, k, name):
    """Hoàng hôn bến cảng: ngay dưới mặt nước cạnh cầu gỗ, tảng đá khắc rõ chữ CỤC LẠ, khoanh vàng; vài vòng sóng nhỏ."""
    g = ca.LinearGradient(0, 0, 0, 560); [g.add_color_stop_rgb(a, *rgb(col)) for a, col in ((0, "#4C5A8C"), (.65, "#D89A82"), (1, "#F2C9A0"))]; c.set_source(g); c.paint()
    glow(c, 1000, 560, 650, (1, .78, .45), .6); oval(c, 1000, 560, 100, 100, rgb("#FFE2A8"), 0)                         # mặt trời lặn
    g = ca.LinearGradient(0, 560, 0, H); g.add_color_stop_rgb(0, *rgb("#5FA2AE")); g.add_color_stop_rgb(1, *rgb("#21566A")); c.set_source(g); c.rectangle(0, 560, W, 540); c.fill()
    for i in range(14):                                                                                                     # vệt nắng trên mặt nước
        y = 580 + i * 26; w = 200 - i * 9; c.set_source_rgba(1, .86, .6, .7 - i * .045); c.rectangle(1000 - w / 2 + 14 * sin(i * 1.7), y, w, 7); c.fill()
    stroke(c, [(-20, 560), (1940, 560)], INK, 6)
    [stroke(c, [(x, y), (x + 110, y + 4)], rgb("#8FC3CC"), 5) for x, y in ((120, 600), (520, 640), (1500, 610), (1750, 690), (300, 980), (1650, 1000))]
    fill(c, [(1300, 560), (1360, 520), (1480, 510), (1560, 525), (1620, 560)], rgb("#6B6470"), 5)                       # đảo + hải đăng xa
    rect(c, 1452, 430, 26, 90, "#F0EADF", 5); rect(c, 1448, 418, 34, 16, "#C9553C", 4); glow(c, 1465, 420, 70, (1, .9, .6), .7)
    cx, cy = 830, 790
    for i in range(4):
        c.save(); c.translate(cx, cy); c.scale(1, .3); c.arc(0, 0, 330 + i * 110, 0, 2 * pi); c.restore(); c.set_source_rgba(.85, .97, 1, .5 - i * .1); c.set_line_width(7); c.stroke()
    c.save(); c.translate(cx, cy); c.rotate(-.04); c.scale(.78, .78)
    fill(c, [(-330, -90), (-210, -150), (220, -140), (340, -60), (300, 90), (-290, 100)], rgb("#5E7A86"), 9)
    text(c, "CỤC LẠ", 0, -18, 120, "1E3640"); c.restore()
    c.set_source_rgba(.25, .55, .65, .35); c.rectangle(0, cy - 130, W, 240); c.fill()
    for j in range(4):
        y = cy - 95 + j * 55; c.new_path(); [c.line_to(x, y + 7 * sin(x * .025 + j)) for x in range(560, 1100, 12)]; c.set_source_rgba(.85, .97, 1, .45); c.set_line_width(5); c.stroke()
    c.arc(cx, cy - 10, 290, 0, 2 * pi); c.set_source_rgb(*GOLD); c.set_line_width(14); c.stroke()
    fill(c, [(1100, 700), (1940, 640), (1940, 760), (1100, 790)], rgb("#7A4A2C"), 9)                               # cầu gỗ bên phải
    [rect(c, x, 760 - (x - 1100) * .07, 26, 340, "#5A3820", 6) for x in (1180, 1420, 1660, 1880)]


@insert("thumb_t2")
def thumb_t2(c, t, k, name):
    """Phòng đèn: hai tấm ảnh cùng một khung, tấm trái đủ cả nhóm, tấm phải trắng trơn chỉ còn nét viền; mũi tên vàng nối hai tấm."""
    back(c, "#3F4F6E", "#2A3550")                                                                                           # tường gỗ xanh đêm, đèn vàng rọi
    for x in range(-40, 1960, 150): fill(c, [(x, -20), (x + 150, -20), (x + 150, 900), (x, 900)], rgb("#43557A" if (x // 150) % 2 else "#3C4D70"), 5)
    glow(c, 1500, 700, 760, (1, .66, .3), .32)
    fill(c, [(-20, 880), (1940, 860), (1940, 1100), (-20, 1100)], rgb("#8A5A34"), 9); [stroke(c, [(-20, y), (1940, y - 14)], rgb("#6E4626"), 5) for y in (950, 1020)]
    glow(c, 1360, 900, 700, (1, .75, .4), .35)
    def pic(x, y, rot, blank):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(.44, .44); rect(c, -580, -440, 1160, 780, "#FBF8F0", 10); team_pic(c)
        if blank:
            c.rectangle(-540, -400, 1080, 660); c.set_source_rgba(1, 1, 1, .93); c.fill()
            for px in (-400, -190, 30, 245, 420): c.arc(px, 120, 60, 0, 2 * pi); c.set_source_rgba(.6, .6, .6, .6); c.set_line_width(6); c.set_dash([18, 14]); c.stroke(); c.set_dash([])
        c.restore()
    pic(1090, 720, -.06, False); pic(1640, 735, .05, True)
    stroke(c, [(1330, 640), (1365, 610), (1400, 640)], GOLD, 16); fill(c, [(1420, 668), (1370, 628), (1428, 615)], GOLD, 0)
    text(c, "HÔM QUA", 1090, 975, 50, "FBF3E0"); text(c, "HÔM NAY", 1640, 985, 50, "FBF3E0")


@insert("thumb_t3")
def thumb_t3(c, t, k, name):
    """Bình minh: con thuyền cắm mũi đá có miếng vá tròn; phía trước, tấm ảnh cũ 30 năm có đúng miếng vá đó; hai vòng vàng nối nhau."""
    c.save(); c.translate(600, 230); c.scale(.78, .78); sky(c, DAWN, 330); sand(c, 640); scene_wedge(c); c.restore()
    g_ = ca.LinearGradient(0, 0, 0, 420); g_.add_color_stop_rgb(0, *rgb('#3C4A78')); g_.add_color_stop_rgb(1, *rgb('#C9937F')); c.set_source(g_); c.rectangle(0, 0, W, 232); c.fill()
    c.set_source_rgba(.04, .05, .10, .2); c.paint(); glow(c, 1500, 820, 360, (1, .8, .3), .5)
    px, py = 600 + 1150 * .78, 230 + 755 * .78                                            # miếng vá trên thuyền thật (sau khi thu nhỏ)
    c.arc(px, py, 64, 0, 2 * pi); c.set_source_rgb(*GOLD); c.set_line_width(13); c.stroke()
    def old():
        c.save(); c.translate(-960, -620); sky(c, (( 0, "#C9B79A"), (1, "#E8D9BE")), 380); sand(c, 520); hull(c, 980, 760, .8, -.08, False); c.restore()
        c.set_source_rgba(.55, .38, .18, .32); c.paint()
    photo(c, 900, 800, .7, -.13, old)
    c.save(); c.translate(900, 800); c.rotate(-.13); c.scale(.7, .7); text(c, "1996", 230, 270, 70, "5A4632", "inter"); c.restore()
    th = -.13; x0, y0 = 135 * cos(th) + 55 * sin(th), 135 * sin(th) - 55 * cos(th); qx, qy = 900 + .7 * x0, 800 + .7 * y0 + 55
    c.arc(qx, qy, 52, 0, 2 * pi); c.set_source_rgb(*GOLD); c.set_line_width(12); c.stroke()
    for i in range(7):
        u0, u1 = i / 7, (i + .55) / 7; stroke(c, [(qx + (px - qx) * u0, qy + (py - qy) * u0), (qx + (px - qx) * u1, qy + (py - qy) * u1)], GOLD, 10)


@insert("thumb_t4")
def thumb_t4(c, t, k, name):
    """Bàn gỗ trong trạm, nắng chiều: bàn tay Cục Lạ đặt trên bàn đang mờ dần, nhìn xuyên thấy vân gỗ; máy đo bên cạnh dừng ở 47 Hz."""
    from longform.inserts_d import screen
    g = ca.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *rgb("#FFD54A")); g.add_color_stop_rgb(1, *rgb("#F2A92E")); c.set_source(g); c.paint()          # tông vàng
    for x in range(-40, 1960, 150): fill(c, [(x, -20), (x + 150, -20), (x + 150, 620), (x, 620)], rgb("#FFCF3F" if (x // 150) % 2 else "#F7C232"), 5)
    glow(c, 800, 400, 760, (1, 1, .85), .55)
    fill(c, [(-20, 600), (1940, 580), (1940, 1100), (-20, 1100)], rgb("#B7782E"), 9); [stroke(c, [(-20, y), (1940, y - 14)], rgb("#8E5A22"), 5) for y in (680, 780, 880, 980)]
    c.save(); c.translate(780, 150); c.scale(.36, .36); screen(c); c.restore()
    from longform.inserts import big
    big(c, "47 Hz", 780 + .36 * 1240, 150 + .36 * 230, 40, "FFC400", 1)
    im = ca.ImageSurface(ca.FORMAT_ARGB32, W, H); g2 = ca.Context(im); g2.set_line_cap(1); g2.set_line_join(1)
    hand(g2, [(1300, 1400), (1050, 1050), (820, 790)], "#F2F2F2", None, 2.4)
    mk = ca.LinearGradient(1250, 1300, 820, 790); mk.add_color_stop_rgba(0, 0, 0, 0, 1); mk.add_color_stop_rgba(.72, 0, 0, 0, 1); mk.add_color_stop_rgba(.95, 0, 0, 0, .15)
    c.set_source_surface(im, 0, 0); c.mask(mk)
    r = random.Random(6)
    for _ in range(22):
        x, y = 800 + r.gauss(0, 110), 700 + r.gauss(0, 90); s = 4 + r.random() * 7; oval(c, x, y, s, s, (1, 1, 1), 0)
    c.arc(830, 790, 230, 0, 2 * pi); c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(11); c.stroke()
