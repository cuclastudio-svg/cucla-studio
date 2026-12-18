"""Owner-approved cover replacement; never regenerate or alter master."""
import hashlib,hmac,json,os,re,sys,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"work/cover-revision"
CFG=ROOT/"production/cover_revision.json"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare():
    import cover
    d=json.loads(CFG.read_text());slug=d["slug"]
    p=ROOT/"source/work"/slug
    old=json.loads((p/"bundle/media_manifest.json").read_text())
    story=json.loads((ROOT/"episodes"/slug/"story.json").read_text())
    assert old["episode"]==slug and old["version"]==story["version"]==d["version"]
    assert old["artifact"]["run_id"]==d["source_run_id"] and old["review_only"] and old["editorial"]=="HOLD"
    master=p/f"Cucla-{slug}.mp4"
    assert sha(master)==old["source_master_sha256"]==old["media"]["master"]["sha256"]
    assert sha(p/"cover.jpg")==old["media"]["thumbnail"]["sha256"]
    OUT.mkdir(parents=True,exist_ok=True)
    report=cover.make(story,OUT/"cover.jpg")
    assert report["main_title_backing"]=="none" and report["title_gap_px"]>=22
    image=OUT/"cover.jpg";newsha=sha(image)
    assert newsha!=old["media"]["thumbnail"]["sha256"]
    previous=old["media"]["thumbnail"]["sha256"]
    old["media"]["thumbnail"]=dict(sha256=newsha,size_bytes=image.stat().st_size,object_key=f"cucla/media/{newsha}/thumb.jpg")
    (OUT/"request.json").write_text(json.dumps(dict(previous=previous,manifest=old),ensure_ascii=False))
    (OUT/"cover_report.json").write_text(json.dumps(report,ensure_ascii=False))
    print("COVER ONLY",old["episode"],old["version"],"master unchanged",old["sha256"])
def register():
    x=json.loads((OUT/"request.json").read_text());m=x["manifest"];a=m["media"]["thumbnail"]
    token=os.environ["TELEGRAM_BOT_TOKEN"]
    assert re.fullmatch(r"\d+:[A-Za-z0-9_-]{24,}",token), "configured bot token required"
    seed=hmac.new(token.encode(),b"cucla-studio/distribution/v1",hashlib.sha256).digest()
    key=hmac.new(seed,b"ingest",hashlib.sha256).hexdigest()
    host="https://cucla-review.cucla-studio.workers.dev"
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args): return None
    client=urllib.request.build_opener(NoRedirect)
    def call(route,method,data,headers):
        req=urllib.request.Request(host+route,data=data,headers={"Authorization":"Bearer "+key,"Accept":"application/json","User-Agent":"CuclaStudio-Distribution/1.0","Content-Length":str(len(data)),**headers},method=method)
        try:
            with client.open(req,timeout=110) as r: obj=json.load(r)
        except urllib.error.HTTPError as exc:
            # Print only known safe backend reason, never headers, secrets or raw HTML.
            reason="non-json response"
            try:
                raw=json.loads(exc.read(4096));v=raw.get("error")
                if v in ("outer-gate","inner-gate","Bản đã đổi hoặc đã được duyệt. Mở lại /khovideo.","Sai checksum","Dữ liệu không hợp lệ"): reason=v
                else: reason="backend rejected request"
            except (ValueError,AttributeError): pass
            raise SystemExit(f"HOLD cover-only {method} HTTP {exc.code}: {reason}") from None
        assert obj["ok"] is True
        return obj
    assert sha(OUT/"cover.jpg")==a["sha256"]
    call("/v1/assets/"+a["object_key"],"PUT",(OUT/"cover.jpg").read_bytes(),{"Content-Type":"application/octet-stream"})
    receipt=call("/v1/videos","POST",json.dumps(m).encode(),{"Content-Type":"application/json","Idempotency-Key":m["delivery_key"],"If-Match":x["previous"]})
    assert receipt["id"]==m["sha256"][:20]
    (OUT/"receipt.json").write_text(json.dumps({k:receipt[k] for k in ("id","duplicate","review_state")}))
    print("COVER UPDATED",receipt["id"],receipt["review_state"],"master unchanged")
if __name__=="__main__": {"prepare":prepare,"register":register}[sys.argv[1]]()
