"""Skin rig V3 — cử động từng khối mà KHÔNG cắt ảnh.

Thay cho rig cắt lớp (rig_v3): mỗi khối có vùng ảnh hưởng (polygon) làm mềm ở khớp.
Mỗi khung hình, mỗi điểm ảnh lấy mẫu từ ảnh gốc qua phép xoay của khối nó thuộc về,
trộn mượt trong dải khớp. Kết quả: không khe, không vệt vẽ bù, không nét thừa; viền mực
liền mạch vì chỉ uốn nhẹ ở đúng chỗ khớp.

draw(c, cid, action, u, x, y, height_px, facing=1, t=0) giống rig_v3.
"""
from functools import lru_cache
from math import sin, cos, pi, radians
from pathlib import Path
import json
import numpy as np
import cv2
import cairocffi as cairo

import rig_v3  # dùng lại bảng tư thế (bip_pose) và hàm vẽ miệng
import people_v3  # noqa: F401  (đăng ký tư thế 6 nhân vật người)

ROOT = Path(__file__).resolve().parents[2] / "characters" / "cast_v3"
PAD = 140


@lru_cache(maxsize=None)
def model(cid, q=1.0):
    """q < 1: dựng ở độ phân giải thấp hơn khi nhân vật nhỏ trên khung hình (nhanh hơn, không mất nét)."""
    spec = json.loads((ROOT / "rig" / f"{cid}_skin.json").read_text(encoding="utf-8"))
    if q != 1.0:
        spec = json.loads(json.dumps(spec))
        for b in spec["bones"].values():
            b["pivot"] = [v * q for v in b["pivot"]]
            b["poly"] = [[x * q, y * q] for x, y in b["poly"]]
            b["soft"] = b.get("soft", 14) * q
        if "mouth" in spec:
            spec["mouth"]["line"] = [[x * q, y * q] for x, y in spec["mouth"]["line"]]
    src = cv2.imread(str(ROOT / spec["source"]), cv2.IMREAD_UNCHANGED)  # BGRA
    if q != 1.0:
        src = cv2.resize(src, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)
    src = cv2.copyMakeBorder(src, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    # premultiply để nội suy mép không bị viền tối/sáng
    f = src.astype(np.float32)
    f[..., :3] *= f[..., 3:4] / 255.0
    H, W = f.shape[:2]
    names = list(spec["bones"])
    raw = []
    for n in names:
        m = np.zeros((H, W), np.uint8)
        poly = np.array(spec["bones"][n]["poly"], np.int32) + PAD
        cv2.fillPoly(m, [poly], 255)
        s = spec["bones"][n].get("soft", 14)
        raw.append(cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s))
    raw = np.stack(raw)
    body = np.clip(1 - raw.sum(0), 0, 1)
    wts = np.concatenate([body[None], raw])
    wts /= np.maximum(wts.sum(0), 1e-6)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    return dict(spec=spec, img=f, W=W, H=H, names=["body"] + names, w=wts.astype(np.float32), xs=xs, ys=ys)


def _mat(angle_deg, px, py):
    a = radians(angle_deg)
    c_, s_ = cos(a), sin(a)
    # xoay quanh (px,py) trong hệ ảnh (y xuống); góc dương = ngược chiều kim đồng hồ trên màn
    return np.array([[c_, s_, px - c_ * px - s_ * py], [-s_, c_, py + s_ * px - c_ * py], [0, 0, 1]], np.float32)


def frame(cid, joints, q=1.0):
    """Trả về ảnh BGRA (premultiplied float) đã uốn theo góc khớp + ma trận đầu (cho miệng)."""
    m = model(cid, q)
    spec = m["spec"]
    glob = {"body": _mat(joints.get("body", 0), m["W"] / 2, m["H"] - PAD)}
    for n in m["names"][1:]:
        b = spec["bones"][n]
        par = glob[b.get("parent", "body")]
        px, py = b["pivot"][0] + PAD, b["pivot"][1] + PAD
        glob[n] = par @ _mat(joints.get(n, 0), px, py)
    # ánh xạ ngược: điểm đích → điểm nguồn, trộn theo trọng số tại đích (xấp xỉ tốt với góc nhỏ)
    invs = [np.linalg.inv(glob[n]) for n in m["names"]]
    cand = [(iv[0, 0] * m["xs"] + iv[0, 1] * m["ys"] + iv[0, 2], iv[1, 0] * m["xs"] + iv[1, 1] * m["ys"] + iv[1, 2]) for iv in invs]
    w = m["w"]
    mx = sum(w[k] * cand[k][0] for k in range(len(cand)))
    my = sum(w[k] * cand[k][1] for k in range(len(cand)))
    # nghịch đảo đúng của skinning: trọng số phải lấy tại điểm NGUỒN → lặp điểm bất động
    for _ in range(3):
        ws = np.stack([cv2.remap(w[k], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in range(len(cand))])
        ws /= np.maximum(ws.sum(0), 1e-6)
        mx = sum(ws[k] * cand[k][0] for k in range(len(cand)))
        my = sum(ws[k] * cand[k][1] for k in range(len(cand)))
    out = cv2.remap(m["img"], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    out = np.clip(out, 0, 255)
    # bỏ mảnh rời (nét thừa) tách khỏi thân sau khi uốn: chỉ giữ khối liền lớn nhất
    solid = (out[..., 3] > 30).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
    if n > 2:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        keep = cv2.dilate((lab == big).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        out[~keep] = 0
    return out, glob


@lru_cache(maxsize=64)
def _surface_cache(key):
    return None


def draw(c, cid, action, u, x, y, height_px, facing=1, t=0.0, shadow=True, gaze=0.0):
    """gaze: độ nghiêng đầu thêm để nhìn vào bạn diễn (âm = cúi xuống với người, dương = ngẩng lên với Bíp)."""
    H_src = model(cid)["H"] - 2 * PAD
    q = 0.5 if height_px < 0.6 * H_src else 1.0
    m = model(cid, q)
    pose_fn = rig_v3.POSES[cid][0]
    j, lift, bx, flip = pose_fn(action, u, t)
    j = dict(j, head=j.get("head", 0.0) + gaze)
    lift, bx = lift * q, bx * q
    img, glob = frame(cid, j, q)
    H0 = m["H"] - 2 * PAD
    W0 = m["W"] - 2 * PAD
    f = -facing if flip else facing
    k = height_px / H0
    if shadow:
        rr = W0 * k * .4 * (1 - min(.6, lift / 300))
        c.save(); c.translate(x, y); c.scale(1, .13); c.arc(0, 0, rr, 0, 2 * pi)
        c.set_source_rgba(.04, .06, .1, .26); c.fill(); c.restore()
    data = np.ascontiguousarray(img.astype(np.uint8))  # BGRA premultiplied = cairo ARGB32 little-endian
    surf = cairo.ImageSurface.create_for_data(bytearray(data.tobytes()), cairo.FORMAT_ARGB32, m["W"], m["H"], m["W"] * 4)
    c.save()
    c.translate(x + bx * k * facing, y - lift * k)
    c.scale(k * f, k)
    c.translate(-m["W"] / 2, -(m["H"] - PAD))
    c.set_source_surface(surf, 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint()
    mouth = m["spec"].get("mouth")
    if mouth and j.get("jaw", 0) > 0.4:
        g = glob[mouth["bone"]]
        c.save()
        c.transform(cairo.Matrix(float(g[0, 0]), float(g[1, 0]), float(g[0, 1]), float(g[1, 1]), float(g[0, 2]), float(g[1, 2])))
        c.translate(PAD, PAD)
        rig_v3._mouth(c, mouth["line"], j["jaw"])
        c.restore()
    c.restore()
    del surf
