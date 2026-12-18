"""Kiểm lời đọc tập mới trước khi thu giọng (chủ kênh 14/12/2026).

Áp cho story có voice_tone (thế hệ kịch bản mới); tập cũ đã duyệt không bị chặn lại.
1. Chữ đạo diễn không được lọt vào lời Elio: "Cục Lạ nhìn máy quay:", "(cười)", "[SFX]", "Cảnh 3", "Elio:".
2. Nhịp clip ngắn: mỗi cảnh ≤ 22 chữ và ≤ 3,0 chữ/giây theo seconds dự kiến (để còn chỗ nhấn nhá).
"""
import re

STAGE = [
    (r"\b(nhìn|quay|ngó)\s+(vào\s+|thẳng\s+)?(máy\s+quay|ống\s+kính|camera)\s*:", "chỉ dẫn diễn xuất trước dấu hai chấm"),
    (r"\b(nói|hét|thì\s+thầm|cười|thở\s+dài)\s*:", "lời dẫn thoại kiểu kịch bản"),
    (r"[\(\[\{].*?[\)\]\}]", "ghi chú trong ngoặc"),
    (r"\b(SFX|BGM|CUT|ZOOM|VO|OS)\b", "thuật ngữ dựng"),
    (r"^\s*(Elio|Cục Lạ|Bíp|Người kể)\s*:", "tên người nói đầu câu"),
    (r"\b[Cc]ảnh\s+\d+", "đánh số cảnh"),
]
MAX_WORDS, MAX_RATE = 22, 3.0
# Khung clip ngắn (chủ kênh 14/12/2026): ~90 giây, cuốn từ đầu tới cuối.
SHORT_SECONDS = (80, 95)       # mục tiêu 90 s; trần 95 s để file ≤ 23,5 MB cho Telegram
HITS = {"surprise", "wow", "reveal", "gag", "twist", "question"}   # điểm "dopamine"
MAX_GAP = 12                   # không quá 12 s liền không có điểm cuốn
WOW_BY = 25                    # cú "wow" đầu tiên trước giây 25


def retention(data):
    """Bản đồ cuốn của clip ngắn: mỗi beat khai báo "hit" (surprise/wow/reveal/gag/twist/question
    hoặc explain). Mở bằng surprise, wow trước 25 s, không quá 12 s giải thích liền
    không có điểm cuốn, kết bằng gag."""
    rows = data.get("beats", [])
    errs = []
    total = sum(float(b.get("seconds") or 0) for b in rows)
    lo, hi = SHORT_SECONDS
    if not lo <= total <= hi:
        errs.append(f"tổng {total:.1f}s ngoài khung {lo}–{hi}s (mục tiêu 90s; để dư ≥1s dưới trần)")
    hits = [b.get("hit") for b in rows]
    if any(h not in HITS | {"explain"} for h in hits):
        errs.append("mỗi beat cần 'hit' ∈ surprise/wow/reveal/gag/twist/question/explain")
        return errs
    if hits[0] != "surprise":
        errs.append("beat 1 phải là 'surprise' (mở đầu giữ chân, bất ngờ)")
    if hits[-1] != "gag":
        errs.append("beat cuối phải là 'gag' (kết hài)")
    t, last, wow, run = 0.0, 0.0, None, 0
    for i, (b, h) in enumerate(zip(rows, hits), 1):
        sec = float(b.get("seconds") or 0)
        if h in HITS:
            if t - last > MAX_GAP:
                errs.append(f"beat {i}: {t - last:.0f}s giải thích liền không có điểm cuốn (> {MAX_GAP}s)")
            last = t + sec
            run = 0

        if h == "wow" and wow is None:
            wow = t
        t += sec
    if t - last > MAX_GAP:
        errs.append(f"đoạn cuối {t - last:.0f}s không có điểm cuốn")
    if wow is None or wow > WOW_BY:
        errs.append(f"cần cú 'wow' trước giây {WOW_BY}")
    return errs


def check(data):
    """Trả về danh sách cảnh báo; raise khi có lỗi chặn (chỉ với tập khai báo voice_tone)."""
    strict = bool(data.get("voice_tone"))
    errors, warns = [], []
    short = data.get("format") != "longform"
    for i, b in enumerate(data.get("beats", []), 1):
        line = str(b.get("spoken", ""))
        for pat, why in STAGE:
            if re.search(pat, line, re.I):
                (errors if strict else warns).append(f"beat {i}: {why} — '{line[:60]}'")
        if short:
            n = len(line.split())
            sec = float(b.get("seconds") or 0)
            if n > MAX_WORDS:
                (errors if strict else warns).append(f"beat {i}: {n} chữ > {MAX_WORDS}, tách cảnh")
            if sec and n / sec > MAX_RATE:
                (errors if strict else warns).append(f"beat {i}: {n / sec:.1f} chữ/giây > {MAX_RATE}, nới thời lượng")
    if short:
        (errors if strict else warns).extend(retention(data))
    if errors:
        raise ValueError("HOLD script: " + "; ".join(errors))
    return warns
