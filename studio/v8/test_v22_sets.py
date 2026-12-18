import copy, json, unittest
from pathlib import Path
import v22_sets
from v22_sets import engine

ROOT = Path(__file__).resolve().parents[2]


def beat(spoken="Một câu thôi.", scene="v22_beach_flat", **cucla):
    a = dict(id="cucla", pose="front", x=380, y=1330, h=620); a.update(cucla)
    return dict(beat_id="b01", spoken=spoken, scene_ids=[scene], v22=dict(scene=scene, actors=[a, dict(id="bip", pose="bip_stand", x=800, y=1340, h=300)]))


class V22(unittest.TestCase):
    def ok(self, b): return engine.validate({"beats": [b]})

    def test_one_move_per_sentence(self):
        self.ok(beat(move="hop"))
        with self.assertRaisesRegex(ValueError, "tối đa 1 lần/câu"):
            self.ok(beat(move="hop", next="surprise"))
        self.ok(beat(spoken="Câu một. Câu hai.", move="hop", next="surprise"))

    def test_moves_settle_then_hold(self):
        for mv in engine.MOVES - {"hold"}:
            a = dict(id="cucla", pose="front", x=400, y=1300, move=mv, at=.1)
            end = [engine.motion(a, s, 5, 600) for s in (2.2, 3.4, 4.9)]
            self.assertEqual(end[0], end[1], mv); self.assertEqual(end[1], end[2], mv)

    def test_no_flip_no_unknown(self):
        with self.assertRaisesRegex(ValueError, "không lật"):
            self.ok(beat(flip=True))
        with self.assertRaisesRegex(ValueError, "chưa có pose"):
            self.ok(beat(pose="khong_co"))
        with self.assertRaisesRegex(ValueError, "chưa có bản 9:16"):
            self.ok(beat(scene="v22_shore_wide"))

    def test_bip_required(self):
        b = beat(); b["v22"]["actors"].pop()
        with self.assertRaisesRegex(ValueError, "cần Bíp"):
            self.ok(b)

    def test_every_asset_draws(self):
        import cairocffi as ca
        for n, r in engine.bank()["poses"].items():
            s = ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920)
            q = engine.actor(ca.Context(s), dict(id=r["actor"], pose=n, x=540, y=1300), 9, 9)
            self.assertGreater(q["box"][3] - q["box"][1], 60, n)
        for n, r in engine.bank()["backgrounds"].items():
            if r["native_aspect"] == "9:16": engine.plate(n)


if __name__ == "__main__":
    unittest.main()
