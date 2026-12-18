"""Set dùng chung cho mọi clip ngắn V2.2: nối story.json với visual_v22/engine.py.

Không viết set riêng cho từng tập. Cảnh mới thêm ở visual_v22/art/scenes.py.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from visual_v22 import engine  # noqa: E402


def prepare(beats, fmt):
    if fmt != "short":
        raise ValueError("HOLD V2.2: bộ dựng mới hiện chỉ nhận clip ngắn 9:16")
    for b in beats:
        lead = next(a for a in b["v22"]["actors"] if a["id"] == "cucla")
        b["pose"] = lead["pose"]
        b["bank_background"] = b["v22"]["scene"]
        b["wide34"] = True


def cover_background(c, t, asset=None):
    c.set_source_surface(engine.plate(asset), 0, 0)
    c.paint()


def cover_mascot(c, cov):
    """Cục Lạ (và Bíp) trên bìa: cao rig chuẩn 650, tư thế V2.2."""
    m = cov.get("mascot", {})
    if set(m) - {"x", "y", "pose", "bip", "sand"}:
        raise ValueError("HOLD thumbnail V2.2: mascot chỉ nhận x, y, pose, sand, bip")
    if m.get("bip"):
        engine.actor(c, dict({"id": "bip", "h": 330, "x": 830, "y": 1600, "shadow": True}, **m["bip"]), 9, 9)
    return engine.actor(c, dict(id="cucla", pose=m.get("pose", "surprise"), x=m.get("x", 350), y=m.get("y", 1595), h=650, sand=m.get("sand")), 9, 9)
