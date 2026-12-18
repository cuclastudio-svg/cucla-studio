import copy
import unittest

from longform.plan import PROFILE, facebook_draft, timestamps, validate
from longform.test_story_director import fixture as story_fixture


def fixture():
    narrative = story_fixture()
    chapters = []
    for index, story_chapter in enumerate(narrative["chapters"], 1):
        chapters.append({
            **story_chapter,
            "seconds": 100,
            "title": f"Chapter {index}",
            "story_goal": "test",
            "question": "test",
            "payoff": "test",
            "visual_direction": "test",
        })
    return {
        "format": "longform",
        "slug": "test_fixture",
        "canvas": PROFILE["canvas"],
        "publish_targets": ["yt"],
        "voice": "Elio",
        "title": "Test fixture",
        "duration_seconds": 700,
        "approval": "draft",
        "chapters": chapters,
        "facebook": {
            "mode": "text_post_then_first_comment",
            "upload_video": False,
            "approval": "draft",
            "body": "Nội dung bài viết thử.",
        },
        "tiktok_upload": False,
        "narrative_contract_version": narrative["narrative_contract_version"],
        "cast_plan": narrative["cast_plan"],
        "story_contract": narrative["story_contract"],
        "reveal_ladder": narrative["reveal_ladder"],
        "story_director_review": narrative["story_director_review"],
    }


class LongformTest(unittest.TestCase):
    def test_plan(self):
        plan = fixture()
        result = validate(plan)
        self.assertEqual(result["total_seconds"], 700)
        self.assertEqual(result["story"]["status"], "ready_for_script")
        self.assertEqual(timestamps(plan["chapters"])[-1], "10:00 Chapter 7")

    def test_wrong_routes_rejected(self):
        for key, value in [
            ("publish_targets", ["yt", "fb"]),
            ("publish_targets", ["tt"]),
            ("tiktok_upload", True),
            ("duration_seconds", 850),
        ]:
            plan = fixture()
            plan[key] = value
            with self.assertRaises(ValueError):
                validate(plan)

    def test_duration_bounds(self):
        for seconds in (44, 151):
            plan = fixture()
            for chapter in plan["chapters"]:
                chapter["seconds"] = seconds
            plan["duration_seconds"] = len(plan["chapters"]) * seconds
            with self.assertRaises(ValueError):
                validate(plan)

    def test_post_draft_never_sends(self):
        plan = fixture()
        receipt = {
            "privacy": "public",
            "processed": True,
            "episode": plan["slug"],
            "format": "longform",
            "video_id": "abcdefghijk",
            "master_sha256": "a" * 64,
            "channel_id": "UCtest",
        }
        draft = facebook_draft(plan, receipt)
        self.assertFalse(draft["publish"])
        self.assertTrue(draft["approval_required"])
        self.assertNotIn("https://", draft["body"])
        self.assertIn("https://www.youtube.com/watch?v=abcdefghijk", draft["first_comment"])
        for key, value in (("privacy", "private"), ("processed", False), ("episode", "other")):
            with self.assertRaises(ValueError):
                facebook_draft(plan, dict(receipt, **{key: value}))
        plan["facebook"]["body"] = "https://youtu.be/abcdefghijk"
        with self.assertRaises(ValueError):
            validate(plan)
