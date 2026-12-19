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
    g = ca.LinearGradient(cx - 170, 0, cx + 170, 0); g.add_color_stop_rgba(0, .4, .95, 1, 0); g.add_color_stop_rgba(.5, .7, 1, 1, .75); g.add_color_stop_rgba(1, .4, .95, 1, 0)
    c.move_to(cx - 90, cy); c.line_to(cx - 260, -10); c.line_to(cx + 260, -10); c.line_to(cx + 90, cy); c.close_path(); c.set_source(g); c.fill()          # cột sáng phụt lên
    g = ca.LinearGradient(cx - 60, 0, cx + 60, 0); g.add_color_stop_rgba(0, .8, 1, 1, 0); g.add_color_stop_rgba(.5, 1, 1, 1, .95); g.add_color_stop_rgba(1, .8, 1, 1, 0)
    c.move_to(cx - 40, cy); c.line_to(cx - 80, -10); c.line_to(cx + 80, -10); c.line_to(cx + 40, cy); c.close_path(); c.set_source(g); c.fill(); glow(c, cx, cy, 260, (.8, 1, 1), .9)
    for j, (al, lw) in enumerate(((.25, 34), (.5, 14), (1, 6))):                                                                               # sóng âm 47 Hz
        c.new_path()
        for x in range(-20, W + 20, 6):
            e = max(0, 1 - ((x - cx) / 900) ** 2) ** 1.5; c.line_to(x, 600 + e * (130 * sin(x * .045) * sin(x * .006 + 1)))
        c.set_source_rgba(1, .8, .2, al); c.set_line_width(lw); c.stroke()
    r = random.Random(8)
    for _ in range(40):                                                                                                                         # bọt nước bắn
        a = -pi / 2 + r.gauss(0, .6); d = 60 + r.random() * 300; x, y = cx + d * cos(a), cy - 10 + d * sin(a) * .8
        oval(c, x, y, 6 + r.random() * 10, 6 + r.random() * 10, (.8, 1, 1), 0)
    fill(c, [(-20, 860), (640, 840), (660, 880), (-20, 900)], rgb("#2A1E1A"), 0)                 # cầu cảng tối
    for x in (80, 260, 440, 600): rect(c, x, 860, 22, 230, "#1E1512", 0)


@insert("thumb_t2")
def thumb_t2(c, t, k, name):
    """Tấm ảnh kỷ niệm cả nhóm: ngón tay Cục Lạ chạm vào góc ảnh, vòng sáng xanh lan ra, nửa nhóm bạn đang bị xóa trắng thành mảnh vụn."""
    g = ca.RadialGradient(1250, 520, 0, 1250, 520, 1300); g.add_color_stop_rgb(0, .12, .22, .38); g.add_color_stop_rgb(1, .02, .03, .07); c.set_source(g); c.paint()
    glow(c, 1250, 560, 820, (.45, .8, 1), .55)
    s_ = .76; ox, oy, rot = 1340, 670, -.07
    c.save(); c.translate(ox, oy); c.rotate(rot); c.scale(s_, s_)
    rect(c, -580, -440, 1160, 780, "#FBF8F0", 0); team_pic(c)
    c.rectangle(40, -400, 500, 660); g2 = ca.LinearGradient(-60, 0, 540, 0); g2.add_color_stop_rgba(0, 1, 1, 1, 0); g2.add_color_stop_rgba(.35, 1, 1, 1, .92); g2.add_color_stop_rgba(1, 1, 1, 1, 1); c.set_source(g2); c.fill()
    c.restore()
    r = random.Random(4)
    for _ in range(140):                                          # mảnh ký ức bong ra bay lên
        x, y = ox + 120 + abs(r.gauss(0, 330)), oy + r.gauss(-60, 260); s2 = 8 + r.random() * 30
        if x > 1940: continue
        c.save(); c.translate(x, y); c.rotate(r.random()); c.rectangle(-s2 / 2, -s2 / 2, s2, s2); c.restore(); c.set_source_rgba(1, 1, 1, .35 + .6 * r.random()); c.fill()
    tx, ty = ox + 420, oy + 330
    for i in range(4):
        c.arc(tx, ty, 70 + i * 85, 0, 2 * pi); c.set_source_rgba(.6, .92, 1, .9 - i * .2); c.set_line_width(16 - i * 3); c.stroke()
    hand(c, [(1960, 1260), (1800, 1080), (tx + 10, ty + 10)], "#F2F2F2", None, .8)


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
