"""Cắt một lượt thu dài thành từng câu. Nhận dạng chữ (faster-whisper, chạy trên GitHub) để biết câu nào ở đâu,
rồi đặt nhát cắt vào giữa khoảng lặng dài nhất quanh ranh giới. Không có bộ nhận dạng thì dò theo số âm tiết."""
import difflib, json, math, re, unicodedata
from pathlib import Path

import numpy as np
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "studio/v8"))
import autoalign as A  # noqa: E402


def toks(t):
    t = unicodedata.normalize("NFD", t.lower().replace("đ", "d")); t = "".join(c for c in t if not unicodedata.combining(c)); return re.findall(r"[a-z0-9]+", t)


def recognise(wav, cache):
    cache = Path(cache)
    if cache.exists():
        return json.loads(cache.read_text())
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    x, sr = A._read(wav); g = math.gcd(sr, 16000); x = resample_poly(x, 16000 // g, sr // g).astype(np.float32)      # đưa mẫu âm thẳng, khỏi qua PyAV
    m = WhisperModel("small", device="cpu", compute_type="int8"); seg, _ = m.transcribe(x, language="vi", word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=False)
    w = [[x.word, round(x.start, 3), round(x.end, 3)] for s in seg for x in s.words]; cache.write_text(json.dumps(w, ensure_ascii=False)); return w


def windows(lines, heard, total):
    """Ghép chuỗi chữ nghe được với lời gốc → với mỗi ranh giới câu: (lúc dứt chữ khớp cuối câu trước, lúc bắt đầu chữ khớp đầu câu sau), tỷ lệ khớp."""
    want, owner = [], []
    for i, l in enumerate(lines):
        for t in toks(l):
            want.append(t); owner.append(i)
    got, at = [], []
    for w, a, b in heard:
        for t in toks(w):
            got.append(t); at.append((a, b))
    sm = difflib.SequenceMatcher(None, want, got, autojunk=False); first, last, hit = {}, {}, [0] * len(lines)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            i = owner[a + k]; hit[i] += 1; first.setdefault(i, at[b + k][0]); last[i] = at[b + k][1]
    lo = [max([last[j] for j in range(i) if j in last] or [0]) for i in range(1, len(lines))]; hi = [min([first[j] for j in range(i, len(lines)) if j in first] or [total]) for i in range(1, len(lines))]
    return [(min(a, b), max(a, b)) for a, b in zip(lo, hi)], sum(hit) / len(want)


def by_syllables(wav, lines, win=None):
    """win: khung thời gian từng ranh giới do bộ nhận dạng chỉ ra; nhát cắt ra ngoài khung thì bị phạt nặng.
    Quy hoạch động như autoalign nhưng chỉ xét ứng viên gần vị trí dự kiến, nên chạy được cả trăm câu."""
    x, sr = A._read(wav); total = len(x) / sr; pt = np.sort(A.syllables(x, sr)); w = [len(l.split()) for l in lines]; scale = len(pt) / sum(w)
    C = [(0., 0.)] + [(a, b) for a, b in A.pauses(x, sr, .12) if .3 < a < total - .2] + [(total, total)]; n = np.array([np.searchsorted(pt, (a + b) / 2) for a, b in C]); cum = np.cumsum([0] + w) * scale
    dp = {0: (0., None)}; rows = [dp]
    for k in range(1, len(lines) + 1):
        new = {}
        for c in ([len(C) - 1] if k == len(lines) else range(1, len(C) - 1)):
            if abs(n[c] - cum[k]) > 45 and not (win and k < len(lines)):
                continue
            gap = min(1.4, C[c][1] - C[c][0]) if k < len(lines) else 1; e = w[k - 1] * scale; best = None; far = 0
            if win and k < len(lines):
                m = (C[c][0] + C[c][1]) / 2; far = max(0, win[k - 1][0] - .3 - m, m - win[k - 1][1] - .3)
                if far > 4:
                    continue
            for p, (v, _) in rows[-1].items():
                if p < c:
                    s = v + 2.2 * gap - abs(n[c] - n[p] - e) / math.sqrt(e + 1) * (1 if win else 3) - 6 * far
                    if best is None or s > best[0]:
                        best = (s, p)
            if best:
                new[c] = best
        rows.append(new)
    if win and len(C) - 1 not in rows[-1]:                        # khung của bộ nhận dạng mâu thuẫn nhau: dò theo âm tiết
        return by_syllables(wav, lines)
    seq, c = [], len(C) - 1
    for k in range(len(lines), 0, -1):
        seq.append(c); c = rows[k][c][1]
    seq = seq[::-1]; return [0.0] + [round(sum(C[c]) / 2, 3) for c in seq[:-1]] + [total]


def trim(x, sr, pad=.06):
    e = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, "same")); on = np.nonzero(e > max(.004, e.max() * .03))[0]
    if not len(on):
        return x
    return x[max(0, on[0] - int(pad * sr)):on[-1] + int((pad + .08) * sr)]


def cut(wav, lines, cache=None, asr=True):
    """→ (list mẫu âm 24 kHz từng câu, báo cáo)."""
    x, sr = A._read(wav); total = len(x) / sr; rep = dict(method="syllables")
    syl = by_syllables(wav, lines); cuts = syl
    if asr:
        heard = recognise(wav, cache); win, ratio = windows(lines, heard, total); cuts = by_syllables(wav, lines, win); rep = dict(method="asr", matched=round(ratio, 3), differs=[i + 1 for i, (a, b) in enumerate(zip(cuts, syl)) if abs(a - b) > .5])
        rep["edges"] = []                                         # câu nghe ra chữ đầu/cuối khác lời gốc: để người soi trong nhật ký
        for i, (l, a, b) in enumerate(zip(lines, cuts, cuts[1:])):
            t = " ".join(w.strip() for w, p, q in heard if a <= (p + q) / 2 < b); u, v = toks(l), toks(t)
            if u and (not v or u[0] != v[0] or u[-1] != v[-1]):
                rep["edges"].append(f"{i + 1} @{a:.1f}+{b - a:.1f}s | {l} | {t}")
        if ratio < .55:
            raise ValueError(f"HOLD cắt giọng: chỉ khớp {ratio:.0%} lời")
    parts = [trim(x[int(a * sr):int(b * sr)], sr) for a, b in zip(cuts, cuts[1:])]; rate = np.median([len(l.split()) / (len(p) / sr) for l, p in zip(lines, parts)])
    rep["odd"] = [(i + 1, round(len(p) / sr, 2), l[:40]) for i, (l, p) in enumerate(zip(lines, parts)) if len(p) / sr < .12 + len(l.split()) / rate * .42 or len(p) / sr > 1.6 + len(l.split()) / rate * 1.9]
    if len(rep["odd"]) > max(2, len(lines) // 8):
        raise ValueError(f"HOLD cắt giọng: nhiều câu dài/ngắn bất thường {rep['odd']}")
    return parts, rep
