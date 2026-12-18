import unittest

from motion_lint import lint


def doc(*beats):
    return {"beats": list(beats)}


def walker(surface, action, **extra):
    return {"name": "cucla", "surface": surface, "action": action,
            "rig": "shared_leg_joints", **extra}


class MotionLintTest(unittest.TestCase):
    def errors(self, *beats):
        return lint(doc(*beats))[0]

    def test_keyword_without_contact_holds(self):
        e = self.errors({"spoken": "Khủng long đi trên lớp bùn ven hồ."})
        self.assertTrue(e and "thiếu khối 'contact'" in e[0])

    def test_song_is_not_song(self):
        self.assertEqual(self.errors({"spoken": "Nếu khủng long vẫn còn sống thì sao?"}), [])

    def test_walking_on_water_holds(self):
        e = self.errors({"spoken": "Cục Lạ qua suối.",
                         "contact": {"actors": [walker("shallow_water", "walk")]}})
        self.assertTrue(any("đường khô" in x for x in e))

    def test_wading_passes(self):
        self.assertEqual(self.errors({"spoken": "Cục Lạ lội qua suối.",
                                      "contact": {"actors": [walker("shallow_water", "wade")],
                                                  "water": [{"type": "stream", "sunken": True,
                                                             "banks": True, "exit": "frame_edge"}]}}), [])

    def test_deep_water_needs_swim(self):
        e = self.errors({"contact": {"actors": [walker("deep_water", "wade")]}})
        self.assertTrue(e)

    def test_footprints_only_on_soft_ground(self):
        e = self.errors({"contact": {"actors": [{"name": "sauropod", "surface": "deep_water",
                                                 "action": "swim", "footprints": True}]}})
        self.assertTrue(any("dấu chân" in x for x in e))

    def test_river_needs_banks_and_exit(self):
        e = self.errors({"contact": {"water": [{"type": "river", "exit": "rock_wall"}]}})
        self.assertEqual(len(e), 2)

    def test_mascot_walk_needs_shared_rig(self):
        e = self.errors({"contact": {"actors": [{"name": "cucla", "surface": "ground", "action": "walk"}]}})
        self.assertTrue(any("ống quần" in x for x in e))

    def test_uplift_rules(self):
        e = self.errors({"spoken": "Mảng kiến tạo ép, lớp đá uốn cong và nâng lên.",
                         "contact": {"uplift": {"anchored_base": True}}})
        self.assertEqual(len(e), 3)
        ok, warns = lint(doc({"spoken": "Lớp đá uốn cong và nâng lên.",
                              "contact": {"uplift": {"anchored_base": True, "continuous_bend": True,
                                                     "keeps_thickness": True, "time_marker": True,
                                                     "matches_beat": 3}}}))
        self.assertEqual((ok, warns), ([], []))

    def test_uplift_keyword_requires_block(self):
        e = self.errors({"spoken": "Dãy núi dần nâng lên.",
                         "contact": {"actors": [walker("ground", "look_up")]}})
        self.assertTrue(any("contact.uplift" in x for x in e))

    def test_exempt(self):
        self.assertEqual(self.errors({"spoken": "Nước là gì?", "contact": {"exempt": "chỉ có chữ"}}), [])

    def test_scenes_format(self):
        e = lint({"scenes": [{"narration": "Biển dâng cao."}]})[0]
        self.assertTrue(e)


if __name__ == "__main__":
    unittest.main()
