"""Kiểm tra một phát trước khi đẩy story.json lên main (chat bất kỳ, GPT hay Claude, đều chạy lệnh này).

    python studio/v8/tools/preflight.py episodes/<slug>/story.json [--fix]

--fix: tự sửa phần máy móc (seconds theo số chữ, tư thế/bề mặt, chuỗi cause, nhãn khám phá,
tắt Mise-goma không vừa, ảnh mẫu, review_hash) rồi kiểm. Không đổi lời đọc, không hạ luật chất lượng.

Làm lần lượt, dừng ở lỗi đầu tiên và in cách sửa:
  1. Thư viện tại chỗ khớp bản ghim trong produce.yml (lệch → lỗi chỉ hiện trên GitHub, như cv2 thiếu).
  2. motion_lint (logic chuyển động/tiếp xúc).
  3. Test bộ dựng như workflow + test của set tập dùng + test bảng màu.
  4. Gate thật của produce.py (nguồn, 4 hồi, nhịp, lint lời đọc, tư thế, bìa) + preview đầu/giữa/cuối mỗi cảnh.
Không gọi TTS, không đẩy, không gửi Telegram. In "PREFLIGHT OK" mới được đẩy một lần.
"""
import importlib.metadata as md
import math
import os
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
V8 = ROOT / "studio/v8"


def step(name, cmd, cwd=ROOT):
    print(f"\n== {name}", flush=True)
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode:
        sys.exit(f"PREFLIGHT HOLD ở bước '{name}'. Sửa lỗi trên rồi chạy lại; không đẩy lên main.")


def pins():
    wf = (ROOT / ".github/workflows/produce.yml").read_text(encoding="utf-8")
    line = next(l for l in wf.splitlines() if "pip install numpy==" in l)
    return dict(re.findall(r"([A-Za-z0-9_.-]+)==([0-9][^\s#]*)", line))


def autofix(story, data):
    """Tự sửa phần MÁY MÓC (không đổi lời, không đổi chất lượng nội dung), ghi lại từng thay đổi.
    Chất lượng (mở bất ngờ, wow, điểm cuốn, kết hài, nguồn, giấu cú chốt) vẫn để người viết quyết."""
    sys.path[:0] = [str(V8), str(ROOT), str(ROOT / "library")]
    import science25, misegoma, script_lint
    notes = []
    rows = data.get("beats", [])
    poses = {p["id"]: p for p in json.loads((ROOT / "library/poses.json").read_text())["poses"]}
    short = data.get("format") != "longform"
    # 1. Thời lượng ước tính theo số chữ (giọng thật sẽ căn lại theo WAV).
    if short:
        for i, b in enumerate(rows, 1):
            n = len(str(b.get("spoken", "")).split())
            need = math.ceil(n / script_lint.MAX_RATE * 10) / 10
            if float(b.get("seconds") or 0) < need:
                notes.append(f"b{i:02}: seconds {b.get('seconds')} → {need} (theo {n} chữ)")
                b["seconds"] = need
    # 2. Tư thế không hợp bề mặt hoặc thiếu thời lượng → tư thế tương thích gần nhất.
    prefer = ["turn_front", "look_back", "turn_back", "magnify", "camera", "tape", "map", "facepalm", "shiver"]
    for i, b in enumerate(rows, 1):
        pose = b.get("pose41")
        if not pose:
            continue
        actor = next((x for x in b.get("contact", {}).get("actors", []) if x.get("name") == "cucla"), {})
        surf, sec = actor.get("surface"), float(b.get("seconds") or 0)
        p = poses.get(pose)
        if p and surf in p["surfaces"] and sec >= p["min_seconds"]:
            continue
        alt = next((q for q in prefer if surf in poses[q]["surfaces"] and sec >= poses[q]["min_seconds"]), None)
        if alt:
            notes.append(f"b{i:02}: pose41 {pose} không hợp '{surf}'/{sec}s → {alt}")
            b["pose41"] = alt
    # 3. Chuỗi cause → result liền mạch.
    state = data.get("story", {}).get("initial_state")
    for i, b in enumerate(rows, 1):
        if state and b.get("cause") != state:
            notes.append(f"b{i:02}: cause nối theo result cảnh trước")
            b["cause"] = state
        state = b.get("result", state)
    # 4. Chuỗi khám phá attempt → consequence → insight (nhãn metadata, không đổi lời).
    ex = [b for b in rows if b.get("act") == "explore"]
    steps = [b.get("step") for b in ex]
    it = iter(steps)
    if ex and not all(k in it for k in ("attempt", "consequence", "insight")):
        a0 = next((j for j, s_ in enumerate(steps) if s_ == "attempt"), 0)
        c = next((j for j in range(a0 + 1, len(ex)) if ex[j].get("hit") in ("wow", "twist", "reveal", "surprise")), None)
        if c is None:
            c = min(a0 + 1, len(ex) - 2)
        ex[a0]["step"] = "attempt"; ex[c]["step"] = "consequence"
        if not any(x.get("step") == "insight" for x in ex[c + 1:]) and c + 1 < len(ex):
            ex[c + 1]["step"] = "insight"
        notes.append(f"chuỗi khám phá: gán consequence cho beat explore thứ {c + 1}, đảm bảo có insight sau đó")
    # 5. Mise-goma không vừa luật → tắt, không ép (lời đã duyệt giữ nguyên).
    try:
        misegoma.validate(data)
    except Exception as e:  # noqa: BLE001
        for b in rows:
            b.pop("panel", None); b.pop("misegoma", None)
        data["mise_goma"] = {"enabled": False, "reason": f"tự tắt bởi preflight --fix: {e}"}
        notes.append(f"Mise-goma tắt ({e})")
    # 6. Ảnh mẫu thiếu → xuất lại atlas.
    if subprocess.run([sys.executable, "library/atlas.py", "--check"], cwd=ROOT, capture_output=True).returncode:
        subprocess.run([sys.executable, str(ROOT / "library/atlas.py")], cwd=V8, check=False)
        notes.append("atlas: đã xuất ảnh mẫu còn thiếu (nhớ commit library/atlas/)")
    # 7. review_hash cuối cùng.
    if "science" in data:
        h = science25.digest(data)
        if data["science"].get("review_hash") != h:
            data["science"]["review_hash"] = h
            notes.append("science.review_hash tính lại")
    story.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("\n== --fix đã tự sửa (lời đọc không đổi):")
    for n in notes or ["không có gì cần sửa"]:
        print("  •", n)
    return data


HINTS = {
    "không có điểm cuốn": "gán hit twist/reveal/gag cho một beat giữa đoạn đó nếu nó thật sự lật thông tin, hoặc tách câu dài thành beat có hình đổi",
    "ngoài khung": "rút/gộp câu (cần duyệt lại lời) hoặc bỏ bớt beat giải thích; giọng thật sẽ căn lại theo WAV",
    "Exploration duration": "gán lại beat lập luận (attempt/consequence/insight/verify) sang act explore, không đổi lời",
    "Hook duration": "câu mở ≤ 15 chữ, ≤ 5 s",
    "cần cú 'wow'": "đưa sự thật gây 'ồ' lên trước giây 25 và gắn hit wow",
    "phải là 'surprise'": "beat 1 là tình huống bất ngờ đang xảy ra, hit surprise",
    "phải là 'gag'": "beat cuối là cú hài từ tình huống của Cục Lạ, hit gag",
}


def hint(msg):
    return next((f" → {v}" for k, v in HINTS.items() if k in msg), "")


def collect(story, data):
    """Chạy MỌI kiểm tra nội dung độc lập, gom đủ lỗi một lần (không dừng ở lỗi đầu)."""
    sys.path[:0] = [str(V8), str(ROOT), str(ROOT / "library")]
    errs = []
    def run(name, fn):
        try:
            fn()
        except SystemExit as e:
            errs.append(f"[{name}] {e}")
        except Exception as e:  # noqa: BLE001 — gom lỗi để báo một lần
            errs.append(f"[{name}] {type(e).__name__}: {e}")
    from visual_v22 import engine
    run("hình V2.2 (pose, cảnh, 1 cử động/câu, Bíp)", lambda: engine.validate(data))
    import planner, script_lint, science25, story19, misegoma, reveal47
    if data.get("slug") != story.parent.name:
        errs.append("[slug] thư mục tập phải trùng slug")
    run("thư viện cảnh/tư thế (planner)", lambda: planner.validate_story(data))
    run("lời đọc + nhịp + bản đồ cuốn (script_lint)", lambda: script_lint.check(data))
    run("nguồn khoa học (science25; sửa xong metadata thì tính lại review_hash)", lambda: science25.review(data))
    run("cấu trúc 4 hồi (story19)", lambda: story19.compile_story(json.loads(json.dumps(data))))
    run("Mise-goma", lambda: misegoma.validate(data))
    run("protected reveal", lambda: reveal47.validate(data))
    if data.get("format") != "longform" or data.get("delivery") == "short_vertical":
        from distribution.export import validate_captions
        run("caption phân phối (chung gate với pack)", lambda: validate_captions(data.get("distribution", {})))
    s = data.get("set")
    if s and s not in ("thoi41", "bank_sets") and not (V8 / f"test_{s}.py").exists():
        errs.append(f"[set] '{s}' chưa có studio/v8/test_{s}.py")
    r = subprocess.run([sys.executable, "library/atlas.py", "--check"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        errs.append("[atlas] " + (r.stderr or r.stdout).strip().splitlines()[-1])
    # Bản đồ cuốn để người viết nhìn một lượt
    t = 0.0
    print("\n== Bản đồ thời gian (giây · hit · số chữ)")
    for i, b in enumerate(data.get("beats", []), 1):
        n = len(str(b.get("spoken", "")).split()); sec = float(b.get("seconds") or 0)
        print(f"  b{i:02} {t:5.1f}s +{sec:4.1f}  {str(b.get('hit', '-')):9} {n:2} chữ  {n / sec if sec else 0:.1f} chữ/s")
        t += sec
    print(f"  tổng {t:.1f}s")
    return errs


def cached_alignment(story, data):
    """Replay real cached short voice through alignment/reveal and renderer; never call TTS."""
    if data.get("format")=="longform" or not (ROOT/"voice-bank/takes").is_dir():
        return
    import tempfile
    from tools import produce
    from engine.voice_store import read_profile, identity, valid
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        (folder/"transcript.txt").write_text("\n".join(b["spoken"] for b in data["beats"]))
        (folder/"style.txt").write_text(produce.tone_style(data))
        profile=read_profile(folder)
        take=ROOT/"voice-bank/takes"/identity(profile)
        if not valid(take,profile):
            print("Cached voice preflight: no matching take; no TTS requested")
            return
    env=dict(os.environ)
    env.pop("GEMINI_API_KEY",None)
    print("\n== Cached Elio: actual align + protected reveal + measured preview (no TTS)",flush=True)
    r=subprocess.run([sys.executable,"-B","studio/v8/tools/produce.py",str(story),"align"],cwd=ROOT,env=env)
    if r.returncode:
        sys.exit("PREFLIGHT HOLD: cached Elio alignment/reveal failed")
    print("CACHED ELIO ALIGN + REVEAL OK",flush=True)


def main(story, fix=False):
    sys.path.insert(0, str(ROOT))
    from visual_v22.check import require_story
    require_story(json.loads(Path(story).read_text(encoding="utf-8")), production=False)  # no implicit old rig
    # Child tests run from V8; root packages must remain importable in production too.
    existing = os.environ.get("PYTHONPATH")
    os.environ["PYTHONPATH"] = str(ROOT) + (os.pathsep + existing if existing else "")
    os.environ.setdefault("CUCLA_FONTS", str(ROOT / "fonts/STAGWARH_Fonts"))
    story = Path(story).resolve()
    data = json.loads(story.read_text(encoding="utf-8"))
    # Fast shared style contract before expensive atlas generation; retain full tests below.
    step("Kiểm nét và bảng màu sớm", [sys.executable, "-B", "-m", "unittest", "test_style.StyleTest.test_no_raw_rgb_and_line_width"], cwd=V8)
    if fix:
        data = autofix(story, data)
    print("== Thư viện so với produce.yml")
    bad = []
    for pkg, want in pins().items():
        try:
            have = md.version(pkg)
        except md.PackageNotFoundError:
            have = None
        if have != want:
            bad.append(f"{pkg} cần {want}, đang có {have}")
    if bad:
        print("  Lệch:", "; ".join(bad))
        sys.exit("PREFLIGHT HOLD: cài đúng bản ghim (pip install " + " ".join(f"{k}=={v}" for k, v in pins().items()) + ")")
    print("  khớp")
    if not data.get("voice_tone"):
        print("  CẢNH BÁO: tập mới nên khai báo voice_tone (short_comedy / long_serious) — tập cũ đã thu giọng thì bỏ qua.")
    step("motion_lint", [sys.executable, "engine/motion_lint.py", str(story)])
    errs = collect(story, data)
    if errs:
        print(f"\nPREFLIGHT HOLD — {len(errs)} nhóm lỗi, sửa HẾT rồi chạy lại một lần:")
        for i, e in enumerate(errs, 1):
            print(f"  {i}. {e}{hint(e)}")
        print("Gợi ý: chạy lại với --fix để tự sửa phần máy móc trước.")
        sys.exit(1)
    tests = ["test_misegoma", "test_palette", "test_script_lint", "test_reveal47"]
    s = data.get("set")
    if s and (V8 / f"test_{s}.py").exists():
        tests.append(f"test_{s}")
    elif s and s not in ("thoi41", "bank_sets"):
        sys.exit(f"PREFLIGHT HOLD: set '{s}' chưa có studio/v8/test_{s}.py")
    step("Test bộ dựng", [sys.executable, "-B", "-m", "unittest", *tests], cwd=V8)
    step("Gate + preview (không TTS)", [sys.executable, "-B", "studio/v8/tools/produce.py", str(story), "gate"])
    cached_alignment(story, data)
    print(f"\nPREFLIGHT OK — xem work/{data['slug']}/preview_contact.jpg (đầu/giữa/cuối mỗi cảnh) rồi mới đẩy một lần.")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0], fix="--fix" in sys.argv)
