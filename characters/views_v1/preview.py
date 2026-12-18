"""Independent angle preview — no changes to production render or voice.
python characters/views_v1/preview.py --cucla back --bip rear_left_135 --out /tmp/angle.png
"""
import argparse, json, pathlib, hashlib
from PIL import Image, ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[2]
HERE=pathlib.Path(__file__).resolve().parent
REG=json.loads((HERE/"registry.json").read_text(encoding="utf-8"))
def load(cid,view):
    r=REG["characters"][cid]["draft_views"].get(view)
    if not r: raise ValueError("HOLD missing view "+cid+"/"+view)
    p=ROOT/r["path"]
    if not p.exists(): raise ValueError("HOLD import draft pack first: "+str(p))
    b=p.read_bytes(); sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
    if sha!=r["git_blob_sha"]: raise ValueError("HOLD hash mismatch")
    im=Image.open(p).convert("RGBA")
    if im.getchannel("A").getextrema()[0]!=0: raise ValueError("HOLD transparency required")
    return im,r
def draw_actor(canvas,cid,view,x,y,ppcm):
    im,r=load(cid,view)
    if r["anchor"]!="ground_center" or r.get("contains_prop"):
        raise ValueError("HOLD this preview requires a standing ground-anchored view")
    height=round(REG["characters"][cid]["height_cm"]*ppcm)
    im.thumbnail((canvas.width,height),Image.Resampling.LANCZOS)
    if im.height!=height:
        im=im.resize((round(im.width*height/im.height),height),Image.Resampling.LANCZOS)
    canvas.alpha_composite(im,(round(x-im.width/2),round(y-im.height)))
def preview(cucla,bip,out):
    canvas=Image.new("RGBA",(1080,1920),"#95ACB6")
    d=ImageDraw.Draw(canvas);d.rectangle((0,1420,1080,1920),fill="#243446")
    draw_actor(canvas,"cucla",cucla,400,1450,5.5)
    if bip: draw_actor(canvas,"bip",bip,760,1480,5.5)
    d.text((70,60),"DRAFT ANGLE PREVIEW / 9:16",fill="#101827")
    canvas.convert("RGB").save(out)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--cucla",default="front");p.add_argument("--bip");p.add_argument("--out",required=True);a=p.parse_args();preview(a.cucla,a.bip,a.out)
