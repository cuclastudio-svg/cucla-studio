"""Tuyến giao VIDEO DÀI tự động (produce.py → Telegram dài). Mỗi bước có checkpoint trong work/<slug>/longform/,
chạy lại sẽ bỏ qua bước đã xong (preview, archive từng phần 16 MiB, đăng ký duyệt). Không đăng công khai.

1. Kiểm master 1920×1080 H.264/AAC 9–14 phút.
2. Bản xem nhanh 960×540 < 47 MB gửi vào chat duyệt của chủ kênh → message_id = preview.
3. Lưu master nguyên byte vào kho Telegram dài (longform.master.archive, resume theo offset, tải lại kiểm SHA).
4. Đăng ký manifest kind=longform lên Worker → thẻ duyệt Telegram (YouTube không công khai → Facebook).
"""
import hashlib
import json
import os
import re
import subprocess
import urllib.request
from pathlib import Path

from .archive import need
from .delivery import verify
from .master import Telegram, archive, describe, load
from .review import api

TAG_DEFAULT = ["Cục Lạ", "khoa học", "what if", "giả tưởng khoa học"]


def _json(path, value=None):
    if value is None:
        return json.loads(path.read_text()) if path.exists() else None
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2))
    return value


def preview(master, folder, title):
    done = _json(folder / "preview.json")
    if done:
        print("HIT longform preview", done["message_id"], flush=True)
        return done["message_id"]
    token, owner = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_OWNER_USER_ID"]
    need(re.fullmatch(r"\d+", owner), "owner")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(master)]))
    clip = folder / "preview.mp4"
    kbps = int(44_000_000 * 8 / dur / 1000) - 96
    need(kbps >= 250, "preview bitrate")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master), "-vf", "scale=960:540", "-c:v", "libx264", "-preset", "veryfast",
                    "-b:v", f"{kbps}k", "-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k", "-c:a", "aac", "-b:a", "96k",
                    "-movflags", "+faststart", str(clip)], check=True)
    need(clip.stat().st_size < 48_000_000, "preview size")
    r = subprocess.run(["curl", "--silent", "--max-time", "300", "-X", "POST", f"https://api.telegram.org/bot{token}/sendVideo",
                        "--form-string", "chat_id=" + owner, "-F", "video=@" + str(clip), "--form-string", "width=960",
                        "--form-string", "height=540", "--form-string", "supports_streaming=true",
                        "--form-string", "caption=" + title[:900] + " · bản xem nhanh 540p, master nguyên bản nằm trong kho dài"],
                       capture_output=True)
    try:
        v = json.loads(r.stdout)
        assert r.returncode == 0 and v["ok"] and str(v["result"]["chat"]["id"]) == owner
    except Exception:
        raise SystemExit("HOLD longform preview: kiểm chat chủ kênh trước khi chạy lại") from None
    return _json(folder / "preview.json", dict(message_id=v["result"]["message_id"]))["message_id"]


def captions(data):
    d = data["distribution"]
    tags = d.get("tags") or TAG_DEFAULT
    return dict(yt_title=d["yt_title"], yt_desc=d["yt_desc"], fb=d["fb"], tags=tags)


def deliver(work, data, master, srt, thumb, run_id, commit):
    version = int(data.get("version", 1))                          # biên nhận riêng từng bản: bản sửa không được trúng biên nhận bản cũ
    folder = work / "longform" / f"v{version}-{hashlib.sha256(Path(master).read_bytes()).hexdigest()[:16]}"
    folder.mkdir(parents=True, exist_ok=True)
    receipt = _json(folder / "receipt.json")
    if receipt:
        print("HIT longform register", receipt, flush=True)
        return receipt
    meta = verify(master)
    duration = meta["frames"] / 30
    need(540 <= duration <= 1200, f"thời lượng {duration:.0f}s ngoài 9–20 phút")
    msg = preview(master, folder, (data.get("cover_title") or data["title"]) + (f" · bản {version}" if version > 1 else ""))
    remote = Telegram()
    index = folder / "index.json"
    archive(master, index, folder / "restored.mp4", remote)   # resume theo index nếu run trước đứt giữa chừng
    (folder / "restored.mp4").unlink(missing_ok=True)
    state = load(index)
    a = describe(master)
    need(a == state["manifest"] and state.get("receipt") and len(a["parts"]) == len(state["ids"]), "archive mismatch")
    sha = meta["sha256"]
    health = api("wide-health", {})
    need(health.get("mode") == "live" and health.get("yt") and health.get("handle"), "tài khoản YouTube chưa kết nối")
    q = dict(status="HOLD", publish=False, technical=dict(sha256=sha, decode_ok=True, verified_restore=True, video_s=duration,
             fps="30/1", resolution=[1920, 1080], frames=meta["frames"], video="h264", audio="aac"))

    def asset(name, data_bytes):
        h = hashlib.sha256(data_bytes).hexdigest()
        obj = dict(object_key=f"cucla/media/{h}/{name}", sha256=h, size_bytes=len(data_bytes))
        api("assets/" + obj["object_key"], data_bytes, "ingest")
        return obj

    media = dict(master=dict(object_key=f"cucla/media/{sha}/master.mp4", sha256=sha, size_bytes=meta["size"]),
                 thumbnail=asset("thumb.jpg", thumb.read_bytes()), subtitle=asset("caption.srt", srt.read_bytes()),
                 qc=asset("qc.json", json.dumps(q).encode()))
    key = f"cucla-{data['slug']}-v{version}-{sha[:24]}"
    parts = [dict(offset=p["offset"], size=p["size"], sha256=p["sha256"], file=f) for p, f in zip(a["parts"], state["ids"], strict=True)]
    m = dict(schema_version=1, studio="cucla", qc_pass=True, review_only=True, editorial="HOLD",
             artifact=dict(repo="cuclastudio-svg/cucla-studio", run_id=run_id, commit=commit, name=f"cucla-produce-{run_id}"),
             disclosures=dict(rights=False, commercial=False, kids=False, synthetic=False), duration=duration, sha256=sha,
             delivery_key=key, kind="longform", privacy="unlisted", media=media, preview=msg,
             archive=dict(sha256=sha, size=a["size"], verified=True, parts=parts),
             episode=data["slug"], version=version, title=(data.get("cover_title") or data["title"])[:120], captions=captions(data))
    reg = api("videos", m, "ingest", **{"Idempotency-Key": key})
    need(reg["id"] == sha[:20], "registration")
    print("REGISTERED LONGFORM", reg, flush=True)
    return _json(folder / "receipt.json", dict(id=reg["id"], key=key, preview=msg, parts=len(parts)))
