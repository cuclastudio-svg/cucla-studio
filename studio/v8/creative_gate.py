"""Measured editorial review evidence, not an automated aesthetic verdict."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import subprocess
import numpy as np
from PIL import Image, ImageDraw

def inspect(plan, rows, video, technical, output):
    beats=plan["beats"]
    if not beats or len(rows)!=len(beats) or technical.get("errors") or technical.get("decoded_frames")!=plan["frames"]:
        raise ValueError("HOLD creative evidence: invalid technical/beat proof")
    video=Path(video)
    digest=sha256(video.read_bytes()).hexdigest()
    if technical.get("sha256")!=digest:
        raise ValueError("HOLD creative evidence: wrong MP4")
    indices=[]
    for b,r in zip(beats,rows):
        f=(b["start_frame"]+b["end_exclusive"]-1)//2
        comp=r.get("composition_midpoint") or {}
        if r.get("beat_id")!=b["beat_id"] or comp.get("frame")!=f:
            raise ValueError("HOLD creative evidence: missing midpoint composition")
        indices.append(f)
    vf="select="+ "+".join("eq(n\\,%d)"%i for i in indices)+",scale=180:320:flags=area"
    raw=subprocess.check_output(["ffmpeg","-v","error","-nostdin","-threads","2","-filter_threads","1","-i",str(video),"-an","-vf",vf,"-fps_mode","vfr","-f","rawvideo","-pix_fmt","rgb24","-"],timeout=180)
    if len(raw)!=len(indices)*180*320*3:
        raise ValueError("HOLD creative evidence: decoded sample count mismatch")
    frames=np.frombuffer(raw,np.uint8).reshape(len(indices),320,180,3)
    cols=min(5,len(indices)); sheet=Image.new("RGB",(cols*180,((len(indices)+cols-1)//cols)*348),"#182738")
    draw=ImageDraw.Draw(sheet)
    results=[]; flags=[]; run=[]; prev=None
    for i,(b,r,frame) in enumerate(zip(beats,rows,frames)):
        x0,y0,x1,y1=r["composition_midpoint"]["box"]
        w,h=plan["width"],plan["height"]
        if not (0<=x0<x1<=w and 0<=y0<y1<=h):
            raise ValueError("HOLD creative evidence: invalid actor bounds")
        cx=(x0+x1)/(2*w); size=(y1-y0)/h
        side="left" if cx<.4 else "right" if cx>.6 else "center"
        scale="small" if size<.23 else "medium" if size<.36 else "large"
        key=(side,scale)
        seconds=(b["end_exclusive"]-b["start_frame"])/30
        lum=frame.astype(np.float32)@np.array([.2126,.7152,.0722],np.float32)/255
        signature=frame[64:264:8,::6].astype(np.float32)/255
        delta=None if prev is None else round(float(np.mean(abs(signature-prev))),4)
        prev=signature
        info=dict(beat_id=b["beat_id"],frame=indices[i],seconds=round(seconds,2),actor_center_x=round(cx,3),actor_height_fraction=round(size,3),side=side,scale=scale,mean_luma=round(float(lum.mean()),3),previous_sample_delta=delta,pose=r.get("pose"),camera=r.get("camera_usage"))
        results.append(info)
        if i and key!=(results[i-1]["side"],results[i-1]["scale"]): run=[]
        run.append(b["beat_id"])
        if len(run)==4: flags.append(dict(kind="repeated_composition",beats=list(run),note="Four consecutive midpoint samples in same actor position/size bucket; inspect intentional continuity versus monotony."))
        if delta is not None and delta<.035: flags.append(dict(kind="similar_adjacent_samples",beats=[beats[i-1]["beat_id"],b["beat_id"]],note="Low color difference in central region; not proof of duplicate motion."))
        if seconds>7.5: flags.append(dict(kind="long_beat",beats=[b["beat_id"]],note="Inspect pacing or internal cuts; measured beat is not necessarily one shot."))
        x,y=i%cols*180,i//cols*348
        sheet.paste(Image.fromarray(frame),(x,y))
        draw.text((x+4,y+323),f"{b['beat_id']} | {indices[i]/30:.2f}s",fill="white")
    sheet.save(output,quality=87)
    return dict(schema=1,status="review_required",video_sha256=digest,method="One decoded final-MP4 midpoint per beat; actor bounds measured before encoding on same frame. Heuristic review flags, not ratings.",samples=results,flags=flags,summary=dict(beats=len(beats),actor_sides=dict(Counter(x["side"] for x in results)),actor_scales=dict(Counter(x["scale"] for x in results)),flag_count=len(flags)),manual_checks=["scientific accuracy","spoken meaning vs visual","actual motion and continuity","humor","voice and music listening","thumbnail aesthetic"],contact_sheet=Path(output).name)


def preview(plan, output):
    """Cheap real-render storyboard, not an encoded-film or artistic PASS."""
    import stage14
    from cover import surface_image
    beats=plan["beats"]
    if not beats:
        raise ValueError("HOLD preview: no beats")
    sheet=Image.new("RGB",(3*240,len(beats)*450),"#182738")
    draw=ImageDraw.Draw(sheet)
    rows=[]
    for j,b in enumerate(beats):
        a,z=b["start_frame"],b["end_exclusive"]
        samples=[]
        for i,f in enumerate((a,(a+z-1)//2,z-1)):
            surf,qa=stage14.frame(plan,j,f)
            box=qa["presence"]["box"]
            if not (0<=box[0]<box[2]<=plan["width"] and 0<=box[1]<box[3]<=plan["height"]):
                raise ValueError("HOLD preview: invalid actor bounds "+b["beat_id"])
            image=surface_image(surf).convert("RGB").resize((240,426),Image.Resampling.LANCZOS)
            sheet.paste(image,(i*240,j*450))
            draw.text((i*240+5,j*450+428),f"{b['beat_id']} | {f/30:.2f}s",fill="white")
            samples.append({"frame":f,"actor_box":box,"zoom":qa["camera"][0],"background":qa.get("rendered_background")})
        rows.append({"beat_id":b["beat_id"],"role":b.get("role"),"samples":samples})
    sheet.save(output,quality=85)
    return {"schema":1,"status":"review_required","method":"Real renderer at start/mid/end of each planned beat before TTS. Estimated timing, not final MP4.","beats":rows,"contact_sheet":Path(output).name}
