import json, unittest
from pathlib import Path
import numpy as np
from tools.finish33 import gain, tempo
from episode33 import dialogue, prepare


class Episode(unittest.TestCase):
    def test_film(self):
        root = Path(__file__).parent / "stories33"
        b = json.loads((root / "khung_long.json").read_text())["beats"]
        for x in b:
            x["performance"] = {}
        prepare(b)
        self.assertEqual(sum(round(x["seconds"] * 30) for x in b), 2370)
        self.assertIn(
            "\n\n".join(x["spoken"] for x in b), (root / "Kich_ban.md").read_text()
        )

    def test_reveal(self):
        b = dict(beat_id="b13", caption="ending")
        self.assertNotEqual(dialogue(b, 0.81)["caption"], "ending")
        self.assertEqual(dialogue(b, 0.83)["caption"], "ending")

    def test_voice_guard(self):
        self.assertEqual(tempo(79, 79), 1)
        with self.assertRaises(ValueError):
            tempo(68, 79)
        with self.assertRaises(ValueError):
            gain(np.zeros(32))
