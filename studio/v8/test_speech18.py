import unittest, json
import director14 as D, speech18 as S, sound14, narration14
from tools import studio14


def fixture():
    data = json.loads((D.STORIES / "quen_vi.json").read_bytes())
    p = D.direct(data)
    rows = {}
    for b in p["beats"]:
        t = b["start_frame"] / 30 + 0.15
        rows[b["beat_id"]] = [
            [w, t + i * 0.24, t + i * 0.24 + 0.18]
            for i, w in enumerate(S.tokens(b["spoken"]))
        ]
    data["speech_timing"] = dict(
        source="fixture", script_sha256=S.fingerprint(p["beats"]), words=rows
    )
    return data


class Speech(unittest.TestCase):
    def test_clock(self):
        for fmt in ("short", "long"):
            data = fixture()
            p = D.direct(data, fmt)
            b = p["beats"][2]
            self.assertEqual(b["delivery"]["focus_word"], 4)
            self.assertEqual(
                b["hit_frame"], round(data["speech_timing"]["words"]["b03"][4][1] * 30)
            )
            self.assertAlmostEqual(b["performance"]["hit"], b["hit"])
            _, log = sound14.build(p)
            self.assertGreater(log["speech_duck_samples"], 0)
            self.assertEqual(log["events"][2]["frame"], b["hit_frame"])
            self.assertIsNone(log["voice"])
            self.assertEqual(studio14.visit(p, 2)["lead_frames"], 66)

    def test_priority(self):
        d = fixture()
        b = d["beats"][2]
        b["hit"] = 0.2
        self.assertEqual(D.direct(d)["beats"][2]["hit"], 0.2)
        b["focus_word"] = 5
        self.assertNotEqual(D.direct(d)["beats"][2]["hit"], 0.2)
        del d["speech_timing"]
        self.assertEqual(D.direct(d)["beats"][2]["hit"], 0.2)

    def test_reject(self):
        for field, value in [(0, "sai"), (1, -1), (1, float("nan")), (2, 9)]:
            d = fixture()
            d["speech_timing"]["words"]["b01"][0][field] = value
            with self.assertRaises(ValueError):
                D.direct(d)
        d = fixture()
        d["beats"][0]["spoken"] = "Khác rồi."
        with self.assertRaises(ValueError):
            D.direct(d)
