"""Evidence-only YouTube retention mapped to verified final-video beat boundaries."""
import argparse
import json
import math
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from statistics import median

def read(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError,ValueError):
        return {}

def finite(x):
    return type(x) in (float,int) and math.isfinite(x)

def timeline(work, master_sha, tech):
    # plan and visual manifest are emitted by the actual mux stage.
    p=work/"plan.json"
    plan=read(p); visual=read(work/"visual.json")
    frames=tech.get("decoded_frames")
    if not master_sha or tech.get("sha256")!=master_sha or visual.get("video_sha256")!=master_sha or tech.get("errors")!=[]:
        return None
    if type(frames) is not int or frames<=0 or plan.get("frames")!=frames or tech.get("fps")!="30/1":
        return None
    if not p.is_file() or visual.get("plan_sha256")!=sha256(p.read_bytes()).hexdigest():
        return None
    beats=plan.get("beats",[]); proof=visual.get("rows",[])
    if not beats or len(beats)!=len(proof):
        return None
    out=[]; cursor=0
    for b,r in zip(beats,proof):
        a,z=b.get("start_frame"),b.get("end_exclusive")
        if type(a) is not int or type(z) is not int or a!=cursor or not a<z<=frames or not b.get("beat_id") or b["beat_id"]!=r.get("beat_id"):
            return None
        out.append({"beat_id":b["beat_id"],"start_frame":a,"end_exclusive":z,"role":b.get("role"),"action":b.get("action"),"scene_ids":b.get("scene_ids",[]),"rendered_pose":r.get("pose"),"camera":r.get("camera_usage")})
        cursor=z
    if cursor!=frames or len({b["beat_id"] for b in out})!=len(out):
        return None
    return {"fps":30,"frames":frames,"master_sha256":master_sha,"beats":out}

def analyze(v,t):
    a=v.get("analytics") or {}
    if a.get("status")!="ok" or not a.get("retention"):
        return {"status":"awaiting_retention"}
    if not t or t.get("master_sha256")!=v.get("master_sha256"):
        return {"status":"missing_verified_timeline"}
    # Each interval is the 1%-wide segment ending at fraction k/100.
    # Reject incomplete, duplicated, or malformed curves rather than interpolate.
    bins={}
    for x in a["retention"]:
        f,w,rel=x.get("fraction"),x.get("watch_ratio"),x.get("relative")
        if not all(finite(q) for q in (f,w,rel)) or not .01<=f<=1 or w<0 or not 0<=rel<=1:
            return {"status":"invalid_retention"}
        k=round(f*100)
        if abs(f*100-k)>1e-6 or k in bins:
            return {"status":"invalid_retention"}
        bins[k]=(w,rel)
    if len(bins)!=100:
        return {"status":"incomplete_retention","bins":len(bins)}
    frames=t.get("frames")
    if type(frames) is not int or frames<=0 or t.get("fps")!=30:
        return {"status":"invalid_timeline"}
    rows=[]; cursor=0; previous=None
    for b in t.get("beats",[]):
        start,end=b.get("start_frame"),b.get("end_exclusive")
        if type(start) is not int or type(end) is not int or start!=cursor or not start<end<=frames:
            return {"status":"invalid_timeline"}
        # Use bins wholly inside the beat, not boundary-crossing samples.
        ks=[k for k in bins if (k-1)*frames>=100*start and k*frames<=100*end]
        ks.sort()
        row={**b,"start_seconds":round(start/30,3),"end_seconds":round(end/30,3),"bins":len(ks),"mean_watch_ratio":None,"median_relative_retention":None,"change_within_beat":None,"change_vs_previous_beat":None}
        if len(ks)>=2:
            m=sum(bins[k][0] for k in ks)/len(ks)
            row.update(mean_watch_ratio=round(m,4),median_relative_retention=round(median(bins[k][1] for k in ks),4),change_within_beat=round(bins[ks[-1]][0]-bins[ks[0]][0],4),change_vs_previous_beat=round(m-previous,4) if previous is not None else None)
            previous=m
        else:
            previous=None
        rows.append(row);cursor=end
    if cursor!=frames or not rows:
        return {"status":"invalid_timeline"}
    flags=[{"beat_id":r["beat_id"],"start_seconds":r["start_seconds"],"change":r["change_within_beat"],"reason":"review_drop" if r["change_within_beat"]<0 else "review_replay_or_jump"} for r in rows if r["change_within_beat"] is not None and abs(r["change_within_beat"])>=.10]
    return {"status":"exploratory_review","report_start":a.get("start_date"),"report_end":a.get("end_date"),"beats":rows,"review_flags":flags,"note":"Observational only. Ratio may exceed 1 from replays. No attribution to sound, script, or camera; public views are not the retention sample count."}

def report(bank):
    bank=Path(bank)
    records=defaultdict(list)
    for p in sorted(bank.glob("records/*/*.json")):
        r=read(p)
        if r.get("job_outcome")=="success" and r.get("master_sha256") and r.get("retention_timeline"):
            records[(r.get("episode"),r.get("version"),r["master_sha256"])].append(r["retention_timeline"])
    latest={}
    for p in sorted(bank.glob("audience/*.json")):
        d=read(p)
        try:
            stamp=datetime.fromisoformat(d["observed_at"].replace("Z","+00:00"))
            for v in d.get("videos",[]):
                if v.get("platform")!="yt":continue
                key=(v["episode"],v["version"],v["master_sha256"])
                if key not in latest or stamp>latest[key][0]:
                    latest[key]=(stamp,v,p.name)
        except (ValueError,KeyError,TypeError):
            continue
    out=[]
    for key,(stamp,v,source) in sorted(latest.items()):
        ts=records.get(key,[])
        t=ts[0] if ts and all(x==ts[0] for x in ts) else None
        out.append({"episode":key[0],"version":key[1],"master_sha256":key[2],"observed_at":stamp.isoformat(),"source":source,**analyze(v,t)})
    return {"schema":1,"episodes":out,"policy":"Exact master identity and final frame boundaries only; no automatic creative rules or ranking from scene retention."}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--bank",type=Path,required=True)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    result=report(a.bank)
    value=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if a.out:
        a.out.parent.mkdir(parents=True,exist_ok=True)
        a.out.write_text(value,encoding="utf-8")
    else:
        print(value,end="")
