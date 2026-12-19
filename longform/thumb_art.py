"""Tranh nền ảnh bìa Tần Số 47 (mỗi tập một cảnh, chung một hệ: Cục Lạ to bên trái, tiêu điểm phát sáng bên phải, chữ góc phải trên).
Đăng ký như cận cảnh (REG) để thumb.py gọi theo T0X.json: "thumb": {"art": "thumb_t1", ...}."""
import random
from math import cos, pi, sin

import cairocffi as ca

from longform.inserts import GOLD, glow, hand, insert, rect, text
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
    """Biển đêm: vòng sóng âm xanh bùng lên từ đáy nước, nốt nhạc bay lên, tảng đá khắc tên phát sáng dưới mặt nước."""
    g = ca.LinearGradient(0, 0, 0, H); [g.add_color_stop_rgb(a, *rgb(col)) for a, col in ((0, "#050A1C"), (.5, "#0C1E3A"), (.52, "#06263A"), (1, "#020C16"))]; c.set_source(g); c.paint(); stars(c)
    glow(c, 1700, 140, 160, (.85, .9, 1), .5); oval(c, 1700, 140, 46, 46, rgb("#EEF3FF"), 0)
    cx, cy = 1260, 760
    glow(c, cx, cy, 760, (.25, .9, 1), .55)
    for i in range(7):                                              # vòng sóng âm trên mặt nước (phối cảnh dẹt)
        r = 120 + i * 120; c.save(); c.translate(cx, cy); c.scale(1, .32); c.arc(0, 0, r, 0, 2 * pi); c.restore()
        c.set_source_rgba(.55, .97, 1, max(.1, .95 - i * .12)); c.set_line_width(16 - i * 1.6); c.stroke()
    c.save(); c.translate(cx, cy + 40); c.rotate(-.06)                                     # tảng đá khắc tên dưới nước
    fill(c, [(-260, -60), (-150, -120), (170, -110), (270, -40), (230, 70), (-220, 80)], rgb("#16405A"), 0)
    text(c, "CỤC LẠ", 0, -12, 92, "B8FBFF"); c.restore()
    c.set_source_rgba(.02, .2, .3, .38); c.rectangle(0, cy - 30, W, 200); c.fill()
    for j in range(6):
        y = cy - 20 + j * 28; c.new_path(); [c.line_to(x, y + 6 * sin(x * .03 + j)) for x in range(900, 1640, 12)]; c.set_source_rgba(.6, .95, 1, .35); c.set_line_width(4); c.stroke()
    for i, (x, y, s) in enumerate(((980, 560, 1.1), (1240, 520, 1.4), (1520, 590, 1.0), (1700, 470, .9))):
        glow(c, x, y, 90 * s, (.4, .95, 1), .5); oval(c, x, y, 26 * s, 20 * s, (.75, 1, 1), 0); stroke(c, [(x + 24 * s, y), (x + 24 * s, y - 90 * s)], (.75, 1, 1), 9 * s)
        if i % 2: stroke(c, [(x + 24 * s, y - 90 * s), (x + 60 * s, y - 60 * s)], (.75, 1, 1), 9 * s)
    fill(c, [(-20, 860), (640, 840), (660, 880), (-20, 900)], rgb("#2A1E1A"), 0)                 # cầu cảng tối
    for x in (80, 260, 440, 600): rect(c, x, 860, 22, 230, "#1E1512", 0)


@insert("thumb_t2")
def thumb_t2(c, t, k, name):
    """Phòng tối: tay Cục Lạ chạm tờ giấy, vòng sáng xanh bùng ra; tấm ảnh kỷ niệm bay lên và tan thành mảnh trắng."""
    g = ca.RadialGradient(1250, 640, 0, 1250, 640, 1300); g.add_color_stop_rgb(0, .10, .18, .30); g.add_color_stop_rgb(1, .02, .03, .07); c.set_source(g); c.paint()
    fill(c, [(-20, 820), (1940, 780), (1940, 1100), (-20, 1100)], rgb("#2B2019"), 0)
    c.save(); c.translate(1450, 900); c.scale(1, .42); glow(c, 0, 0, 700, (.45, .8, 1), .8)
    for i in range(5):
        c.arc(0, 0, 180 + i * 150, 0, 2 * pi); c.set_source_rgba(.6, .9, 1, .9 - i * .16); c.set_line_width(22 - i * 3); c.stroke()
    c.restore()
    c.save(); c.translate(1450, 900); c.scale(1, .42); fill(c, [(-330, -260), (330, -260), (330, 260), (-330, 260)], rgb("#F4EEDF"), 8); c.restore()
    [stroke(c, [(1210, y), (1690 - (y % 3) * 40, y)], rgb("#8A8173"), 5) for y in (840, 870, 900, 930, 960)]
    hand(c, [(1960, 1240), (1750, 1080), (1500, 920)], "#F2F2F2", None, .9)
    s = .40; c.save(); c.translate(1000, 690); c.rotate(-.16); c.scale(s, s)                    # tấm ảnh kỷ niệm đang trắng dần
    rect(c, -580, -440, 1160, 760, "#FBF8F0", 0); team_pic(c); c.set_source_rgba(1, 1, 1, .55); c.rectangle(-540, -400, 1080, 660); c.fill(); c.restore()
    r = random.Random(4)
    for _ in range(70):                                          # mảnh ký ức bong ra
        x, y = 1000 + r.gauss(0, 320), 690 + r.gauss(0, 170); s_ = 8 + r.random() * 26
        if x < 640: continue
        c.save(); c.translate(x, y); c.rotate(r.random()); c.rectangle(-s_ / 2, -s_ / 2, s_, s_); c.restore(); c.set_source_rgba(1, 1, 1, .4 + .5 * r.random()); c.fill()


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
