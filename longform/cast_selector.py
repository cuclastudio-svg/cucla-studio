"""Select a small recurring cast without forcing the whole universe into one story."""

import json
import re
from pathlib import Path


ROSTER_PATH = Path(__file__).resolve().parents[1] / "characters" / "roster.json"
INTERACTION_PATH = Path(__file__).resolve().parents[1] / "characters" / "interaction_contract.json"
ROSTER = json.loads(ROSTER_PATH.read_text())
INTERACTIONS = json.loads(INTERACTION_PATH.read_text())
CHARACTERS = {character["id"]: character for character in ROSTER["characters"]}
MODES = set(ROSTER["selection"]["modes"])


def need(condition, reason):
    if not condition:
        raise ValueError("HOLD cast director: " + reason)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_cast(plan):
    cast = plan.get("cast_plan")
    need(isinstance(cast, dict), "cast plan")
    mode = cast.get("mode")
    need(mode in MODES, "story mode")

    recurring = cast.get("recurring")
    maximum = ROSTER["selection"]["max_recurring_per_longform"]
    need(isinstance(recurring, list) and 1 <= len(recurring) <= maximum, "recurring cast size")
    need(len(recurring) == len(set(recurring)), "duplicate recurring character")
    need(recurring[0] == ROSTER["selection"]["anchor_required"], "Cục Lạ must anchor the cast")
    need(all(character_id in CHARACTERS for character_id in recurring), "unknown recurring character")

    assignments = cast.get("assignments")
    need(isinstance(assignments, list) and len(assignments) == len(recurring), "cast assignments")
    by_id = {assignment.get("id"): assignment for assignment in assignments}
    need(set(by_id) == set(recurring), "one assignment per recurring character")
    for character_id in recurring:
        assignment = by_id[character_id]
        need(text(assignment.get("story_job")) and text(assignment.get("why_this_character")),
             character_id + " dramatic reason")

    guests = cast.get("guests", [])
    need(isinstance(guests, list) and len(guests) <= 5, "guest cast")
    guest_ids = set()
    for guest in guests:
        guest_id = guest.get("id", "")
        need(re.fullmatch(r"guest_[a-z0-9_]{1,40}", guest_id) is not None, "guest id")
        need(guest_id not in guest_ids and guest_id not in CHARACTERS, "duplicate guest")
        guest_ids.add(guest_id)
        need(all(text(guest.get(key)) for key in
                 ("name", "story_function", "want", "blind_spot", "visual_signature")),
             guest_id + " complete character")

    story_lead = cast.get("story_lead")
    need(story_lead in set(recurring) | guest_ids, "story lead")
    cucla_presence = cast.get("cucla_presence")
    if mode == "direct_adventure":
        need(story_lead == "cucla" and cucla_presence == "primary", "direct adventure lead")
    else:
        need(story_lead in guest_ids, "reconstruction requires a guest lead")
        need(cucla_presence in {"framing_narrator", "witness_narrator"}, "longform narrator mode")

    if "bip" in recurring:
        need(cast.get("pet_power") == ROSTER["selection"]["pet_power"], "Bíp cannot solve the plot")

    interaction_plan = cast.get("interactions")
    partners = set(recurring) - {INTERACTIONS["anchor"]}
    need(isinstance(interaction_plan, list) and len(interaction_plan) == len(partners), "one compact interaction per recurring partner")
    interaction_by_partner = {item.get("with"): item for item in interaction_plan}
    need(set(interaction_by_partner) == partners, "interaction partners")
    for partner in partners:
        item = interaction_by_partner[partner]
        need(item.get("cue") in INTERACTIONS["characters"][partner]["cues"], partner + " interaction cue")
        if partner == "bip":
            need(item.get("stance") == INTERACTIONS["characters"][partner]["stance"], "Bíp natural stance")

    return {
        "mode": mode,
        "recurring": recurring,
        "guests": sorted(guest_ids),
        "story_lead": story_lead,
        "interactions": {partner: interaction_by_partner[partner]["cue"] for partner in sorted(partners)},
        "status": "cast_ready",
    }
