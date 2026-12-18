import unittest
import director14, stage14, presence15


class Morning(unittest.TestCase):
    def test_street(self):
        plan = director14.read("stories33/khung_long.json")
        for i in (0, 1, 2, 5, 7, 12):
            b = plan["beats"][i]
            self.assertTrue(b["wide34"])
            for f in [b["start_frame"], b["end_exclusive"] - 1]:
                surface, q = stage14.frame(plan, i, f)
                x, y, r, d = q["presence"]["box"]
                self.assertLess(d - y, 245 if i < 2 else 365)
                self.assertEqual(q["presence"]["occluded"], 0)
                blue, green, red = bytes(
                    surface.get_data()[
                        4 * (1080 * 85 + 522) : 4 * (1080 * 85 + 522) + 3
                    ]
                )
                self.assertTrue(blue > green > red and green > 135)

    def test_standard(self):
        self.assertEqual(presence15.limits(False), (325, 34000, 23, 9))
