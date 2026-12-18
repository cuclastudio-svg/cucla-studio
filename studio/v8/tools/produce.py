"""Cục Lạ · sản xuất một tập từ story.json tới gói duyệt Telegram (một lệnh).

    python studio/v8/tools/produce.py episodes/<slug>/story.json [stop]

stop: gate | voice | align | picture | sound | mix | qc | export | pack | register (mặc định register)

Chạy từ thư mục gốc repo. Mỗi bước có dấu kiểm (stamp) và cache trong work/<slug>; chạy lại chỉ làm
phần thay đổi. Giọng Elio: tìm trong voice-bank theo khóa nội dung; thiếu thì gọi API một lần
(GEMINI_API_KEY, theo hạn mức trong engine.voice_store), không cần duyệt tay — chủ kênh đã duyệt
kịch bản trong chat. Không bao giờ tự đăng công khai: gói chỉ vào kho duyệt Telegram (HOLD).
"""

from pathlib import Path
import argparse, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "studio/v8")]
from engine.voice_store import read_profile, identity, valid, digest, Store  # noqa: E402
from tools import studio14 as studio, audit14, finish33  # noqa: E402
import cache32, review26, continuity27, presence15, director14, mixdesk10, science25  # noqa: E402
import autoalign  # noqa: E402

STOPS = "gate voice align picture sound mix qc export pack register".split()
STYLE = ROOT / "approved-voice/vach_da/style.txt"  # chỉ dẫn giọng Elio chuẩn của kênh
WORKER = "https://cucla-review.cucla-studio.workers.dev"
LIMIT = 23_400_000  # Worker Telegram nhận tối đa 23,5 MB


def write(file, data):
    tmp = file.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    tmp.replace(file)


def stage(folder, name, inputs, files, build):
    stamp = folder / (name + ".stamp")
    key = review26.stamp(inputs)
    try:
        data = json.loads(stamp.read_bytes())
        if data["key"] == key and data["files"] == {f: digest(folder / f) for f in files}:
            print("HIT", name, flush=True)
            return
    except (ValueError, KeyError, OSError, TypeError):
        pass
    print("BUILD", name, flush=True)
    with tempfile.TemporaryDirectory(dir=folder) as d:
        tmp = Path(d)
        build(tmp)
        hashes = {f: digest(tmp / f) for f in files}
        for f in files:
            (tmp / f).replace(folder / f)
        write(stamp, dict(key=key, files=hashes))


def gate(story_path):
    """Cổng nội dung: nguồn/claim (science25), cấu trúc 4 hồi, nhịp đọc, bối cảnh, tư thế."""
    data = json.loads(story_path.read_bytes())
    slug = data["slug"]
    if story_path.parent.name != slug:
        raise ValueError("HOLD: thư mục tập phải trùng slug")
    plan = director14.direct(data)
    dist = data.get("distribution", {})
    for k in ("fb", "yt_title", "yt_desc", "tiktok"):
        if not str(dist.get(k, "")).strip() or "#" in dist[k]:
            raise ValueError("HOLD: thiếu caption " + k)
    poses = [b["pose"] for b in plan["beats"]]
    if len(set(poses)) < min(8, len(poses) // 2):
        raise ValueError("HOLD: quá ít tư thế khác nhau " + str(sorted(set(poses))))
    print("GATE OK", slug, len(plan["beats"]), "cảnh,", round(plan["frames"] / 30, 1), "giây dự kiến,",
          len(set(poses)), "tư thế", flush=True)
    return data, plan


def voice(slug, data):
    """Gói giọng tự sinh từ lời đọc (không ghi chú diễn xuất) + lấy WAV từ kho hoặc API."""
    folder = ROOT / "approved-voice" / slug
    folder.mkdir(parents=True, exist_ok=True)
    transcript = "\n".join(b["spoken"] for b in data["beats"])
    style = data.get("voice_style") or STYLE.read_text()
    (folder / "transcript.txt").write_text(transcript)
    (folder / "style.txt").write_text(style)
    p = read_profile(folder)
    key = identity(p)
    (folder / "approval.sha256").write_text(key + "\n")
    bank = ROOT / "voice-bank"
    take = bank / "takes" / key
    if valid(take, p):
        print("HIT Elio", key, flush=True)
        return take, p, key
    if not os.environ.get("GEMINI_API_KEY"):
        raise ValueError("HOLD voice: thiếu WAV trong kho và không có GEMINI_API_KEY")

    def save():
        def git(*a):
            subprocess.run(["git", "-C", str(bank), *a], check=True)

        (bank / "report.json").write_text(json.dumps(store.report(), indent=2))
        git("add", "usage.jsonl", "report.json")
        if (bank / "takes").exists():
            git("add", "takes")
        if subprocess.run(["git", "-C", str(bank), "diff", "--cached", "--quiet"]).returncode:
            git("commit", "-m", f"Elio take {slug} [skip ci]")
        git("push", "origin", "HEAD:voice-bank")

    store = Store(bank, checkpoint=save)
    try:
        wav = store.resolve(slug, p, allow=True, expected=key)
    finally:
        if store.log.exists():
            save()
    print("NEW Elio", key, flush=True)
    return wav.parent, p, key


def run(story_path, stop):
    story_path = story_path.resolve()
    data, _ = gate(story_path)
    slug = data["slug"]
    if stop == "gate":
        return
    work = ROOT / "work" / slug
    work.mkdir(parents=True, exist_ok=True)
    take, p, key = voice(slug, data)
    wav = take / "Elio.wav"
    if stop == "voice":
        return

    lines = [b["spoken"] for b in data["beats"]]

    def align(tmp):
        from ink import mask

        bounds, report, pt = autoalign.measure(wav, lines)
        fits = lambda t: mask(t, 53, "inter", 808)[3] >= 46  # noqa: E731
        story = json.loads(story_path.read_bytes())
        for beat, a, b in zip(story["beats"], bounds[:-1], bounds[1:], strict=True):
            beat["seconds"] = (round(b * 30) - round(a * 30)) / 30
        story["science"]["review_hash"] = science25.digest(story)
        write(tmp / "timing.json", story)
        write(tmp / "cues.json", autoalign.cues(bounds, lines, pt, fits))
        write(tmp / "align_report.json", report)

    stage(work, "align", [digest(story_path), digest(wav), digest(ROOT / "studio/v8/autoalign.py"), key],
          ["timing.json", "cues.json", "align_report.json"], align)
    plan = director14.read(work / "timing.json")
    review26.preflight(plan)
    if stop == "align":
        return
    picture_plan = autoalign.attach(plan, json.loads((work / "cues.json").read_bytes()))
    code = digest(Path(__file__))
    vis = [{k: v for k, v in b.items() if k not in ("sound", "claim", "cause", "result", "spoken")}
           for b in picture_plan["beats"]]

    def encode_picture(crf):
        pp = dict(picture_plan, crf41=crf)

        def picture(tmp):
            with ProcessPoolExecutor(2) as pool:
                rows = list(pool.map(studio.encode, [(pp, j, tmp) for j in range(len(plan["beats"]))]))
            continuity27.boundaries(rows)
            (tmp / "list.txt").write_text("".join("file '" + r["clip"] + "'\n" for r in rows))
            subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-f", "concat", "-i", str(tmp / "list.txt"),
                            "-an", "-c:v", "copy", str(tmp / "silent.mp4")], check=True)
            write(tmp / "proof.json", rows)

        stage(work, "picture", [code, cache32.engine("video"), vis, plan["fmt"], crf],
              ["silent.mp4", "proof.json"], picture)

    # Chọn mức nén để master vừa Worker Telegram (thử 16 → 17 → 18 → 19).
    crf = 16 if plan["frames"] <= 3000 else 17
    while True:
        encode_picture(crf)
        est = (work / "silent.mp4").stat().st_size + plan["frames"] / 30 * 25_500  # AAC ~200 kbps
        if est <= LIMIT or crf >= 19:
            break
        crf += 1
    if stop == "picture":
        return

    stage(work, "sound", [code, cache32.engine("audio"), plan], ["audio_mix.wav", "sound.json"],
          lambda tmp: studio.score((plan, tmp)))
    if stop == "sound":
        return

    def mix(tmp):
        import numpy as np

        target = plan["frames"] * 1600
        bg = finish33.decode(work / "audio_mix.wav", 2)[:target]
        vo = finish33.decode(wav, 1)
        if not 0 <= target - len(vo) <= 1600:
            raise ValueError("HOLD re-align required")
        vo = np.pad(vo, ((0, target - len(vo)), (0, 0)))
        track = mixdesk10.master(tmp, "spoken", vo * finish33.gain(vo) + bg * finish33.gain(bg) * 10 ** (-14 / 20))
        (tmp / track["file"]).replace(tmp / "mix.wav")

    stage(work, "mix", [code, digest(wav), digest(work / "audio_mix.wav"), digest(Path(mixdesk10.__file__)),
                        digest(Path(finish33.__file__))], ["mix.wav"], mix)
    if stop == "mix":
        return

    def mux(tmp):
        mixdesk10.mux(work / "silent.mp4", work / "mix.wav", tmp / "film.mp4")
        rows = json.loads((work / "proof.json").read_bytes())
        for r in rows:
            r["plan26"] = review26.stamp(picture_plan)
        write(tmp / "plan.json", picture_plan)
        write(tmp / "visual.json", dict(policy=presence15.VERSION, rows=rows, plan_sha256=digest(tmp / "plan.json"),
                                        video_sha256=digest(tmp / "film.mp4")))

    stage(work, "mux", [code, digest(work / "silent.mp4"), digest(work / "proof.json"), digest(work / "mix.wav"),
                        picture_plan], ["film.mp4", "plan.json", "visual.json"], mux)

    def qa(tmp):
        result = audit14.audit(work / "film.mp4")
        if result["errors"]:
            raise ValueError(result["errors"])
        write(tmp / "qc.json", dict(status="HOLD", publish=False, technical=result, voice_sha256=digest(wav)))

    stage(work, "qc", [code, digest(Path(audit14.__file__)), digest(Path(presence15.__file__)),
                       digest(work / "mux.stamp"), digest(wav)], ["qc.json"], qa)
    if stop == "qc":
        return
    master = f"Cucla-{slug}"

    def export(tmp):
        from subtitles40 import srt
        import cover

        (tmp / f"{master}.srt").write_text(srt(picture_plan), encoding="utf-8")
        shutil.copyfile(work / "film.mp4", tmp / f"{master}.mp4")
        cover.make(json.loads(story_path.read_bytes()), tmp / "cover.jpg")

    stage(work, "export", [digest(work / "qc.json"), digest(work / "film.mp4"), digest(story_path),
                           digest(ROOT / "studio/v8/cover.py")], [f"{master}.mp4", f"{master}.srt", "cover.jpg"], export)
    if stop == "export":
        return

    # Gói duyệt: cấu hình phân phối sinh từ story, bìa vừa dựng, QC kỹ thuật bắt buộc đạt.
    sys.path.insert(0, str(ROOT / "distribution"))
    import export as dist

    cfg_dir = work / "episodes"
    cfg_dir.mkdir(exist_ok=True)
    shutil.copyfile(work / "cover.jpg", cfg_dir / f"{slug}.jpg")
    d = data["distribution"]
    write(cfg_dir / f"{slug}.json", dict(
        episode=slug, version=int(data.get("version", 1)), title=data.get("cover_title") or data["title"],
        master=master, voice_sha256=digest(wav), thumbnail_sha256=digest(cfg_dir / f"{slug}.jpg"),
        fb=d["fb"], yt_title=d["yt_title"], yt_desc=d["yt_desc"], tiktok=d["tiktok"]))
    src = work / "source"
    src.mkdir(exist_ok=True)
    for f in (f"{master}.mp4", f"{master}.srt", "qc.json"):
        shutil.copyfile(work / f, src / f)
    bundle = work / "bundle"
    shutil.rmtree(bundle, ignore_errors=True)
    dist.ROOT = work  # export.pack đọc <ROOT>/episodes/<slug>.json
    run_id = int(os.environ.get("GITHUB_RUN_ID", "1"))
    commit = os.environ.get("GITHUB_SHA") or subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    m = dist.pack(src, bundle, slug, run_id, commit, master)
    print("PACKED", m["delivery_key"], round(m["media"]["master"]["size_bytes"] / 1e6, 2), "MB", flush=True)
    if stop == "pack":
        return
    os.environ.setdefault("CUCLA_BACKEND_URL", WORKER)
    dist.register(bundle)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story", type=Path)
    ap.add_argument("stop", nargs="?", default="register", choices=STOPS)
    a = ap.parse_args()
    run(a.story, a.stop)
