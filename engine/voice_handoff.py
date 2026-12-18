"""Nhờ người khác thu giọng phim dài rồi nhận về.

  python -m engine.voice_handoff out    <T01.txt> <thư mục>   bộ bàn giao cho các giọng còn thiếu
  python -m engine.voice_handoff import <T01.txt> <thư mục>   nhận <id>.wav, kiểm rồi cất vào voice-bank/cast (không gọi dịch vụ giọng)
Bản nhận về dùng đúng khóa như bản tự lấy, nên luồng phim dài thấy là dùng luôn.
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from engine import cast_voice as C
from engine.voice import ROOT, digest, wav_info

TEXT = ROOT / "engine/voice_handoff_kit"


def words(lines):
    return sum(len(x.split()) for x in lines)


def out(lines, bank, dst, title):
    cfg = json.loads(C.CAST.read_text(encoding="utf-8")); dst = Path(dst); rows = []
    for d in ("loi_doc", "yeu_cau", "giong_mau"):
        (dst / d).mkdir(parents=True, exist_ok=True)
    for who, q in lines.items():
        p = C.profile(who, q)
        if C.valid(C.take(bank, who, p), p):
            continue
        c = cfg["cast"][who]; (dst / "loi_doc" / f"{who}.txt").write_text("\n".join(q) + "\n", encoding="utf-8")
        (dst / "yeu_cau" / f"{who}.json").write_text(json.dumps(dict(path=p[0], body=p[2], words=words(q), lines=len(q)), ensure_ascii=False, indent=1), encoding="utf-8")
        old = [m for m in Path(bank).glob(f"cast/{who}/*/meta.json") if json.loads(m.read_text(encoding="utf-8"))["voice"] == c["voice"]]; ref = ""
        if old:
            shutil.copy(old[0].parent / "voice.wav", dst / "giong_mau" / f"{who}_mau.wav"); ref = f" Nghe mẫu: `giong_mau/{who}_mau.wav`."
        rows.append(f"### {c['name']} → lưu tên `{who}.wav`\n- Giọng: **{c['voice']}**. {len(q)} câu, dài chừng {words(q) / 3:.0f} giây.{ref}\n- Lời: `loi_doc/{who}.txt`\n- Chỉ dẫn giọng (dán nguyên văn):\n\n```\n{p[1]['style']}\n```\n")
    (dst / "BAN_GIAO.md").write_text((TEXT / "BAN_GIAO.md").read_text(encoding="utf-8").replace("{TAP}", title).replace("{MA}", title.split()[-1]).replace("{MODEL}", cfg["model"]).replace("{GIONG}", "\n".join(rows)).replace("{FILES}", ", ".join(f"`{p.stem}.wav`" for p in sorted((dst / "loi_doc").glob("*.txt")))), encoding="utf-8")
    shutil.copy(TEXT / "lay_giong.py", dst); return rows


def take_in(lines, bank, src):
    """→ (đã cất, lỗi). Không đè bản tự lấy; chỉ thay bản nhận về trước đó khi có file mới."""
    ok, bad = [], []
    for f in sorted(Path(src).glob("*.wav")):
        who = f.stem.lower()
        if who not in lines:
            bad.append(f"{f.name}: không có nhân vật này trong tập"); continue
        q = lines[who]; p = C.profile(who, q); d = C.take(bank, who, p); src_sha = digest(f)
        if C.valid(d, p):
            m = json.loads((d / "meta.json").read_text(encoding="utf-8"))
            if m.get("source") != "import" or m.get("source_sha256") == src_sha:
                continue
        with tempfile.TemporaryDirectory() as t:
            w = Path(t) / "voice.wav"
            try:
                try:
                    wav_info(f); shutil.copy(f, w)
                except Exception:                                 # khác chuẩn 24 kHz mono 16 bit thì đổi
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", "-map_metadata", "-1", "-fflags", "+bitexact", str(w)], check=True)
                n = wav_info(w); v = words(q) / n
                if not 1.4 <= v <= 5.5:
                    raise ValueError(f"dài {n:.0f} giây cho {words(q)} chữ, có vẻ thiếu hoặc thừa lời")
            except Exception as e:
                bad.append(f"{f.name}: {e}"); continue
            d.mkdir(parents=True, exist_ok=True); shutil.copy(w, d / "voice.wav")
        (d / "meta.json").write_text(json.dumps(dict(key=C.identity(p), who=who, voice=p[1]["voice"], model=C.MODEL, style=p[1]["style"], lines=q, duration=n, wav_sha256=digest(d / "voice.wav"), source="import", source_sha256=src_sha), ensure_ascii=False, indent=1), encoding="utf-8"); ok.append(who)
    return ok, bad


def main(argv):
    from longform.film import read, voice_lines
    bank = ROOT / "voice-bank"; f = Path(argv[1]); lines = voice_lines(read(f))
    if argv[0] == "out":
        print(len(out(lines, bank, argv[2], f"Tần Số 47 · {f.stem}")), "giọng cần thu"); return
    ok, bad = take_in(lines, bank, argv[2]); print("ĐÃ NHẬN", ok or "không có file mới")
    for b in bad:
        print("::warning::Chưa nhận " + b)
    if ok:
        git = lambda *a: subprocess.run(["git", "-C", str(bank), *a], check=True)
        git("add", "cast"); git("commit", "-qm", "Nhận giọng thu hộ [skip ci]"); git("push", "-q", "origin", "HEAD:voice-bank")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("out", "import"):
        sys.exit(__doc__)
    main(sys.argv[1:])
