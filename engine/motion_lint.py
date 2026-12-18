"""Cục Lạ · kiểm tra logic chuyển động của storyboard trước khi render.

    python engine/motion_lint.py story.json [story2.json ...]

Đọc `beats[]` (studio/v8) hoặc `scenes[]` (examples). Mã thoát 1 nếu có LỖI → HOLD hình.
Luật: design/MOTION_CONTACT.md và design/MOTION_CASES.md. Chỉ kiểm metadata; QC khung hình vẫn bắt buộc.
"""
import json
import re
import sys
import unicodedata

SURFACES = {"ground", "rock", "mud_shore", "sand", "shallow_water", "deep_water",
            "air", "indoor", "vehicle"}
WATER_ACTIONS = {
    "shallow_water": {"wade", "swim", "boat", "jump_stones", "stand_shore"},
    "deep_water": {"swim", "boat"},
}
MOVING = {"walk", "run", "wade", "jump", "jump_stones", "climb"}
FOOTPRINT_OK = {"mud_shore", "sand", "ground"}
WATER_TYPES = {"river", "stream", "lake", "sea", "waterfall"}
EXITS = {"frame_edge", "lake", "sea", "waterfall"}
MASCOT = {"cucla", "cuc_la", "mascot"}

# Từ khóa (có dấu, chữ thường) khiến cảnh bắt buộc khai báo `contact`.
TRIGGERS = {
    "nước": r"\bnước\b", "sông": r"\bsông\b", "suối": r"\bsuối\b",
    "hồ": r"\bhồ nước\b|\bven hồ\b|\bbờ hồ\b|\bmặt hồ\b|\blòng hồ\b",
    "biển": r"\bbiển\b", "bùn": r"\bbùn\b", "lội": r"\blội\b", "bơi": r"\bbơi\b",
    "vách": r"\bvách\b", "núi": r"\bnúi\b", "nâng": r"\bnâng lên\b|\bnâng dần\b|\bdần nâng\b",
    "kiến tạo": r"\bkiến tạo\b", "uốn": r"\buốn cong\b", "dấu chân": r"\bdấu chân\b",
}


def _plain(text):
    return unicodedata.normalize("NFC", str(text)).lower()


def _text(scene):
    parts = []
    for key in ("spoken", "narration", "caption", "result", "cause"):
        if scene.get(key):
            parts.append(str(scene[key]))
    copy = scene.get("copy")
    if isinstance(copy, list):
        parts.extend(map(str, copy))
    elif copy:
        parts.append(str(copy))
    return _plain(" ".join(parts))


def triggers(scene):
    text = _text(scene)
    return [name for name, pat in TRIGGERS.items() if re.search(pat, text)]


def lint_scene(i, scene, handled=False):
    errors, warns = [], []
    p = f"Cảnh {i + 1}:"
    hits = triggers(scene)
    contact = scene.get("contact")
    if contact is None:
        if hits:
            msg = f"{p} nhắc tới {', '.join(hits)} nhưng thiếu khối 'contact' (MOTION_CASES mục 8)."
            # Story dùng module bối cảnh (set/geo38/logic41): logic vật lý nằm trong code bối cảnh.
            (warns if handled else errors).append(msg)
        return errors, warns
    if not isinstance(contact, dict):
        return [f"{p} 'contact' phải là object."], warns
    if contact.get("exempt"):
        return errors, warns

    actors = contact.get("actors", [])
    if hits and not actors and not contact.get("water") and not contact.get("uplift"):
        errors.append(f"{p} 'contact' rỗng dù cảnh nhắc tới {', '.join(hits)}.")
    for a in actors:
        name = str(a.get("name", "?"))
        surf, act = a.get("surface"), str(a.get("action", ""))
        if surf not in SURFACES:
            errors.append(f"{p} '{name}' surface '{surf}' không hợp lệ ({', '.join(sorted(SURFACES))}).")
            continue
        if surf in WATER_ACTIONS and act not in WATER_ACTIONS[surf]:
            errors.append(f"{p} '{name}' '{act}' trên {surf} = đi trên nước như đường khô. "
                          f"Dùng {', '.join(sorted(WATER_ACTIONS[surf]))} hoặc chuyển lên mud_shore/ground.")
        if a.get("footprints") and surf not in FOOTPRINT_OK:
            errors.append(f"{p} '{name}' để dấu chân trên '{surf}'; dấu chân chỉ in trên bùn/cát/đất.")
        if name.lower() in MASCOT and act in MOVING and a.get("rig") != "shared_leg_joints":
            errors.append(f"{p} Cục Lạ '{act}' nhưng rig != 'shared_leg_joints'; ống quần sẽ không theo chân.")
        if surf == "air" and act not in {"fly", "jump", "fall", "hang", "float"}:
            warns.append(f"{p} '{name}' ở trên không với action '{act}'; kiểm tra lơ lửng vô lý.")

    for w in contact.get("water", []):
        kind = w.get("type")
        if kind not in WATER_TYPES:
            errors.append(f"{p} nước loại '{kind}' không hợp lệ.")
            continue
        if kind in {"river", "stream"}:
            if not (w.get("sunken") and w.get("banks")):
                errors.append(f"{p} {kind} phải thấp hơn mặt đất và có bờ (sunken, banks).")
            if w.get("exit") not in EXITS:
                errors.append(f"{p} {kind} thiếu lối ra hợp lệ ({', '.join(sorted(EXITS))}).")
            if w.get("uphill"):
                errors.append(f"{p} {kind} chảy ngược lên cao.")

    up = contact.get("uplift")
    if up:
        for key, msg in [("anchored_base", "chân khối phải neo trong đất"),
                         ("continuous_bend", "các lớp uốn liên tục, không xoay tấm phẳng quanh cạnh"),
                         ("keeps_thickness", "giữ nguyên độ dày, không mỏng dần"),
                         ("time_marker", "cần ký hiệu thời gian địa chất")]:
            if not up.get(key):
                errors.append(f"{p} nâng địa tầng: {msg} ({key}).")
        if up.get("matches_beat") is None:
            warns.append(f"{p} vách sau khi nâng nên trùng vách ở cảnh đầu (matches_beat).")
    elif any(h in hits for h in ("nâng", "kiến tạo", "uốn")):
        errors.append(f"{p} nói về nâng/uốn địa tầng nhưng thiếu 'contact.uplift'.")
    return errors, warns


def lint(doc):
    scenes = doc.get("beats") or doc.get("scenes") or []
    errors, warns = [], []
    handled = bool(doc.get("set") or doc.get("geo38") or doc.get("logic41") or doc.get("thoi41"))
    for i, scene in enumerate(scenes):
        e, w = lint_scene(i, scene, handled)
        errors += e
        warns += w
    return errors, warns


def main(paths):
    if not paths:
        print(__doc__)
        return 2
    failed = False
    for path in paths:
        with open(path, encoding="utf-8") as f:
            errors, warns = lint(json.load(f))
        print(f"== {path}")
        for w in warns:
            print("CẢNH BÁO:", w)
        for e in errors:
            print("LỖI:", e)
        print(f"{len(errors)} lỗi, {len(warns)} cảnh báo." + (" HOLD hình." if errors else " Metadata đạt; QC khung hình vẫn bắt buộc."))
        failed |= bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
