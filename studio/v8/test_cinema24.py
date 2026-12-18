from pathlib import Path
import unittest, json
from unittest.mock import patch
import numpy as np
import cairocffi as ca
import director14 as D, stage14 as S, sound14, score13, cinema24 as C
from tools import studio14

ROOT = Path(__file__).parent


def wallet():
    return json.loads((ROOT / "topics14/quen_vi.json").read_bytes())


class Cinema(unittest.TestCase):
    def test_pixels(self):
        for fmt, n in [("short", 8), ("long", 11)]:
            plan = D.direct(wallet(), fmt)
            b = plan["beats"][2]
            c = b["still24"]
            self.assertEqual(c["stop"] - c["start"], n)
            self.assertEqual(studio14.visit(plan, 2)["held_frames"], n)
            frames = [
                C.clock(b, f)[0] for f in range(b["start_frame"], b["end_exclusive"])
            ]
            self.assertLess(max(np.diff(frames)), 1.8)
            self.assertEqual(sum(np.diff(frames) == 0), n - 1)
            self.assertEqual(frames[-1], b["end_exclusive"] - 1)

    def test_color(self):
        s = ca.ImageSurface(ca.FORMAT_ARGB32, 12, 12)
        pen = ca.Context(s)
        pen.set_source_rgba(1, 0.25, 0, 0.5)
        pen.paint()
        C.grey(s)
        a = np.frombuffer(s.get_data(), np.uint8).reshape(-1, 4)
        self.assertTrue((a[:, 3] == 128).all())
        self.assertTrue((a[:, :3] == a[:, 0:1]).all())
        p = D.direct(wallet())
        s, q = S.frame(p, 2, p["beats"][2]["still24"]["start"])
        x, y, r, d = q["presence"]["box"]
        actor = np.frombuffer(s.get_data(), np.uint8).reshape(1920, 1080, 4)[
            y:d, x:r, :3
        ]
        self.assertGreater(np.count_nonzero(np.ptp(actor, axis=2) > 120), 2000)

    def test_music(self):
        for fmt in ("short", "long"):
            p = D.direct(wallet(), fmt)
            c = p["beats"][2]["still24"]
            with patch.object(score13, "combine", wraps=score13.combine) as mix:
                y, log = sound14.build(p)
                music = mix.call_args.args[0]
                a, z = c["start"] * 1600, c["stop"] * 1600
                self.assertFalse(music[a:z].any())
                self.assertTrue(music[z : z + 4800].any())
                self.assertTrue(y[a:z].any())
                self.assertEqual(len(y), p["frames"] * 1600)
                self.assertEqual(
                    [e["frame"] for e in log["events"]],
                    [b["hit_frame"] for b in p["beats"]],
                )

    def test_protection(self):
        d = wallet()
        d["beats"][2]["freeze"] = "off"
        self.assertFalse(any("still24" in b for b in D.direct(d)["beats"]))
        d["beats"][2].update(freeze="on", hit=0.95)
        with self.assertRaises(ValueError):
            D.direct(d)
        for f in (
            "stories22/ice.json",
            "topics14/nhat_thuc.json",
            "topics14/quan_tinh.json",
        ):
            self.assertFalse(any("still24" in b for b in D.read(ROOT / f)["beats"]))

    def test_transition_pairs(self):
        p = D.read(ROOT / "stories21/sau_canh.json")
        rows = p["beats"]
        self.assertTrue(any(b["transition"] == "match" for b in rows))
        self.assertEqual(sum("still24" in b for b in rows), 1)
        for a, b in zip(rows, rows[1:]):
            self.assertEqual(a["exit"], b["transition"])
