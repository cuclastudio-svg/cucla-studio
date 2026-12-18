"""Tự căn lời theo bản thu Elio (không cần ASR, không gọi dịch vụ ngoài).

Tiếng Việt đơn âm tiết: mỗi chữ ≈ một đỉnh năng lượng. Ranh giới cảnh được chọn trong các
khoảng lặng sao cho số âm tiết đo được ở mỗi câu khớp số chữ của câu đó (quy hoạch động).
Kết quả kèm báo cáo độ khớp; lệch lớn thì HOLD thay vì đoán.
"""

import json
import math
import re
import wave

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt

FPS = 30


def _read(path):
    with wave.open(str(path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(axis=1)
    return x, sr


def syllables(x, sr):
    sos = butter(4, [300, 3000], btype="band", fs=sr, output="sos")
    y = sosfiltfilt(sos, x)
    hop = int(sr * 0.005)
    env = np.sqrt(np.convolve(y**2, np.ones(hop * 4) / (hop * 4), "same"))[::hop]
    db = 20 * np.log10(gaussian_filter1d(env, 4) + 1e-6)
    peaks, _ = find_peaks(db, prominence=4, distance=22, height=-38)
    return peaks * 0.005


def pauses(x, sr, min_s=0.15):
    hop = int(sr * 0.01)
    e = np.sqrt(np.convolve(x**2, np.ones(hop) / hop, "same"))[::hop]
    sil = 20 * np.log10(e + 1e-6) < -42
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if (j - i) * 0.01 >= min_s:
                runs.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return runs


def measure(wav, lines):
    """Trả về (bounds giây, report). bounds có len(lines)+1 phần tử, bắt đầu 0, kết thúc tổng thời lượng."""
    x, sr = _read(wav)
    total = len(x) / sr
    pt = syllables(x, sr)
    words = [len(l.split()) for l in lines]
    L = len(lines)
    cands = [(0.0, 0.0)] + [(a, b) for a, b in pauses(x, sr) if 0.5 < a < total - 0.3] + [(total, total)]
    C = len(cands)
    scale = len(pt) / max(1, sum(words))

    def count(a, b):
        return int(((pt >= a) & (pt < b)).sum())

    NEG = -1e18
    dp = np.full((L + 1, C), NEG)
    back = np.full((L + 1, C), -1, int)
    dp[0][0] = 0
    for k in range(1, L + 1):
        for c in range(1, C):
            if (k < L) == (c == C - 1):
                continue
            gap = (cands[c][1] - cands[c][0]) if c < C - 1 else 1.0
            for p in range(c):
                if dp[k - 1][p] == NEG:
                    continue
                e = words[k - 1] * scale
                m = count(cands[p][1], cands[c][0])
                s = dp[k - 1][p] + 2 * gap - abs(m - e) / math.sqrt(e + 1) * 3
                if s > dp[k][c]:
                    dp[k][c] = s
                    back[k][c] = p
    if dp[L][C - 1] == NEG:
        raise ValueError("HOLD align: không đủ khoảng lặng cho số câu")
    seq, c = [], C - 1
    for k in range(L, 0, -1):
        seq.append(c)
        c = back[k][c]
    seq = [0] + seq[::-1]
    bounds = [0.0] + [round(min(cands[c][0] + 0.25, sum(cands[c]) / 2), 3) for c in seq[1:-1]] + [round(total, 3)]
    rows = []
    for i in range(L):
        m = count(cands[seq[i]][1], cands[seq[i + 1]][0])
        rows.append(dict(line=i + 1, start=bounds[i], end=bounds[i + 1], syllables=m, words=words[i],
                         ratio=round(m / max(1, words[i]), 3)))
    ratios = [r["ratio"] for r in rows if r["words"] >= 5]
    med = float(np.median(ratios)) if ratios else 1.0
    bad = [r for r in rows if r["words"] >= 5 and abs(r["ratio"] - med) > 0.3]
    report = dict(method="pauses+syllables", total=round(total, 3), median_ratio=round(med, 3),
                  suspicious=[r["line"] for r in bad], rows=rows)
    if len(bad) > max(1, L // 8):
        raise ValueError(("HOLD align: nhiều câu lệch âm tiết", [r["line"] for r in bad]))
    return bounds, report, pt


def frame_bounds(bounds, decoded_samples, sample_rate=48000):
    """Snap interior cuts to nearest frame, ceil the final frame to preserve ALL speech.
    
    The same decoded PCM clock used by mix() is authoritative at the tail.
    Reject disagreement with the WAV duration rather than stretch or truncate speech.
    """
    if type(decoded_samples) is not int or decoded_samples<=0 or sample_rate<=0 or sample_rate%FPS:
        raise ValueError("HOLD align: invalid decoded sample clock")
    if len(bounds)<2 or bounds[0]!=0 or abs(bounds[-1]-decoded_samples/sample_rate)>.002:
        raise ValueError("HOLD align: decoded duration differs from measured WAV")
    samples_per_frame=sample_rate//FPS
    end=(decoded_samples+samples_per_frame-1)//samples_per_frame
    frames=[round(t*FPS) for t in bounds[:-1]]+[end]
    if any(a>=b for a,b in zip(frames,frames[1:])):
        raise ValueError("HOLD align: empty frame interval")
    return frames

def _chunks(words, fits):
    out, cur = [], []
    for wd in words:
        cur.append(wd)
        if (re.search(r"[,.?!…:]$", wd) and len(cur) >= 3) or len(cur) >= 7:
            out.append(cur)
            cur = []
    if cur:
        if out and len(cur) <= 2:
            out[-1] += cur
        else:
            out.append(cur)
    res = []
    for ch in out:
        while not fits(" ".join(ch)) and len(ch) > 1:
            half = len(ch) // 2
            res.append(ch[:half])
            ch = ch[half:]
        res.append(ch)
    return res


def cues(bounds, lines, pt, fits, min_frames=15):
    """Câu phụ đề theo mốc âm tiết thật; nối lại đúng nguyên văn từng câu."""
    starts = {round(b * FPS) for b in bounds}
    out = []
    for i, line in enumerate(lines):
        a, z = bounds[i], bounds[i + 1]
        fa, fz = round(a * FPS), round(z * FPS)
        words = line.split()
        P = pt[(pt >= a) & (pt < z)]

        def t_of(k):
            if len(P) == 0:
                return a + (z - a) * k / len(words)
            return P[min(len(P) - 1, int(round(k * len(P) / len(words))))] - 0.08

        chs = _chunks(words, fits)
        firsts, k = [], 0
        for ch in chs:
            firsts.append(k)
            k += len(ch)
        fr = [fa] + [max(fa, round(t_of(s) * FPS)) for s in firsts[1:]]
        for j, ch in enumerate(chs):
            e = fr[j + 1] if j + 1 < len(chs) else fz
            out.append([int(fr[j]), int(e), " ".join(ch)])
    # Gộp câu quá ngắn vào câu trước cùng cảnh (hoặc câu sau nếu là câu đầu cảnh).
    merged = []
    for cue in out:
        if cue[1] - cue[0] < min_frames and merged and cue[0] not in starts and fits(merged[-1][2] + " " + cue[2]):
            merged[-1] = [merged[-1][0], cue[1], merged[-1][2] + " " + cue[2]]
        else:
            merged.append(cue)
    res, i = [], 0
    while i < len(merged):
        cue = merged[i]
        if cue[1] - cue[0] < min_frames and i + 1 < len(merged) and merged[i + 1][0] not in starts:
            nxt = merged[i + 1]
            text = cue[2] + " " + nxt[2]
            if fits(text):
                res.append([cue[0], nxt[1], text])
                i += 2
                continue
            mid = cue[0] + max(min_frames, (nxt[1] - cue[0]) // 2)
            res += [[cue[0], mid, cue[2]], [mid, nxt[1], nxt[2]]]
            i += 2
            continue
        res.append(cue)
        i += 1
    return res


def attach(plan, cue_list):
    """Gắn phụ đề vào kế hoạch dựng; kiểm khớp nguyên văn và không tràn cảnh."""
    from ink import mask

    beats = [dict(b, subtitles=[]) for b in plan["beats"]]
    last = 0
    for a, z, text in cue_list:
        if not (last <= a < z <= plan["frames"]) or z - a < 15 or mask(text, 53, "inter", 808)[3] < 46:
            raise ValueError(("HOLD: subtitle timing or width", a, z, text))
        beat = next(b for b in beats if b["start_frame"] <= a < b["end_exclusive"])
        if z > beat["end_exclusive"]:
            raise ValueError(("HOLD: subtitle exceeds shot", text))
        beat["subtitles"].append([a, z, text])
        last = z
    for b in beats:
        if " ".join(t for _, _, t in b["subtitles"]) != b["spoken"]:
            raise ValueError(("HOLD: subtitle differs from narration", b["beat_id"]))
    return dict(plan, beats=beats)
