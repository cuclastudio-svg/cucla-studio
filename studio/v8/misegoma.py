"""Gate Mise-goma (Dominant Impact Panel) — design/MISE_GOMA.md, L036.

validate(story) -> danh sách beat cao trào hợp lệ; lỗi → ValueError("HOLD misegoma: ...").
Không có beat "panel": "misegoma" thì không kiểm gì (kỹ thuật dùng thỉnh thoảng).
"""
REASONS = {"twist", "decisive_action", "disaster", "big_reveal", "key_debut"}
FIELDS = ("reason", "build_1", "build_2", "climax", "focus", "emotion", "why_big")


def _hold(why):
    raise ValueError("HOLD misegoma: " + why)


def _sec(b):
    return float(b.get("seconds") or len(str(b.get("spoken", "")).split()) / 3.4)


def validate(story):
    beats = story.get("beats") or []
    long = story.get("format") == "longform"
    hits = [i for i, b in enumerate(beats) if b.get("panel") == "misegoma"]
    if not hits:
        return []
    if not long and len(hits) > 1:
        _hold("Short chỉ được 1 khung Mise-goma")
    t, starts = 0.0, []
    for b in beats:
        starts.append(t)
        t += _sec(b)
    seen_chapters = set()
    for n, i in enumerate(hits):
        b = beats[i]
        tag = b.get("beat_id", str(i))
        if i < 2:
            _hold(f"{tag}: cần đủ 2 cảnh tạo đà phía trước")
        m = b.get("misegoma") or {}
        missing = [k for k in FIELDS if not str(m.get(k, "")).strip()]
        if missing:
            _hold(f"{tag}: thiếu khai báo {missing}")
        if m["reason"] not in REASONS:
            _hold(f"{tag}: lý do '{m['reason']}' không đủ tầm (chỉ {sorted(REASONS)})")
        b1, b2 = beats[i - 2], beats[i - 1]
        if b1.get("panel") != "build" or b2.get("panel") != "build":
            _hold(f"{tag}: hai beat ngay trước phải là panel 'build'")
        s1, s2, sc = _sec(b1), _sec(b2), _sec(b)
        if max(s1, s2) > 2.5:
            _hold(f"{tag}: cảnh tạo đà dài quá 2,5 s ({s1:.1f}/{s2:.1f})")
        if s2 > s1 + 0.05:
            _hold(f"{tag}: cảnh tạo đà 2 phải nhanh hơn hoặc bằng cảnh 1 (tăng tốc)")
        if sc < 3.0 or sc < 1.6 * (s1 + s2) / 2:
            _hold(f"{tag}: cảnh cao trào phải ≥ 3 s và ≥ 1,6× cảnh tạo đà ({sc:.1f}s)")
        if len(str(b.get("spoken", "")).split()) > 12:
            _hold(f"{tag}: lời cảnh cao trào quá 12 chữ")
        if len(b.get("copy") or []) > 1:
            _hold(f"{tag}: chữ trong hình cảnh cao trào tối đa 1 dòng")
        if n and hits[n - 1] >= i - 3:
            _hold(f"{tag}: hai Mise-goma quá gần nhau")
        if long:
            ch = b.get("chapter")
            if ch in seen_chapters:
                _hold(f"{tag}: chương {ch} đã có Mise-goma")
            seen_chapters.add(ch)
            if n and starts[i] - starts[hits[n - 1]] < 60:
                _hold(f"{tag}: cách Mise-goma trước < 60 giây")
    return [beats[i].get("beat_id", i) for i in hits]
