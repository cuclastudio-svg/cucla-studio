"""Editorial coverage and bilingual retrieval. Does not render, publish or call AI."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]

def load(name):
    return json.loads((ROOT / "library" / name).read_text(encoding="utf-8"))

def norm(text):
    s = unicodedata.normalize("NFD", str(text).lower().replace("đ", "d"))
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in s if unicodedata.category(c) != "Mn")))

def relevance(query, terms):
    q = norm(query)
    if not q:
        return 0
    words = set(q.split())
    terms = set(norm(t) for t in terms)
    phrases = [t for t in terms if t and (" "+t+" ") in (" "+q+" ")]
    hit = words & set(" ".join(terms).split())
    return (12 if q in terms else 0) + 4*len(hit)/len(words) + sum(min(len(t.split()),4)*2 for t in phrases)

def search(query, *, kind=None, series=None, surface=None, camera=None, world=None, limit=8):
    results = []
    for a in load("scenes.json")["assets"]:
        if any((kind and a["type"] != kind, surface and surface not in a["surfaces"],
                camera and camera not in a["camera"], world and world != a["world"])):
            continue
        score = relevance(query, [a["name"], a["id"], *a["tags"]])
        if not score:
            continue
        score += 2 if series and series in a["series"] else 0
        # Legacy exact aliases remain retrievable; deprioritize only broad searches.
        if a.get("selection_status")=="legacy_only" and norm(query) not in {norm(a["id"]),norm(a["name"]),*(norm(t) for t in a["tags"])}:
            score *= .55
        results.append(dict(a, score=round(score,3)))
    return sorted(results,key=lambda a:(-a["score"],a["id"]))[:limit]

def background_plan():
    """Map each series to reusable scene recipes; no unsupported performance claims."""
    assets=load("scenes.json")["assets"]
    rows=[]
    for s in load("topics.json")["series"]:
        candidates=[a for a in assets if s["id"] in a["series"] and a["type"]=="background"]
        new=[a for a in candidates if a.get("style")=="cinematic_2d_v22"]
        rows.append(dict(series=s["id"],name=s["name"],cinematic=[a["id"] for a in new],
                         grounded=[a["id"] for a in new if a["surfaces"] and a["surfaces"][0] in ("ground","indoor","sand")],
                         existing=[a["id"] for a in candidates if a not in new and a.get("selection_status")!="legacy_only"],
                         legacy_only=[a["id"] for a in candidates if a.get("selection_status")=="legacy_only"],
                         policy="V2.2 preview reference only. Production HOLD pending new renderer and approved poses; no legacy reuse."))
    return rows

def history(bank):
    """One latest successful REGISTERED version per episode, not per retry."""
    latest = {}
    for path in Path(bank).glob("records/*/*.json"):
        try:
            r = json.loads(path.read_text(encoding="utf-8"))
            if r.get("job_outcome")!="success" or not (r.get("review_receipt") or {}).get("id"):
                continue
            slug=r["episode"]
            key=(int(r["version"]),int(r["run_id"]),int(r.get("attempt",1)))
            if slug not in latest or key>latest[slug][0]:
                latest[slug]=(key,r)
        except (OSError,ValueError,KeyError,TypeError):
            continue
    return sorted((r for _,r in latest.values()),key=lambda r:int(r["run_id"]))

def coverage(records, config=None):
    cfg=config or load("topics.json")
    known={s["id"] for s in cfg["series"]}
    rows=[]
    for r in records:
        series=r.get("series_id") or cfg["legacy"].get(r["episode"])
        if series in known:
            rows.append(series)
    recent=rows[-cfg["window"]:]
    counts=Counter(recent)
    avoid=set(recent[-cfg["minimum_gap"]:])
    out=[]
    for s in cfg["series"]:
        n=counts[s["id"]]
        target=s["weight"]/100*max(len(recent)+1,len(known))
        # Give unseen series a first opportunity; then prioritize proportional gaps.
        score=(5 if n==0 else 0)+target-n
        out.append(dict(s,count=n,total_recorded=rows.count(s["id"]),recently_used=s["id"] in avoid,score=round(score,3)))
    return sorted(out,key=lambda r:(r["recently_used"],-r["score"],r["id"]))

def pose_counts(records):
    counts=Counter()
    for r in records[-20:]:
        # Prefer proof from actual rendered beats; historical records may only have declared poses.
        rows=r.get("rendered_pose_usage") or r.get("poses") or {}
        if isinstance(rows,dict):
            counts.update({k:v for k,v in rows.items() if isinstance(v,int) and v>=0})
    return counts

def poses(query,surface,seconds,counts=None,recent=()):
    counts=counts or {}
    matches=[]
    for p in load("poses.json")["poses"]:
        if surface not in p["surfaces"] or seconds<p["min_seconds"]:
            continue
        score=relevance(query,p["tags"])
        if score:
            matches.append(dict(p,score=round(score,3),used=counts.get(p["id"],0),recent=p["id"] in recent[-2:]))
    # Relevance dominates. Variety is a tie breaker; no irrelevant fallback.
    return sorted(matches,key=lambda p:(-p["score"],p["recent"],p["used"],p["id"]))


def validate_story(story):
    """Mandatory editorial schema for new episodes; no changes to old masters."""
    cfg=load("topics.json")
    if story.get("slug") in cfg["legacy"] and not story.get("library_schema"):
        return
    def require(ok,msg):
        if not ok:
            raise ValueError("HOLD library: "+msg)
    require(story.get("library_schema")==1,"library_schema must be 1")
    require(story.get("series_id") in {s["id"] for s in cfg["series"]},"choose one registered primary series")
    applied=story.get("learning_applied")
    lessons=set(re.findall(r"\| (L\d+) \|",(ROOT/"learning/LESSONS.md").read_text(encoding="utf-8")))
    require(isinstance(applied,list) and len(set(applied))>=2 and set(applied)<=lessons,"apply at least two relevant recorded lesson IDs")
    from library.paleo import validate as validate_paleo
    validate_paleo(story)
    require((story.get("cover") or {}).get("template")=="bright_v1","use bright_v1 thumbnail template")
    assets={a["id"]:a for a in load("scenes.json")["assets"]}
    bank={p["id"]:p for p in load("poses.json")["poses"]}
    for i,b in enumerate(story.get("beats",[]),1):
        ids=b.get("scene_ids")
        require(isinstance(ids,list) and ids and all(x in assets for x in ids),f"beat {i}: register/reuse scene_ids")
        require(isinstance(b.get("pose_intent"),str) and b["pose_intent"].strip(),f"beat {i}: explain action/pose in context")
        pose=b.get("pose41")
        if pose:
            p=bank.get(pose)
            require(p is not None,f"beat {i}: unknown V41 pose")
            actor=next((x for x in b.get("contact",{}).get("actors",[]) if x.get("name")=="cucla"),{})
            require(actor.get("surface") in p["surfaces"],f"beat {i}: incompatible pose/surface {pose}")
            require(float(b.get("seconds",0))>=p["min_seconds"],f"beat {i}: insufficient pose duration {pose}")
    return True

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bank",type=Path,default=ROOT/"learning-bank")
    sub=p.add_subparsers(dest="cmd",required=True)
    s=sub.add_parser("search")
    s.add_argument("query")
    for k in ("kind","series","surface","camera","world"):
        s.add_argument("--"+k)
    sub.add_parser("topics")
    sub.add_parser("backgrounds")
    sub.add_parser("pose-coverage")
    s=sub.add_parser("pose")
    s.add_argument("query")
    s.add_argument("--surface",required=True)
    s.add_argument("--seconds",type=float,required=True)
    args=p.parse_args()
    records=history(args.bank)
    if args.cmd=="search":
        result=search(args.query,**{k:getattr(args,k) for k in ("kind","series","surface","camera","world")})
    elif args.cmd=="topics":
        result={"recorded_unique_episodes":len(records),"coverage":coverage(records),"warning":"Only verified receipts in available records; not the entire historical channel."}
    elif args.cmd=="backgrounds":
        result=background_plan()
    elif args.cmd=="pose-coverage":
        counts=pose_counts(records)
        result=[{"pose":p["id"],"recorded_uses":counts[p["id"]]} for p in load("poses.json")["poses"]]
    else:
        result=poses(args.query,args.surface,args.seconds,pose_counts(records))
    if args.cmd=="topics":
        import sys
        sys.path.insert(0,str(ROOT))
        from learning.audience import signals
        from learning.retention import report as retention_report
        result['retention_review']=retention_report(args.bank)
        from learning.followup import queue
        result["learning_review_queue"]=queue(args.bank)
        result["background_bank"]=background_plan()
        evidence=signals(args.bank,load("topics.json"))
        result["audience_signals"]=evidence
        # Keep rotation as primary ranking. Real comparable cohorts break ties only.
        for row in result["coverage"]:
            row["audience"]=evidence.get(row["id"])
        result["coverage"].sort(key=lambda r:(r["recently_used"],-r["score"],-(r["audience"]["median_day7_views"] if r["audience"] and r["audience"]["eligible"] else -1),r["id"]))
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
