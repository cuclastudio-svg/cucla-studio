"""Regression checks and evidence binding for the editorial cut."""

import sys, unittest, json, hashlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import board, render, ink

OUT = Path(sys.argv.pop(1))


class TestV81(unittest.TestCase):
    def test_glyphs(self):
        for face in ink.FONTS:
            for s in [
                "BẤC NẾN ĐÃ NGUỘI",
                "Nếu bấc nến đã nguội,",
                "CỤC LẠ",
                "N₂",
                "GIẢM ≈ 21%",
            ]:
                mask, w, h, size = ink.mask(s, 54, face, 810)
                self.assertGreaterEqual(size, 38)

    def test_fonts_locked(self):
        self.assertEqual(
            {v[0].split("-")[0] for v in ink.FONTS.values()},
            {"Inter", "MaisonNeueExtended"},
        )
        with self.assertRaises(ValueError):
            ink.mask(chr(0x10FFFF), 50)

    def test_layout(self):
        for f in board.FORMATS:
            frames = json.loads((OUT / f / "boxes.json").read_text())
            self.assertEqual(len(frames), 2100)
            for row in frames:
                self.assertEqual(
                    set(row),
                    {
                        "chapter",
                        "brand",
                        "title",
                        "punch",
                        "mascot",
                        "line1",
                        "line2",
                        "art",
                    },
                )
                board.check(f, row)

    def test_faults(self):
        for f in board.FORMATS:
            with self.assertRaises(ValueError):
                board.check(f, dict(a=[130, 240, 280, 480], b=[200, 420, 290, 530]))
            with self.assertRaises(ValueError):
                board.check(f, dict(a=[0, 0, 5, 6]))

    def test_sky(self):
        for i in (1, 10):

            def bg(k, t):
                s = ink.ca.ImageSurface(ink.ca.FORMAT_RGB24, 1080, 1920)
                board.world.draw(ink.ca.Context(s), k, t, 1080, 1920, 527, 885)
                return hashlib.sha256(s.get_data()).hexdigest()

            self.assertEqual(bg(i - 1, board.STORY[i - 1][1]), bg(i, 0))
            self.assertNotEqual(bg(i, 0), bg(i, 2))

    def test_artifacts(self):
        m = json.loads((OUT / "manifest.json").read_text())
        self.assertEqual(m["source"], render.source())
        self.assertEqual(m["audio"], render.sha(OUT / "mix.wav"))
        self.assertFalse(m["publish"])
        self.assertEqual(m["status"], "HOLD")
        for f in board.FORMATS:
            report = json.loads((OUT / f / "qc.json").read_text())
            self.assertEqual(report["sha256"], render.sha(OUT / report["file"]))
            self.assertEqual(report["decoded_frames"], 2100)
            self.assertFalse(report["failed_checks"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
