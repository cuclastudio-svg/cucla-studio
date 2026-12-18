"""Comparable-age YouTube public counters, separate from production QC."""
from datetime import datetime
from collections import defaultdict
from statistics import median
import json
from pathlib import Path

def date(s):
    return datetime.fromisoformat(s.replace("Z","+00:00"))

def signals(bank,config):
    # Compare cumulative views near day 7 only, one sample per episode.
    picked={}
    for p in Path(bank).glob("audience/*.json"):
        try:
            d=json.loads(p.read_text())
            for v in d["videos"]:
                if v["platform"]!="yt" or type(v["views"]) is not int or v["views"]<0: continue
                age=(date(d["observed_at"])-date(v["published_at"])).total_seconds()/86400
                if not 6<=age<=8: continue
                key=v["episode"]
                candidate=(abs(age-7),-int(v["version"]),v)
                if key not in picked or candidate[:2]<picked[key][:2]: picked[key]=candidate
        except (ValueError,KeyError,TypeError,OSError): continue
    # Match only exact source identity, never title similarity.
    mapping={}
    for p in Path(bank).glob("records/*/*.json"):
        try:
            r=json.loads(p.read_text())
            series=r.get("series_id") or config["legacy"].get(r["episode"])
            if r.get("job_outcome")=="success" and r.get("master_sha256"):
                mapping[(r["episode"],r["version"],r["master_sha256"])]=series
        except (ValueError,KeyError,TypeError,OSError): continue
    groups=defaultdict(list)
    for _,_,v in picked.values():
        series=mapping.get((v["episode"],v["version"],v["master_sha256"]))
        if series: groups[series].append(v["views"])
    return {k:{"sample_n":len(v),"median_day7_views":median(v),"eligible":len(v)>=3} for k,v in groups.items()}
