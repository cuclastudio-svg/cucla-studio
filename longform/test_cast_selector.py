import unittest

from longform.cast_selector import validate_cast


def direct_fixture():
    return {
        "cast_plan": {
            "mode": "direct_adventure",
            "recurring": ["cucla", "lam", "bip"],
            "assignments": [
                {"id": "cucla", "story_job": "theo đuổi tín hiệu", "why_this_character": "sự tò mò khởi động biến cố"},
                {"id": "lam", "story_job": "đo sự biến mất của dải tần", "why_this_character": "mô hình của Lam xung đột với trải nghiệm con người"},
                {"id": "bip", "story_job": "phản ứng với rung động còn lại", "why_this_character": "gieo cách dẫn đường bằng rung động"},
            ],
            "guests": [],
            "story_lead": "cucla",
            "cucla_presence": "primary",
            "pet_power": "reaction_foreshadow_only",
            "interactions": [
                {"with": "lam", "cue": "measure_before_move"},
                {"with": "bip", "cue": "follow_vibration", "stance": "natural_quadruped"},
            ],
        }
    }


class CastSelectorTest(unittest.TestCase):
    def test_direct_adventure(self):
        result = validate_cast(direct_fixture())
        self.assertEqual(result["status"], "cast_ready")
        self.assertEqual(result["recurring"], ["cucla", "lam", "bip"])

    def test_mammoth_can_lead_reconstruction(self):
        plan = direct_fixture()
        plan["cast_plan"] = {
            "mode": "narrated_life",
            "recurring": ["cucla", "mam", "dau"],
            "assignments": [
                {"id": "cucla", "story_job": "mở và khép cuộc điều tra", "why_this_character": "kết nối chiếc ngà hiện tại với câu chuyện quá khứ"},
                {"id": "mam", "story_job": "đọc hành vi và môi trường đàn", "why_this_character": "phân biệt dữ kiện sinh học với phần tái dựng"},
                {"id": "dau", "story_job": "đọc lớp chôn vùi", "why_this_character": "khóa trình tự hình thành dấu tích"},
            ],
            "guests": [{
                "id": "guest_mammoth_calf",
                "name": "voi ma mút con",
                "story_function": "gánh hành trình cảm xúc ở quá khứ",
                "want": "theo kịp đàn trước mùa đông",
                "blind_spot": "liên tục quay lại tìm dấu chân mẹ",
                "visual_signature": "ngà trái mới nhú và chỏm lông sáng",
            }],
            "story_lead": "guest_mammoth_calf",
            "cucla_presence": "framing_narrator",
            "interactions": [
                {"with": "mam", "cue": "read_life_sign"},
                {"with": "dau", "cue": "evidence_check"},
            ],
        }
        result = validate_cast(plan)
        self.assertEqual(result["story_lead"], "guest_mammoth_calf")

    def test_crowded_cast_and_magic_pet_are_held(self):
        plan = direct_fixture()
        plan["cast_plan"]["recurring"] = ["cucla", "lam", "tin", "mam", "bip"]
        with self.assertRaisesRegex(ValueError, "cast size"):
            validate_cast(plan)
        plan = direct_fixture()
        plan["cast_plan"]["pet_power"] = "solves_everything"
        with self.assertRaisesRegex(ValueError, "cannot solve"):
            validate_cast(plan)

    def test_wrong_interaction_or_reversed_bip_stance_is_held(self):
        plan = direct_fixture()
        plan["cast_plan"]["interactions"][0]["cue"] = "generic_chat"
        with self.assertRaisesRegex(ValueError, "lam interaction cue"):
            validate_cast(plan)
        plan = direct_fixture()
        plan["cast_plan"]["interactions"][1]["stance"] = "reversed_legs"
        with self.assertRaisesRegex(ValueError, "natural stance"):
            validate_cast(plan)


if __name__ == "__main__":
    unittest.main()
