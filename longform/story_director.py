"""Narrative contract for future Cục Lạ longform plans."""

import re

from longform.cast_selector import validate_cast


FUNCTIONS = {
    "opening_image",
    "inciting_incident",
    "decision",
    "escalation",
    "midpoint_reversal",
    "collapse",
    "climax",
    "resolution",
}
REQUIRED_FUNCTIONS = {"midpoint_reversal", "climax", "resolution"}


def need(condition, reason):
    if not condition:
        raise ValueError("HOLD story director: " + reason)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_story(plan):
    cast_result = validate_cast(plan)
    need(plan.get("narrative_contract_version") == 2, "narrative contract v2")
    story = plan.get("story_contract")
    need(isinstance(story, dict), "story contract")

    required = (
        "engine",
        "protagonist",
        "want",
        "need",
        "urgency",
        "personal_stakes",
        "world_stakes",
        "false_belief",
        "dramatic_question",
        "midpoint_truth",
        "climax_choice",
        "ending_answer",
        "meaning",
        "opening_image",
        "final_image",
    )
    need(all(text(story.get(key)) for key in required), "complete story contract")
    need(story["engine"] in {"countdown", "bounded_journey", "transformation", "investigation"}, "story engine")
    need(story["dramatic_question"].rstrip().endswith("?"), "dramatic question")
    need(story["opening_image"].strip() != story["final_image"].strip(), "final image must change meaning")

    chapters = plan.get("chapters", [])
    functions = []
    changes = set()
    for index, chapter in enumerate(chapters):
        chapter_id = f"c{index + 1:02d}"
        need(chapter.get("id") == chapter_id, "chapter order")
        function = chapter.get("dramatic_function")
        need(function in FUNCTIONS, chapter_id + " dramatic function")
        functions.append(function)
        required_chapter = (
            "character_action",
            "story_change",
            "open_loop",
            "knowledge_idea",
            "physical_demo",
            "visible_consequence",
            "story_use",
        )
        need(all(text(chapter.get(key)) for key in required_chapter), chapter_id + " story bridge")
        need(chapter["story_change"] not in changes, chapter_id + " unique story change")
        changes.add(chapter["story_change"])
        if index == 0:
            need(chapter.get("because_of") == "opening", "first chapter cause")
        else:
            previous = f"c{index:02d}"
            need(re.match(rf"^{previous}\s*:", chapter.get("because_of", "")), chapter_id + " must follow " + previous)

    need(REQUIRED_FUNCTIONS.issubset(functions), "midpoint, climax and resolution")
    need(functions.index("midpoint_reversal") < functions.index("climax") < functions.index("resolution"), "dramatic order")

    reveals = plan.get("reveal_ladder")
    need(isinstance(reveals, list) and len(reveals) >= 2, "at least two planted reveals")
    kinds = set()
    chapter_numbers = {chapter["id"]: number for number, chapter in enumerate(chapters)}
    for reveal in reveals:
        need(all(text(reveal.get(key)) for key in ("setup", "setup_chapter", "payoff", "payoff_chapter", "changes", "kind")), "complete reveal")
        need(reveal["kind"] in {"plot", "emotional", "both"}, "reveal kind")
        kinds.add(reveal["kind"])
        setup = chapter_numbers.get(reveal["setup_chapter"])
        payoff = chapter_numbers.get(reveal["payoff_chapter"])
        need(setup is not None and payoff is not None and setup < payoff, "reveal setup before payoff")
    need("both" in kinds or {"plot", "emotional"}.issubset(kinds), "plot and emotional reveals")

    review = plan.get("story_director_review")
    need(isinstance(review, dict), "story director review")
    need(review.get("status") == "ready_for_script", "story director HOLD")
    need(review.get("chapter_order_swappable") is False, "chapters must be causal")
    need(review.get("lecture_only_chapters") == [], "lecture-only chapter")
    need(review.get("unearned_payoffs") == [], "unearned payoff")
    return {
        "narrative_contract_version": 2,
        "cast": cast_result,
        "dramatic_functions": functions,
        "reveal_count": len(reveals),
        "status": "ready_for_script",
    }
