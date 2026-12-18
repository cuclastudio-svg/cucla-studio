"""Regression tests. No network, no speech synthesis, no output outside temp."""

import json, unittest, tempfile
from pathlib import Path

import numpy as np
import director14 as director, stage14, sound14, narration14


def source(name):
    return json.loads((director.STORIES / (name + ".json")).read_bytes())


class Studio14(unittest.TestCase):
    def test_three_stories(self):
        for name, count in [("quan_tinh", 570), ("nhat_thuc", 654), ("banh_mi", 627)]:
            p = director.direct(source(name))
            self.assertEqual(p["frames"], count)
            self.assertIsNone(p["voice"])
            self.assertFalse(p["publish"])
            self.assertEqual(p["status"], "HOLD")
            for j, b in enumerate(p["beats"]):
                s, log = stage14.frame(p, j, b["hit_frame"])
                self.assertIn(log["grip"], (1, 2))
                self.assertEqual(s.get_width(), 1080)
                self.assertEqual(s.get_height(), 1920)

    def test_json_only_new_subject(self):
        data = dict(
            slug="new_story",
            title="Đi một vòng",
            mood="comedy",
            sources=["fiction"],
            beats=[
                dict(
                    role=r,
                    place=p,
                    seconds=1.8,
                    copy=["ĐI MỘT VÒNG", "LẠI VỀ ĐÂY"],
                    caption="Đi đâu thế?",
                    spoken="Đi đâu thế?",
                )
                for r, p in [("hook", "market"), ("turn", "tram"), ("payoff", "ridge")]
            ],
        )
        plan = director.direct(data)
        self.assertEqual([b["pose"] for b in plan["beats"]], ["shock", "idea", "tug"])
        self.assertEqual(
            [b["transition"] for b in plan["beats"]], ["open", "whip", "whip"]
        )
        self.assertEqual(
            [b["sound"] for b in plan["beats"]], ["paper", "brake", "reveal"]
        )
        mix, cues = sound14.build(plan)
        self.assertEqual(len(mix), plan["frames"] * 1600)
        for j, b in enumerate(plan["beats"]):
            stage14.frame(plan, j, b["hit_frame"])
            self.assertEqual(b["hit_frame"], cues["events"][j]["frame"])

    def test_no_direction_fields(self):
        story = source("quen_vi")
        for beat in story["beats"]:
            self.assertFalse(
                {"pose", "action", "hit", "sound", "motion", "energy"} & beat.keys()
            )
        p = director.direct(story)
        self.assertEqual(
            [b["pose"] for b in p["beats"]], ["hungry", "point", "shock", "tug"]
        )
        self.assertTrue(all(b["inferred_action"] for b in p["beats"]))
        story["beats"][0]["action"] = "present"
        self.assertEqual(director.direct(story)["beats"][0]["pose"], "point")

    def test_rename_has_no_side_effect(self):
        x = source("banh_mi")
        p = director.direct(x)
        x["slug"] = "case_other"
        x["title"] = "Tên khác"
        self.assertEqual(p["beats"], director.direct(x)["beats"])

    def test_duration_changes_track_and_hits(self):
        x = source("quan_tinh")
        x["beats"] = x["beats"][:3]
        p = director.direct(x)
        x["beats"][1]["seconds"] += 0.5
        q = director.direct(x)
        a, c = sound14.build(p)
        b, d = sound14.build(q)
        self.assertEqual(len(b) - len(a), 24000)
        self.assertEqual(d["events"][2]["frame"] - c["events"][2]["frame"], 15)
        self.assertAlmostEqual(d["music"][2]["start"] - c["music"][2]["start"], 0.5)
        self.assertEqual(c["music"][0], d["music"][0])
        self.assertTrue(np.isfinite(a).all())

    def test_recording_identity(self):
        x = source("nhat_thuc")
        with tempfile.TemporaryDirectory() as root:

            def key():
                m = narration14.prepare(director.direct(x), Path(root))
                self.assertEqual(m["request_attempts"], 0)
                self.assertFalse(m["aligned"])
                self.assertIsNone(m["raw_audio_sha256"])
                return m["request_key"]

            k = key()
            x["beats"][0]["copy"][0] = "NHỎ XÍU"
            x["beats"][1]["seconds"] += 0.5
            self.assertEqual(k, key())
            x["beats"][0]["spoken"] = "Mặt Trăng bé thế cơ mà?"
            self.assertNotEqual(k, key())

    def test_invalid_inputs_fail_closed(self):
        for field, v in [
            ("energy", -1),
            ("hit", 1.1),
            ("place", "unknown"),
            ("action", "missing"),
            ("seconds", 0),
            ("caption", ""),
        ]:
            x = source("banh_mi")
            x["beats"][0][field] = v
            with self.assertRaises(ValueError):
                director.direct(x)

    def test_solar_cut_and_impact(self):
        p = director.direct(source("nhat_thuc"))
        self.assertEqual(p["beats"][1]["transition"], "match")
        self.assertEqual(p["beats"][4]["transition"], "match")
        p = director.direct(source("quan_tinh"))
        self.assertEqual(p["beats"][2]["transition"], "impact")
        self.assertEqual(p["beats"][3]["transition"], "dive")
        self.assertLess(stage14.camera(p["beats"][3], 0.3)[0], 1.2)


if __name__ == "__main__":
    unittest.main()
