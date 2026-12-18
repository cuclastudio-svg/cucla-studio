"""Evidence-based follow-up flags, not autonomous editorial judgments."""
import json
from pathlib import Path

def tasks(record):
    out=[]
    def flag(kind, evidence, next_action):
        out.append(dict(kind=kind,evidence=evidence,next_action=next_action,status="review_required"))
    if record.get("job_outcome")=="failure":
        flag("production_failure",{"outcome":"failure","cached_stage_stamps":record.get("completed_stage_stamps",[])},
             "Read exact run log; stamps may predate this attempt. Find root cause, add regression, record verified fix.")
    tech=record.get("technical_qc") or {}
    if tech.get("errors"):
        flag("technical_qc",tech["errors"],"Verify errors against this master/run; fix and retest.")
    if record.get("alignment_suspicious"):
        flag("alignment",record["alignment_suspicious"],"Listen to flagged lines and compare actual WAV/frames.")
    creative=record.get("creative_review") or {}
    if creative.get("flags"):
        flag("creative_flags",creative["flags"],"Inspect flagged shots in actual video; no automatic artistic verdict.")
    if record.get("job_outcome")=="success" and record.get("master_sha256") and record.get("editorial_review")!="approved":
        flag("editorial_review",{"master_sha256":record["master_sha256"]},"Watch/listen to master; collect owner feedback and write evidence-based lesson if warranted.")
    return out

def queue(bank,limit=12):
    """Read immutable attempts, newest first. Earlier failures remain historical, not proof of current blockage."""
    rows=[]
    for p in Path(bank).glob("records/*/*.json"):
        try:
            r=json.loads(p.read_text(encoding="utf-8"))
            flags=r.get("learning_followup",tasks(r))
            if flags:
                rows.append(dict(episode=r["episode"],version=r.get("version"),run_id=r["run_id"],attempt=r.get("attempt",1),commit=r.get("commit"),source=str(p.relative_to(bank)),flags=flags))
        except (OSError,ValueError,KeyError,TypeError):
            continue
    rows.sort(key=lambda r:(int(r["run_id"]) if str(r["run_id"]).isdigit() else 0,int(r["attempt"]) if str(r["attempt"]).isdigit() else 0),reverse=True)
    return {"policy":"Review candidates, not confirmed causes or open incidents. Reconcile later runs and LESSONS before promoting. Do not auto-edit masters.","attempts":rows[:limit]}
