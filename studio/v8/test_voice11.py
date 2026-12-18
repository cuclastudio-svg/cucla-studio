"""Offline tests only. Never connect to a network or a production cache."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave

if __package__:
    from . import voice11 as v
else:
    import voice11 as v


class VoiceSetup(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.timeline, self.out = self.root / "timeline.json", self.root / "plan"
        self.start_patch(patch.object(v, "CACHE", self.root / "cache"))
        self.start_patch(
            patch("socket.socket.connect", side_effect=AssertionError("network"))
        )
        self.record = self.start_patch(
            patch.object(v.speech, "record", side_effect=AssertionError("TTS"))
        )
        beats, start = [], 0
        for sid, duration, *_ in v.speech.STORY:
            for span in (12, duration * 30 - 12):
                end = start + span
                beats.append(
                    dict(
                        beat_id=f"b{len(beats)+1:02d}",
                        scene_id=sid,
                        scene_script=v.speech.LINES[sid],
                        start_frame=start,
                        end_exclusive=end,
                        start_s=start / 30,
                        end_s=end / 30,
                        voice_timestamps=None,
                    )
                )
                start = end
        self.doc = dict(
            status="HOLD",
            publish=False,
            anchor="editorial",
            voice=None,
            fps=30,
            beats=beats,
        )
        self.timeline.write_text(json.dumps(self.doc), encoding="utf8")
        _, self.key = v.speech.request_data()
        self.wav = v.CACHE / self.key / "narration.wav"

    def start_patch(self, p):
        self.addCleanup(p.stop)
        return p.start()

    def test_default_offline_exact_script_and_style(self):
        original = os._Environ.__getitem__

        def guard(env, key):
            if key == "GEMINI_API_KEY":
                raise AssertionError("credential read")
            return original(env, key)

        with patch.object(os._Environ, "__getitem__", guard):
            result = v.prepare(self.timeline, self.out)
            self.assertEqual(result, v.prepare(self.timeline, self.out))
        self.record.assert_not_called()
        self.assertFalse(v.CACHE.exists())
        self.assertEqual(result["status"], "HOLD")
        self.assertIsNone(result["narration"])
        self.assertFalse(result["aligned"] or result["publish"])
        self.assertEqual(len(result["scenes"]), 11)
        self.assertEqual(result["duration_s"], 70)
        block = v.speech.request_data()[0]["input"][0]["content"][0]
        self.assertEqual(
            (self.out / "transcript.txt").read_bytes(), block["text"].encode()
        )
        self.assertEqual(
            (self.out / "style.txt").read_text(), block["annotations"][0]["style"]
        )
        self.assertEqual((self.out / "transcript.txt").read_text().count("\n"), 10)
        self.assertEqual(json.loads((self.out / "voice_plan.json").read_text()), result)

    def test_bad_beat(self):
        row = self.doc["beats"][1]
        for field, bad in (
            ("scene_script", "TẮT"),
            ("scene_id", "fire"),
            ("end_s", 3),
            ("start_frame", 13),
            ("voice_timestamps", []),
            ("beat_id", "b01"),
            ("end_exclusive", 12),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                v.scene_plan(
                    dict(
                        self.doc,
                        beats=[
                            self.doc["beats"][0],
                            dict(row, **{field: bad}),
                            *self.doc["beats"][2:],
                        ],
                    )
                )
        with self.assertRaises(ValueError):
            v.scene_plan(dict(self.doc, beats=self.doc["beats"][:-2]))

    def test_individual_flags_never_generate(self):
        for flag in ("generate", "free_tier_confirmed"):
            with self.assertRaises(ValueError):
                v.prepare(self.timeline, self.out, **{flag: True})
        self.record.assert_not_called()

    def test_request_lock_survives_ambiguous_failure(self):
        self.record.side_effect = TimeoutError("offline stub")
        with self.assertRaises(TimeoutError):
            v.prepare(self.timeline, self.out, generate=True, free_tier_confirmed=True)
        with self.assertRaises(ValueError):
            v.prepare(self.timeline, self.out, generate=True, free_tier_confirmed=True)
        self.record.assert_called_once()

    def test_no_regeneration_for_broken_cache(self):
        self.wav.parent.mkdir(parents=True)
        self.wav.write_bytes(b"broken")
        with self.assertRaises(ValueError):
            v.prepare(self.timeline, self.out, generate=True, free_tier_confirmed=True)
        self.record.assert_not_called()

    def test_existing_cache_checked_before_lock_or_request(self):
        self.wav.parent.mkdir(parents=True)
        with wave.open(str(self.wav), "wb") as f:
            f.setparams((1, 2, 24000, 0, "NONE", ""))
            f.writeframes(b"\x01\0\xff\xff" * (12000 * 60))
        meta = dict(
            key=self.key,
            model=v.speech.MODEL,
            voice=v.speech.VOICE,
            duration=60,
            wav_sha256=v.speech.voice.digest(self.wav),
        )
        self.wav.with_suffix(".sha256").write_text(json.dumps(meta))
        result = v.prepare(
            self.timeline, self.out, generate=True, free_tier_confirmed=True
        )
        self.assertEqual(result["narration"], meta)
        self.assertFalse(result["aligned"] or result["listening_verified"])
        self.wav.write_bytes(self.wav.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            v.prepare(self.timeline, self.out, generate=True, free_tier_confirmed=True)
        self.record.assert_not_called()


if __name__ == "__main__":
    unittest.main()
