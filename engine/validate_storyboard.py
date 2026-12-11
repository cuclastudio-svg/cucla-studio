import json, sys
EMOTIONS = {"curious","surprised","focused","thinking","worried","happy","excited","satisfied"}
ACTIONS = {"tilt","recoil","point","look_up","tremble","bounce","float","nod"}
def validate(doc):
    if doc.get("format") not in {"short","long"} or not doc.get("scenes"):
        raise ValueError("Missing format or scenes")
    for i, scene in enumerate(doc["scenes"]):
        m = scene.get("mascot", {})
        if m.get("visible") is not True or m.get("emotion") not in EMOTIONS or m.get("action") not in ACTIONS:
            raise ValueError(f"Scene {i+1}: mascot missing or invalid")
        for k in ("x","y","scale"):
            if not isinstance(m.get(k), (int,float)) or not 0 < m[k] <= 1:
                raise ValueError(f"Scene {i+1}: invalid {k}")
if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        validate(json.load(f))
    print("Storyboard metadata valid; visual QC still required")
