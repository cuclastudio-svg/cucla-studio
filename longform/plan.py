"""Longform-only planning and release contract. No network or posting side effects."""
import json,re
from pathlib import Path
from longform.story_director import validate_story
PROFILE=json.loads(Path(__file__).with_name("profile.json").read_text())
def need(ok,reason):
    if not ok:raise ValueError("HOLD longform: "+reason)
def validate(p):
    need(p.get("format")=="longform","format")
    need(re.fullmatch(r"[a-z][a-z0-9_]{0,55}",p.get("slug","")),"slug")
    need(p.get("canvas")==PROFILE["canvas"],"1920x1080 at 30 fps")
    need(p.get("publish_targets")==["yt"],"only YouTube video")
    need(p.get("voice")=="Elio","voice identity")
    need(isinstance(p.get("title"),str) and 0<len(p["title"])<=100,"title")
    if p.get("narrative_contract_version") == PROFILE["narrative_contract_version"]:
        story_result = validate_story(p)
    else:
        need(p.get("legacy_story_contract") is True and p.get("slug") in PROFILE["legacy_story_slugs"],
             "story director contract v2")
        story_result = {"status": "legacy_locked"}
    chapters=p.get("chapters")
    need(isinstance(chapters,list) and len(chapters)>=4,"chapter list")
    total=0;seen=set()
    for i,c in enumerate(chapters,1):
        need(c.get("id")==f"c{i:02d}" and c["id"] not in seen,"ordered stable chapter IDs")
        seen.add(c["id"])
        need(type(c.get("seconds")) is int and 45<=c["seconds"]<=150,"chapter duration")
        need(all(isinstance(c.get(k),str) and c[k].strip() for k in ("title","story_goal","question","payoff","visual_direction")),"chapter story and art")
        total+=c["seconds"]
    need(540<=total<=1200,"total 9–20 minutes")
    need(p.get("duration_seconds")==total,"chapter total")
    need(p.get("approval") in ("draft","owner_approved"),"explicit story approval")
    fb=p.get("facebook",{})
    need(fb.get("mode")=="text_post_then_first_comment" and fb.get("upload_video") is False,"Facebook text only")
    need(fb.get("approval") in ("draft","owner_approved"),"separate Facebook approval")
    need(isinstance(fb.get("body"),str) and bool(fb["body"].strip()),"Facebook post draft")
    need(not re.search(r"https?://|youtu\.be|youtube\.com",fb["body"],re.I),"put link in first comment, not body")
    need(p.get("tiktok_upload") is False,"no TikTok")
    return {"total_seconds":total,"chapters":len(chapters),"video_targets":["yt"],
            "story":story_result,"status":"planned"}
def timestamps(chapters):
    seconds=0;rows=[]
    for c in chapters:
        minutes,s=divmod(seconds,60)
        rows.append(f"{minutes:02d}:{s:02d} {c['title']}")
        seconds+=c["seconds"]
    return rows
def facebook_draft(p,verified):
    """Prepare only after an actual verified public YouTube receipt.
    Never send anything; caller must separately approve post + comment.
    """
    validate(p)
    need(verified.get("privacy")=="public" and verified.get("processed") is True,"YouTube must be public and processed")
    need(verified.get("episode")==p["slug"] and verified.get("format")=="longform","receipt identity")
    need(re.fullmatch(r"[A-Za-z0-9_-]{11}",verified.get("video_id","")),"YouTube video ID")
    need(re.fullmatch(r"[a-f0-9]{64}",verified.get("master_sha256","")),"master identity")
    need(isinstance(verified.get("channel_id"),str) and verified["channel_id"].startswith("UC"),"verified channel")
    return {"body":p["facebook"]["body"],"first_comment":"Xem video đầy đủ trên YouTube: https://www.youtube.com/watch?v="+verified["video_id"],"publish":False,"approval_required":True}

