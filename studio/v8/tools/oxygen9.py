"""Oxygen V9: native V8 segments + shared visual master for the A/B test."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys, json, argparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render, board as b, pacing9 as edit, sound9, ink
from director_team import digest


def plan():
    sources = json.loads(
        (ink.ROOT.parent / "v7/research.json").read_text(encoding="utf8")
    )
    marks = [(round(t * 30), role, focus) for t, role, focus in edit.MARKS]
    beats = []
    assert all(a[0] < b1[0] for a, b1 in zip(marks, marks[1:]))
    for k, (n, role, focus) in enumerate(marks):
        nxt = marks[k + 1][0] if k + 1 < len(marks) else 2100
        i = next(i for i in range(11) if n < 30 * b.CUTS[i + 1])
        sid = b.STORY[i][0]
        t = (n - 30 * b.CUTS[i]) / 30
        lead = edit.is_lead(i, t)
        obj = lead[2] if lead else "fuel" if i == 2 and t >= 3 else sid
        trans = "continue"
        if n == 0:
            trans = "start"
        elif n == b.CUTS[i] * 30:
            trans = (
                "wipe_6f" if i in edit.WIPES else "match" if i in (1, 3, 10) else "hard"
            )
        elif obj != beats[-1]["subject"]:
            trans = "hard"
        title = list(lead[-2:] if lead else edit.words(i, t))
        if n == 0:
            title[1] = ""
        beats.append(
            dict(
                beat_id=f"b{k+1:02}",
                start_frame=n,
                end_exclusive=nxt,
                start_s=round(n / 30, 4),
                end_s=round(nxt / 30, 4),
                scene_id=sid,
                semantic_role=role,
                subject=obj,
                shot_id=f"{sid}-{obj}",
                visual_focus=focus,
                transition=trans,
                screen_copy=title,
                scene_script=b.LINES[sid],
                voice_timestamps=None,
                source_ids=sources["claim_refs"][sid],
                review_status="HOLD",
            )
        )
    return dict(
        status="HOLD",
        publish=False,
        voice=None,
        anchor="editorial",
        fps=30,
        beats=beats,
        source_manifest="studio/v7/research.json",
    )


def picture(root, workers):
    root.mkdir(exist_ok=True, parents=True)
    data = plan()
    render.save(root / "timeline.json", data)
    for f in ink.FONTS:
        ink.cmap(f)
    for fmt in b.FORMATS:
        (root / fmt).mkdir(exist_ok=True)
        for row in data["beats"]:
            b.render(fmt, row["start_frame"], edit)
        s, _ = b.still(fmt, 0, 1.12, True)
        s.write_to_png(str(root / f"Oxy_V9_{fmt}.png"))
    parts = root / "segments"
    parts.mkdir(exist_ok=True)
    files = render.source()
    key = digest([files, ink.FONTS, data])
    jobs = [(parts, fmt, i, key, 9) for fmt in b.FORMATS for i in range(11)]
    with ProcessPoolExecutor(workers) as pool:
        output = list(pool.map(render.piece, jobs))
    if files != render.source():
        raise ValueError("Sources changed while rendering")
    for fmt in b.FORMATS:
        for variant in ["A", "B"]:
            path = root / variant
            events = json.loads((path / "events.json").read_text())
            if events["files_sha256"]["mix.wav"] != render.sha(path / "mix.wav"):
                raise ValueError("Invalid mix")
            render.finish(
                root, fmt, [a for a in output if a.name.startswith(fmt)], variant
            )
    render.save(
        root / "manifest.json",
        dict(
            source=files,
            fonts=ink.FONTS,
            cache_key=key,
            status="HOLD",
            publish=False,
            voice=None,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--reuse-mixes", action="store_true")
    p.add_argument("--workers", type=int, default=5)
    args = p.parse_args()
    root = args.folder.resolve()
    if not args.reuse_mixes:
        for version in "AB":
            sound9.build(root, version, None)
    picture(root, args.workers)
    import audit9

    sys.exit(audit9.run(root))
