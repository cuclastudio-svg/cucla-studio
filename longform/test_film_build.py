"""Phim dài (thời lượng ở đây là ước tính chưa có giọng thật, thường ngắn hơn bản dựng 1–2 phút): mọi kịch bản phim phải đọc được, hình chèn có thật, mọi đoạn chữ có chỗ đặt. Chạy: python -m unittest longform.test_film_build"""
import json, unittest
from pathlib import Path

from longform import build as B, film as F, inserts as I

FILMS = sorted((B.ROOT / "series").glob("*/phim/*.txt"))


class Film(unittest.TestCase):
    def test_films(self):
        for p in FILMS:
            d = json.loads(p.with_suffix(".json").read_text(encoding="utf-8")); f = F.read(p); f["next"] = d.get("next", ""); B.timeline(f); self.assertTrue(480 <= f["frames"] / 30 <= 1200 and d["distribution"]["yt_title"]); self.assertNotIn("bip", F.voice_lines(f))
            w = B.Painter(f)
            for j, s in enumerate(f["shots"]):
                n = str(s["opt"].get("insert") or ""); self.assertTrue(not n or n.startswith("overview") or n in I.REG, n)
                for k in range(0, s["n"], 60):
                    w.frame(j, k)


if __name__ == "__main__":
    unittest.main()
