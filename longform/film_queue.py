"""Phim dài nào đến lượt: python -m longform.film_queue pick [T01] | done T01 <run>
Một phim đến lượt khi T..json có "approved": true và bản (version) đó chưa có biên nhận trong voice-bank/film. Sửa phim đã gửi thì tăng version. --trial: chạy thử cả phim chưa duyệt."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "voice-bank/film"


def pick(want="", trial=False):
    for p in sorted(ROOT.glob("series/*/phim/*.json")):
        d = json.loads(p.read_text(encoding="utf-8")); r = BANK / f"{d['slug']}.json"
        if want and p.stem != want or not (d.get("approved") or trial and want):
            continue
        if want or not r.exists() or json.loads(r.read_text())["version"] != d["version"]:
            return p.with_suffix(".txt").relative_to(ROOT).as_posix()
    return ""


def done(script, run):
    d = json.loads((ROOT / script).with_suffix(".json").read_text(encoding="utf-8")); w = [json.loads(p.read_text()) for p in (ROOT / "work" / d["slug"] / "longform").glob(f"v{d['version']}-*/receipt.json")]
    if not w:
        sys.exit("HOLD: chưa có biên nhận gửi của đúng bản này")
    r = w[-1]; BANK.mkdir(parents=True, exist_ok=True)
    (BANK / f"{d['slug']}.json").write_text(json.dumps(dict(version=d["version"], run=run, receipt=r), indent=1))


if __name__ == "__main__":
    print(pick(next((x for x in sys.argv[2:] if x != "--trial"), ""), "--trial" in sys.argv)) if sys.argv[1] == "pick" else done(sys.argv[2], sys.argv[3])
