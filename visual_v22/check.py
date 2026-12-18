"""Validate approved visual direction asset bytes; fail closed on production during migration."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"visual_v22/manifest.json"

def load():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))

def verify():
    m=load()
    assert m["visual_setup"]=="cucla_v22" and m["legacy_fallback"] is False
    invariants=m["character_invariants"]
    assert (invariants["cucla_eye_count"],invariants["cucla_mouth_count"],invariants["bip_leg_count"])==(1,0,4)
    paths=set()
    for a in [*m["poses"],*m["backgrounds"],*m.get("props",[]),*m.get("people",[]),*m["review"]]:
        p=ROOT/a["file"]
        assert p.resolve().is_relative_to(ROOT/"visual_v22"),f"outside new art bank: {p}"
        assert a["file"] not in paths,f"duplicate file {p}"
        paths.add(a["file"])
        b=p.read_bytes()
        assert len(b)==a["bytes"] and hashlib.sha256(b).hexdigest()==a["sha256"],f"asset bytes changed: {p}"
        if a.get("vector_source"):
            v=ROOT/a["vector_source"]
            assert v.resolve().is_relative_to(ROOT/"visual_v22") and hashlib.sha256(v.read_bytes()).hexdigest()==a["vector_sha256"],f"vector source changed: {v}"
        if a["file"].endswith(".png"):
            assert b.startswith(b"\x89PNG\r\n\x1a\n"),f"invalid PNG {p}"
        elif a["file"].endswith(".jpg"):
            assert b.startswith(b"\xff\xd8"),f"invalid JPEG {p}"
    if (ROOT/"characters").exists():
        assert not list((ROOT/"characters/views_v1/drafts/cucla").glob("*.png")),"old Cục Lạ sprite restored"
        for actor in ("bip","tin","lam","dau","nhip","mam","vien"):
            assert (ROOT/f"characters/cast_v3/{actor}.png").is_file(),f"cast missing {actor}"
    if (ROOT/"library/scenes.json").exists():
        scenes=json.loads((ROOT/"library/scenes.json").read_text(encoding="utf-8"))["assets"]
        assert {x["id"] for x in scenes}=={x["id"] for x in m["backgrounds"]},"legacy scene registry restored"
    if (ROOT/"library/objects.json").exists():
        kept=json.loads((ROOT/"library/objects.json").read_text(encoding="utf-8"))["objects"]
        assert all(x["kind"]=="creature" for x in kept),"old non-character visual entries restored"
        expected={ROOT/x["thumb"] for x in kept}
        actual=set((ROOT/"library/atlas").glob("*"))
        assert actual==expected,"old scene atlas files restored or preserved character files missing"
    if (ROOT/"longform/releases/incursion48").exists():
        assert not list((ROOT/"longform/releases/incursion48").glob("sky*.png")),"old raw sky backgrounds restored"
    print(f"VISUAL V2.2 ASSET CHECK PASS: {len(m['poses'])} pose previews, {len(m['backgrounds'])} background plates, {len(paths)} verified files; production {m['state']}")
    return m

def require_story(data,production=True):
    """Chỉ story V2.2 được kiểm/dựng. production=True (thu giọng, dựng, gửi) cần chủ kênh đã mở cổng clip ngắn."""
    m=load()
    if data.get("visual_setup")!="cucla_v22" or data.get("set")!="v22_sets":
        raise RuntimeError("HOLD VISUAL V2.2: story thiếu visual_setup=cucla_v22 / set=v22_sets. Legacy visual fallback forbidden. No TTS or render.")
    if data.get("format")=="longform":
        raise RuntimeError("HOLD VISUAL V2.2: phim dài 16:9 chưa có bộ dựng mới.")
    if production and m.get("shorts_production_enabled") is not True:
        raise RuntimeError(f"HOLD VISUAL V2.2: {m['state']}; chủ kênh chưa duyệt mở cổng clip ngắn. No TTS or render.")

def require_production():
    if load().get("shorts_production_enabled") is not True:
        raise RuntimeError("HOLD VISUAL V2.2: chủ kênh chưa duyệt mở cổng clip ngắn. No TTS or render.")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("command",choices=("verify","require-production","story"),default="verify",nargs="?")
    ap.add_argument("path",nargs="?",type=Path)
    ap.add_argument("--preview",action="store_true",help="chỉ kiểm xem trước, không thu giọng")
    args=ap.parse_args()
    if args.command=="verify":
        verify()
    elif args.command=="story":
        try:require_story(json.loads(args.path.read_text(encoding="utf-8")),not args.preview)
        except RuntimeError as exc:sys.exit(str(exc))
    else:
        try:require_production()
        except RuntimeError as exc:sys.exit(str(exc))
