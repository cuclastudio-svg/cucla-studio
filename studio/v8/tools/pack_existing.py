"""Package an already-exported episode artifact without rerendering."""
from pathlib import Path
import json, os, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"distribution"))
import export as dist

def main(story_path):
    story=json.loads(Path(story_path).read_bytes())
    slug=story["slug"]; work=ROOT/"work"/slug; master=f"Cucla-{slug}"
    src=work/"source"; src.mkdir(exist_ok=True)
    for f in (f"{master}.mp4",f"{master}.srt","qc.json"):
        p=work/f
        if not p.is_file(): raise SystemExit(f"missing exported artifact: {p}")
        shutil.copyfile(p,src/f)
    episodes=work/"episodes"; episodes.mkdir(exist_ok=True)
    cover=work/"cover.jpg"
    (episodes/f"{slug}.jpg").write_bytes(cover.read_bytes())
    d=story["distribution"]
    def sha(p):
        import hashlib
        return hashlib.file_digest(open(p,"rb"),"sha256").hexdigest()
    cfg=dict(episode=slug,version=int(story.get("version",1)),title=story.get("cover_title") or story["title"],
             master=master,voice_sha256=json.loads((work/"qc.json").read_bytes())["voice_sha256"],
             thumbnail_sha256=sha(cover),fb=d["fb"],yt_title=d["yt_title"],yt_desc=d["yt_desc"],tiktok=d["tiktok"])
    (episodes/f"{slug}.json").write_text(json.dumps(cfg,ensure_ascii=False,indent=2))
    bundle=work/"bundle"; shutil.rmtree(bundle,ignore_errors=True)
    dist.ROOT=work
    run=int(os.environ.get("GITHUB_RUN_ID","1")); commit=os.environ.get("GITHUB_SHA") or "0"*40
    m=dist.pack(src,bundle,slug,run,commit,master)
    print("PACKED",m["delivery_key"],m["media"]["master"]["size_bytes"])
    os.environ.setdefault("CUCLA_BACKEND_URL","https://cucla-review.cucla-studio.workers.dev")
    dist.register(bundle)
if __name__=="__main__": main(sys.argv[1])
