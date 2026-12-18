"""Bìa 1080×1920 theo khuôn bìa mẫu Cục Lạ: chữ đen + khung vàng ở y≈470..700, logo cucla.studio
ở x≈584..894, y≈355..421, chủ thể trong vùng an toàn y=240..1679 (crop giữa 1080×1440 vẫn đọc được).

Module bối cảnh (story["set"]) có hàm cover_art(c, t) thì dùng; không thì lấy nền cảnh mở đầu
và Cục Lạ lớn ở tiền cảnh. Chữ bìa lấy từ story["cover"] = {"top": "...", "box": "..."}.
"""

import importlib

import cairocffi as ca
from PIL import Image

import cast41
import wordmark
from ink import label, mask, rect, Y

D = "102639"


def make(story, out):
    s = ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920)
    c = ca.Context(s)
    t = 2.0
    mod = importlib.import_module(story["set"]) if story.get("set") else None
    if mod and hasattr(mod, "cover_art"):
        mod.cover_art(c, t)
    elif mod:
        b = dict(story["beats"][0], beat_id="b01", set=story["set"], performance={"fmt": "short"})
        mod.back(c, b, 0.5, t)
        cast41.draw(c, "look_back", t, 0.05, 330, 1650, 560, 0, 0.6, acting={"gaze_y": -0.4})
    else:
        rect(c, 0, 0, 1080, 1920, "79B6D7")
        cast41.draw(c, "turn_back", t, 0.0, 330, 1650, 560, 0, 0.6)
    cov = story.get("cover") or {"top": story["beats"][0]["copy"][0], "box": story["beats"][0]["copy"][1]}
    top, box = cov["top"], cov["box"]
    size = 112
    while size > 60 and (mask(top, size, "black", 820)[1] > 860 or mask(box, size, "black", 820)[1] > 860):
        size -= 4
    label(c, top, 96, 515, size, D, "black", 860, "l")
    _, w, h, _ = mask(box, size, "black", 860)
    rect(c, 76, 575, w + 44, 124 * size / 112, Y)
    label(c, box, 96, 575 + 61 * size / 112, size, D, "black", 860, "l")
    wordmark.draw(c, 584, 355, 310, dark=True)
    path = str(out) + ".png"
    s.write_to_png(path)
    Image.open(path).convert("RGB").save(out, quality=92)
