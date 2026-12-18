"""Tách Bíp (PNG khóa) thành khối có khớp — bản 2, sạch mối nối.

- Không làm nhòe: khối con lấy thêm dải gốc chồng lên thân, mép dải mờ dần theo khoảng cách,
  nên khi xoay góc nhỏ mối nối được che bằng chính pixel gốc.
- Lỗ còn lại trên thân được tô phẳng bằng màu pixel gần nhất (giữ mảng màu cứng, không nhòe).
- Dây chuyền là lớp riêng nằm trên đầu và thân, che mối nối cổ.
- Miệng không xoay hàm; miệng mở được vẽ trong rig_v3 theo nét cười đã sửa.
"""
from pathlib import Path
import json
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "bip.png"
OUT = HERE / "bip"

PARTS = {
    "leg_back_far": dict(parent="body", pivot=(585, 790), poly=[(540, 760), (640, 755), (640, 880), (540, 880)],
                         root=[], keep=[(530, 740), (650, 740), (650, 800), (530, 800)]),
    "tail": dict(parent="body", pivot=(830, 485), poly=[(765, 462), (790, 330), (850, 230), (990, 110), (1191, 100), (1191, 470), (900, 466)],
                 root=[], keep=[(740, 440), (960, 440), (960, 520), (740, 520)]),
    "leg_back": dict(parent="body", pivot=(800, 660), poly=[(690, 690), (880, 680), (960, 760), (960, 912), (690, 912)],
                     root=[(690, 600), (900, 590), (910, 720), (690, 725)]),
    "head": dict(parent="body", pivot=(430, 520), poly=[(0, 270), (120, 160), (190, 0), (660, 0), (775, 412), (565, 448), (470, 458), (440, 520), (390, 585), (300, 600), (60, 585), (0, 470)],
                 root=[(120, 440), (480, 440), (560, 400), (610, 400), (600, 680), (120, 680)]),
    "leg_front_far": dict(parent="body", pivot=(455, 690), poly=[(340, 715), (580, 705), (600, 912), (340, 912)],
                          root=[(330, 620), (600, 610), (610, 750), (330, 755)]),
    "leg_front": dict(parent="body", pivot=(205, 700), poly=[(40, 720), (300, 712), (320, 912), (40, 912)],
                      root=[(50, 630), (320, 620), (330, 760), (50, 765)]),
}
OFF = (231, 62)  # bip.png bị cắt viền so với PNG nguồn 1536x1024
CHAIN_BOX = [(150, 420), (560, 420), (560, 700), (150, 700)]
ORDER = ["leg_back_far", "tail", "leg_back", "body", "head", "leg_front_far", "chain", "leg_front"]


def poly_mask(poly, W, H):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    return np.array(m) > 0


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = np.array(Image.open(SRC).convert("RGBA"))
    H, W = src.shape[:2]
    a0 = src[..., 3].astype(float) / 255
    sil = a0 > 0.08
    box = poly_mask(CHAIN_BOX, W, H)
    hsv = cv2.cvtColor(np.ascontiguousarray(src[..., :3]), cv2.COLOR_RGB2HSV)
    gold = (hsv[..., 0] > 12) & (hsv[..., 0] < 35) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150) & box
    gold = cv2.morphologyEx(gold.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    n, lab, stats, _ = cv2.connectedComponentsWithStats(gold.astype(np.uint8))
    keep = np.zeros_like(gold)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] > 300:
            keep |= lab == i
    chain = (cv2.dilate(keep.astype(np.uint8), np.ones((19, 19), np.uint8)) > 0) & sil & box

    rig = {"source": "bip.png", "size": [W, H], "order": ORDER, "parts": {}}
    used = np.zeros((H, W), bool)
    alpha_body = a0.copy()
    roots = np.zeros((H, W), bool)

    def save(name, rgba, parent, pivot):
        Image.fromarray(rgba).save(OUT / f"{name}.png")
        rig["parts"][name] = dict(parent=parent, pivot=list(pivot), file=f"bip/{name}.png")

    for name in ["leg_front", "leg_front_far", "head", "leg_back", "tail", "leg_back_far"]:
        p = PARTS[name]
        core = poly_mask(p["poly"], W, H) & sil & ~used & ~chain
        rz = poly_mask(p["root"], W, H) if p["root"] else np.zeros((H, W), bool)
        roots |= rz
        root = rz & sil & ~used & ~core & ~chain
        used |= core
        dist_core = cv2.distanceTransform((~core).astype(np.uint8), cv2.DIST_L2, 5)
        # dải gốc đặc trong lòng thân (đã lùi khỏi viền mực), chỉ mờ 10 px cuối → không lộ vệt mờ
        inner = cv2.erode(sil.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
        dist_edge = cv2.distanceTransform((root & inner).astype(np.uint8), cv2.DIST_L2, 5)
        ramp = np.where(root & inner, np.clip(dist_edge / 10.0, 0, 1), 0.0)
        img = src.copy()
        img[..., 3] = np.clip(a0 * np.where(core, 1.0, ramp) * 255, 0, 255).astype(np.uint8)
        save(name, img, p["parent"], p["pivot"])
        keep = poly_mask(p["keep"], W, H) if p.get("keep") else np.zeros((H, W), bool)
        alpha_body = np.where(core & ~keep, 0.0, alpha_body)

    # lỗ trên thân ở vùng gốc khớp → tô phẳng bằng màu pixel thân gần nhất
    holes = (alpha_body < 0.05) & sil & roots & ~chain
    near = (alpha_body > 0.5) & ~chain
    body = src.copy()
    if holes.any():
        _, idx = cv2.distanceTransformWithLabels((~near).astype(np.uint8), cv2.DIST_L2, 5,
                                                 labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.where(near)
        table = np.zeros((idx.max() + 1, 2), int)
        table[idx[ys, xs]] = np.stack([ys, xs], 1)
        hy, hx = np.where(holes)
        sy, sx = table[idx[hy, hx]].T
        body[hy, hx, :3] = src[sy, sx, :3]
    a_body = np.where(holes, 1.0, alpha_body)
    # dây chuyền vẫn có lớp riêng; dưới nó thân cũng tô phẳng để đầu xoay không lộ khe
    under = chain & ~(alpha_body > 0.5) | chain
    if under.any():
        _, idx = cv2.distanceTransformWithLabels((~near).astype(np.uint8), cv2.DIST_L2, 5,
                                                 labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.where(near)
        table = np.zeros((idx.max() + 1, 2), int)
        table[idx[ys, xs]] = np.stack([ys, xs], 1)
        hy, hx = np.where(under)
        sy, sx = table[idx[hy, hx]].T
        body[hy, hx, :3] = src[sy, sx, :3]
        a_body = np.where(under, a0, a_body)
    body[..., 3] = np.clip(a_body * 255, 0, 255).astype(np.uint8)
    save("body", body, None, (W / 2, H))
    ch = src.copy()
    ch[..., 3] = np.where(chain, src[..., 3], 0)
    save("chain", ch, "body", (430, 560))
    rig["mouth"] = dict(parent="head", line=[[x - OFF[0], y - OFF[1]] for x, y in [[312, 534], [350, 540], [398, 542], [438, 538], [460, 529], [471, 519]]])
    (OUT / "jaw.png").unlink(missing_ok=True)
    (HERE / "bip_rig.json").write_text(json.dumps(rig, ensure_ascii=False, indent=2))
    print("ok chain px", int(chain.sum()), "holes", int(holes.sum()))


if __name__ == "__main__":
    main()
