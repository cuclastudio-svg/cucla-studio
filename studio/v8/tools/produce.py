"""Cục Lạ · sản xuất một tập từ story.json tới gói duyệt Telegram (một lệnh).

    python studio/v8/tools/produce.py episodes/<slug>/story.json [stop]

stop: gate | voice | align | picture | sound | mix | qc | export | pack | register (mặc định register)

Chạy từ thư mục gốc repo. Mỗi bước có dấu kiểm (stamp) và cache trong work/<slug>; chạy lại chỉ làm
phần thay đổi. Giọng Elio: tìm trong voice-bank theo khóa nội dung; thiếu thì gọi API một lần
(GEMINI_API_KEY, theo hạn mức trong engine.voice_store), không cần duyệt tay — chủ kênh đã duyệt
kịch bản trong chat. Không bao giờ tự đăng công khai: gói chỉ vào kho duyệt Telegram (HOLD).
"""

from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "studio/v8")]
from engine.voice_store import read_profile, identity, valid, digest, Store, profile  # noqa: E402
from engine.voice_identity import choose_style  # noqa: E402
from tools import studio14 as studio, audit14, finish33  # noqa: E402
import cache32, review26, continuity27, presence15, director14, mixdesk10, science25  # noqa: E402
import autoalign  # noqa: E402
from library import planner  # noqa: E402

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


# Đổi số này khi thay đổi cách dựng hình/âm thanh. Sửa code khác (đóng gói, gửi, kiểm) KHÔNG làm dựng lại.
RENDER_REV = "r1-2026-12-13"


def long_cover(film, data, plan, out):
    """Bìa 16:9 từ khung hình thật: beat Mise-goma, hoặc beat chỉ định ở cover.beat, hoặc 40 % phim; chữ tiêu đề nét mực."""
    from PIL import Image, ImageDraw, ImageFont
    beats = plan["beats"]
    want = (data.get("cover") or {}).get("beat")
    pick = next((i for i, b in enumerate(beats) if b.get("beat_id") == want), None)
    if pick is None:
        pick = next((i for i, b in enumerate(beats) if b.get("panel") == "misegoma"), None)
    t, at = 0.0, None
    for i, b in enumerate(beats):
        if i == pick:
            at = t + b["seconds"] * 0.6
        t += b["seconds"]
    at = at if at is not None else t * 0.4
    raw = out.with_suffix(".png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at:.2f}", "-i", str(film), "-frames:v", "1", str(raw)], check=True)
    im = Image.open(raw).convert("RGB")
    d = ImageDraw.Draw(im)
    title = (data.get("cover_title") or data["title"]).upper()
    font = None
    for f in sorted(Path(os.environ.get("CUCLA_FONTS", ROOT / "fonts")).glob("**/*Black*.otf")):
        font = ImageFont.truetype(str(f), 88)
        break
    font = font or ImageFont.load_default()
    words, lines, cur = title.split(), [], ""
    for w in words:
        if d.textlength((cur + " " + w).strip(), font=font) > 1500:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = 70
    for ln in lines[:2]:
        d.text((80, y), ln, font=font, fill="#FFC700", stroke_width=10, stroke_fill="#0B0F19")
        y += 104
    im.save(out, quality=92)
    raw.unlink(missing_ok=True)
    return dict(template="long_frame_v1", second=round(at, 2), lines=lines[:2])


def fmt_of(data):
    """Tập dài → 16:9 tuyến Telegram dài; mặc định tập ngắn 9:16."""
    return "long" if data.get("format") == "longform" and data.get("delivery") != "short_vertical" else "short"


def gate_story_cast(data):
    """Chặn trước TTS/dựng: giám đốc kịch bản (video dài), dàn nhân vật có rig, Mise-goma, tuyến giao."""
    import misegoma
    long = data.get("format") == "longform"
    if long or "cast_plan" in data:
        if str(ROOT / "longform") not in sys.path:
            sys.path.insert(0, str(ROOT))
        from longform.story_director import validate_story as director
        from longform.cast_selector import validate_cast
        (director if long else validate_cast)(data)
    spec = json.loads((ROOT / "characters/cast_v3/cast_v3.json").read_text(encoding="utf-8"))
    rigged, acts = set(spec["characters"]) | {"cucla"}, spec["per_character"]
    used = set((data.get("cast_plan") or {}).get("recurring") or [])
    for b in data.get("beats", []):
        tag = b.get("beat_id", "?")
        if (b.get("interaction") or {}).get("with"):
            used.add(b["interaction"]["with"])
        if b.get("duet"):
            import duet_v3
            duet_v3.validate(b["duet"])
            used.add(b["duet"]["with"])
        for c in b.get("cast") or []:
            if c.get("view") in ("side", "back"):
                raise ValueError(f"HOLD cast: {tag} {c.get('id')} chưa có bản vẽ góc {c['view']} — dùng 3/4 + lật hoặc che khuất")
            cid, act = c.get("id"), c.get("action", "idle")
            if cid not in rigged:
                raise ValueError(f"HOLD cast: {tag} gọi '{cid}' nhưng chưa có rig")
            if cid != "cucla" and act not in acts[cid]:
                raise ValueError(f"HOLD cast: {tag} {cid} chưa có động tác '{act}' ({acts[cid]})")
            used.add(cid)
    missing = sorted(used - rigged)
    if missing:
        raise ValueError("HOLD cast: nhân vật chưa có rig " + str(missing))
    hits = misegoma.validate(data)
    route = fmt_of(data)
    print("CAST OK", sorted(used) or ["cucla"], "· Mise-goma", hits or "không dùng", "· tuyến", route, flush=True)


def gate(story_path, production=False):
    """Cổng nội dung: nguồn/claim (science25), cấu trúc 4 hồi, nhịp đọc, bối cảnh, tư thế."""
    from visual_v22.check import require_story
    data = json.loads(story_path.read_bytes())
    require_story(data, production)  # Chỉ nhận story V2.2; sản xuất cần chủ kênh đã mở cổng.
    slug = data["slug"]
    if story_path.parent.name != slug:
        raise ValueError("HOLD: thư mục tập phải trùng slug")
    planner.validate_story(data)
    import script_lint
    for w in script_lint.check(data):
        print("LINT", w, flush=True)
    gate_story_cast(data)
    import reveal47
    reveal47.validate(data)
    plan = director14.direct(data, fmt_of(data))
    if fmt_of(data) == "long" and not 480 <= plan["frames"] / 30 <= 1200:
        raise ValueError(f"HOLD route: video dài phải 8–20 phút, dự kiến {plan['frames'] / 30:.0f}s")
    # Test actual thumbnail composition before spending TTS/render resources.
    if (data.get("cover") or {}).get("template") == "bright_v1":
        import cover
        with tempfile.TemporaryDirectory() as d:
            cover.make(data, Path(d)/"cover.jpg")
    dist = data.get("distribution", {})
    if fmt_of(data) == "short":
        from distribution.export import validate_captions
        validate_captions(dist)
    else:
        for k in ("fb", "yt_title", "yt_desc", "tiktok"):
            if not str(dist.get(k, "")).strip() or "#" in dist[k]:
                raise ValueError("HOLD: thiếu caption " + k)
    poses = [b["pose"] for b in plan["beats"]]
    from v22_sets import engine
    bad = []
    for j in range(len(plan["beats"])):
        try:
            engine.check_settled(plan, j)
        except ValueError as e:
            bad.append(str(e))
    if bad:
        raise ValueError("; ".join(bad))
    if len(set(poses)) < min(8, len(poses) // 2):
        raise ValueError("HOLD: quá ít tư thế khác nhau " + str(sorted(set(poses))))
    print("GATE OK", slug, len(plan["beats"]), "cảnh,", round(plan["frames"] / 30, 1), "giây dự kiến,",
          len(set(poses)), "tư thế", flush=True)
    return data, plan


PACK = int(os.environ.get("CUCLA_TTS_PACK_CHARS", "6000"))  # ~7 phút đọc, dưới trần audio mỗi lần gọi


def voice(slug, data):
    """Giọng Elio. Video dài: thu theo từng chương → sửa lời một chương chỉ thu lại đúng chương đó."""
    beats = data["beats"]
    if fmt_of(data) != "long" or not all(b.get("chapter") for b in beats):
        return voice_take(slug, data, [b["spoken"] for b in beats], ROOT / "approved-voice" / slug)
    groups = []
    for b in beats:
        if not groups or groups[-1][0] != b["chapter"]:
            groups.append((b["chapter"], []))
        groups[-1][1].append(b["spoken"])
    # Gom chương liền nhau thành gói ≤ PACK ký tự: ít lần gọi API hơn (hạn mức 10/ngày);
    # gói tham lam theo thứ tự nên sửa một chương chỉ đổi gói chứa nó.
    packs = []
    for ch, lines in groups:
        size = sum(len(x) for x in lines)
        if packs and packs[-1][1] + size <= PACK:
            packs[-1][0].extend(lines); packs[-1][1] += size
        else:
            packs.append([list(lines), size])
    groups = [(None, q[0]) for q in packs]
    parts, keys = [], []
    for n, (ch, lines) in enumerate(groups, 1):
        take, _, k = voice_take(f"{slug}_c{n:02d}", data, lines, ROOT / "approved-voice" / slug / f"c{n:02d}")
        parts.append(take / "Elio.wav"); keys.append(k)
    key = hashlib.sha256("|".join(keys).encode()).hexdigest()
    out = ROOT / "approved-voice" / slug / "combined"
    out.mkdir(parents=True, exist_ok=True)
    wav = out / "Elio.wav"
    stamp = out / "keys.json"
    if not (wav.exists() and stamp.exists() and json.loads(stamp.read_text()) == keys):
        lst = out / "list.txt"
        gap = out / "gap.wav"
        rate = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                                        "-of", "csv=p=0", str(parts[0])], text=True).strip()
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={rate}:cl=mono", "-t", "0.35",
                        "-c:a", "pcm_s16le", str(gap)], check=True)
        lst.write_text("".join(f"file '{x}'\nfile '{gap}'\n" for x in parts[:-1]) + f"file '{parts[-1]}'\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-ac", "1",
                        "-c:a", "pcm_s16le", str(wav)], check=True)
        stamp.write_text(json.dumps(keys))
    print("VOICE PACKS", len(parts), "· gói không đổi lời dùng lại cache", flush=True)
    return out, None, key


def tone_style(data, lines=None):
    """One shared style selector for production and preflight. Existing WAV keys stay valid."""
    tones = json.loads((ROOT / "config/voice_tones.json").read_text(encoding="utf-8"))
    if lines is None:
        lines = [b["spoken"] for b in data.get("beats", [])]
    def cached_legacy(style):
        cfg = json.loads((ROOT / "config/voice.json").read_text())
        cfg["style"] = style
        old = profile("\n".join(lines), cfg)
        return valid(ROOT / "voice-bank" / "takes" / identity(old), old)
    return choose_style(data, STYLE.read_text(), tones, cached_legacy)

def voice_take(slug, data, lines, folder):
    folder.mkdir(parents=True, exist_ok=True)
    transcript = "\n".join(lines)
    style = tone_style(data, lines)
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
    preflight = store.preflight(slug, p, allow=True, expected=key)
    if not preflight["ok"]:
        raise RuntimeError(
            "HOLD voice preflight: " + preflight["reason"] +
            " (key " + preflight["key"][:12] + ")"
        )
    print("VOICE PREFLIGHT OK", "cached" if preflight.get("cached") else "quota", flush=True)
    try:
        wav = store.resolve(slug, p, allow=True, expected=key)
    finally:
        if store.log.exists():
            save()
    print("NEW Elio", key, flush=True)
    return wav.parent, p, key


def run(story_path, stop):
    story_path = story_path.resolve()
    # gate/align không có khóa TTS chỉ là xem trước; từ bước giọng trở đi phải được mở cổng.
    preview_only = stop == "gate" or (stop == "align" and not os.environ.get("GEMINI_API_KEY"))
    data, draft_plan = gate(story_path, production=not preview_only)
    slug = data["slug"]
    work = ROOT / "work" / slug
    work.mkdir(parents=True, exist_ok=True)
    if data.get("library_schema")==1:
        import creative_gate
        def preview(tmp):
            report=creative_gate.preview(draft_plan,tmp/"preview_contact.jpg")
            write(tmp/"preview_report.json",report)
        stage(work,"preview",[digest(story_path),digest(Path(creative_gate.__file__)),cache32.engine("video")],
              ["preview_contact.jpg","preview_report.json"],preview)
    if stop == "gate":
        return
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
        decoded_samples=len(finish33.decode(wav,1))
        frames=autoalign.frame_bounds(bounds,decoded_samples)
        for beat, a, b in zip(story["beats"], frames[:-1], frames[1:], strict=True):
            beat["seconds"] = (b-a)/30
        # Preserve the acoustic interior boundaries used for syllable cues;
        # only extend the terminal boundary to the first full frame.
        bounds=list(bounds)
        bounds[-1]=frames[-1]/30
        report["frame_clock"]={"decoded_voice_samples_48k":decoded_samples,
                               "target_frames":frames[-1],
                               "tail_silence_samples":frames[-1]*1600-decoded_samples,
                               "terminal_rounding":"ceil; no speech trimming or tempo change"}
        story["science"]["review_hash"] = science25.digest(story)
        write(tmp / "timing.json", story)
        write(tmp / "cues.json", autoalign.cues(bounds, lines, pt, fits))
        write(tmp / "align_report.json", report)

    stage(work, "align", [digest(story_path), digest(wav), digest(ROOT / "studio/v8/autoalign.py"), digest(Path(finish33.__file__)), RENDER_REV, key],
          ["timing.json", "cues.json", "align_report.json"], align)
    plan = director14.read(work / "timing.json", fmt_of(data))
    review26.preflight(plan)
    picture_plan = autoalign.attach(plan, json.loads((work / "cues.json").read_bytes()))
    if any(b.get("protected_reveal") for b in picture_plan["beats"]):
        import reveal47
        report=reveal47.apply(picture_plan,wav)
        write(work/"reveal_report.json",report)
    if stop == "align":
        import creative_gate
        report=creative_gate.preview(picture_plan,work/"aligned_preview_contact.jpg")
        write(work/"aligned_preview_report.json",report)
        return
    code = RENDER_REV
    vis = [{k: v for k, v in b.items() if k not in ("sound", "claim", "cause", "result", "spoken")}
           for b in picture_plan["beats"]]

    if data.get("selective_revision"):
        import revision46
        revision46.build(data,picture_plan,wav,work,LIMIT,write)
        if stop in ("picture","sound","mix"):return
    else:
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
                raise ValueError(f"HOLD re-align required: picture={target} voice={len(vo)} samples; delta={target-len(vo)}")
            vo = np.pad(vo, ((0, target - len(vo)), (0, 0)))
            import audio26
            voice_stem=vo * finish33.gain(vo)
            bed_stem=bg * finish33.gain(bg) * 10 ** (-14 / 20)
            write(tmp/"mix_balance.json",audio26.balance_report(plan,voice_stem,bed_stem))
            track = mixdesk10.master(tmp, "spoken", voice_stem + bed_stem)
            (tmp / track["file"]).replace(tmp / "mix.wav")

        stage(work, "mix", [code, digest(wav), digest(work / "audio_mix.wav"), digest(Path(mixdesk10.__file__)),
                            digest(Path(finish33.__file__)), digest(ROOT / "studio/v8/audio26.py")], ["mix.wav","mix_balance.json"], mix)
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
    if data.get("library_schema")==1:
        import creative_gate
        def creative(tmp):
            report=creative_gate.inspect(picture_plan,json.loads((work/"proof.json").read_bytes()),work/"film.mp4",json.loads((work/"qc.json").read_bytes())["technical"],tmp/"creative_contact.jpg")
            write(tmp/"creative_review.json",report)
            print("CREATIVE REVIEW",report["summary"],flush=True)
        stage(work,"creative",[digest(Path(creative_gate.__file__)),digest(work/"qc.json"),digest(work/"proof.json"),digest(work/"film.mp4")],["creative_review.json","creative_contact.jpg"],creative)
    if stop == "qc":
        return
    master = f"Cucla-{slug}"

    def export(tmp):
        from subtitles40 import srt
        import cover

        (tmp / f"{master}.srt").write_text(srt(picture_plan), encoding="utf-8")
        shutil.copyfile(work / "film.mp4", tmp / f"{master}.mp4")
        if fmt_of(data) == "long":
            evidence = long_cover(work / "film.mp4", data, picture_plan, tmp / "cover.jpg")
        else:
            evidence = cover.make(json.loads(story_path.read_bytes()), tmp / "cover.jpg")
        write(tmp / "cover_report.json", evidence or {"template":"legacy","review":"not assessed"})

    stage(work, "export", [digest(work / "qc.json"), digest(work / "film.mp4"), digest(story_path),
                           digest(ROOT / "studio/v8/cover.py"), digest(ROOT / "library/thumbnail_rules.json"), cache32.engine("video")], [f"{master}.mp4", f"{master}.srt", "cover.jpg", "cover_report.json"], export)
    if stop == "export":
        return
    if fmt_of(data) == "long":
        from longform import route
        os.environ.setdefault("CUCLA_BACKEND_URL", WORKER)
        route.deliver(work, data, work / f"{master}.mp4", work / f"{master}.srt", work / "cover.jpg",
                      int(os.environ.get("GITHUB_RUN_ID", "1")), os.environ.get("GITHUB_SHA") or "0" * 40)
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
