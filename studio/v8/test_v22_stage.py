"""Cảnh nhiều nhân vật V2.2: góc máy, chỗ đứng, góc nhìn nhân vật, ô thoại — kể cả mọi câu thoại của bản đọc Tần Số 47."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "studio/v8")]
import pytest
from visual_v22 import stage as S, world

ALL = ["mam", "tin", "lam", "cucla", "bip", "nhip", "dau", "vien"]
LINE = "Hồi nãy con nghe bên bến báo bác tìm thấy có người trên bãi đá. Bạn này hả bác?"


def test_pieces():
    b = S.bank()
    for who in S.PEOPLE:
        assert all(f"{who}_body_{p}" in b for p in [*S.POSES, "back", "rear34"]) and all(f"{who}_head_{f}" in b for f in [*S.FACES, "back", "rear34"])
        for view in ("front", "side"):
            assert all(f"{who}_body_{view}_{S.VIEW_POSE.get(p, p)}" in b for p in S.POSES) and all(f"{who}_head_{view}_{f}" in b for f in S.FACES)


@pytest.mark.parametrize("fmt", ["long", "short"])
@pytest.mark.parametrize("cam", sorted(S.CAMS))
@pytest.mark.parametrize("scene", sorted(world.SETS))
def test_every_speaker_every_camera(scene, cam, fmt):
    for cast in (["tin", "cucla", "bip"], ["vien", "cucla"], ["mam", "tin", "lam", "cucla", "nhip"], ALL):
        for who in [c for c in cast if c != "bip"]:               # ai nói cũng thấy người đó, ô thoại có chỗ
            v = dict(scene=scene, cast=cast, say=[dict(who=who, text=LINE, cam=cam)]); S.validate(v); _, q = S.frame(v, 1.0, fmt)
            assert q["speaker"] == who and q["bubble"] and who in [a["id"] for a in q["actors"]]


def test_auto_camera_changes():
    v = dict(scene="station", cast=["tin", "cucla"], say=[dict(who=w, text="Dạ con biết rồi.") for w in ("tin", "cucla") * 4]); c = S.shots(v)
    assert c[0] == "wide" and len(set(c)) >= 4 and all(a != b for a, b in zip(c, c[1:]))


def test_one_bubble_and_split():
    v = dict(scene="station", cast=["tin", "cucla"], say=[dict(who="tin", text=" ".join(["chữ"] * 50)), dict(who="cucla", text="Dạ.")])
    tl = S.timeline(v); assert len(tl) == 4 and all(len(q["text"].split()) <= 22 for _, _, q in tl)
    assert all(b <= c + 1e-6 for (_, b, _), (c, _, _) in zip(tl, tl[1:]))


def test_bip_never_speaks():
    with pytest.raises(Exception):
        S.validate(dict(scene="station", cast=["bip", "cucla"], say=[dict(who="bip", text="Xin chào")]))


def test_ts47_text_fits():
    files = sorted((ROOT / "series/tan_so_47/ban_doc_v2").glob("T*.md")); assert len(files) == 9
    for f in files:
        for v in S.read_md(f):
            assert len(v["cast"]) <= 8, (f.name, v["title"])
            for s in v["say"]:
                for x in S.chunks(s["text"]):
                    for F in S.FMT.values():
                        assert len(S.wrap(x, F["size"], F["wrap"])) <= 3, (f.name, x)


def test_place_map():
    from visual_v22 import place as P
    for f in sorted((ROOT / "series/tan_so_47/ban_doc_v2").glob("T*.md")):      # tinh tế: cảnh đầu có bản đồ, cả tập không quá 3
        k = [v["opening"] for v in S.read_md(f)]; assert k[0] == "map" and k.count("map") <= P.MAX_MAPS and None in k
    for fmt, (w, h) in (("long", (1920, 1080)), ("short", (1080, 1920))):
        for i, p in enumerate(P.PLACES):
            s, (x, y) = P.frame(dict(place=p, when=["day", "dusk", "night"][i % 3]), 2.4, fmt, "pier"); assert (s.get_width(), s.get_height()) == (w, h) and 40 < x < w - 40 and 60 < y < h - 60
    a, at = P.frame(dict(place="pier"), 2.6); v = dict(scene="station", cast=["tin", "cucla"], say=[]); b, _ = S.frame(v, 0); P.into(a, b, at, 1); P.tag(b, dict(place="pier"), 1)
