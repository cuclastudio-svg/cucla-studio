"""Chặn mã màu hex viết tay ngoài palette.py trong các module đã dùng bảng màu chung."""
import re
import unittest
from pathlib import Path
import palette


class PaletteTest(unittest.TestCase):
    def test_adopted_modules_use_palette_only(self):
        allowed = palette.all_colors()
        for name in palette.ADOPTED:
            if name == "palette":
                continue
            src = Path(__file__).with_name(name + ".py").read_text(encoding="utf-8")
            stray = set(re.findall(r"""['"]([0-9A-Fa-f]{6})['"]""", src))
            self.assertFalse(stray - allowed, f"{name}: màu ngoài bảng {sorted(stray - allowed)} — thêm vào palette.py hoặc dùng palette.haze/shade")

    def test_haze_moves_toward_sky(self):
        far = palette.haze(palette.LEAF_DARK, 1.0)
        self.assertNotEqual(far, palette.LEAF_DARK)
        self.assertEqual(palette.haze(palette.LEAF_DARK, 0.0), palette.LEAF_DARK)


if __name__ == "__main__":
    unittest.main()
