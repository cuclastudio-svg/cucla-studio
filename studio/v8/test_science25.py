import json, math, unittest, tempfile
from pathlib import Path
import director14, science25, action22, stage14
from tools import studio14

story = Path(__file__).parent / "stories25/pendulum.json"


class Science(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(story.read_text())

    def test_evidence(self):
        p = director14.batch([story], "short")[0]
        self.assertEqual(p["evidence25"]["ledger"]["b07"]["evidence"], [0])
        self.assertEqual(p["status"], "HOLD")
        self.assertIsNone(p["voice"])

    def test_edit(self):
        for key in ("spoken", "caption", "copy"):
            d = json.loads(story.read_text())
            d["beats"][-1][key] += ["sai"] if key == "copy" else " gấp bốn"
            with self.assertRaisesRegex(ValueError, "script changed"):
                science25.review(d)

    def test_sources(self):
        self.data["beats"][2]["claim"]["sources"] = []
        with self.assertRaisesRegex(ValueError, "missing source"):
            science25.review(self.data)

    def test_bad_dependencies(self):
        for p in ("b01", "b02", "b07", "b99"):
            self.data["beats"][-1]["claim"]["based_on"] = [p]
            with self.assertRaisesRegex(ValueError, "premise"):
                science25.review(self.data)

    def test_model(self):
        for key, value in (
            ("gravity", 0),
            ("degrees", 30),
            ("lengths_m", [1, float("nan")]),
            ("period_ratio", 4),
        ):
            d = json.loads(story.read_text())
            d["science"]["experiment"][key] = value
            with self.assertRaisesRegex(
                ValueError, "SI parameters|drawing scale|period ratio"
            ):
                science25.review(d)

    def test_caption(self):
        self.data["beats"][4]["caption"] = "4 giây"
        with self.assertRaisesRegex(ValueError, "trial caption"):
            science25.review(self.data)

    def test_motion(self):
        for fmt in ("short", "long"):
            a, b = director14.direct(self.data, fmt)["beats"][3:5]
            for row, expected in [(a, 1.003), (b, 2.006)]:
                self.assertNotIn("still24", row)
                self.assertEqual(stage14.camera(row, 0.4), (1, 0, 0, 0))
                model = action22.sample(row, 0.5)["experiment"]
                self.assertAlmostEqual(model["period"], expected, places=3)
                x, y = action22.bob(0, model)
                self.assertAlmostEqual(
                    action22.bob(expected / 2, model)[0], -x, places=4
                )
                self.assertAlmostEqual(action22.bob(model["period"], model)[0], x)
            self.assertEqual(b["pendulum25"]["length"], 4 * a["pendulum25"]["length"])

    def test_short_trial(self):
        self.data["beats"][4]["hit"] = 0.7
        self.data["science"]["review_hash"] = science25.digest(self.data)
        with self.assertRaisesRegex(ValueError, "incomplete swing"):
            director14.direct(self.data)

    def test_unreviewed(self):
        path = story.parent.parent / "stories22/ice.json"
        self.assertEqual(director14.read(path)["evidence25"]["status"], "unreviewed")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            with self.assertRaisesRegex(ValueError, "requires evidence"):
                studio14.run([path], out, 1)
            self.assertFalse(out.exists())
