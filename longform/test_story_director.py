import unittest

from longform.story_director import validate_story


def fixture():
    functions = [
        "opening_image",
        "inciting_incident",
        "decision",
        "midpoint_reversal",
        "collapse",
        "climax",
        "resolution",
    ]
    chapters = []
    for index, function in enumerate(functions, 1):
        chapter_id = f"c{index:02d}"
        chapters.append({
            "id": chapter_id,
            "dramatic_function": function,
            "because_of": "opening" if index == 1 else f"c{index - 1:02d}: hậu quả buộc nhân vật đổi kế hoạch",
            "character_action": f"Hành động {index}",
            "story_change": f"Tình thế đổi lần {index}",
            "open_loop": f"Câu hỏi nối {index}",
            "knowledge_idea": f"Ý khoa học {index}",
            "physical_demo": f"Vật thể {index}",
            "visible_consequence": f"Hậu quả nhìn thấy {index}",
            "story_use": f"Quyết định {index}",
        })
    return {
        "narrative_contract_version": 2,
        "cast_plan": {
            "mode": "direct_adventure",
            "recurring": ["cucla", "lam", "bip"],
            "assignments": [
                {"id": "cucla", "story_job": "theo đuổi tín hiệu", "why_this_character": "sự tò mò khởi động biến cố"},
                {"id": "lam", "story_job": "đo dải tần đang mất", "why_this_character": "mô hình của Lam tạo xung đột với trải nghiệm con người"},
                {"id": "bip", "story_job": "phản ứng với rung động", "why_this_character": "gieo cách dẫn đường nhưng không giải quyết cao trào"},
            ],
            "guests": [],
            "story_lead": "cucla",
            "cucla_presence": "primary",
            "pet_power": "reaction_foreshadow_only",
            "interactions": [
                {"with": "lam", "cue": "measure_before_move"},
                {"with": "bip", "cue": "follow_vibration", "stance": "natural_quadruped"},
            ],
        },
        "story_contract": {
            "engine": "countdown",
            "protagonist": "Cục Lạ",
            "want": "Nối lại cuộc gọi",
            "need": "Hiểu giá trị của việc ở lại lắng nghe",
            "urgency": "Tín hiệu biến mất sau 48 giờ",
            "personal_stakes": "Mất người duy nhất ở căn nhà bên kia",
            "world_stakes": "Hai thế giới va chạm",
            "false_belief": "Chỉ một kế hoạch cứu hộ lớn mới có ý nghĩa",
            "dramatic_question": "Cục Lạ có nối lại được cuộc gọi trước khi tín hiệu biến mất không?",
            "midpoint_truth": "Phương tiện cứu hộ không đến kịp",
            "climax_choice": "Ở lại máy phát để nghe lời cuối",
            "ending_answer": "Cuộc gọi được nối lại trong vài giây cuối",
            "meaning": "Cứu một khoảnh khắc vẫn có ý nghĩa",
            "opening_image": "Hai đèn trên máy thu nhấp nháy lệch nhau",
            "final_image": "Hai đèn nhấp nháy cùng lúc rồi tắt",
        },
        "chapters": chapters,
        "reveal_ladder": [
            {"setup": "Địa chỉ giống nhau", "setup_chapter": "c01", "payoff": "Hai căn nhà cùng tồn tại", "payoff_chapter": "c04", "changes": "Đổi kế hoạch tìm người", "kind": "plot"},
            {"setup": "Người bên kia luôn hỏi giờ", "setup_chapter": "c02", "payoff": "Người ấy chỉ muốn được nghe", "payoff_chapter": "c07", "changes": "Đổi ý nghĩa của nhiệm vụ", "kind": "emotional"},
        ],
        "story_director_review": {
            "status": "ready_for_script",
            "chapter_order_swappable": False,
            "lecture_only_chapters": [],
            "unearned_payoffs": [],
        },
    }


class StoryDirectorTest(unittest.TestCase):
    def test_complete_causal_story_passes(self):
        result = validate_story(fixture())
        self.assertEqual(result["status"], "ready_for_script")
        self.assertEqual(result["reveal_count"], 2)
        self.assertEqual(result["cast"]["status"], "cast_ready")

    def test_disconnected_chapter_is_held(self):
        plan = fixture()
        plan["chapters"][3]["because_of"] = "Sau đó ta học thêm một kiến thức"
        with self.assertRaisesRegex(ValueError, "c04 must follow c03"):
            validate_story(plan)

    def test_unearned_or_lecture_only_story_is_held(self):
        plan = fixture()
        plan["story_director_review"]["lecture_only_chapters"] = ["c03"]
        with self.assertRaisesRegex(ValueError, "lecture-only"):
            validate_story(plan)


if __name__ == "__main__":
    unittest.main()
