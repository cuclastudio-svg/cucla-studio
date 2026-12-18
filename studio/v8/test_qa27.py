import unittest, json, tempfile
from unittest.mock import patch
from pathlib import Path
import cairocffi as ca
import continuity27 as C
from tools import qa27 as Q, studio14 as S
from director14 import read

SAMPLE = Q.ROOT / "topics14/quen_vi.json"


def frame(value):
    surf = ca.ImageSurface(ca.FORMAT_RGB24, 8, 8)
    ctx = ca.Context(surf)
    ctx.set_source_rgb(value / 10, 0, 0)
    ctx.paint()
    return surf


class Continuity(unittest.TestCase):
    def sequence(self, values, hold=None):
        b = dict(beat_id="b01", start_frame=0, end_exclusive=len(values), still24=hold)
        seq = C.Sequence(b)
        for i, v in enumerate(values):
            seq.add(i, frame(v))
        return seq.finish()

    def test_single_duplicate(self):
        with self.assertRaisesRegex(ValueError, "b01.*at 2"):
            self.sequence([0, 1, 1, 2])

    def test_hold(self):
        cue = dict(start=1, stop=4)
        self.assertEqual(self.sequence([0, 1, 1, 1, 2], cue)["held_frames"], 3)
        for vals in ([0, 1, 1, 1, 1], [0, 1, 2, 1, 2], [1, 1, 1, 1, 2]):
            with self.assertRaises(ValueError):
                self.sequence(vals, cue)

    def test_cut(self):
        a = self.sequence([0, 1])
        C.boundaries([a, self.sequence([2, 3])])
        with self.assertRaisesRegex(ValueError, "b02"):
            C.boundaries([a, dict(self.sequence([1, 2]), beat_id="b02")])

    def test_pair_clock(self):
        a = read(SAMPLE)
        b = read(SAMPLE, "long")
        self.assertEqual(Q.clock(a), Q.clock(b))
        b["beats"][0]["caption"] += "?"
        self.assertNotEqual(Q.clock(a), Q.clock(b))

    def test_missing_pair(self):
        with self.assertRaisesRegex(ValueError, "incomplete pair"):
            Q.Matrix([SAMPLE]).report()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            Q.Matrix([SAMPLE, SAMPLE])

    def test_changed_input(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "story.json"
            p.write_bytes(SAMPLE.read_bytes())
            m = Q.Matrix([p])
            p.write_text("{}")
            with self.assertRaisesRegex(ValueError, "source changed"):
                m.report()

    def test_failed_run(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "report.json"
            p.write_text('{"previous":true}')
            with patch.object(S, "verify", side_effect=ValueError("test failure")):
                with self.assertRaisesRegex(ValueError, "test failure"):
                    Q.run([SAMPLE], 1, p)
            self.assertTrue(json.loads(p.read_text())["incomplete"])

    def test_reject_overwrite(self):
        with self.assertRaisesRegex(ValueError, "separate JSON"):
            Q.run([SAMPLE], 1, SAMPLE)


class Batch(unittest.TestCase):
    def test_bad_second_audit_keeps_first_episode(self):
        from contextlib import ExitStack
        from concurrent.futures import Future

        def fake_submit(fn, args):
            result = Future()
            p, j, *rest = args
            if fn is S.score:
                result.set_result(("audio.wav", "token"))
            else:
                result.set_result(dict(clip=str(j) + ".mp4", first27="a", last27="b"))
            return result

        def fake_mux(pic, audio, out):
            out.write_bytes(b"simulation")

        with tempfile.TemporaryDirectory() as t, ExitStack() as stack:
            out = Path(t)
            first = out / "quen_vi" / "film.mp4"
            first.parent.mkdir()
            first.write_bytes(b"original")
            pool = stack.enter_context(patch.object(S, "ProcessPoolExecutor"))
            pool.return_value.__enter__.return_value.submit.side_effect = fake_submit
            stack.enter_context(patch.object(S.subprocess, "run"))
            stack.enter_context(patch.object(S.mixdesk10, "mux", side_effect=fake_mux))
            stack.enter_context(patch.object(S.review26, "finish", return_value={}))
            stack.enter_context(
                patch.object(
                    S.audit14,
                    "audit",
                    side_effect=[dict(errors=[]), dict(errors=["second audit"])],
                )
            )
            with self.assertRaisesRegex(ValueError, "second audit"):
                S.run([SAMPLE, SAMPLE.with_name("banh_mi.json")], out, 1)
            self.assertEqual(first.read_bytes(), b"original")
            self.assertFalse((out / "banh_mi").exists())
