"""An unseen fictional story, using only portable verbs and existing sets."""

import unittest
from director14 import direct
import presence15
from tools import studio14


def story():
    # Two train journeys, a change of scale, and no prop-specific action hints.
    shots = [
        ("market", "hook", "CHIẾC CHÌA", "ĐÂU RỒI?", "Cục Lạ quên chìa khóa!"),
        ("tram", "setup", "LÊN TÀU", "ĐI TÌM", "Có khi rơi trên ghế."),
        ("orbit", "turn", "KHOAN ĐÃ", "ĐI XA QUÁ!", "Úi da, tới tận đây rồi!"),
        ("ridge", "detail", "CÓ GÌ", "LẤP LÁNH?", "Thử nhìn kỹ xem."),
        ("tram", "explain", "NGHĨ THỬ", "XEM NÀO", "Mình đã tìm ở đâu rồi?"),
        ("market", "payoff", "THÌ RA", "TRONG TÚI", "Túi quần bên trái!"),
    ]
    return dict(
        slug="chiec_chia",
        title="Chiếc chìa ở đâu?",
        mood="comedy",
        sources=["Truyện hư cấu của Cục Lạ Studio"],
        beats=[
            dict(place=p, role=r, copy=[a, b], caption=line, spoken=line, seconds=1.5)
            for p, r, a, b, line in shots
        ],
    )


class Portable(unittest.TestCase):
    def test_new_story_both_formats(self):
        for fmt in ("short", "long"):
            plan = direct(story(), fmt)
            self.assertEqual(
                set(b["place"] for b in plan["beats"]),
                {"tram", "ridge", "market", "orbit"},
            )
            self.assertTrue(all(b["inferred_action"] for b in plan["beats"]))
            self.assertEqual(plan["beats"][-1]["action"], "joke")
            self.assertIn("whip", [b["transition"] for b in plan["beats"]])
            rows = [studio14.visit(plan, i) for i in range(len(plan["beats"]))]
            self.assertEqual(presence15.validate(plan, rows), 270)
            self.assertEqual(sum(r["optical_frames"] for r in rows), 270)


if __name__ == "__main__":
    unittest.main()
