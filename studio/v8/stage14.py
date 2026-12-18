"""Interactive sets and action-driven shot grammar. Text stays in screen space."""

import ink, kit25
import geo38
import importlib
import road35

from math import sin, cos, tau, pi, exp
from ink import *
import light16, motion16
import episode33, morning34
import cinema24, lens28, visual30
import story19, weather19
import world20, action22
import sets14, presence15, avatar, wordmark, bakery14, astronomy14 as astro


def arrow(c, x, y, x2, col):
    if abs(x2 - x) < 20:
        return
    h = 1 if x2 > x else -1
    for color, width in [(N, 24), (col, 12)]:
        line(c, [(x, y), (x2, y)], color, width)
        line(c, [(x2 - 28 * h, y - 23), (x2, y), (x2 - 28 * h, y + 23)], color, width)


def oval(c, x, y, w, h, col, a):
    c.save()
    c.translate(x, y)
    c.scale(w, h)
    dot(c, 0, 0, 1, col, a)
    c.restore()


ASTRO = {"size", "distance", "apparent", "crescent", "cover", "corona", "filter"}


def act(c, b, t, u, x, y, h, lean=0, look=1, target=None, locked=False):
    if target is None and b["place"] == "market":
        ty = {
            "wallet": 788,
            "price": 750,
            "newprice": 750,
            "change": 1019,
            "value": 756,
            "hunger": 1025,
        }.get(b["action"], 965)
        if b["action"] == "four":
            ty = 1100 - 390 * smooth(u / 0.68)
        if b["action"] == "three":
            ty = 716 + 184 * smooth((u - b["hit"]) / 0.23)
        if b["action"] in (
            "wallet",
            "price",
            "newprice",
            "change",
            "value",
            "hunger",
            "three",
            "four",
        ):
            target = (684, ty)
    return presence15.direct_actor(c, b, t, u, x, y, h, lean, look, target, locked)


def detail(c, b, t, u):
    # Optical insert follows the point of contact. The lead remains whole.
    k = punch((u - b["hit"] + 0.19) / 0.24)
    x, y = 731, 887
    # Connect the inset to the toe after final framing, even on wide shots.
    actor = act(c, b, t, u, 280, 1272, 490, 3.4, target=(x, y))
    anchor = c.device_to_user(*actor.soles[1])
    line(c, [anchor, (514, 1210), (658, 1019)], N, 11)
    line(c, [anchor, (514, 1210), (658, 1019)], C, 5)
    dot(c, *anchor, 14, Y)
    c.save()
    c.translate(x, y)
    c.scale(0.38 + 0.62 * k, 0.38 + 0.62 * k)
    glow(c, 0, 0, 254, C, 0.43)
    for r, col in [(188, N), (179, C), (171, N), (163, "163859")]:
        dot(c, 0, 0, r, col)
    c.arc(0, 0, 162, 0, tau)
    c.clip()
    for j in range(8):
        line(c, [(-170, -154 + j * 35), (173, -154 + j * 35)], "5D91B1", 1, 0.4)
    rect(c, -180, 9, 360, 160, "12314C")
    line(c, [(-170, 10), (170, 10)], Y, 9)
    for j in range(-7, 8):
        xx = j * 29 + 24 * smooth(u / 0.33)
        line(c, [(xx, 20), (xx - 11, 32)], W, 4, 0.63)
    c.save()
    c.translate(-31 + 28 * smooth(u / 0.33), -48)
    c.scale(3.68, 3.68)
    avatar.foot(c, 0, 0, 0)
    c.restore()
    arrow(c, 88, 81, -28 - 69 * smooth(u / 0.42), Y)
    c.restore()
    return actor


def transport(c, b, t, u):
    a = b["action"]
    v = max(0, u - b["performance"]["hit"])
    if a == "shoe":
        return detail(c, b, t, u)
    x = 458
    lean = 0
    h = 585
    if a == "ride":
        lean = 13 * sin(pi * smooth(u / 0.8))
        for j in range(4):
            xx = 850 - (t * 950 + 231 * j) % 920
            line(c, [(xx, 752 + j * 72), (xx + 138, 752 + j * 72)], W, 4, 0.43)
    elif a == "cruise":
        x = 413
        h = 537
        arrow(c, 682, 906, 830 + 44 * sin(u * pi), Y)
        lean = sin(t * 3.3) * 1.8
    elif a in ["brake", "drift"]:
        x = 371
        h = 535
        dt = v * b["performance"]["duration"]
        k = smooth(dt / 0.33) if a == "brake" else smooth(u / 0.52)
        lean = (23 + 5 * sin(12 * dt) * exp(-dt * 2.6)) * k
        if a == "brake":
            for j in range(5):
                xx = 66 + j * 13
                yy = 779 + 86 * j
                line(c, [(xx, yy), (xx + 160 * k, yy - 23)], Y, 6, 0.65 * k)
        else:
            arrow(c, 607, 698, 612 + 243 * smooth(u / 0.48), Y)
            line(c, [(370, 719), (370, 1227)], W, 3, 0.47)
            for j in range(8):
                dot(c, 370, 728 + j * 71, 6, C, 0.76)
    elif a == "recover":
        lean = 15 * (1 - smooth(u / 0.33))
        h = 571
    elif a == "tug":
        h = 563
        lean = 4 * sin(15 * v) * exp(-v * 5)
    return act(
        c,
        b,
        t,
        u,
        x,
        1272,
        h,
        lean,
        target=(768, 775) if a in ("brake", "drift") else None,
    )


def bakery(c, b, t, u):
    a = b["action"]
    v = u - b["performance"]["hit"]

    def loaf(x, y, w, theta, k=1):
        if k < 0.03:
            return
        oval(c, x, 1175, w * 0.44 * k, 15, N, 0.42 * k)
        bakery14.bread(
            c,
            x,
            y + 3 * sin(5 * t + x) + 67 * (1 - k),
            w * k,
            theta + 0.035 * sin(t * 4 + y),
            t,
        )

    if a in ["four", "three", "value"]:
        n = 4 if a == "four" else 3
        x = 261
        for j in range(n):
            k = punch((u - j * 0.19) / 0.17) if n == 4 else 1
            loaf(681, 1109 - j * 131, 329, (-1) ** j * 0.083, k)
        if a == "three":
            k = 1 - smooth(v / 0.18)
            loaf(
                685 + 365 * (1 - k),
                716 - 100 * (1 - k),
                337,
                -0.07 + (0.86 * (1 - k)),
                k,
            )
        if a == "value":
            bakery14.cash(c, 685, 700, 301, 0.053 * sin(4 * t), t)
        return act(c, b, t, u, x, 1182, 421, 2 * sin(t * 3))
    if a == "wallet":
        bakery14.cash(
            c, 700, 882 - 116 * punch(u / 0.35), 343, -0.12 + 0.054 * sin(t * 5), t
        )
        loaf(744, 1078, 374, -0.09)
        return act(c, b, t, u, 284, 1186, 480, -3)
    if a in ["price", "newprice"]:
        k = smooth((v + 0.09) / 0.18) if a == "newprice" else 0
        cx = 702
        cy = 751 + 55 * sin(k * pi)
        line(
            c,
            [(cx - 109, 464), (cx - 109, cy), (cx + 109, cy), (cx + 109, 464)],
            "513439",
            6,
        )
        c.save()
        c.translate(cx, cy)
        c.scale(1, max(0.04, abs(cos(k * pi))))
        rect(c, -195, -77, 390, 154, N)
        rect(c, -187, -69, 374, 138, Y if k < 0.5 else "FF6954")
        for xx in [-166, 166]:
            dot(c, xx, -48, 7, N)
        label(c, "10.000đ" if k < 0.5 else "12.000đ", 0, 3, 69, N, "black", 321, "m")
        c.restore()
        loaf(703, 1058, 423, -0.13)
        return act(
            c,
            b,
            t,
            u,
            266 + 54 * (1 if a == "newprice" else 0),
            1180,
            431,
            -3 * sin(pi * k),
        )
    if a == "change":
        for j in range(4):
            p = punch((u - j * 0.084) / 0.22)
            x = 642 + 68 * (j % 2)
            y = 1112 - 38 * j - 55 * sin(pi * min(1, p)) - (1 - p) * 134
            oval(c, x, y, 95, 40, "B6690D", 1)
            oval(c, x, y - 14, 95, 40, Y, 1)
            oval(c, x, y - 14, 76, 30, "E8920E", 1)
            label(c, "1K", x, y - 12, 36, W, "black", 102, "m")
        label(c, "4.000đ", 689, 734, 66, Y, "black", 387, "m", 5)
        return act(c, b, t, u, 282, 1180, 492)
    if a == "hunger":
        for j in range(3):
            k = punch((u - 0.04 * j) / 0.2)
            loaf(638 + 32 * j, 1090 - 104 * j, 298, -0.13 + j * 0.16, k)
        return act(c, b, t, u, 303, 1183, 498, 5 + 3 * sin(6 * t))
    return act(c, b, t, u, 440, 1183, 508)


def camera(b, u):
    if b.get("set") and b.get("camera_intent"):
        return cinema24.set_lens(b,u)
    if b.get("geo38") or b.get("set"): return 1,0,0,0
    if b.get("road35"):
        return 1, 0, 0, 0
    if b.get("commute33"):
        return episode33.camera(b, u)
    if b["performance"].get("acting29"):
        return lens28.camera(b, u)
    if b.get("pendulum25"):
        return 1, 0, 0, 0
    d = u - b["performance"]["hit"]
    k = smooth(u)
    p = 1 - (1 - u) ** 3
    motion = b["motion"]
    z = {
        "push": 1 + 0.21 * p,
        "pull": 1 + 0.24 * (1 - p),
        "hold": 1 + 0.022 * k,
        "snap": 1
        + 0.155 * punch((d + 0.05) / 0.155)
        - 0.07 * smooth((d - 0.19) / 0.42),
        "macro": 1 + 0.14 * k,
        "track": 1 + 0.17 * k,
        "drift_left": 1 + 0.11 * p,
    }[motion]
    dx = (0.5 - k) * 64 if motion in ("drift_left", "track") else 0
    dy = 0
    if b["transition"] == "settle":
        z += 0.12 * (1 - smooth(u / 0.25))
    if b["transition"] == "dive":
        z += 0.20 * (1 - smooth(u / 0.22))
    if b["exit"] == "dive":
        z += 0.29 * smooth((u - 0.82) / 0.18)
    if b["transition"] == "whip":
        dx += 200 * (1 - smooth(u / 0.10))
    if b["exit"] == "whip":
        dx -= 200 * smooth((u - 0.91) / 0.09)
    if b["action"] == "brake":
        dy -= 38 + 67 * smooth((u - 0.77) / 0.23)
        dx -= 62 * smooth((u - 0.77) / 0.23)
    if b["action"] == "shoe":
        z = 1 + 0.057 * p
        dy = -17 * p
        dx = -8 * p
    if b["action"] == "drift":
        dx += 70 - 142 * k
    if b["place"] in ("market", "orbit"):
        z = 1 + (z - 1) * 0.54
    if b["place"] == "ridge" or b["place"] in world20.SETS:
        dy = 82
    if b["action"] == "four":
        z = 1.39 - 0.39 * smooth(u / 0.64)
        dx = -54 * (1 - smooth(u / 0.64))
        dy = 28
    if b["action"] == "newprice":
        q = smooth(u / 0.27) - smooth((u - 0.52) / 0.32)
        z += 0.18 * q
        dx -= 21 * q
        dy += 72 * q
    if b["action"] == "hunger":
        q = smooth((u - 0.46) / 0.38)
        z += 0.17 * q
        dx += 46 * q
        dy -= 38 * q
    if b["action"] in ASTRO:
        start, end = {
            "crescent": (1, 1.075),
            "size": (1.075, 1.018),
            "distance": (1.018, 1.056),
            "apparent": (1.056, 1.035),
            "cover": (1.035, 1.096),
            "corona": (1.096, 1.024),
            "filter": (1.024, 1),
        }[b["action"]]
        z = start + (end - start) * k
        return z, (513 - 650) * (z - 1), (930 - 850) * (z - 1), 0
    if b["action"] == "tug":
        q = smooth((u - 0.18) / 0.19) - smooth((u - 0.53) / 0.28)
        z += 0.068 * q
        dy += 14 * q
        dx += 18 * q
    if b["action"] == "recover":
        dy = -31
    if b["action"] == "drift":
        dy = -28
    if b["action"] == "ride":
        dy = -16
    # A whip carries the scenery past a readable subject. Keep the feet
    # on the ground during a turn and ease the lens back before recentering.
    if b["place"] == "market" and b["action"] in (
        "four",
        "three",
        "price",
        "newprice",
        "wallet",
        "value",
        "hunger",
        "change",
    ):
        z = min(1.16, z)
        dx = max(8 + (z - 1) * 260, dx)
        if b["action"] in ("price", "newprice"):
            dx = 16 + (z - 1) * 70
    if b["place"] == "tram":
        z = min(1.17, z)
        dy = min(dy, 40 - (z - 1) * 342)
    if b["place"] == "ridge" or b["place"] in world20.SETS:
        dy = min(dy, 38 - (z - 1) * 340)
    if b["performance"]["fmt"] == "long":
        z, dx, dy = 1 + (z - 1) * 0.77, dx * 0.82, dy * 0.84
    ox, oy, angle = motion16.impulse(b, u)
    return cinema24.lens(b, u, z, dx + ox, dy + oy, angle)


def landscape(c, b, index, n, u):
    # Full native vector set on the right. Keep typography on its own plane.
    shade = ca.LinearGradient(0, 0, 1920, 0)
    for x, a in [
        (0, 1),
        (620, 1),
        (813, 0.99),
        (910, 0.39),
        (980, 0.03),
        (1530, 0),
        (1920, 0.18),
    ]:
        shade.add_color_stop_rgba(x / 1920, *rgb(N), a)
    c.set_source(shade)
    c.paint()
    g = ca.LinearGradient(0, 0, 0, 1080)
    for y, a in [(0, 0.56), (128, 0.19), (231, 0), (842, 0), (1080, 0.49)]:
        g.add_color_stop_rgba(y / 1080, *rgb(N), a)
    c.set_source(g)
    c.paint()
    rect(c, 104, 109, 76, 56, Y)
    boxes = [label(c, f"{index+1:02}", 142, 137, 35, N, "black", 64, "m")]
    spacing = min(39, 500 / n)
    for j in range(n):
        rect(
            c, 208 + j * spacing, 131, spacing * 0.75, 12, Y if j <= index else "536481"
        )
    wordmark.draw(c, 104, 853, 364)
    first, second = b["copy"]
    dx = round(29 * (1 - punch(u / 0.2)))
    boxes.append(label(c, first, 108 + dx, 348, 93, W, "black", 734, "l", 3))
    _, w, h, _ = mask(second, 99, "black", 710)
    rect(c, 100, 502 - h / 2 - 21, w + 46, h + 42, Y)
    boxes.append(label(c, second, 123, 502, 99, N, "black", 710))
    words = b["caption"].split()
    lines = [b["caption"]]
    if mask(b["caption"], 53, "inter", 730)[3] < 45 and len(words) > 1:
        split = min(
            range(1, len(words)),
            key=lambda j: abs(len(" ".join(words[:j])) - len(" ".join(words[j:]))),
        )
        lines = [" ".join(words[:split]), " ".join(words[split:])]
    for j, line in enumerate(lines):
        boxes.append(label(c, line, 108, 660 + 72 * j, 53, W, "inter", 730))
    if not all(
        84 <= x < right <= 888 and 76 <= y < bottom <= 958
        for x, y, right, bottom in boxes
    ):
        raise ValueError("Landscape text outside stage")
    return boxes


def ui(c, b, index, n, u):
    if b.get("geo38") or b.get("set"):return road35.ui(c,b,index,n,u)
    if b.get("road35"):
        return road35.ui(c, b, index, n, u)
    if b.get("wide34"):
        return morning34.titles(c, b, index, n, u)
    # Fixed contrast across bright clouds and the night market.
    g = ca.LinearGradient(0, 0, 0, 1920)
    for y, a in [
        (0, 0.49),
        (185, 0.83),
        (330, 0.84),
        (466, 0.71),
        (606, 0.03),
        (1020, 0),
        (1272, 0.12),
        (1367, 0.79),
        (1478, 0.95),
        (1920, 0.47),
    ]:
        g.add_color_stop_rgba(y / 1920, *rgb(N), a)
    c.set_source(g)
    c.paint()
    boxes = []
    wordmark.draw(c, 594, 133, 335)
    rect(c, 89, 145, 72, 54, Y)
    boxes.append(label(c, f"{index+1:02}", 125, 172, 32, N, "black", 62, "m"))
    spacing = min(35, 370 / n)
    for i in range(n):
        rect(
            c, 184 + i * spacing, 165, spacing * 0.77, 12, Y if i <= index else "536481"
        )
    x = 512
    first, second = b["copy"]
    enter = round(23 * (1 - punch(u / 0.15)))
    boxes.append(label(c, first, x + enter, 316, 91, W, "black", 815, "m", 5))
    _, w, h, _ = mask(second, 98, "black", 784)
    rect(c, x - w / 2 - 24 + 7 - enter, 465 - h / 2 - 12, w + 48, h + 39, N, 0.93)
    rect(c, x - w / 2 - 24 - enter, 465 - h / 2 - 19, w + 48, h + 39, Y)
    boxes.append(label(c, second, x - enter, 465, 98, N, "black", 784, "m"))
    boxes.append(label(c, b["caption"], x, 1418, 58, W, "inter", 824, "m", 4))
    for x1, y1, x2, y2 in boxes:
        if x1 < 65 or y1 < 125 or x2 > 954 or y2 > 1525:
            raise ValueError(("safe area", b["beat_id"], boxes))
    return boxes


def _transition_weight(plan,j,f):
    """Short world-only blend; no prior mascot, captions, or headline."""
    if j<=0 or plan["fmt"]!="short":
        return 0.
    b,prev=plan["beats"][j],plan["beats"][j-1]
    if b.get("editing_standard")!="smooth_v2" or not b.get("set") or b.get("set")!=prev.get("set"):
        return 0.
    if not (b.get("wide34") and prev.get("wide34")) or any(x.get("protected_reveal") or x.get("reveal_phrase") or x.get("experience") or x.get("still24") for x in (b,prev)):
        return 0.
    if b.get("bank_background")==prev.get("bank_background") and b.get("shot")==prev.get("shot"):
        return 0.  # match framing for same set, no unnecessary dissolve/flicker
    n=min(6,max(1,(b["end_exclusive"]-b["start_frame"])//5))
    q=(f-b["start_frame"])/n
    return .82*(1-smooth(q)) if 0<=q<1 else 0.


def _blend_world(c,plan,j,f):
    alpha=_transition_weight(plan,j,f)
    if not alpha:
        return
    p=plan["beats"][j-1]
    pf=p["end_exclusive"]-1
    pu=(pf-p["start_frame"])/(p["end_exclusive"]-p["start_frame"])
    z,dx,dy,angle=camera(p,pu)
    old=ca.ImageSurface(ca.FORMAT_RGB24,plan["width"],plan["height"])
    oc=ca.Context(old);oc.set_line_cap(1);oc.set_line_join(1)
    oc.translate(513+dx,930+dy);oc.rotate(angle);oc.scale(z,z);oc.translate(-513,-930)
    import palette
    ink.grading(p["set"] not in palette.ADOPTED)
    try:
        importlib.import_module(p["set"]).back(oc,p,pu,pf/30)
        kit25.depth_grade(oc,False)
    finally:
        ink.grading(False)
    c.save();c.identity_matrix();c.set_source_surface(old,0,0);c.paint_with_alpha(alpha);c.restore()


def frame(plan, j, f):
    if plan.get("visual_setup") == "cucla_v22":
        from v22_sets import engine
        return engine.frame(plan, j, f)
    beats = plan["beats"]
    b = beats[j]
    a = b["action"]
    place = b["place"]
    if not b["start_frame"] <= f < b["end_exclusive"]:
        raise ValueError("Frame outside beat")
    # Keep subtitles on the original audio clock, including animated holds.
    if b.get("geo38") or (b.get("set") and "subtitles" in b):
        from subtitles40 import at
        b = dict(b, caption=at(b, f))
    # All text reveals follow the original audio clock, never the animation clock.
    if b.get('reveal_phrase'):
        if b.get('reveal_frame') is not None and f>=b['reveal_frame']:
            b=dict(b,copy=b['reveal_copy'])
        elif 'subtitles' not in b:
            b=dict(b,caption='')
    f, still = cinema24.clock(b, f)
    t = f / 30
    if not b.get("pose") or not plan.get("lead_required"):
        raise ValueError("Missing lead")
    u = (f - b["start_frame"]) / (b["end_exclusive"] - b["start_frame"])
    wide = plan["fmt"] == "long"
    size = plan["width"], plan["height"]
    if size != presence15.CANVAS[plan["fmt"]] or b["performance"]["fmt"] != plan["fmt"]:
        raise ValueError("Camera format mismatch")
    surface = ca.ImageSurface(ca.FORMAT_RGB24, *size)
    c = ca.Context(surface)
    c.set_line_cap(1)
    c.set_line_join(1)
    z, dx, dy, angle = camera(b, u)
    c.save()
    if wide:
        src(c, N)
        c.paint()
        c.translate(*presence15.OFFSET)
    c.translate(513 + dx, 930 + dy)
    c.rotate(angle)
    c.scale(z, z)
    c.translate(-513, -930)
    far_x, far_y, near_x, near_y = motion16.parallax(b, u, z, dx, dy)
    shift = 0.0
    light = light16.daylight(a, u)
    if "experience" in b:
        b = story19.sample(b, u)
        e = b["experience"]
        if e["weather"] == "rain" and not b.get("personal_cloud"):
            light = 1 - 0.82 * e["intensity"]
    brake_at = b["performance"].get("brake_at", 1e6)
    solar = None
    rendered_background = None
    import palette
    legacy = b.get("set") not in palette.ADOPTED
    ink.grading(legacy)   # chỉ chuẩn hóa màu cảnh cũ về palette.py; set đã dùng palette giữ nguyên; tắt trước nhân vật
    if place in world20.SETS:
        level = world20.sample(b, u)
        if b.get("set"):
            result = importlib.import_module(b["set"]).back(c, b, u, t)
            if b.get("bank_background"):
                if result != b["bank_background"]:
                    raise ValueError("HOLD: bank background was not drawn")
                rendered_background = result
        elif b.get("geo38"):
            geo38.back(c,b,u,t)
        elif b.get("road35"):
            road35.back(c, b, t, u)
        elif b.get("wide34"):
            morning34.back(c, t, place == "jungle", far_x)
        else:
            world20.SETS[place].back(c, t, level, (far_x, far_y))
    elif place == "orbit":
        solar = astro.orbit(c, a, t, u, shift)
    else:
        sets14.back(c, place, t, shift, light, brake_at, (far_x, far_y))
        if "experience" in b and not b.get("personal_cloud"):
            weather19.back(c, b, t, u)
    if place == "ridge" and a in ASTRO:
        solar = astro.eclipse(c, a, t, u)
    key = (
        light16.Key(c.user_to_device(884, 478), rgb("FFF2C1"), 0.88, 0.12)
        if b.get("wide34")
        else (
            (
                world20.color21.grade(c, b, u, level)
                if place in world20.color21.SETS
                else world20.key(c, place, level)
            )
            if place in world20.SETS
            else light16.resolve(c, b, t, u, shift, brake_at, solar)
        )
    )
    kit25.depth_grade(c, wide)
    ink.grading(False)
    _blend_world(c,plan,j,f)
    if b["performance"].get("acting29"):
        visual30.draw(c, b, u)
    if b.get("geo38") or b.get("set"):
        mod = importlib.import_module(b["set"]) if b.get("set") else geo38
        x,y,h,target=mod.scene(c,b,u,t)
        walk = mod.shoes(b,u)
        if walk:
            b = dict(b, performance=dict(b["performance"], kinematics=walk))
        pose_u=u
        if b.get('reveal_phrase') and b.get('reveal_frame') is not None:
            cut=b['reveal_frame'];pose_u=0 if f<cut else min(1,(f-cut)/max(1,b['end_exclusive']-cut))
        actor=act(c,b,t,pose_u,x,y,h,target=target)
        if walk:
            actor.motion = walk
    elif b.get("commute33"):
        x, y, h, target = (road35.scene if b.get("road35") else episode33.scene)(
            c, b, u, t
        )
        walk = road35.shoes(u) if b.get("road35") and j == 5 else None
        if walk:
            b = dict(b, performance=dict(b["performance"], kinematics=walk))
        lean = 0 if b.get("road35") else world20.stance(place, level, t)[1]
        actor = act(c, b, t, u, x, y, h, lean, target=target)
        if walk:
            actor.motion = walk
    elif a in ASTRO:
        # The presenter is in front of the illustration, facing the viewer.
        # Focus on the diagram. No direct sun-watching gesture.
        focus = astro.target(a, u) if place == "orbit" or a == "filter" else None
        actor = act(c, b, t, u, 246, 1290, 421, look=0.22, target=focus, locked=True)
    elif b.get("move") in action22.MOVES:
        state = action22.sample(b, u)
        if b["move"] == "climb":
            action22.ledge(c)
        b = dict(b, performance=dict(b["performance"], kinematics=state))
        actor = act(
            c,
            b,
            t,
            u,
            state["x"],
            state["y"],
            state["h"],
            state["lean"],
            target=(695, 1135),
        )
        actor.motion = state
    elif place in world20.SETS:
        x, lean, target = world20.stance(place, level, t)
        actor = act(c, b, t, u, x, 1268, 498, lean, target=target)
    elif place == "tram":
        actor = transport(c, b, t, u)
    elif place == "market":
        actor = bakery(c, b, t, u)
    else:
        lean = 0
        if "experience" in b:
            e = b["experience"]
            lean = (
                4 * e["wetness"] * sin(32 * t)
                if e["weather"] == "rain"
                else 8 * e["intensity"]
            )
        x = b.get("previous_x", 445)
        travel = b.get("position", 445) - x
        k = smooth(u / 0.63)
        x += travel * k
        lean += 12 * sin(k * pi) * max(-1, min(1, travel / 120))
        actor = act(c, b, t, u, x, 1268, 435 if b.get("personal_cloud") else 522, lean)
        if b.get("personal_cloud"):
            weather19.personal(c, actor, b, t)
    optics = light16.apply(c, actor, b, key, shift)
    if place in world20.SETS and not b.get("wide34"):
        world20.contact(actor, b, t, u, level)
    if "experience" in b:
        weather19.touch(actor, b, t, u)
    camera_matrix = c.get_matrix()
    c.restore()
    # The actual actor is isolated from props and branding. Everything
    # composited above it is measured, including any future overlays.
    top = ca.ImageSurface(ca.FORMAT_ARGB32, *size)
    front = ca.Context(top)
    front.save()
    front.set_matrix(camera_matrix)
    if place != "orbit" and not b.get("wide34"):
        front.translate(near_x, near_y)
        ink.grading(b.get("set") not in __import__("palette").ADOPTED)
        sets14.front(front, place, t, shift, light)
        ink.grading(False)
    front.restore()
    if still:
        cinema24.grey(surface)
        cinema24.grey(top)
    if b.get("commute33") and not b.get("road35"):
        b = episode33.dialogue(b, u)
    if b.get("set") and not wide:
        # Khu tiêu đề không có dải nền cố định: đo độ sáng nền thật phía sau chữ.
        import numpy as _np

        surface.flush()
        px = _np.ndarray((1920, 1080, 4), _np.uint8, buffer=surface.get_data())[120:330, 80:960, :3]
        lum = float((0.0722 * px[..., 0] + 0.7152 * px[..., 1] + 0.2126 * px[..., 2]).mean()) / 255
        b = dict(b, title_on_dark=lum < 0.55)
    if b.get("editing_standard")=="smooth_v2":
        b=dict(b,film_progress=f/max(1,plan["frames"]-1))
    boxes = (landscape if wide else ui)(front, b, j, len(beats), u)
    try:
        proof = actor.inspect(top, establishing=b.get("wide34", False))
    except ValueError as e:
        raise ValueError((plan["slug"], b["beat_id"], f, str(e))) from e
    actor.paint(c)
    c.set_source_surface(top, 0, 0)
    c.paint()
    presence15.verify_composite(actor, surface, top)
    return surface, dict(grip=actor.grip, boxes=boxes, presence=proof, optics=optics, camera=[z,dx,dy,angle], rendered_background=rendered_background)
