"""Giọng nhân vật phim dài (ngoài Elio). Dùng chung hạn mức, sổ ghi và kho voice-bank với Elio.

  python -m engine.cast_voice film series/tan_so_47/phim/T01.txt [id ...]   mỗi nhân vật MỘT lượt gồm mọi lời của tập (bỏ qua bản đã có)
Lưu: voice-bank/cast/<id>/<khóa>/voice.wav + meta.json. Khóa = model + giọng + chỉ dẫn + lời; đổi lời mới thu mới.
"""
import json, os, subprocess, sys, time
from pathlib import Path
from engine.voice import ROOT, digest, wav_info
from engine.voice_store import MODEL, RPD, Store, day, identity, synth

CAST = ROOT / "series/tan_so_47/voices.json"


def profile(who, lines, cfg=None):
    cfg = cfg or json.loads(CAST.read_text(encoding="utf-8")); c = cfg["cast"][who]
    if cfg["model"] != MODEL or not lines or any(ch in "".join(lines) for ch in "[]<>"):
        raise ValueError("HOLD cast profile")
    style = c.get("style_full") or cfg["base_style"] + " " + c["style"]; block = dict(type="text", text="\n".join(lines), annotations=[dict(type="speech_metadata", style=style)])
    return ["v1beta/interactions", dict(model=MODEL, voice=c["voice"], temperature=1, api_version="v1beta", style=style),
            dict(model=MODEL, input=[dict(type="user_input", content=[block])], response_format=dict(type="audio", mime_type="audio/wav"),
                 generation_config=dict(speech_config=[dict(voice=c["voice"])], temperature=1), store=False)]


def take(bank, who, p):
    return Path(bank) / "cast" / who / identity(p)


def valid(path, p):
    try:
        m = json.loads((path / "meta.json").read_text(encoding="utf-8")); w = path / "voice.wav"
        return m["key"] == identity(p) and m["wav_sha256"] == digest(w) and wav_info(w) > 0
    except (OSError, KeyError, ValueError):
        return False


def blocked(store, p):
    """Trần theo CUCLA_TTS_RPD (chủ kênh cho mở rộng 16/12/2026); Google báo 429 thì dừng hẳn trong ngày."""
    now = store.clock(); rows = [r for r in store.rows() if r["day"] == day(now)]
    if any(r.get("code") == 429 for r in rows):
        return "Google báo hết hạn mức hôm nay (429)"
    if sum(r["event"] == "requests" for r in rows) >= RPD:
        return "hết lượt hôm nay"
    mine = [r for r in rows if r["key"] == identity(p) and r["event"] in ("requests", "failure")]; tries = sum(r["event"] == "requests" for r in mine)
    if tries and not (tries < 3 and mine[-1]["event"] == "failure" and (mine[-1].get("code") or 0) >= 500):      # máy chủ Google quá tải (5xx) thì được thử lại, tối đa 3 lần
        return "đã thử đúng lời này hôm nay"
    return None


def acquire(store, who, lines, send=synth, sleep=time.sleep):
    p = profile(who, lines); out = take(store.root, who, p); k = identity(p); tag = f"cast_{who}"
    if valid(out, p):
        store.emit(tag, k, "hit"); return out
    why = blocked(store, p)
    if why:
        store.emit(tag, k, "hold"); raise RuntimeError(f"HOLD {who}: {why}")
    while True:                                                   # tối đa 3 lượt/phút
        t = sorted(r["at"] for r in store.rows() if r["event"] == "requests" and store.clock() - r["at"] < 62)
        if len(t) < 3:
            break
        sleep(max(1, 62 - (store.clock() - t[0])))
    store.emit(tag, k, "requests", units=len(json.dumps(p[2], ensure_ascii=False).encode()) + 64); store.checkpoint()
    try:
        raw = send(p); out.mkdir(parents=True, exist_ok=True); w = out / "voice.wav"; w.write_bytes(raw); d = wav_info(w)
    except Exception as e:
        code = getattr(e, "code", None); store.emit(tag, k, "failure", code=code if isinstance(code, int) else None); store.checkpoint()
        raise RuntimeError(f"HOLD {who}: lỗi dịch vụ giọng {code if isinstance(code, int) else type(e).__name__}") from None
    (out / "meta.json").write_text(json.dumps(dict(key=k, who=who, voice=p[1]["voice"], model=MODEL, style=p[1]["style"], lines=lines, duration=d, wav_sha256=digest(w)), ensure_ascii=False, indent=1), encoding="utf-8")
    store.emit(tag, k, "success"); store.checkpoint(); return out


def main(argv):
    from longform.film import read, voice_lines
    bank = ROOT / "voice-bank"; lines = voice_lines(read(ROOT / argv[1]))

    def save():
        git = lambda *a, **k: subprocess.run(["git", "-C", str(bank), *a], check=k.get("check", True))
        (bank / "report.json").write_text(json.dumps(store.report(), indent=2)); git("add", "usage.jsonl", "report.json")
        if (bank / "cast").exists():
            git("add", "cast")
        if git("diff", "--cached", "--quiet", check=False).returncode:
            git("commit", "-qm", "Giọng nhân vật phim dài [skip ci]"); git("push", "-q", "origin", "HEAD:voice-bank")

    store = Store(bank, checkpoint=save); bad = []
    for who in argv[2:] or list(lines):
        try:
            out = acquire(store, who, lines[who]); print("OK", who, len(lines[who]), "câu", json.loads((out / "meta.json").read_text(encoding="utf-8"))["duration"], "giây", flush=True)
        except RuntimeError as e:
            print(e, flush=True); bad.append(who)
            if "429" in str(e) or "hết lượt" in str(e):
                break
    save()
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] != "film":
        sys.exit(__doc__)
    main(sys.argv[1:])
