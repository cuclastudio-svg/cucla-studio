#!/usr/bin/env python3
"""Thu các giọng còn thiếu. Chỉ cần Python 3, không cài thêm gì.

  Mac/Linux:  export GEMINI_API_KEY=...      rồi  python3 lay_giong.py
  Windows:    set GEMINI_API_KEY=...         rồi  python lay_giong.py
Thu một người:  python3 lay_giong.py vien
Mỗi người đúng MỘT lượt gọi. Đã có <id>.wav thì bỏ qua. Google báo 429 là dừng hẳn, không gọi dồn.
"""
import base64, io, json, os, sys, time, urllib.error, urllib.request, wave
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")             # cửa sổ lệnh Windows
HERE = Path(__file__).resolve().parent
KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not KEY:
    sys.exit("Chưa có GEMINI_API_KEY. Đừng ghi khóa vào file hay gửi vào chat.")
jobs = [p for p in sorted((HERE / "yeu_cau").glob("*.json")) if not sys.argv[1:] or p.stem in sys.argv[1:]]
first = True
for p in jobs:
    out = HERE / f"{p.stem}.wav"
    if out.exists():
        print("ĐÃ CÓ", out.name); continue
    if not first:
        time.sleep(25)                                            # tối đa 3 lượt mỗi phút
    first = False; job = json.loads(p.read_text(encoding="utf-8"))
    req = urllib.request.Request("https://generativelanguage.googleapis.com/" + job["path"], data=json.dumps(job["body"]).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            sys.exit(f"DỪNG ở {p.stem}: hết hạn mức (429). File đã thu vẫn dùng được, lần sau chạy lại sẽ thu tiếp.")
        sys.exit(f"LỖI {p.stem}: {e.code} {e.read()[:400].decode(errors='replace')}")
    audio = [a for s in res.get("steps", []) if s.get("type") == "model_output" for a in s.get("content", []) if a.get("type") == "audio"]
    if len(audio) != 1:
        sys.exit(f"LỖI {p.stem}: không nhận được tiếng")
    raw = base64.b64decode(audio[0]["data"])
    with wave.open(io.BytesIO(raw)) as w:
        sec = w.getnframes() / w.getframerate()
    out.write_bytes(raw); v = job["words"] / sec; print("XONG", out.name, f"{sec:.0f} giây", "" if 1.4 <= v <= 5.5 else "← ĐỘ DÀI LẠ, nghe lại xem có thiếu lời không")
