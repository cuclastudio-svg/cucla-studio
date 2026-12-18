"""Phim dài nhiều nhân vật: đọc kịch bản phim .txt → danh sách cảnh/khung, lời từng người.

Cú pháp (xem series/tan_so_47/phim/T01.txt):
  # Tên phim | Tên tập
  == bối_cảnh buổi | cast=a,b music=... map=nơi note=... tag=...
  ai>với_ai [tùy chọn]: lời            N [..]: lời dẫn            ~ giây [..]   khoảng lặng có hình
Giữ tới khi đổi: pose.ai= (dấu - là bỏ), mood.ai=, music=, glow / noglow. Một lần: cam to focus insert enter exit sfx.
{đọc|hiện}: chữ trước gạch để đọc, chữ sau để hiện trong ô thoại.
"""
from pathlib import Path
import re

SHARED = {"khiem": "tin", "khiemxua": "tin", "hanhxua": "nhip", "hanh": "nhip"}                          # đọc chung lượt thu, xử lý tiếng sau
OPT = re.compile(r"\[([^\]]*)\]")


def options(text):
    out = {}
    for t in text.split():
        k, _, v = t.partition("="); out[k] = v if _ else True
    return out


def spoken(t):
    return re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", t)


def shown(t):
    return re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", t)


def read(path):
    """→ dict(title, name, shots=[...]). Mỗi shot đủ trạng thái để vẽ độc lập."""
    title = name = ""; shots, scene, st = [], None, None; n = 0
    for no, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if not title and "|" in line:
                title, name = (x.strip() for x in line[1:].split("|"))
            continue
        if line.startswith("=="):
            head, _, tail = line[2:].partition("|"); place, when = head.split(); m = re.match(r"(.*?)(?:\b(note|tag)=(.*))?$", tail.strip()); o = options(m[1]); n += 1
            if m[2]:
                o[m[2]] = m[3].strip()
            scene = dict(id=n, scene=place, when=when, cast=[x for x in str(o.get("cast", "")).split(",") if x and x is not True], map=o.get("map"), note=o.get("note"), tag=o.get("tag"))
            st = dict(pose={}, mood={}, music=o.get("music", "none"), glow="glow" in o)
            for k, v in o.items():
                if k.startswith(("pose.", "mood.")):
                    st[k[:4]][k[5:]] = v
            first = True; continue
        m = OPT.search(line.split(": ")[0] + " ") if not line.startswith("~") else OPT.search(line); o = options(m[1]) if m else {}
        for k, v in list(o.items()):
            if k.startswith(("pose.", "mood.")):
                (st[k[:4]].pop(k[5:], None) if v == "-" else st[k[:4]].__setitem__(k[5:], v)); del o[k]
        st["music"] = o.pop("music", st["music"]); st["glow"] = (st["glow"] or "glow" in o) and "noglow" not in o
        body = OPT.sub("", line, count=1).strip() if m else line
        s = dict(no=no, scene=scene, pose=dict(st["pose"]), mood=dict(st["mood"]), music=st["music"], glow=st["glow"], opt=o, first=first, who=None, to=None, text=None); first = False
        if body.startswith("~"):
            s["seconds"] = float(body[1:].split()[0])
        else:
            who, _, text = body.partition(":"); who, _, to = who.strip().partition(">"); s.update(who="dan" if who == "N" else who, to=to or None, text=text.strip())
            if not s["text"]:
                raise ValueError(f"dòng {no}: thiếu lời")
        shots.append(s)
    return dict(title=title, name=name, slug=Path(path).stem, shots=shots)


def voice_lines(film):
    """{giọng: [lời...]} theo thứ tự trong phim."""
    out = {}
    for s in film["shots"]:
        if s["text"]:
            out.setdefault(SHARED.get(s["who"], s["who"]), []).append(spoken(s["text"]))
    return out
