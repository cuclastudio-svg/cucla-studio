import unittest
import script_lint


class ScriptLintTest(unittest.TestCase):
    def story(self, line, sec=8.0, tone="short_comedy"):
        return {"voice_tone": tone, "beats": [{"spoken": line, "seconds": sec}]}

    def arc(self, hits, sec=9.0):
        return {"voice_tone": "short_comedy", "beats": [{"spoken": "Một câu sạch.", "seconds": sec, "hit": h} for h in hits]}

    def test_good_90s_arc(self):
        self.assertEqual(script_lint.retention(self.arc(["surprise", "question", "wow", "explain", "reveal", "explain", "twist", "explain", "reveal", "gag"])), [])

    def test_director_retention_labels_and_legacy_timing(self):
        from director14 import normalize_hit
        for label in script_lint.HITS | {"explain"}:
            b = {"hit": label}
            self.assertEqual(normalize_hit(b, 0.31), 0.31)
            self.assertEqual(b["narrative_hit"], label)
        legacy = {"hit": 0.72}
        self.assertEqual(normalize_hit(legacy, 0.31), 0.72)
        self.assertNotIn("narrative_hit", legacy)
        with self.assertRaises(ValueError):
            normalize_hit({"hit": "typo"}, 0.31)

    def test_bad_arc_flags(self):
        errs = script_lint.retention(self.arc(["question", "explain", "explain", "explain", "explain", "reveal"], 15))
        self.assertTrue(any("surprise" in e for e in errs) and any("gag" in e for e in errs) and any("wow" in e for e in errs))

    def test_stage_direction_blocked(self):
        with self.assertRaises(ValueError):
            script_lint.check(self.story("Cục Lạ nhìn máy quay: điện thì có, đồng đội thì không."))

    def test_dense_short_line_blocked(self):
        with self.assertRaises(ValueError):
            script_lint.check(self.story(" ".join(["chữ"] * 23), 10))

    def test_clean_line_passes_word_rules(self):
        warns = script_lint.check(dict(self.story("Con cá bơi mất, để lại Cục Lạ với cục pin rỗng.", 5), voice_tone=None))
        self.assertFalse(any("chữ" in w for w in warns))

    def test_legacy_story_only_warns(self):
        self.assertTrue(script_lint.check(self.story("Cục Lạ nhìn máy quay: hết.", 4, None)))


if __name__ == "__main__":
    unittest.main()
