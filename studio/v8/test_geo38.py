from pathlib import Path
import json, unittest, tempfile
import director14, narration14, geo38
from tools import voice38


class TestGeo38(unittest.TestCase):
    def setUp(self):
        self.p = director14.read(str(Path(__file__).parent / "stories38/vach_da.json"))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.m = narration14.prepare(self.p, self.d)

    def test_names(self):
        cues = json.loads((self.d / "pronunciation.json").read_bytes())
        self.assertEqual(
            [c["beat_id"] for c in cues["cues"]], ["b02", "b06", "b11", "b20"]
        )
        self.assertEqual(self.m["request_attempts"], 0)
        self.assertNotEqual(self.m["style_sha256"], narration14.STYLE_SHA)
        self.p["beats"][1]["spoken"] = "Cục Lạc"
        with self.assertRaises(ValueError):
            narration14.prepare(self.p, self.d)

    def test_repair(self):
        src = self.d / "in.wav"
        data = bytes(range(256)) * 20
        voice38.write(src, data)
        patch = self.d / "patch.wav"
        voice38.write(patch, b"xx" * 80)
        cuts = {
            key: dict(start=i * 400, end=i * 400 + 100)
            for i, key in enumerate(["b02", "b06", "b11", "b20"])
        }
        cuts["b06"]["replacement"] = str(patch)
        out = self.d / "out"
        voice38.repair(self.d, src, cuts, out)
        self.assertEqual(
            voice38.read(out / "candidate_HOLD.wav"),
            data[:800] + b"xx" * 80 + bytes(40) + data[1000:],
        )
        self.assertEqual(voice38.read(src), data)
        for start in [50, 350]:
            cuts["b06"]["start"] = start
            cuts["b06"]["end"] = 400
            with self.assertRaises(ValueError):
                voice38.repair(self.d, src, cuts, self.d / "bad")

    def test_bed(self):
        self.assertEqual(self.p["frames"], 3120)
        self.assertLess(
            geo38.project(330, 154, 0, 1.43)[1], geo38.project(330, 154, 0, 0)[1] - 300
        )
