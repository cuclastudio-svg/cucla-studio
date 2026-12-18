"""Offline packager and idempotent private archive. No renderer or social credentials."""
import argparse, hashlib, json, os, re, shutil, subprocess, urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
REPO = "cuclastudio-svg/cucla-studio"
TAG = "#cuclastudio #whatif"
CHECKS = "decoded_audio_timing lead_coverage resolution streams frame_count fps duration sync faststart no_black no_freeze loudness true_peak".split()
NAMES = dict(master="master.mp4", thumbnail="thumb.jpg", subtitle="caption.srt", qc="qc.json", review="review.mp4")


def require(ok, why):
    if not ok:
        raise ValueError("HOLD " + why)


def validate_captions(config):
    """One metadata gate shared by preflight and the final short packager."""
    fields = ("fb", "yt_title", "yt_desc", "tiktok")
    require(all(isinstance(config.get(k), str) for k in fields), "titles: missing caption field")
    captions = {k: config[k].strip() for k in fields}
    require(all(s and "#" not in s for s in captions.values()), "titles: empty caption or manual hashtag")
    require(len(captions["yt_title"]) <= 100, "titles: YouTube title exceeds 100 characters")
    require(len({captions[k].casefold() for k in ("fb", "yt_title", "tiktok")}) == 3,
            "titles: Facebook, YouTube and TikTok captions must differ")
    return captions


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def probe(path):
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                               "-of", "json", str(path)]))["streams"]


def delivery_copy(master, q, out, limit=23_500_000):
    """Telegram Worker copy under its size limit. Same 1080x1920 frames, fps and duration;
    the original master is untouched and stays identified by source_master_sha256."""
    t = q["technical"]
    _, a = probe(master)
    akbps = int(a.get("bit_rate") or 0) // 1000
    audio = ["-c:a", "copy"] if 0 < akbps <= 160 else ["-c:a", "aac", "-b:a", "128k"]
    abudget = akbps if audio[1] == "copy" else 128
    review = out/"review.mp4"
    target = int(limit * 0.93)
    for _ in range(4):
        kbps = int(target * 8 / t["video_s"] / 1000) - abudget - 8
        require(kbps >= 150, "review bitrate")
        subprocess.run(["ffmpeg","-y","-v","error","-xerror","-nostdin","-i",str(master),"-map","0:v:0","-map","0:a:0",
                        "-c:v","libx264","-preset","faster","-pix_fmt","yuv420p","-fps_mode","passthrough",
                        "-b:v",f"{kbps}k","-maxrate",f"{kbps}k","-bufsize",f"{kbps*2}k",*audio,
                        "-movflags","+faststart",str(review)],check=True)
        if review.stat().st_size <= limit:
            break
        target = int(target * 0.85)
    require(review.stat().st_size <= limit, "review size")
    v, ra = probe(review)
    require((v["width"], v["height"], v["codec_name"], v["avg_frame_rate"], ra["codec_name"]) ==
            (1080,1920,"h264","30/1","aac") and int(v["nb_frames"]) == t["expected_frames"]
            and abs(float(v["duration"])-t["video_s"]) < .05 and abs(float(ra["duration"])-t["video_s"]) < .1,
            "review stream mismatch")
    subprocess.run(["ffmpeg","-v","error","-xerror","-nostdin","-i",str(review),"-f","null","-"],check=True)
    dq = json.loads(json.dumps(q))
    dq["technical"]["sha256"] = sha(review)
    dq["technical"]["delivery_derivative"] = dict(source_master_sha256=sha(master), video_kbps=kbps,
                                                  audio="copy" if audio[1] == "copy" else "aac 128k",
                                                  frames=int(v["nb_frames"]))
    qc = out/"qc.json"
    qc.write_text(json.dumps(dq, ensure_ascii=False, indent=2))
    return review, qc


def pack(src, out, episode, run, commit, artifact, version=None):
    require(re.fullmatch("[a-z0-9_-]{1,60}", episode), "episode")
    config = ROOT / "episodes" / (episode + ".json")
    c = json.loads(config.read_bytes())
    require(c["episode"] == episode and re.fullmatch(r"[\w-]+", c["master"]), "source")
    captions = validate_captions(c)
    files = dict(master=src/(c["master"]+".mp4"), thumbnail=config.with_suffix(".jpg"),
                 subtitle=src/(c["master"]+".srt"), qc=src/"qc.json")
    require(all(p.is_file() and not p.is_symlink() and p.stat().st_size for p in files.values()), "assets")
    q = json.loads(files["qc"].read_bytes())
    t = q["technical"]
    # stages39 sets an editorial HOLD after passing the technical gate.
    require(q["status"] in ("HOLD", "PASS") and q["publish"] is False
            and set(q) == {"status", "publish", "voice_sha256", "technical"}
            and q["voice_sha256"] == c["voice_sha256"], "unexpected QC envelope")
    require(t["errors"] == [] and t["decode_ok"] is True and t["sha256"] == sha(files["master"])
            and all(t["checks"].get(k) is True for k in CHECKS)
            and all(v is True for v in t["checks"].values())
            and t.get("status", "PASS") == "PASS" and not t.get("hold")
            and not t.get("unexpected_freezes") and not t.get("black_frames"), "technical QC")
    require(c["thumbnail_sha256"] == sha(files["thumbnail"]), "cover changed")
    pic, = probe(files["thumbnail"])
    require((pic["width"],pic["height"],pic["codec_name"]) == (1080,1920,"mjpeg"), "cover 9x16")
    v, a = probe(files["master"])
    require((v["width"], v["height"], v["codec_name"], v["avg_frame_rate"], a["codec_name"]) ==
            (1080,1920,"h264","30/1","aac") and int(v["nb_frames"]) == t["decoded_frames"] ==
            t["expected_frames"] == t["checked_lead_frames"] and abs(float(v["duration"])-t["video_s"]) < .05
            and abs(float(a["duration"])-t["video_s"]) < .1, "stream mismatch")
    subprocess.run(["ffmpeg","-v","error","-xerror","-nostdin","-i",str(files["master"]),
                    "-map","0:v","-map","0:a","-f","null","-"],check=True)
    require("-->" in files["subtitle"].read_text(encoding="utf-8-sig"), "subtitles")
    out.mkdir(exist_ok=True, parents=True)
    source_master_sha256 = sha(files["master"])
    if files["master"].stat().st_size > 23_500_000:
        files["master"], files["qc"] = delivery_copy(files["master"], q, out)
    media = {}
    for role,path in files.items():
        name = NAMES[role]
        h = sha(path)
        media[role] = dict(sha256=h, size_bytes=path.stat().st_size, object_key=f"cucla/media/{h}/{name}")
        if path != out/name:
            shutil.copyfile(path,out/name)
    h = media["master"]["sha256"]
    if "review" in media:
        media["review"]["parent"] = h
    ver = c["version"] if version is None else version
    require(type(ver) is int and 0 < ver <= 999999 and run > 0 and re.fullmatch("[0-9a-f]{40}",commit), "provenance")
    for k in ("fb","yt_desc","tiktok"):
        captions[k] += "\n\n" + TAG
    manifest = dict(schema_version=1, studio="cucla", episode=episode, version=ver, sha256=h,
        source_master_sha256=source_master_sha256,
        delivery_key=f"cucla-{episode}-v{ver}-{h[:24]}", title=c["title"], duration=t["video_s"],
        artifact=dict(repo=REPO,run_id=run,name=artifact,commit=commit), media=media, qc_pass=True,
        review_only=True, editorial="HOLD", captions=captions,
        disclosures=dict(kids=None,synthetic=None,commercial=None,rights=False))
    (out/"media_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    return manifest


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def register(out):
    m = json.loads((out/"media_manifest.json").read_bytes())
    url = os.environ["CUCLA_BACKEND_URL"].rstrip("/")
    bot = os.environ["TELEGRAM_BOT_TOKEN"]
    require(re.fullmatch(r"\d+:[A-Za-z0-9_-]{24,}",bot), "bot token")
    seed = __import__("hmac").new(bot.encode(),b"cucla-studio/distribution/v1",hashlib.sha256).digest()
    key = __import__("hmac").new(seed,b"ingest",hashlib.sha256).hexdigest()
    require(re.fullmatch(r"https://[A-Za-z0-9.-]+", url) and len(key)>=32, "configuration")
    client = urllib.request.build_opener(NoRedirect)
    def call(route, method, data, **headers):
        request=urllib.request.Request(url+route, data, {"Authorization":"Bearer "+key,"Accept":"application/json","User-Agent":"CuclaStudio-Distribution/1.0",**headers},method=method)
        with client.open(request,timeout=110) as r:
            result=json.load(r)
            require(result.get("ok") is True, "missing acknowledgement")
            return result
    require(m["media"]["master"]["size_bytes"]<=23500000, "Worker limit 23.5 MB")
    for role, asset in m["media"].items():
        path=out/NAMES[role]
        require(sha(path)==asset["sha256"] and path.stat().st_size==asset["size_bytes"], "changed bytes")
        with path.open("rb") as stream:
            call("/v1/assets/"+asset["object_key"],"PUT",stream,**{
                "Content-Length":str(asset["size_bytes"]), "Content-Type":"application/octet-stream"})
    res=call("/v1/videos","POST",json.dumps(m).encode(),**{
        "Content-Type":"application/json","Idempotency-Key":m["delivery_key"]})
    receipt={k:res[k] for k in ("id","duplicate","review_state")}
    (out/"ingest_receipt.json").write_text(json.dumps(receipt))
    print("REGISTERED",receipt)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",choices=["pack","register"])
    ap.add_argument("--source",type=Path,default=Path("source"))
    ap.add_argument("--out",type=Path,default=Path("bundle"))
    ap.add_argument("--episode",default="vach_da")
    ap.add_argument("--version",type=int)
    args=ap.parse_args()
    if args.action=="pack":
        require(os.environ["GITHUB_REPOSITORY"]==REPO, "repository")
        pack(args.source,args.out,args.episode,int(os.environ["SOURCE_RUN"]),os.environ["SOURCE_SHA"],
             os.environ["SOURCE_ARTIFACT"],args.version)
    else:
        try:
            register(args.out)
        except ValueError as e:
            raise SystemExit(str(e)) from None
        except Exception as e:
            raise SystemExit("HOLD ingest "+str(getattr(e,"code","uncertain"))+"; reuse the same bundle") from None
