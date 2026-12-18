"""Isolated offline checks. Audio here is a temporary PCM fixture, never a voice."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave
from zipfile import ZipFile

if __package__:
    from . import voice13 as v
else:
    import voice13 as v


class OfflineDirector(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for guard in (
            patch.object(v.base, "CACHE", self.root / "cache"),
            patch("socket.socket.connect", side_effect=AssertionError("network")),
            patch.object(v.speech, "record", side_effect=AssertionError("TTS")),
        ):
            guard.start()
            self.addCleanup(guard.stop)
        self.src = self.root / "timeline.json"
        self.out = self.root / "voice"
        self.body, self.key = v.speech.request_data()
        self.beats = []
        at = 0
        for sid, duration, *_ in v.speech.STORY:
            count = v.DIRECTION[sid][-1]
            for i in range(count):
                a = at + duration * 30 * i // count
                b = at + duration * 30 * (i + 1) // count
                self.beats.append(
                    dict(
                        beat_id=f"b{len(self.beats)+1:02d}",
                        scene_id=sid,
                        start_frame=a,
                        end_exclusive=b,
                        start_s=round(a / 30, 4),
                        end_s=round(b / 30, 4),
                        scene_script=v.speech.LINES[sid],
                        visual_focus=sid,
                        semantic_role="test",
                        screen_copy=["5 GIÂY?"],
                    )
                )
            at += duration * 30
        self.save()

    def save(self):
        doc = dict(
            status="HOLD",
            publish=False,
            anchor="editorial",
            fps=30,
            beats=self.beats,
            acting=[[0, "wish", "Thử nhịp"]],
        )
        self.src.write_bytes(v.encoded(doc))

    def fixture(self, code=1, voice="Elio", corrupt=False):
        wav = self.root / "narration.wav"
        with wave.open(str(wav), "wb") as out:
            out.setparams((1, 2, 24000, 0, "NONE", ""))
            out.writeframes(bytes([code, 0, 0, 0]) * (24000 * 30))
        data = dict(
            api="v1beta/interactions",
            key=self.key,
            model=v.speech.MODEL,
            voice=voice,
            duration=60,
            wav_sha256=v.sha(wav.read_bytes()),
        )
        wav.with_suffix(".sha256").write_bytes(v.encoded(data))
        if corrupt:
            wav.write_bytes(b"truncated")
        bundle = self.root / "fixture.zip"
        bundle.write_bytes(v.package(wav, self.key))
        return bundle

    def restore(self, path):
        return v.prepare(
            self.src, self.out, restore=path, sha256=v.sha(path.read_bytes())
        )

    def test_offline(self):
        result = v.prepare(self.src, self.out)
        self.assertEqual(result["cache_status"], "CACHE_MISS")
        self.assertIsNone(result["raw_audio_sha256"])
        self.assertFalse(result["accent_verified"] or result["expression_verified"])
        self.assertFalse(v.base.CACHE.exists())
        self.assertEqual(result["request_attempts"], 0)
        self.assertFalse((self.out / "vo.wav").exists())
        self.assertEqual(result["raw_cache_key"], self.key)
        self.assertEqual(
            (self.out / "transcript.txt").read_text(),
            self.body["input"][0]["content"][0]["text"],
        )
        self.assertEqual(
            (self.out / "style.txt").read_text(),
            self.body["input"][0]["content"][0]["annotations"][0]["style"],
        )
        for name, digest in result["files_sha256"].items():
            self.assertEqual(v.sha((self.out / name).read_bytes()), digest)
        self.assertIn("21%", (self.out / "display.json").read_text())
        self.assertNotIn("21%", (self.out / "transcript.txt").read_text())
        exp = json.loads((self.out / "expression_map.json").read_bytes())
        self.assertEqual(len(exp["beats"]), 38)
        self.assertEqual(exp["beats"][0]["acting"], ["Thử nhịp"])
        self.assertFalse(exp["applied_to_tts"])

    def test_display_change_only(self):
        a = v.prepare(self.src, self.out)
        self.beats[0]["screen_copy"] = ["Chữ trên hình"]
        self.save()
        b = v.prepare(self.src, self.out)
        for k in (
            "script_sha256",
            "style_sha256",
            "raw_cache_key",
            "processed_cache_key",
        ):
            self.assertEqual(a[k], b[k])
        self.assertNotEqual(
            a["files_sha256"]["display.json"], b["files_sha256"]["display.json"]
        )
        self.beats[2]["scene_script"] = "Sai lời"
        self.save()
        with self.assertRaises(ValueError):
            v.prepare(self.src, self.out)

    def test_cache_restore_and_new_runner(self):
        a = self.restore(self.fixture())
        self.assertEqual(a["cache_status"], "RESTORED")
        self.assertEqual(a["raw_audio_sha256"], a["processed_audio_sha256"])
        self.assertNotEqual(a["raw_cache_key"], a["processed_cache_key"])
        self.assertNotEqual(
            a["processed_cache_key"],
            v.processed_id(self.key, a["raw_audio_sha256"], dict(v.RECIPE, tempo=1.05)),
        )
        self.assertEqual(v.prepare(self.src, self.out)["cache_status"], "CACHE_HIT")
        with patch.object(v.base, "CACHE", self.root / "runner2"):
            b = v.prepare(
                self.src,
                self.root / "run2",
                restore=self.out / "elio.zip",
                sha256=a["bundle_sha256"],
            )
            self.assertEqual(b["cache_status"], "RESTORED")
            self.assertEqual(b["raw_audio_sha256"], a["raw_audio_sha256"])
            self.assertEqual(b["status"], "HOLD")
            self.assertFalse(b["publish"] or b["aligned"] or b["accent_verified"])

    def test_wrong_hash_and_unexpected_file(self):
        path = self.fixture()
        with self.assertRaises(ValueError):
            v.prepare(self.src, self.out, restore=path, sha256="0" * 64)
        with ZipFile(path, "a") as pack:
            pack.writestr("extra.txt", b"irrelevant")
        with self.assertRaises(ValueError):
            self.restore(path)
        self.assertFalse((v.base.CACHE / self.key).exists())

    def test_broken_recordings(self):
        for args in [dict(code=0), dict(voice="Other"), dict(corrupt=True)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.restore(self.fixture(**args))
        self.assertFalse((v.base.CACHE / self.key).exists())

    def test_different_recording_never_overwrites_first(self):
        original = self.restore(self.fixture())
        with self.assertRaises(ValueError):
            self.restore(self.fixture(code=2))
        self.assertEqual(
            v.prepare(self.src, self.out)["raw_audio_sha256"],
            original["raw_audio_sha256"],
        )


if __name__ == "__main__":
    unittest.main()
