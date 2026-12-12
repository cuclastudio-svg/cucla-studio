import sys
import argparse, hashlib, json, os, pathlib, re, wave, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wav_info(path):
    with wave.open(str(path), "rb") as w:
        n = w.getnframes()
        if (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype()) != (
            1,
            2,
            24000,
            "NONE",
        ) or n < 2400:
            raise ValueError("Expected nonempty mono PCM16 24kHz WAV")
        pcm = w.readframes(n)
        if len(pcm) != n * 2 or not any(pcm):
            raise ValueError("Truncated or silent WAV")
        return n / 24000


def cache_hit(output, key):
    try:
        meta = json.loads(output.with_suffix(".sha256").read_text())
        return (
            meta["key"] == key
            and meta["wav_sha256"] == digest(output)
            and wav_info(output) > 0
        )
    except (OSError, ValueError, KeyError, TypeError, wave.Error, EOFError):
        return False


def generate(script, output):
    """Legacy V5 reader. Never send fragments to a provider."""
    cfg = json.loads((ROOT / "config/voice.json").read_text())
    key = hashlib.sha256(
        json.dumps([cfg, script.strip()], sort_keys=True).encode()
    ).hexdigest()
    output = pathlib.Path(output)
    if cache_hit(output, key):
        return
    sys.path.insert(0,str(ROOT))
    from engine.voice_store import Store, profile

    source = Store(ROOT / "voice-bank").resolve(
        "legacy", profile(script, cfg), allow=False
    )
    import shutil

    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    output.with_suffix(".sha256").write_text(
        json.dumps(
            dict(
                key=key,
                wav_sha256=digest(output),
                duration=wav_info(output),
                voice=cfg["voice"],
                model=cfg["model"],
            )
        )
    )


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    generate(pathlib.Path(sys.argv[1]).read_text(), sys.argv[2])
