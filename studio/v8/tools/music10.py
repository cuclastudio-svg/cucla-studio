"""Opt-in mix pass. Use B for shorts and A for long-form. Never publish."""

import sys, json, argparse, subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render, board, sound9
from adaptive10 import score, save, sha
from mixdesk10 import read, compare, mux


def perform(job):
    out, old, fmt = job
    version = "B" if fmt == "short" else "A"
    dest = out / version
    source = old / version
    data = json.loads((source / "events.json").read_text())
    if data["voice_present"]:
        raise ValueError("This example has no realigned Elio VO")
    for name, h in data["files_sha256"].items():
        if sha(source / name) != h:
            raise ValueError(name)
    rows = json.loads((out / "timeline.json").read_text())["beats"]
    choices = [
        ("hook", 0.13),
        ("contrast", 0.2),
        ("reveal", 0.15),
        ("evidence", 0.98),
        ("explanation", 0.48),
        ("contrast", 0.22),
        ("reveal", 0.2),
        ("explanation", 0.52),
        ("reveal", 0.2),
        ("context", 0.23),
        ("resolution", 0.05),
    ]
    segments = []
    for j, (role, level) in enumerate(choices):
        text = next(r["scene_script"] for r in rows if r["start_s"] == board.CUTS[j])
        segments.append(
            dict(
                role=role,
                start=board.CUTS[j],
                end=board.CUTS[j + 1],
                complexity=level,
                breath=j in (2, 6, 9),
                text=text,
                mood="macro" if j == 8 else "investigation" if j == 5 else "story",
            )
        )
    events = [x for x in data["cues"] if x["bus"] == "SFX"]
    bed = score(
        dest,
        70,
        segments,
        brand="cucla",
        variant=version,
        impacts=[a["frame"] / 30 for a in events],
        sync=[1.6, 6, 8.6, 15, 18, 29.3, 32, 35.8, 41.2, 45, 48.3, 54.7, 60.2, 65.1],
        seed=79,
    )
    save(dest / "sound_design.json", events)
    report = compare(
        dest,
        bed,
        read(source / "bgm.wav"),
        read(source / "sfx.wav") + read(source / "ambience.wav"),
    )
    frames = json.loads((out / "frames.json").read_text())
    clips = [out / "segments" / p for p in frames["clips"] if p.startswith(fmt)]
    # The native compositor already validates every bounding box at final assembly.
    picture = out / f"Oxy_V9_{version}_{fmt}.mp4"
    if not (dest / "mix.wav").exists() or sha(dest / "mix.wav") != sha(
        source / "mix.wav"
    ):
        import shutil

        shutil.copyfile(source / "mix.wav", dest / "mix.wav")
    render.finish(out, fmt, clips, version)
    for name, ref in [("new", "V10"), ("old", "Ref")]:
        mux(
            picture, dest / report[name]["file"], out / f"Oxy_{ref}_{version}_{fmt}.mp4"
        )
    picture.unlink()
    (dest / "mix.wav").unlink()
    print(fmt, version, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--source", type=Path)
    args = p.parse_args()
    out = args.out.resolve()
    old = args.source or out / "legacy"
    if not args.source:
        for version in "AB":
            sound9.build(old, version)
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(perform, [(out, old.resolve(), k) for k in board.FORMATS]))
    import audit10

    sys.exit(audit10.run(out))
