import unittest, sys, json, tempfile, wave, os, copy, subprocess, hashlib
from unittest.mock import patch
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import cut
from cut import v
import speech
from engine import voice


class Check(unittest.TestCase):
    def test_type(self):
        self.assertEqual(v.fonts()["brand"]["sha256"], v.brand.EXPECTED)
        self.assertNotEqual(
            v.typo.glyph_mask("U", 62)[0].tobytes(),
            v.typo.glyph_mask("V", 62)[0].tobytes(),
        )
        with patch.dict(os.environ, CUCLA_BRAND_FONT=v.old.FONT_PATH["emphasis"]):
            v.brand.brand_path.cache_clear()
            with self.assertRaises(RuntimeError):
                v.brand.brand_path()
        v.brand.brand_path.cache_clear()
        with patch.dict(v.old.FONT_PATH, caption="/missing/font.ttf"):
            with self.assertRaises(FileNotFoundError):
                v.fonts()
        with patch.dict(v.TITLES, hook="\U0010ffff"):
            with self.assertRaises(ValueError):
                v.fonts()

    def test_chief(self):
        r = v.team.chief(v.FULL)
        self.assertEqual(
            (r["status"], len(r["directors"]), r["revision_queue"], r["publish"]),
            ("HOLD", 7, [], False),
        )
        for i, key, bad in [
            (0, "hook_event_at", 3.6),
            (2, "start", 12.5),
            (1, "claim_refs", []),
        ]:
            q = copy.deepcopy(v.FULL)
            q["shots"][i][key] = bad
            self.assertEqual(v.team.chief(q)["status"], "REVISE")
        q = copy.deepcopy(v.FULL)
        q["shots"][1]["sfx"][0]["at"] += 0.12
        self.assertEqual(v.team.chief(q)["revision_queue"][0]["role"], "sfx")

    def test_evidence_binding(self):
        h = v.team.digest(v.FULL)
        reviews = {
            k: dict(
                status="PASS",
                reviewer="unit",
                notes="fixture only",
                video_sha256="1" * 64,
                plan_sha256=h,
            )
            for k in v.team.ROLES
        }
        e = dict(
            reviews=reviews,
            plan_sha256=h,
            video_sha256="2" * 64,
            layout_ok=True,
            brand_ok=True,
            decode_ok=True,
            audio_ok=True,
        )
        self.assertEqual(len(v.team.chief(v.FULL, e)["missing_evidence"]), 8)
        e["video_sha256"] = "1" * 64
        self.assertEqual(
            v.team.chief(v.FULL, e)["missing_evidence"], ["Elio / alignment"]
        )

    def test_geometry(self):
        with self.assertRaises(ValueError):
            v.ld.validate_visible(
                dict(
                    subject=(120, 300, 440, 660),
                    mascot=(390, 650, 490, 770),
                    watermark=(115, 240, 334, 265),
                ),
                "short",
            )
        with patch.dict(v.CROP, hook=(210, 520, 734, 1199)):
            with self.assertRaises(ValueError):
                v.frame(0, 0, "short")
        with self.assertRaises(ValueError):
            v.frame(1, 2, "long", True, "X")
        for fmt in ("short", "long"):
            for i, s in enumerate(v.SHOTS):
                a = v.frame(i, 0.13, fmt)
                b = v.frame(i, 0.13, fmt)
                self.assertEqual(a[0].tobytes(), b[0].tobytes())
                self.assertIn("mascot", a[1])
                self.assertIn("watermark", a[1])

    def test_captions(self):
        for fmt in ("short", "long"):
            self.assertIn("takeaway", v.frame(10, 6.95, fmt)[1])
        cues = speech.caption_phrases(Path(v.old.FONT_PATH["caption"]))
        self.assertEqual(" ".join(t for _, t in cues), " ".join(speech.LINES.values()))
        for sid, text in cues:
            b = v.frame(speech.SCENES.index(sid), 3.7, "short", True, text)[1]
            self.assertTrue(
                v.ld.rect_ok(b["caption"], v.ld.slots(sid, "short", True)["caption"])
            )

    def test_asr(self):
        phrases = [("hook", "thổi nến"), ("ending", "xong rồi")]
        obs = [("thổi", 0, 0.3), ("nến", 0.3, 0.4), ("xong", 2, 3), ("rồi", 3, 4)]
        self.assertEqual(speech.match(phrases, obs, 70)["match_rate"], 1)
        for bad in [
            obs[1:],
            obs[:1] + [("nến", 0.3, 2.2)] + obs[2:],
            obs + [("ngoài", 4, 6)],
            obs[:-1],
        ]:
            with self.assertRaises(ValueError):
                speech.match(phrases, bad, 70)

    def test_corrupt(self):
        with tempfile.TemporaryDirectory() as d:
            wav = Path(d) / "fixture.wav"
            with wave.open(str(wav), "wb") as f:
                f.setparams((1, 2, 24000, 0, "NONE", ""))
                f.writeframes(b"\x01\x01" * 4800)
            wav.with_suffix(".sha256").write_text(
                json.dumps(dict(key="fixture", wav_sha256=voice.digest(wav)))
            )
            self.assertTrue(voice.cache_hit(wav, "fixture"))
            self.assertFalse(voice.cache_hit(wav, "older"))
            wav.write_bytes(wav.read_bytes()[:-300])
            with self.assertRaises(ValueError):
                voice.wav_info(wav)
            self.assertFalse(voice.cache_hit(wav, "fixture"))
            bad = Path(d) / "broken.mp4"
            bad.write_bytes(b"invalid")
            cut.save(
                bad.with_suffix(".json"),
                dict(key="fixture", sha256="0" * 64, boxes=[{}]),
            )
            self.assertFalse(cut.segment_valid(bad, "fixture", 1, (1080, 1920)))

    def test_encoder_failure(self):
        with tempfile.TemporaryDirectory() as d, patch.object(
            cut.subprocess, "Popen", side_effect=OSError("ffmpeg unavailable")
        ):
            with self.assertRaises(OSError):
                cut.render_part((Path(d), "short", 0, "failure"))
            self.assertEqual(list(Path(d).glob("*.mp4")), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
