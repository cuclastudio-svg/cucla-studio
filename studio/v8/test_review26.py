import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import audio26, review26 as R, science25, cinema24, director14, narration14, sound14

ROOT = Path(__file__).parent
STORY = ROOT / "stories25/pendulum.json"
WALLET = ROOT / "topics14/quen_vi.json"


class Review(unittest.TestCase):
    def test_missing_trial(self):
        doc = json.loads(STORY.read_bytes())
        doc["beats"][-1]["claim"]["based_on"] = ["b04"]
        doc["science"]["review_hash"] = science25.digest(doc)
        with self.assertRaisesRegex(ValueError, "both trials"):
            director14.direct(doc)

    def test_measurement(self):
        p = director14.read(STORY)
        R.preflight(p)
        for b in p["beats"][3:5]:
            self.assertEqual(
                (b["transition"], b["exit"], b["motion"]), ("cut", "cut", "hold")
            )
        p["beats"][4]["transition"] = "dive"
        with self.assertRaisesRegex(ValueError, "b04 cut continuity.*b05 measurement"):
            R.preflight(p)

    def test_hold_boundaries(self):
        b = dict(start_frame=50, end_exclusive=150, transition="settle", exit="dive")
        self.assertTrue(cinema24.clear_window(b, 75, 132))
        self.assertFalse(cinema24.clear_window(b, 74, 132))
        self.assertFalse(cinema24.clear_window(b, 75, 133))

    def test_bad_voice(self):
        p = director14.read(STORY)
        with tempfile.TemporaryDirectory() as t:
            narration14.prepare(p, t)
            self.assertEqual(R.voice(p, t), R.preflight(p))
            (Path(t) / "expression_map.json").write_text("[]")
            with self.assertRaisesRegex(ValueError, "changed expression"):
                R.voice(p, t)

    def test_word_clock(self):
        p = director14.read(STORY)
        p["beats"][0]["delivery"].update(
            clock="word", focus_word=0, intervals=[[0, 0.2]]
        )
        with self.assertRaisesRegex(ValueError, "word clock"):
            R.preflight(p)

    def test_missing_evidence(self):
        p = director14.read(STORY)
        del p["evidence25"]["ledger"]["b04"]
        with self.assertRaisesRegex(ValueError, "b04 evidence"):
            R.preflight(p)

    def test_signatures(self):
        p = director14.read(WALLET)
        token = R.preflight(p)
        with self.assertRaisesRegex(ValueError, "stale audio"):
            R.finish(p, [], R.preflight(director14.read(WALLET, "long")), token)
        rows = [
            dict(held_frames=0, most_covered_frame=b["start_frame"], plan26=token)
            for b in p["beats"]
        ]
        with patch.object(R.presence15, "validate", return_value=p["frames"]):
            with self.assertRaisesRegex(ValueError, "hold b03"):
                R.finish(p, rows, token, token)
            rows[2]["held_frames"] = 8
            rows[1]["plan26"] = "old"
            with self.assertRaisesRegex(ValueError, "hold b02"):
                R.finish(p, rows, token, token)

    def test_audio(self):
        p = director14.read(WALLET)
        m, r = sound14.build(p)
        self.assertEqual(audio26.check(p, m, r), [])
        r["events"][0]["frame"] += 1
        r["rests"] = []
        hold = p["beats"][2]["still24"]
        m[hold["start"] * 1600 : hold["stop"] * 1600] = 0
        errors = " ".join(audio26.check(p, m, r))
        for key in ("b01 SFX", "b03 freeze missing", "b03 freeze lost"):
            self.assertIn(key, errors)
