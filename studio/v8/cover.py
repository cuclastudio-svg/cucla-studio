"""Bìa 1080×1920 theo khuôn bìa mẫu Cục Lạ: chữ đen + khung vàng ở y≈470..700, logo cucla.studio
ở x≈584..894, y≈355..421, chủ thể trong vùng an toàn y=240..1679 (crop giữa 1080×1440 vẫn đọc được).

Module bối cảnh (story["set"]) có hàm cover_art(c, t) thì dùng; không thì lấy nền cảnh mở đầu
và Cục Lạ lớn ở tiền cảnh. Chữ bìa lấy từ story["cover"] = {"top": "...", "box": "..."}.
"""

import importlib
import io
import json
import math
from pathlib import Path

import cairocffi as ca
from PIL import Image, ImageEnhance
import numpy as np

import cast41
import wordmark
from ink import label, mask, rect, Y

D = "102639"


def legacy_make(story, out):
    s = ca.ImageSurface(ca.FORMAT_RGB24, 1080, 1920)
    c = ca.Context(s)
    t = 2.0
    mod = importlib.import_module(story["set"]) if story.get("set") else None
    if mod and hasattr(mod, "cover_art"):
        mod.cover_art(c, t)
    elif mod:
        b = dict(story["beats"][0], beat_id="b01", set=story["set"], performance={"fmt": "short"})
        mod.back(c, b, 0.5, t)
        cast41.draw(c, "look_back", t, 0.05, 330, 1650, 560, 0, 0.6, acting={"gaze_y": -0.4})
    else:
        rect(c, 0, 0, 1080, 1920, "79B6D7")
        cast41.draw(c, "turn_back", t, 0.0, 330, 1650, 560, 0, 0.6)
    cov = story.get("cover") or {"top": story["beats"][0]["copy"][0], "box": story["beats"][0]["copy"][1]}
    top, box = cov["top"], cov["box"]
    size = 112
    while size > 60 and (mask(top, size, "black", 820)[1] > 860 or mask(box, size, "black", 820)[1] > 860):
        size -= 4
    label(c, top, 96, 515, size, D, "black", 860, "l")
    _, w, h, _ = mask(box, size, "black", 860)
    rect(c, 76, 575, w + 44, 124 * size / 112, Y)
    label(c, box, 96, 575 + 61 * size / 112, size, D, "black", 860, "l")
    wordmark.draw(c, 584, 355, 310, dark=True)
    path = str(out) + ".png"
    s.write_to_png(path)
    Image.open(path).convert("RGB").save(out, quality=92)


# New episodes explicitly use bright_v1. Historical versions retain their old cover.
ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "library/thumbnail_rules.json"


def rules():
    return json.loads(RULES.read_text(encoding="utf-8"))


def surface_image(surface):
    stream = io.BytesIO()
    surface.write_to_png(stream)
    stream.seek(0)
    with Image.open(stream) as im:
        return im.convert("RGB")


def metrics(im):
    a = np.asarray(im.convert("RGB"), dtype=np.float32) / 255
    l = a @ np.array([.2126, .7152, .0722], dtype=np.float32)
    sat = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1e-6)
    return {"mean_luma": float(l.mean()), "median_luma": float(np.median(l)),
            "mean_saturation": float(sat.mean())}


def within(value, bounds):
    return bounds[0] <= value <= bounds[1]


def fit_background(im, spec):
    # Never recolor the mascot, yellow hook, or logo. Adjust only the backdrop,
    # and only when needed, with a bounded grade (not a dark/bright overlay).
    m = metrics(im)
    target = spec["reference_luma_mean"]
    if not within(m["mean_luma"], spec["mean_luma_range"]):
        factor = max(.82, min(1.22, target / max(.1, m["mean_luma"])))
        im = ImageEnhance.Brightness(im).enhance(factor)
    m = metrics(im)
    lo, hi = spec["mean_saturation_range"]
    if not lo <= m["mean_saturation"] <= hi:
        target = min(max(m["mean_saturation"], lo+.03), hi-.03)
        factor = max(.75, min(1.35, target / max(.05,m["mean_saturation"])))
        im = ImageEnhance.Color(im).enhance(factor)
    return im


def _title_layout(cov,ts,logo_bounds,mascot_bounds,canvas):
    """Measure actual glyph masks, not nominal font size/line height."""
    top,box=cov["top"],cov["box"]
    left,top_safe,right,bottom_safe=ts.get("text_safe_box",[72,440,1008,810])
    top_safe=max(top_safe,math.ceil(logo_bounds[3])+ts.get("logo_gap",16))
    bottom_safe=min(bottom_safe,math.floor(mascot_bounds[1])-ts.get("mascot_gap",20))
    gap=ts.get("line_gap",22)
    width=min(ts["max_width"],right-ts["x"]-24)
    for size in range(ts["max_size"],ts["min_size"]-1,-1):
        _,tw,th,ta=mask(top,size,"black",width)
        _,bw,bh,ba=mask(box,size,"black",width)
        if ta!=size or ba!=size: continue
        ty=max(ts["top_center_y"],math.ceil(top_safe+th/2))
        top_bounds=[ts["x"],round(ty-th/2),ts["x"]+tw,round(ty-th/2)+th]
        box_h=max(bh+24,math.ceil(124*size/112))
        cy=max(ts["box_center_y"],math.ceil(top_bounds[3]+gap+box_h/2))
        panel=[ts["x"]-20,cy-box_h/2,ts["x"]+bw+24,cy+box_h/2]
        if panel[0]>=left and panel[2]<=right and panel[3]<=bottom_safe and panel[1]-top_bounds[3]>=gap:
            return size,ty,cy,top_bounds,panel
    raise ValueError("HOLD thumbnail: title cannot fit safe box with separation; shorten title or move mascot")


def bright_make(story, out):
    spec = rules()
    cov = story["cover"]
    mascot = cov.get("mascot", {})
    v22 = story.get("visual_setup") == "cucla_v22"
    if not v22 and set(mascot) - {"x","y","pose","u","look","gaze_y"}:
        raise ValueError("HOLD thumbnail: only position, pose and gaze may vary; scale is fixed")
    x,y = (mascot.get(k,v) for k,v in zip(("x","y"),spec["mascot"]["default_anchor"]))
    pose = mascot.get("pose","turn_front")
    u = mascot.get("u",.94)
    look = mascot.get("look",.6)
    gy = mascot.get("gaze_y",-.4)
    if (not v22 and pose not in cast41.POSES) or any(not isinstance(n,(int,float)) or not math.isfinite(n) for n in (x,y,u,look,gy)) or not (0<=u<=1 and -1<=look<=1 and -1<=gy<=1):
        raise ValueError("HOLD thumbnail: invalid pose or position")
    # Background-only entry point prevents double mascots. No arbitrary
    # recipe evaluation. The episode set controls environment/hero object.
    mod = importlib.import_module(story["set"]) if story.get("set") else None
    if not mod or not hasattr(mod, "cover_background"):
        raise ValueError("HOLD thumbnail: set requires cover_background(c,t), no mascot")
    base = ca.ImageSurface(ca.FORMAT_RGB24,*spec["canvas"])
    import ink, palette
    ink.grading(not v22 and story.get("set") not in palette.ADOPTED)
    if story.get("set") in ("bank_sets", "v22_sets"):
        asset = cov.get("background_id")
        if asset not in {x for b in story["beats"] for x in b.get("scene_ids",[])}:
            raise ValueError("HOLD thumbnail: choose a background actually used in the episode")
        mod.cover_background(ca.Context(base),2.0,asset=asset)
    else:
        mod.cover_background(ca.Context(base),2.0)
    ink.grading(False)
    bg = fit_background(surface_image(base),spec["color"])
    stream = io.BytesIO()
    bg.save(stream,format="PNG")
    stream.seek(0)
    s=ca.ImageSurface(ca.FORMAT_RGB24,*spec["canvas"])
    c=ca.Context(s)
    c.set_source_surface(ca.ImageSurface.create_from_png(stream),0,0)
    c.paint()
    # Unbounded recording surface: test true drawn extents before cropping.
    layer=ca.RecordingSurface(ca.CONTENT_COLOR_ALPHA,None)
    if v22:
        mod.cover_mascot(ca.Context(layer),cov)
    else:
        cast41.draw(ca.Context(layer),pose,2.0,u,x,y,spec["mascot"]["rig_height"],0,look,acting={"gaze_y":gy})
    bx,by,bw,bh=layer.ink_extents()
    l,t,r,b=spec["mascot"]["safe_box"]
    if not (l<=bx and t<=by and bx+bw<=r and by+bh<=b and bw>0 and bh>0):
        raise ValueError(f"HOLD thumbnail: mascot outside safe area {(bx,by,bw,bh)}; adjust anchor/pose, not scale")
    c.set_source_surface(layer,0,0)
    c.paint()
    ts=spec["title"]
    top,box=cov["top"],cov["box"]
    if not isinstance(top,str) or not isinstance(box,str) or not top.strip() or not box.strip():
        raise ValueError("HOLD thumbnail: two nonempty title lines required")
    logo=spec["logo"]
    mark=ca.RecordingSurface(ca.CONTENT_COLOR_ALPHA,None)
    wordmark.draw(ca.Context(mark),logo["x"],logo["y"],logo["width"],dark=logo["dark"])
    lx,ly,lw,lh=mark.ink_extents()
    logo_bounds=[lx,ly,lx+lw,ly+lh]
    size,ty,cy,top_bounds,panel=_title_layout(cov,ts,logo_bounds,[bx,by,bx+bw,by+bh],spec["canvas"])
    # L053: no rectangular white/cream backing. Only glyph-local contrast.
    import ink, palette
    glyph,tw,th,_=mask(top,size,"black",ts["max_width"])
    gx,gy=top_bounds[:2]
    # Thin light contour around dark lettering; no fill behind the words.
    for dx,dy in ((-2,0),(2,0),(0,-2),(0,2),(-1,-1),(-1,1),(1,-1),(1,1)):
        ink.src(c,palette.IVORY,.94)
        c.mask_surface(glyph,gx+dx,gy+dy)
    actual=label(c,top,ts["x"],ty,size,ts["ink"],"black",ts["max_width"],"l")
    if actual!=top_bounds: raise ValueError("HOLD thumbnail: title mask mismatch")
    rect(c,panel[0],panel[1],panel[2]-panel[0],panel[3]-panel[1],ts["yellow"])
    box_bounds=label(c,box,ts["x"],cy,size,ts["ink"],"black",ts["max_width"],"l")
    if not (panel[0]<box_bounds[0]<box_bounds[2]<panel[2] and panel[1]<box_bounds[1]<box_bounds[3]<panel[3]):
        raise ValueError("HOLD thumbnail: clipped box glyph")
    c.set_source_surface(mark,0,0);c.paint()
    final=surface_image(s)
    m=metrics(final)
    color=spec["color"]
    for k in ("mean_luma","median_luma","mean_saturation"):
        if not within(m[k],color[k+"_range"]):
            raise ValueError(f"HOLD thumbnail: {k}={m[k]:.3f} outside reference envelope; revise background")
    final.save(out,quality=92)
    return {"template":spec["template"],"mascot_rig_height":spec["mascot"]["rig_height"],
            "mascot_pose":pose,"mascot_anchor":[x,y],"mascot_bounds":[bx,by,bx+bw,by+bh],
            "logo":logo,"logo_bounds":logo_bounds,"title_bounds":top_bounds,"yellow_panel_bounds":panel,
            "box_text_bounds":box_bounds,"title_gap_px":panel[1]-top_bounds[3],"title_size":size,"main_title_backing":"none","glyph_outline_px":2,
            "color":m,"background_id":cov.get("background_id")}


def make(story,out):
    template=(story.get("cover") or {}).get("template")
    if template=="bright_v1":
        return bright_make(story,out)
    if template is not None:
        raise ValueError("HOLD thumbnail: unknown template")
    return legacy_make(story,out)
