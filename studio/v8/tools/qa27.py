"""Run the paired V27 technical review. No delivery or TTS."""

from pathlib import Path
from hashlib import sha256
import argparse, json, os, tempfile

if __package__:
    from . import studio14
else:
    import studio14

ROOT = Path(__file__).resolve().parents[1]
FORMATS = ("short", "long")


def defaults():
    return sorted(ROOT.glob("stories*/*.json")) + sorted(
        (ROOT / "topics14").glob("*.json")
    )


def clock(p):
    keys = (
        "beat_id",
        "start_frame",
        "end_exclusive",
        "hit_frame",
        "place",
        "move",
        "action",
        "spoken",
        "caption",
        "copy",
        "claim",
        "delivery",
        "pendulum25",
    )
    timeline = [{k: b.get(k) for k in keys} for b in p["beats"]]
    return sha256(
        json.dumps(
            [p["slug"], p["fps"], p["sources"], timeline], sort_keys=True
        ).encode()
    ).hexdigest()


class Matrix:
    def __init__(self, paths):
        self.paths = list(paths)
        self.inputs = {p: sha256(p.read_bytes()).hexdigest() for p in self.paths}
        self.slugs = [json.loads(p.read_bytes())["slug"] for p in self.paths]
        if not self.slugs or len(set(self.slugs)) != len(self.slugs):
            raise ValueError("V27 duplicate or empty batch")
        self.results = {}

    def add(self, p, rows, r):
        key = p["slug"], p["fmt"]
        if key in self.results or key[0] not in self.slugs or key[1] not in FORMATS:
            raise ValueError("V27 wrong batch or repeated result")
        studio14.continuity27.boundaries(rows)
        token = studio14.review26.preflight(p)
        if r != studio14.review26.finish(p, rows, token, token):
            raise ValueError("V27 mismatched review")
        self.results[key] = dict(
            r,
            clock=clock(p),
            lead=sum(row["lead_frames"] for row in rows),
            optics=sum(row["optical_frames"] for row in rows),
            safe_text=sum(row["safe_text_frames"] for row in rows),
            cuts=len(rows) - 1,
            compared_pairs=p["frames"] - 1,
            holds=[b["beat_id"] for b in p["beats"] if b.get("still24")],
            min_visible_pixels=min(row["minima"]["pixels"] for row in rows),
            max_cover=max(row["maximum_cover"] for row in rows),
        )

    def report(self):
        items = []
        for slug, path in zip(self.slugs, self.paths, strict=True):
            if sha256(path.read_bytes()).hexdigest() != self.inputs[path]:
                raise ValueError("V27 source changed " + slug)
            versions = {fmt: self.results.get((slug, fmt)) for fmt in FORMATS}
            if not all(versions.values()):
                raise ValueError("V27 incomplete pair " + slug)
            if any(
                versions["short"][k] != versions["long"][k]
                for k in ("clock", "frames", "beats", "evidence")
            ):
                raise ValueError("V27 different story clocks " + slug)
            items.append(dict(slug=slug, input_sha256=self.inputs[path], **versions))
        totals = {
            k: sum(row[k] for row in self.results.values())
            for k in (
                "frames",
                "lead",
                "optics",
                "safe_text",
                "compared_pairs",
                "cuts",
                "held_frames",
            )
        }
        return dict(
            version=27,
            scope="offline technical checks before encoding",
            status="HOLD",
            publish=False,
            voice_requests=0,
            stories=items,
            totals=totals,
        )


def run(paths, workers, out):
    matrix = Matrix(paths)
    if out.suffix != ".json" or out.resolve() in {p.resolve() for p in paths}:
        raise ValueError("V27 use a separate JSON report")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "report.json"
        studio14.write(
            stage, dict(version=27, status="HOLD", publish=False, incomplete=True)
        )
        os.replace(stage, out)
        for fmt in FORMATS:
            studio14.verify(paths, workers, fmt, matrix.add)
        report = matrix.report()
        studio14.write(stage, report)
        os.replace(stage, out)
        print(json.dumps(report["totals"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("stories", nargs="*", type=Path)
    args = ap.parse_args()
    run(args.stories or defaults(), args.workers, args.report)
