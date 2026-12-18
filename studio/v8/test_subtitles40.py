from pathlib import Path
import json
import unittest
from unittest.mock import Mock
import subtitles40 as subs


class TestElioCaptions(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).parent / "stories38"
        self.path = root / "vach_da.sub.json"
        self.plan = json.loads((root / "vach_da.json").read_bytes())
        self.plan.update(fps=30, frames=2976)
        meta = json.loads((root / "recording/alignment.json").read_bytes())
        self.assertEqual(meta["wav_sha256"], subs.TAKE)
        cuts = [round(t * 30) for t in meta["cuts"]]
        for beat, a, z in zip(self.plan["beats"], cuts[:-1], cuts[1:], strict=True):
            beat.update(start_frame=a, end_exclusive=z, beat_id=f"b{cuts.index(a)+1:02}")

    def test_audio_clock_and_silence(self):
        p = subs.attach(self.plan, self.path, subs.TAKE)
        first, fifth = p["beats"][0], p["beats"][4]
        self.assertEqual(subs.at(first, 0), "Nếu khủng long vẫn còn tồn tại,")
        self.assertEqual(subs.at(first, 61), "chúng có thể leo tường không?")
        self.assertEqual(subs.at(first, 113), "")
        self.assertEqual(subs.at(fifth, 613), "vẫn tiếp tục đi lên")
        self.assertEqual(subs.at(self.plan["beats"][0], 0), "")
        self.assertEqual(subs.srt(p).count("-->"), 75)
        self.assertNotIn("Chuyện gì đã xảy ra?", subs.srt(p))

    def test_reject_unrelated_text_or_take(self):
        with self.assertRaises(ValueError):
            subs.attach(self.plan, self.path, "other")
        for row in ([0, 61, "Chuyện gì đã xảy ra?"], [0, 65, "Nếu khủng long vẫn còn tồn tại,"]):
            cues = json.loads(self.path.read_bytes())
            cues[0] = row
            path = Mock()
            path.read_bytes.return_value = json.dumps(cues).encode()
            with self.assertRaises(ValueError):
                subs.attach(self.plan, path, subs.TAKE)
