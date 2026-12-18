"""Check the media and recover from the private Telegram index on a fresh runner."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from .archive import PART, need
from .master import Telegram, archive, load, recover, save


def verify(video):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)])
    streams = json.loads(result)["streams"]
    videos = [s for s in streams if s["codec_type"] == "video"]
    audios = [s for s in streams if s["codec_type"] == "audio"]
    need(len(videos) == len(audios) == 1, "stream count")
    v, a = videos[0], audios[0]
    need((v["codec_name"], v["width"], v["height"], v["avg_frame_rate"]) ==
         ("h264", 1920, 1080, "30/1") and a["codec_name"] == "aac", "format")
    need(abs(float(v["duration"]) - float(a["duration"])) < .1, "audio drift")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i",
                    str(video), "-map", "0:v", "-map", "0:a", "-f", "null", "-"], check=True)
    with video.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return dict(sha256=digest, size=video.stat().st_size, frames=int(v["nb_frames"]),
                width=v["width"], height=v["height"], audio=a["codec_name"])


def from_receipt(receipt, remote, dest):
    # Only the Telegram handle and the original hashes cross the job boundary.
    data = remote.get(receipt["handle"], PART)
    need(hashlib.sha256(data).hexdigest() == receipt["index_sha256"], "index integrity")
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "index.json"
        path.write_bytes(data)
        m = load(path)["manifest"]
        need(m["sha256"] == receipt["source"]["sha256"], "source identity")
        recover(path, dest, remote)
    meta = verify(dest)
    need(meta == receipt["source"], "decoded media differs")
    return dict(**meta, parts=len(m["parts"]), telegram_index_verified=True,
                full_decode=True, published=False)


def store_master(video, remote):
    meta = verify(video)
    path = Path("checkpoint/index.json")
    archive(video, path, Path("check.mp4"), remote)
    state = load(path)
    handle = state.pop("receipt")
    need(state["manifest"]["sha256"] == meta["sha256"], "source changed")
    digest = hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()
    save(Path("transfer/receipt.json"), dict(handle=handle, index_sha256=digest, source=meta))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["store", "restore"])
    args = parser.parse_args()
    try:
        if args.mode == "store":
            store_master(Path("input/master.mp4"), Telegram())
        else:
            receipt = json.loads(Path("transfer/receipt.json").read_text())
            proof = from_receipt(receipt, Telegram(), Path("restored.mp4"))
            save(Path("proof.json"), proof)
            print("VERIFIED", json.dumps(proof))
    except Exception as exc:
        print("HOLD", type(exc).__name__, "at", args.mode, file=sys.stderr)
        sys.exit(1)
