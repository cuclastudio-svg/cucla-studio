"""Giữ một 'tay vẽ' chung (design/STYLE_25.md): hàm vẽ đã đăng ký, không màu tay, nét không quá dày."""
import json
import re
import unittest
from pathlib import Path
import palette

ROOT = Path(__file__).resolve().parents[2]
INTERFACE = {"prepare", "back", "scene", "shoes", "cover_background", "revealed", "size", "wash", "shape", "oval",
             "h01", "wash_clip", "band", "ink_poly", "ell", "win", "board", "bip", "depth_grade", "tank_front",
             "amazon_back", "africa_back", "camp_back", "dark_back", "phone_back", "sign_back", "eel_panel",
             "catfish_panel", "tanks_panel", "mix", "haze", "shade", "night", "all_colors", "contact_shadow"}


class StyleTest(unittest.TestCase):
    def registered(self):
        objs = json.loads((ROOT / "library/objects.json").read_text())["objects"]
        scenes = json.loads((ROOT / "library/scenes.json").read_text())["assets"]
        return {(o["module"], o["fn"]) for o in objs} | {(a["module"], a.get("fn", "")) for a in scenes}

    def test_public_draw_functions_registered(self):
        reg = self.registered()
        for name in palette.ADOPTED:
            src = (Path(__file__).with_name(name + ".py")).read_text(encoding="utf-8")
            for fn in re.findall(r"^def ([a-z][a-z0-9_]*)\(", src, re.M):
                if fn in INTERFACE:
                    continue
                self.assertTrue((name, fn) in reg, f"{name}.{fn} chưa đăng ký library/objects.json — chạy library/atlas.py sau khi thêm")

    def test_no_raw_rgb_and_line_width(self):
        for name in palette.ADOPTED:
            src = (Path(__file__).with_name(name + ".py")).read_text(encoding="utf-8")
            self.assertNotRegex(src, r"set_source_rgba?\(\s*[0-9.]", f"{name}: màu số tay, dùng palette")
            for w in re.findall(r"set_line_width\(\s*([0-9.]+)\s*\)", src):
                self.assertLessEqual(float(w), 6, f"{name}: nét {w}px > 6")

    def test_atlas_thumbs_exist(self):
        for o in json.loads((ROOT / "library/objects.json").read_text())["objects"]:
            self.assertTrue((ROOT / o["thumb"]).exists(), o["id"] + " thiếu ảnh mẫu")


if __name__ == "__main__":
    unittest.main()
