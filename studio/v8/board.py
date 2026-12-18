"""V8.1 shot planning and brand components. Event offsets are for the offline cut."""

import sys, itertools, bisect
from ink import *
import wordmark, world, avatar, candle, piston, physics, biology

sys.path.insert(0, str(ROOT.parent / "v7"))
from story import STORY
from story_revision import LINES

CUTS = list(itertools.accumulate([0] + [s[1] for s in STORY]))
assert CUTS == [0, 6, 12, 18, 25, 32, 39, 45, 51, 58, 63, 70]
FORMATS = {"short": (1080, 1920), "long": (1920, 1080)}
CHAPTER = ["CÂU ĐỐ", "CƠ CHẾ", "BẤT NGỜ", "LỜI GIẢI"]
# Short lines let the accents sit clear of either edge, including the circumflex and acute.
SCRIPT = [
    ("CHƯA THỔI", "NẾN TỰ TẮT?", "Nếu oxy biến mất", "trong 5 giây thì sao?"),
    ("5 GIÂY", "MẤT OXY", "Giả sử chỉ mất oxy", "trong không khí."),
    ("ĐỘNG CƠ", "MẤT LỰC", "Bình vẫn đầy xăng.", "Xăng cần oxy để cháy."),
    ("ÁP SUẤT", "GIẢM ≈ 21%", "Nếu nhiệt độ và thể tích", "chưa kịp thay đổi."),
    ("PHỔI VẪN", "NỞ RA?", "Vẫn hít được không khí,", "nhưng không có thêm oxy."),
    ("TRONG MÁU", "VẪN CÓ OXY", "Hồng cầu vẫn mang oxy", "đã nhận từ trước."),
    ("VÌ SAO TRỜI", "VẪN XANH?", "Nitơ vẫn tán xạ", "ánh sáng Mặt Trời."),
    ("NƯỚC CÓ", "BIẾN MẤT?", "Oxy trong phân tử nước", "vẫn liên kết với hiđrô."),
    ("HẾT 5 GIÂY", "OXY TRỞ LẠI", "Còn ngọn nến thì sao?", "Liệu nó có tự cháy lại?"),
    ("CÓ OXY,", "NẾN VẪN TẮT", "Nếu bấc nến đã nguội,", "phải châm lửa lại."),
    ("CHÂM LẠI", "NGỌN NẾN", "Thắp đến hai lần,", "mới được thổi một lần!"),
]
COVER = ("MẤT OXY", "TRONG 5 GIÂY", "Chưa kịp thổi,", "sao nến đã tắt?")


def chapter(i):
    return bisect.bisect_right([2, 6, 9], i)


def header(c, w, h, i):
    short = w < h
    x, y = (92, 184) if short else (110, 103)
    end = 925 if short else 1802
    n = chapter(i)
    rect(c, x, y - 27, 71, 54, Y)
    label(c, f"0{n+1}", x + 35, y, 32, N, "black", 61, "m")
    label(c, CHAPTER[n], x + 91, y, 35, W, "bold", 305)
    for j in range(4):
        rect(c, x + j * 48, y + 42, 40, 6, Y if j <= n else "60799A")
    ww = 326 if short else 335
    wordmark.draw(c, end - ww, y - ww * 0.114, ww)
    return {
        "chapter": [x, y - 32, x + 398, y + 49],
        "brand": [end - ww, y - 40, end + 2, y + 40],
    }


def hero(c, i, t):
    if i == 8:
        import earth

        earth.draw(c, i, t)
    elif i == 3:
        physics.dial(c, i, t)
    elif i == 6:
        physics.scatter(c, i, t)
    else:
        (candle if i in [0, 1, 9, 10] else piston if i == 2 else biology).draw(c, i, t)


def layer(c, fmt, i, t, cover=False, edit=None):
    camera = getattr(edit, "camera", None)
    if camera is not None and not cover:
        return camera.layer(c, fmt, i, t, edit)
    w, h = FORMATS[fmt]
    short = w < h
    x, y = (527, 885) if short else (1374, 579)
    world.draw(c, i, t, w, h, x, y)
    b = {}
    # Isolated scientific visual with its own action and a fast, damped arrival.
    zoom = (
        (0.914 + 0.086 * punch(t / 0.42))
        if i not in (0, 1, 10)
        else (1 - 0.038 * smooth(t / 2.45) if i == 0 else 1)
    )
    if i in (1, 10):
        zoom = (0.962 + 0.038 * smooth(t / 0.55)) if i == 1 else 1
    side = (576 if short else 823) * zoom * (1 + 0.012 * smooth(t / STORY[i][1]))
    if i in (0, 1, 9, 10):
        side = (588 if short else 837) * zoom
    if cover:
        side = 585 if short else 847
    c.save()
    c.translate(x - side / 2, y - side / 2)
    c.scale(side / 700, side / 700)
    (hero if edit is None else edit.subject)(c, i, t)
    c.restore()
    b["art"] = [
        int(x - side / 2),
        int(y - side / 2),
        math.ceil(x + side / 2),
        math.ceil(y + side / 2),
    ]
    return b


def frame(c, fmt, i, t, cover=False, base=None, edit=None):
    w, h = FORMATS[fmt]
    short = w < h
    if edit and not cover and edit.is_lead(i, t):
        return edit.lead(c, fmt, i, t)
    b = base if base is not None else layer(c, fmt, i, t, cover, edit)
    b.update(header(c, w, h, i))
    first, last, u, v = COVER if cover else SCRIPT[i]
    if not cover:
        if i == 1 and t >= 2.64:
            u, v = "Không còn oxy,", "ngọn lửa vụt tắt."
        if i == 3 and t < 2.04:
            last = "KHÔNG KHÍ"
        if i == 3 and t >= 4.38:
            u, v = "Áp suất giảm đột ngột,", "tai có thể bị ù."
        if i == 10 and t >= 5.56:
            first, last = "THẮP HAI LẦN", "THỔI MỘT LẦN!"
            u, v = "Theo dõi Cục Lạ", "để khám phá thêm!"
    if edit and not cover:
        first, last, u, v = edit.words(i, t)
    if short:
        left = 92
        tx = 504
        ty = 329
        tw = 812
        tz = 96
        gap = 156
        align = "m"
        ax, ay, sz = 70, 1185, 319
        limit = 561
        az = 51
    else:
        left = 110
        tx = left
        ty = 342
        tw = 790
        tz = 106
        gap = 171
        align = "l"
        ax, ay, sz = 83, 633, 342
        limit = 486
        az = 52
    # A precise small lateral snap on arrival. Type is never geometrically stretched.
    enter = round((1 - punch(t / 0.35)) * 29) if i > 0 else 0
    b["title"] = label(c, first, tx + enter, ty, tz, W, "black", tw - 12, align, 5)
    _, bw, bh, _ = mask(last, tz, "black", tw - 60)
    bx = round((tx - bw / 2 - 25 if short else tx) - enter * 0.65)
    by = ty + gap
    rh = bh + 32
    if not (edit and not cover and i == 0 and t < 0.4):
        rect(c, bx + 9, by - rh / 2 + 10, bw + 50, rh, N, 0.95)
        rect(c, bx, by - rh / 2, bw + 50, rh, Y)
        label(c, last, bx + 25, by, tz, N, "black", tw - 60)
        b["punch"] = [bx, int(by - rh / 2), bx + bw + 59, int(by + rh / 2) + 10]
    # Full-body actor is composited above the moving background, never framed.
    c.save()
    c.translate(ax + sz * 0.4, ay + sz * 0.94)
    c.scale(1, 0.12)
    dot(c, 0, 0, sz * 0.31, N, 0.53)
    c.restore()
    p = (edit.host if edit and not cover else avatar.draw)(c, ax, ay, sz, i, t)
    if p is not None and p.gripping != (2 if p.mode == "hold" else 1):
        raise ValueError("missing waistband grip")
    b["mascot"] = [ax, ay, ax + math.ceil(sz * avatar.W / avatar.H), ay + sz]
    ux = ax + math.ceil(sz * avatar.W / avatar.H) + 14
    uy = ay + sz // 2
    b["line1"] = label(c, u, ux, uy - 38, az, W, "inter", limit, "l", 2)
    b["line2"] = label(
        c, v, ux, uy + 38, az, C if i not in (6, 10) else Y, "inter", limit, "l", 2
    )
    return b


def check(fmt, boxes):
    safe = [64, 134, 960, 1510] if fmt == "short" else [70, 48, 1850, 1032]
    l, t, r, d = safe
    for key, (a, b, x, y) in boxes.items():
        if not (l <= a < x <= r and t <= b < y <= d):
            raise ValueError((fmt, key, "outside", boxes[key]))
    for k, q in itertools.combinations(boxes, 2):
        a, b, x, y = boxes[k]
        u, v, m, n = boxes[q]
        if min(x, m) > max(a, u) and min(y, n) > max(b, v):
            raise ValueError((k, q, boxes[k], boxes[q]))


def still(fmt, i, t, cover=False, edit=None):
    w, h = FORMATS[fmt]
    s = ca.ImageSurface(ca.FORMAT_RGB24, w, h)
    b = frame(ca.Context(s), fmt, i, t, cover, edit=edit)
    check(fmt, b)
    return s, b


def render(fmt, index, edit=None):
    t = index / 30
    i = bisect.bisect_right(CUTS, t) - 1
    u = t - CUTS[i]

    # A directional cut across the same spatial anchors. Both shots remain
    # full-bleed, with no duplicate host or duplicate wordmark during the wipe.
    dist = round((CUTS[i + 1] - t) * 30)
    at = round(u * 30)
    radius = 3 if edit else 6
    j = i if at < radius else i + 1
    camera = getattr(edit, "camera", None)
    if edit and j not in (camera.WIPES if camera is not None else edit.WIPES):
        return still(fmt, i, u, edit=edit)
    if j in (0, 1, 10, 11) or min(dist, at) >= radius:
        return still(fmt, i, u, edit=edit)
    w, h = FORMATS[fmt]

    def art(k, z):
        image = ca.ImageSurface(ca.FORMAT_RGB24, w, h)
        return image, layer(ca.Context(image), fmt, k, z, edit=edit)

    s, boxes = art(i, u)
    if at < radius:
        before, _ = art(i - 1, STORY[i - 1][1] - 1 / 30)
        after = s
    else:
        before = s
        after, _ = art(i + 1, 0)
    p = smooth((index - CUTS[j] * 30 + radius) / (2 * radius))
    out = ca.ImageSurface(ca.FORMAT_RGB24, w, h)
    c = ca.Context(out)
    c.set_source_surface(before, 0, 0)
    c.paint()
    flip = j in (2, 5, 8)
    vert = j in (4, 6, 9)
    a, b = (h, w) if vert else (w, h)
    skew = 0.15 * b
    v = (a + skew + 88) * p - 44

    def coord(x, y):
        u = a - x if flip else x
        return (y, u) if vert else (u, y)

    c.save()
    for point in (coord(-b, 0), coord(v, 0), coord(v - skew, b), coord(-b, b)):
        c.line_to(*point)
    c.close_path()
    c.clip()
    c.set_source_surface(after, 0, 0)
    c.paint()
    c.restore()
    # Keep high-contrast speed lines in the illustration lane only.
    c.save()
    if w < h:
        c.rectangle(0, 590, w, 598)
    else:
        c.rectangle(926, 148, w - 926, h - 148)
    c.clip()
    for off, col, wd in [(9, N, 34), (0, Y if j % 2 else C, 21), (-22, W, 4)]:
        line(c, [coord(v + off, 0), coord(v - skew + off, b)], col, wd)
    c.restore()
    boxes = frame(c, fmt, i, u, base=boxes, edit=edit)
    check(fmt, boxes)
    return out, boxes
