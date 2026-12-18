"""Manual, serialized acquisition. Only the bank checkout receives durable writes."""

from engine.voice_store import Store, ROOT, read_profile, identity
import os, subprocess, json, shutil
from pathlib import Path


def main():
    bank = Path("voice-bank")

    def git(*args):
        subprocess.run(["git", "-C", str(bank), *args], check=True)

    def save():
        (bank / "report.json").write_text(json.dumps(store.report(), indent=2))
        git("add", "usage.jsonl", "report.json")
        if (bank / "takes").exists():
            git("add", "takes")
        if subprocess.run(
            ["git", "-C", str(bank), "diff", "--cached", "--quiet"]
        ).returncode:
            git("commit", "-m", "Checkpoint Elio usage and verified takes [skip ci]")
        git("push", "origin", "HEAD:voice-bank")

    store = Store(bank, checkpoint=save)
    video = os.environ["VIDEO"]
    import re

    if not re.fullmatch("[a-zA-Z0-9_-]{1,80}", video):
        raise ValueError("Invalid video")
    folder = ROOT / "approved-voice" / video
    p = read_profile(folder)
    key = (folder / "approval.sha256").read_text().strip()
    if key != identity(p):
        raise ValueError("HOLD unapproved voice request")
    try:
        wav = store.resolve(
            video,
            p,
            allow=os.environ.get("FREE") == "true"
            and os.environ.get("GITHUB_RUN_ATTEMPT", "1") == "1",
            expected=key,
        )
        shutil.copytree(wav.parent, Path("delivery") / key)
        print("Verified", video, key)
    finally:
        if (
            not Path("delivery").exists()
            and (bank / "takes" / key / "Elio.wav").is_file()
        ):
            shutil.copytree(bank / "takes" / key, Path("recovery") / key)
        if store.log.exists():
            save()


if __name__ == "__main__":
    main()
