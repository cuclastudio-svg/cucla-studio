"""Single provider boundary. Offline consumers cannot submit speech."""

import base64, datetime as dt, fcntl, hashlib, json, os, re, shutil, tempfile, time, unicodedata
from pathlib import Path
from urllib import request, error
from zoneinfo import ZoneInfo
from engine.voice import digest, wav_info, cache_hit, ROOT

PACIFIC = ZoneInfo("America/Los_Angeles")
MODEL = "gemini-3.8-flash-tts"
# Google free tier = 10 RPD/project. Raise only after the project tier is raised (e.g. Tier 1).
RPD = int(os.environ.get("CUCLA_TTS_RPD", "10"))


def day(t):
    return dt.datetime.fromtimestamp(t, PACIFIC).date().isoformat()


def profile(script, cfg):
    c = {k: cfg[k] for k in ("model", "voice", "temperature", "api_version", "style")}
    if (c["model"], c["voice"], c["temperature"], c["api_version"]) != (
        MODEL,
        "Elio",
        1,
        "v1beta",
    ):
        raise ValueError("HOLD profile")
    text = unicodedata.normalize("NFC", script.replace("\r\n", "\n").strip())
    if not text or not c["style"].strip():
        raise ValueError("HOLD empty speech")
    block = dict(
        type="text",
        text=text,
        annotations=[dict(type="speech_metadata", style=c["style"])],
    )
    body = dict(
        model=MODEL,
        input=[dict(type="user_input", content=[block])],
        response_format=dict(type="audio", mime_type="audio/wav"),
        generation_config=dict(speech_config=[dict(voice="Elio")], temperature=1),
        store=False,
    )
    return ["v1beta/interactions", c, body]


def identity(p):
    return hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()


def synth(p):
    class NoRedirect(request.HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None

    req = request.Request(
        "https://generativelanguage.googleapis.com/" + p[0],
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": os.environ["GEMINI_API_KEY"],
        },
        data=json.dumps(p[2]).encode(),
    )
    with request.build_opener(NoRedirect).open(req, timeout=200) as stream:
        r = json.load(stream)
    parts = [
        a
        for s in r["steps"]
        if s["type"] == "model_output"
        for a in s.get("content", [])
        if a["type"] == "audio"
    ]
    if len(parts) != 1 or r.get("status", "completed") != "completed":
        raise ValueError("Incomplete synthesis")
    return base64.b64decode(parts[0]["data"], validate=True)


def read_profile(path):
    cfg = json.loads((ROOT / "config/voice.json").read_bytes())
    cfg["style"] = (path / "style.txt").read_text()
    return profile((path / "transcript.txt").read_text(), cfg)


def valid(path, p):
    wav = path / "Elio.wav"
    try:
        m = json.loads(wav.with_suffix(".sha256").read_bytes())
        return (
            read_profile(path) == p
            and cache_hit(wav, identity(p))
            and m["model"] == MODEL
            and m["voice"] == "Elio"
            and m["duration"] == wav_info(wav)
        )
    except (KeyError, ValueError, TypeError, OSError):
        return False


def write_take(path, p, raw):
    path.mkdir(parents=True, exist_ok=True)
    wav = path / "Elio.wav"
    wav.write_bytes(raw)
    duration = wav_info(wav)
    wav.with_suffix(".sha256").write_text(
        json.dumps(
            dict(
                key=identity(p),
                model=MODEL,
                voice="Elio",
                duration=duration,
                wav_sha256=digest(wav),
            )
        )
    )
    (path / "transcript.txt").write_text(p[2]["input"][0]["content"][0]["text"])
    (path / "style.txt").write_text(p[1]["style"])
    (path / "request.json").write_text(json.dumps(p, ensure_ascii=False))
    if not valid(path, p):
        raise ValueError("HOLD invalid take")


class Store:
    def __init__(self, root, sources=(), clock=time.time, checkpoint=lambda: None):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.sources = list(sources)
        self.clock = clock
        self.checkpoint = checkpoint
        self.log = self.root / "usage.jsonl"

    def rows(self):
        return (
            [json.loads(s) for s in self.log.read_text().splitlines()]
            if self.log.exists()
            else []
        )

    def emit(self, video, k, event, **kw):
        t = self.clock()
        row = dict(at=t, day=day(t), model=MODEL, video=video, key=k, event=event, **kw)
        with self.log.open("a") as f:
            print(json.dumps(row), file=f)
            f.flush()
            os.fsync(f.fileno())

    def report(self):
        stats = {}
        for r in self.rows():
            d = stats.setdefault(
                (r["day"], r["model"], r["video"]),
                dict(
                    requests=0,
                    success=0,
                    failure=0,
                    http429=0,
                    hit=0,
                    miss=0,
                    saved=0,
                    hold=0,
                ),
            )
            d[r["event"]] += 1
            d["saved"] += r["event"] == "hit"
            d["http429"] += r.get("code") == 429
        return [dict(day=a, model=b, video=c, **v) for (a, b, c), v in stats.items()]

    def preflight(self, video, p, allow=False, expected=None):
        """Check cache/quota before a production attempt; never consumes a request."""
        if not re.fullmatch("[a-zA-Z0-9_-]{1,80}", video):
            raise ValueError("Invalid video")
        k = identity(p)
        if expected is not None and k != expected:
            return {"ok": False, "reason": "approval mismatch", "key": k}
        target = self.root / "takes" / k
        for src in [target, *self.sources]:
            if valid(src, p):
                return {"ok": True, "cached": True, "key": k}
        if not allow:
            return {"ok": False, "reason": "generation disabled", "key": k}
        now = self.clock()
        rows = self.rows()
        calls = [r for r in rows if r["event"] == "requests"]
        minute = [r for r in calls if now - r["at"] < 60]
        units = len(json.dumps(p[2], ensure_ascii=False).encode()) + 64
        if not os.environ.get("GEMINI_API_KEY"):
            reason = "missing GEMINI_API_KEY"
        elif target.exists():
            reason = "incomplete cached take exists"
        elif len(minute) >= 3:
            reason = "three requests used in the last minute"
        elif sum(r.get("units", 0) for r in minute) + units > 10000:
            reason = f"local minute budget exceeded ({units} units)"
        elif sum(r["day"] == day(now) for r in calls) >= RPD:
            reason = "daily request limit reached"
        elif any(r.get("code") == 429 and r["day"] == day(now) for r in rows):
            reason = "provider returned HTTP 429 today"
        elif any(r["key"] == k and r["day"] == day(now) for r in calls):
            reason = "same transcript already attempted today"
        else:
            return {"ok": True, "cached": False, "key": k, "units": units}
        return {"ok": False, "reason": reason, "key": k, "units": units}


    def resolve(self, video, p, allow=False, send=synth, expected=None):
        if not re.fullmatch("[a-zA-Z0-9_-]{1,80}", video):
            raise ValueError("Invalid video")
        k = identity(p)
        if expected is not None and k != expected:
            raise ValueError("HOLD approval mismatch")
        target = self.root / "takes" / k
        with (self.root / ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            for src in [target, *self.sources]:
                if valid(src, p):
                    self.emit(video, k, "hit")
                    return src / "Elio.wav"
            self.emit(video, k, "miss")
            now = self.clock()
            rows = self.rows()
            calls = [r for r in rows if r["event"] == "requests"]
            minute = [r for r in calls if now - r["at"] < 60]
            # Conservative local upper bound, not a Google token meter.
            units = len(json.dumps(p[2], ensure_ascii=False).encode()) + 64
            blocked = (
                not allow
                or target.exists()
                or len(minute) >= 3
                or sum(r.get("units", 0) for r in minute) + units > 10000
                or sum(r["day"] == day(now) for r in calls) >= RPD
                or any(r.get("code") == 429 and r["day"] == day(now) for r in rows)
                or any(r["key"] == k and r["day"] == day(now) for r in calls)
            )
            if blocked:
                self.emit(video, k, "hold")
                raise RuntimeError("HOLD missing take, reservation or quota")
            if send is synth and not os.environ.get("GEMINI_API_KEY"):
                raise RuntimeError("HOLD missing credential")
            self.emit(video, k, "requests", units=units)
            self.checkpoint()
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                raw = send(p)
                with tempfile.TemporaryDirectory(dir=self.root) as tmp:
                    work = Path(tmp) / "new"
                    write_take(work, p, raw)
                    work.rename(target)
            except Exception as e:
                code = getattr(e, "code", None)
                self.emit(
                    video, k, "failure", code=code if isinstance(code, int) else None
                )
                self.checkpoint()
                raise RuntimeError("HOLD provider or invalid WAV") from None
            self.emit(video, k, "success")
            self.checkpoint()
            return target / "Elio.wav"
