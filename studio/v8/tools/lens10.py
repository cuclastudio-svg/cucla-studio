"""Render the motion edit once. Reuse its compressed picture for blind musical comparisons."""

from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import board, render, ink, pacing10 as edit
from oxygen9 import plan
from director_team import digest


def inputs():
    return {
        p: h
        for p, h in render.source().items()
        if not any(
            name in p
            for name in (
                "mix.py",
                "adaptive10",
                "instruments10",
                "sound9",
                "music10",
                "foley83",
                "score.py",
            )
        )
    }


def picture(root):
    parts = root / "segments"
    parts.mkdir(exist_ok=True, parents=True)
    data = plan()
    for row in data["beats"]:
        if row["transition"] == "wipe_6f" and row["start_s"] != 25:
            row["transition"] = "camera_match"
    data.update(camera=edit.camera.MOVES, transitions=edit.camera.TRANSITIONS)
    render.save(root / "timeline.json", data)
    for fmt in board.FORMATS:
        (root / fmt).mkdir(exist_ok=True)
        for row in data["beats"]:
            board.render(fmt, row["start_frame"], edit)
    files = inputs()
    key = digest([files, ink.FONTS, data])
    jobs = [(parts, fmt, i, key, 10) for fmt in board.FORMATS for i in range(11)]
    with ProcessPoolExecutor(5) as pool:
        paths = list(pool.map(render.piece, jobs))
    if inputs() != files:
        raise RuntimeError("Picture changed. Re-run.")
    render.save(
        root / "frames.json",
        dict(source=files, clips=[p.name for p in paths], status="HOLD"),
    )


if __name__ == "__main__":
    picture(Path(sys.argv[1]).resolve())
