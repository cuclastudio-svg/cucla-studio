"""Visibility gates run offline. Negative tests use in-memory still layers."""

import hashlib, json, tempfile, unittest
from unittest.mock import patch
from pathlib import Path
import cairocffi as ca
import director14 as D, stage14 as S, presence15 as P
from tools import audit14, studio14


def canvas():
    return ca.ImageSurface(ca.FORMAT_ARGB32, 1080, 1920)


def synthetic():
    doc = json.loads((D.STORIES / "quen_vi.json").read_text())
    doc["beats"] = doc["beats"][:1]
    return D.direct(doc)


def actor_fixture():
    b = synthetic()["beats"][0]
    return P.direct_actor(ca.Context(canvas()), b, 0.2, 0.4, 389, 1220, 545, 0, 1)


class Presence(unittest.TestCase):
    def test_every_beat_boundary_both_formats(self):
        for path in sorted(D.STORIES.glob("*.json")):
            for fmt in P.CANVAS:
                plan = D.read(path, fmt)
                for i, b in enumerate(plan["beats"]):
                    for f in {b["start_frame"], b["hit_frame"], b["end_exclusive"] - 1}:
                        with self.subTest(shot=(path.name, fmt, i, f)):
                            s, q = S.frame(plan, i, f)
                            self.assertEqual(
                                (s.get_width(), s.get_height()), P.CANVAS[fmt]
                            )
                            self.assertIn(q["grip"], (1, 2))
                            self.assertGreaterEqual(q["presence"]["face_r"], P.MIN_FACE)
                            self.assertGreaterEqual(q["presence"]["grip_r"], P.MIN_GRIP)

    def test_v14_opt_out_is_rejected(self):
        p = synthetic()
        p["beats"][0]["pose"] = None
        with self.assertRaises(ValueError):
            S.frame(p, 0, 0)

    def test_watermark_does_not_count(self):
        p = synthetic()
        with patch.object(P.Actor, "paint", lambda self, c: None):
            with self.assertRaisesRegex(ValueError, "missing in composite"):
                S.frame(p, 0, 1)

    def test_no_grip_is_rejected(self):
        actor = actor_fixture()
        actor.grip = 0
        with self.assertRaises(ValueError):
            actor.inspect(canvas())

    def test_occlusion_and_blank_layers_fail(self):
        actor = actor_fixture()
        actor.inspect(canvas())
        for key in ("face", "grip"):
            overlay = canvas()
            c = ca.Context(overlay)
            x, y, r = actor.anchors[key]
            ox, oy = actor.xy
            c.arc(x + ox, y + oy, r, 0, 6.29)
            c.set_source_rgb(0.1, 0.1, 0.1)
            c.fill()
            with self.assertRaisesRegex(ValueError, "Occluded"):
                actor.inspect(overlay)
        actor.layer = ca.ImageSurface(
            ca.FORMAT_ARGB32, actor.layer.get_width(), actor.layer.get_height()
        )
        with self.assertRaises(ValueError):
            actor.inspect(canvas())

    def test_gaps_and_duplicates(self):
        p = synthetic()
        e = P.Evidence(p["beats"][0])
        _, q = S.frame(p, 0, 0)
        e.add(0, q)
        with self.assertRaises(ValueError):
            e.add(0, q)
        with self.assertRaises(ValueError):
            e.add(2, q)
        with self.assertRaises(ValueError):
            e.finish()

    def test_retime_with_eye_and_hand_anchors(self):
        p = synthetic()
        b = p["beats"][0]
        self.assertEqual(round(b["performance"]["duration"] * 30), p["frames"])
        self.assertEqual(round(b["performance"]["hit"] * p["frames"]), b["hit_frame"])
        for pose in S.presence15.player14.PEAK:
            b["pose"] = pose
            for lean in [-17, 20]:
                a = P.direct_actor(
                    ca.Context(canvas()), b, 0.43, 0.7, 330, 1260, 490, lean, 1
                )
                a.inspect(canvas())

    def test_no_encode_and_bound_report(self):
        p = synthetic()
        with patch("subprocess.Popen", side_effect=AssertionError), patch.object(
            studio14.sound14, "build", side_effect=AssertionError
        ), patch.object(studio14.narration14, "prepare", side_effect=AssertionError):
            row = studio14.visit(p, 0)
        self.assertEqual(P.validate(p, [row]), p["frames"])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            film = d / "fixture.bin"
            film.write_bytes(b"test digest, no encoded video")
            path = d / "plan.json"
            studio14.write(path, p)
            evidence = dict(
                policy=P.VERSION,
                rows=[row],
                video_sha256=hashlib.sha256(film.read_bytes()).hexdigest(),
                plan_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            )
            studio14.write(d / "visual.json", evidence)
            self.assertEqual(audit14.lead_report(film), p["frames"])
            row["lead_frames"] -= 1
            studio14.write(d / "visual.json", evidence)
            with self.assertRaises(ValueError):
                audit14.lead_report(film)
            row["lead_frames"] += 1
            studio14.write(d / "visual.json", evidence)
            film.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Film changed"):
                audit14.lead_report(film)
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "Plan changed"):
                audit14.lead_report(film)

    def test_clock_and_voice_shared_across_formats(self):
        for path in D.STORIES.glob("*.json"):
            short, wide = (D.read(path, f) for f in ["short", "long"])
            self.assertEqual(short["frames"], wide["frames"])

            def key(plan):
                return studio14.narration14.elio(
                    "\n".join(b["spoken"] for b in plan["beats"])
                )[1]

            self.assertEqual(key(short), key(wide))
            self.assertEqual(
                [b["hit_frame"] for b in short["beats"]],
                [b["hit_frame"] for b in wide["beats"]],
            )


if __name__ == "__main__":
    unittest.main()
