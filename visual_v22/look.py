"""Lớp nâng hình chung cho phim dài (chủ kênh duyệt 18/12/2026, áp từ Tập 3). Năm lớp:
1 ánh sáng + màu + chiều sâu (grade, dof), 2 máy quay (cam_move, ở build), 3 cảnh có sự sống (ambient),
4 nhân vật chớp mắt (blink, ở build), 5 nền chi tiết (texture). Mọi hàm dùng ảnh BGR uint8, OpenCV, không numpy float cả khung.
Tắt cả bộ: phim khai "look": false trong T..json."""
from functools import lru_cache
from math import pi, sin, cos
import random

import cv2
import numpy as np

W, H = 1920, 1080
ON = True


# ---------- 5. nền chi tiết: vân, bụi, bóng góc
@lru_cache(4)
def _grain(seed):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 1.1) * 1.0 + cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 16, W // 16)).astype(np.float32), (0, 0), 1.2), (W // 2, H // 2)) * 1.6
    n = cv2.resize(n, (W, H)); return n / (np.abs(n).max() + 1e-6)


def texture(bgr, seed=1, k=1.0):
    """Vân giấy/gỗ/đá nhẹ + bóng đọng quanh nét viền (đồ vật có khối, có tuổi)."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY); lines = cv2.threshold(g, 48, 255, cv2.THRESH_BINARY_INV)[1]
    ao = cv2.resize(cv2.GaussianBlur(cv2.resize(lines, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3.2), (W, H))
    shade = (255 - (ao.astype(np.uint16) * int(70 * k) // 255)).astype(np.uint8)
    out = cv2.multiply(bgr, cv2.merge([shade] * 3), scale=1 / 255)
    n = (_grain(seed) * 9 * k).astype(np.int16)
    return np.clip(out.astype(np.int16) + n[..., None], 0, 255).astype(np.uint8)


# ---------- 1. chiều sâu
def dof(bgr, kind, when):
    """Cận cảnh: hậu cảnh mờ như ống kính thật, thêm chút khí quyển."""
    r = {"close": 6, "ots": 5, "two": 2.5}.get(kind)
    if not r or when == "night":
        return bgr
    sm = cv2.resize(bgr, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(sm, (0, 0), r / 2), (W, H))
    haze = np.full_like(b, (235, 215, 190) if when == "day" else (120, 110, 170)); return cv2.addWeighted(b, .92, haze, .08, 0)


# ---------- 1. ánh sáng + màu
@lru_cache(24)
def _maps(when, indoor, cx=.5):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); yy /= H; xx /= W
    v = np.clip(1 - .30 * (((xx - cx) / .62) ** 2 + ((yy - .48) / .62) ** 2) ** 1.25, .45, 1)          # sáng quanh người nói, tối dần ra mép
    if when == "night":
        key = np.clip(1 - np.hypot(xx - .5, yy - .45) / .8, 0, 1) ** 2; add = key[..., None] * np.array([12, 18, 26], np.float32) * (1.6 if indoor else 1)
    else:
        key = np.clip(1 - np.hypot(xx - .18, yy - .05) / 1.1, 0, 1) ** 1.6; add = key[..., None] * np.array([8, 22, 40], np.float32) * (.6 if when == "dusk" else 1)
    mul = cv2.merge([v] * 3); return mul, add.astype(np.float32)


_lut = np.clip(np.array([(x / 255) ** 2 * (3 - 2 * x / 255) * .30 + x / 255 * .70 for x in range(256)]) * 255, 0, 255).astype(np.uint8)


def grade(bgr, when="day", indoor=False, k=1.0, cx=.5):
    mul, add = _maps(when, indoor, round(min(.8, max(.2, cx)) * 10) / 10); x = cv2.LUT(bgr, _lut).astype(np.float32); x = x * (1 - (1 - mul) * k) + add * k
    if when != "night":
        x -= np.clip(90 - x.mean(2, keepdims=True), 0, 90) * np.array([-.06, 0, .08], np.float32) * k
    x = np.clip(x, 0, 255).astype(np.uint8)
    hi = cv2.threshold(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), 185, 255, cv2.THRESH_TOZERO)[1]                  # bloom chỗ sáng
    bl = cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.merge([hi] * 3), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 10), (W, H))
    x = 255 - cv2.multiply(255 - x, 255 - cv2.multiply(bl, (int(115 * k),) * 3, scale=1 / 255), scale=1 / 255)
    g = cv2.cvtColor(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); return cv2.addWeighted(x, 1.10, g, -.10, 0)


TINT = {"day": (60, 90, 120), "dusk": (60, 80, 140), "night": (90, 50, 30)}       # BGR: trưa ngả nâu ấm, đêm ngả xanh


def lowkey(bgr, when, k=1.0):
    """Tông trầm cho nền: tối hơn, nhạt màu hơn, ngả về một họ màu; nét viền đen đổi sang màu sẫm cùng tông."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY); line = cv2.threshold(g, 52, 255, cv2.THRESH_BINARY_INV)[1]
    around = cv2.resize(cv2.blur(cv2.resize(bgr, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (5, 5)), (W, H))
    soft = cv2.addWeighted(around, .55, bgr, 0, 0); x = bgr.copy(); np.copyto(x, soft, where=line[..., None] > 0)       # nét: màu sẫm của chính vùng quanh nó
    gray = cv2.cvtColor(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); x = cv2.addWeighted(x, 1 - .32 * k, gray, .32 * k, 0)
    tint = np.full_like(x, TINT.get(when, TINT["day"])); x = cv2.addWeighted(x, 1 - .14 * k, tint, .14 * k, 0)
    return cv2.convertScaleAbs(x, alpha=1 - .26 * k, beta=6 * k)


INSIDE = {"station", "stairs", "lamp", "room"}


def plate_pass(bgr, kind, when, scene):
    """Gọi một lần cho mỗi nền (đã cache theo góc máy). Ngoài trời tông trầm nhẹ một nửa (chủ kênh duyệt 18/12)."""
    return dof(lowkey(texture(bgr, hash(scene) % 97), when, .85 if scene in INSIDE else .42), kind, when)


# ---------- 3. cảnh có sự sống
OUT = {"pier", "shore", "sandbar", "lookout", "beach", "cliff", "market", "rocks", "harbor"}


def bgmask(layer, plate):
    """255 ở chỗ chỉ có nền (không có người)."""
    d = cv2.absdiff(cv2.resize(layer, (W // 4, H // 4), interpolation=cv2.INTER_AREA), cv2.resize(plate, (W // 4, H // 4), interpolation=cv2.INTER_AREA)).max(2)
    m = cv2.threshold(d, 10, 255, cv2.THRESH_BINARY_INV)[1]; m = cv2.erode(m, np.ones((3, 3), np.uint8)); return cv2.resize(m, (W, H), interpolation=cv2.INTER_NEAREST)


@lru_cache(6)
def _stars(seed):
    r = random.Random(seed); return [(r.random() * W, r.random() * H * .55, 1.5 + r.random() * 2.5, r.random() * 6.3, .8 + r.random() * 2) for _ in range(70)]


def ambient(img, mask, t, scene, when, indoor, seed=0):
    """Vẽ chuyển động nhỏ lên khung (tại chỗ). mask: nền trống, để vật bay đi sau lưng người."""
    if mask is None:
        return img
    img = np.ascontiguousarray(img)
    ov = np.zeros_like(img); r = random.Random(seed)
    if indoor and when != "night":                                   # bụi bay trong nắng
        for i in range(46):
            x0, y0, sp = r.random() * W, r.random() * H, 8 + r.random() * 22; x = (x0 + t * sp + 30 * sin(t * .4 + i)) % W; y = (y0 - t * sp * .35 + 20 * cos(t * .5 + i)) % H
            a = int(110 * max(0, 1 - np.hypot(x / W - .2, y / H - .1) / 1.1) * (.5 + .5 * sin(t * 1.3 + i)))
            a > 8 and cv2.circle(ov, (int(x), int(y)), 2 + i % 3, (a, a, a), -1, cv2.LINE_AA)
    if indoor and when == "night":                                   # đèn chập chờn
        f = 1 + .025 * sin(t * 17) * sin(t * 3.1); img = cv2.convertScaleAbs(img, alpha=f)
    if not indoor and when == "night":                               # sao lấp lánh
        for x, y, s, ph, sp in _stars(seed):
            a = int(160 * max(0, sin(t * sp + ph)) ** 3); a > 10 and cv2.circle(ov, (int(x), int(y)), int(s), (a, a, a), -1, cv2.LINE_AA)
    if not indoor and when != "night":                               # mây trôi đổ bóng, chim bay, mặt nước lấp lánh
        x = int((t * 70 + seed * 300) % (W * 2.4)) - W // 2
        cv2.ellipse(ov, (x, int(H * .62)), (520, 160), 0, 0, 360, (1, 1, 1), -1)
        sh = cv2.resize(cv2.GaussianBlur(cv2.resize(ov[..., 0] * 255, (W // 8, H // 8)), (0, 0), 12), (W, H)); ov[:] = 0
        img[:] = cv2.subtract(img, cv2.merge([(sh * .13).astype(np.uint8)] * 3))
        per = 9 + seed % 5; u = (t % per) / 3.2
        if u < 1:
            bx, by = int(-80 + u * (W + 160)), int(H * (.14 + .05 * (seed % 3)) + 30 * sin(u * 6))
            for d in range(3):
                q = bx - d * 70; w = 14 * sin(t * 9 + d * 1.7); cv2.polylines(ov, [np.array([(q - 22, by + d * 26 - int(w)), (q, by + d * 26), (q + 22, by + d * 26 - int(w))], np.int32)], False, (40, 40, 40), 4, cv2.LINE_AA)
            dark = cv2.bitwise_and(ov, ov, mask=mask); img[:] = cv2.subtract(img, dark * 3); ov[:] = 0
        sea = cv2.inRange(cv2.cvtColor(cv2.resize(img, (W // 4, H // 4)), cv2.COLOR_BGR2HSV), (85, 60, 90), (115, 255, 255))
        ys, xs = np.nonzero(sea)
        if len(xs) > 200:
            rr = np.random.default_rng(seed); pick = rr.choice(len(xs), 90, replace=False)
            for i, p in enumerate(pick):
                a = int(150 * max(0, sin(t * (1.5 + i % 4) + i)) ** 4)
                a > 12 and cv2.line(ov, (int(xs[p] * 4 - 7), int(ys[p] * 4)), (int(xs[p] * 4 + 7), int(ys[p] * 4)), (a, a, a), 2, cv2.LINE_AA)
    ov = cv2.bitwise_and(ov, ov, mask=mask); return cv2.add(img, ov)


# ---------- 2. máy quay
def cam_move(img, t, T, kind, j, hit=0.0, still=False):
    """Đẩy vào cận cảnh, lia nhẹ ở toàn cảnh, máy cầm tay thở nhẹ, rung khi có biến."""
    if still:
        return img
    u = min(1, t / max(.1, T)); e = u * u * (3 - 2 * u)
    z = {"close": 1.03 + .06 * e, "ots": 1.03 + .04 * e, "two": 1.04 + .025 * e}.get(kind, 1.05 + .01 * e)
    dx = (.022 * W * (e - .5) * (1 if j % 2 else -1)) if kind in ("wide", "two") else 0
    dx += 3.0 * sin(t * .9 + j); dy = 2.4 * sin(t * .63 + j * 1.7)
    if hit:
        a = max(0, 1 - hit / .45) * 14; dx += a * sin(hit * 71); dy += a * cos(hit * 53)
    cx, cy = W / 2, H * .46; M = np.float32([[z, 0, cx - z * cx + dx], [0, z, cy - z * cy + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


HIT = {"hit_soft", "wave_big", "touch", "keydrop", "shutter", "lamp_off", "bip_cry", "static_up"}


def eye_shut(bgr, box):
    """Cục Lạ nhắm mắt: lấy lòng trắng lớn nhất ở nửa trên người + tròng vàng dính vào nó, phủ bằng màu đầu, kẻ một nét mi."""
    x0, y0, x1, y1 = [int(v) for v in box]; x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y0 + int((y1 - y0) * .62))
    if x1 - x0 < 20 or y1 - y0 < 20:
        return bgr
    roi = bgr[y0:y1, x0:x1]; hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.inRange(hsv, (0, 0, 200), (180, 40, 255)))
    if n < 2:
        return bgr
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); bx, by, bw, bh, area = st[i]
    if area < 150:
        return bgr
    m = (lab == i).astype(np.uint8) * 255; grow = cv2.dilate(m, np.ones((15, 15), np.uint8), iterations=2)
    iris = cv2.inRange(hsv, (15, 110, 120), (35, 255, 255)) | cv2.inRange(hsv, (0, 0, 0), (180, 255, 60))
    k_, lb, st2, cen = cv2.connectedComponentsWithStats(cv2.inRange(hsv, (16, 110, 120), (35, 255, 255)))
    for q in range(1, k_):                                         # cả tròng mắt (kể cả phần lòi ra ngoài lòng trắng), không lấy viền kính
        cxq, cyq = cen[q]
        if bx - bw * .3 < cxq < bx + bw * 1.3 and by - bh * .2 < cyq < by + bh * 1.2 and st2[q, cv2.CC_STAT_AREA] < area * 1.5:
            m |= ((lb == q) * 255).astype(np.uint8)
    m = m | (iris & grow); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); ys, xs = np.nonzero(m)
    hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32)); mm = np.zeros_like(m); cv2.fillConvexPoly(mm, hull, 255); mm = cv2.dilate(mm, np.ones((5, 5), np.uint8))
    ring = cv2.dilate(mm, np.ones((25, 25), np.uint8)) & ~cv2.dilate(mm, np.ones((9, 9), np.uint8)); px = roi[ring > 0]
    px = px[(px.max(1) < 120) & (px.max(1) > 25)]; skin = np.median(px, 0) if len(px) > 20 else np.array([52, 48, 54])
    lid = roi.copy(); lid[mm > 0] = skin; x, y, w, h = cv2.boundingRect(hull)
    cv2.ellipse(lid, (x + w // 2, y + int(h * .55)), (int(w * .46), max(5, h // 5)), 0, 15, 165, (14, 12, 16), max(5, w // 20), cv2.LINE_AA)
    out = bgr.copy(); out[y0:y1, x0:x1] = lid; return out


def blink(k, t, seed):
    """True khi nhân vật k đang chớp mắt (mỗi ~3,5 giây một lần, 0,13 giây)."""
    p = 3.1 + (seed + sum(map(ord, k))) % 7 * .23; ph = (sum(map(ord, k)) * .37) % p; return (t + ph) % p < .13
