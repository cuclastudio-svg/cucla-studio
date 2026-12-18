import unittest, cairocffi as cairo
import cast_v3 as cv


class CastV3(unittest.TestCase):
    def test_every_action_renders_with_uniform_scale(self):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 320, 320)
        c = cairo.Context(s)
        for cid, acts in cv.SPEC["per_character"].items():
            for a in acts:
                for u in (0, .5, 1):
                    dx, dy, rot, sc, _ = cv.pose(cid, a, u, u * 3)
                    self.assertLess(abs(rot), 12)
                    self.assertTrue(.9 < sc < 1.1)
                    cv.draw(c, cid, a, u, 160, 300, 200, t=u * 3)

    def test_unknown_action_holds(self):
        with self.assertRaises(ValueError):
            cv.pose("lam", "moonwalk", .5)


if __name__ == "__main__":
    unittest.main()
