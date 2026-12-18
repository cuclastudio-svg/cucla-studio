"""Reusable layered 2D environments. No mascot or text in backgrounds."""
from math import sin, cos, tau
from ink import poly, rect, dot, line
from incursion_sets import gradient

W,H=1080,1920
D="193B50"

def lab(c,t):
    gradient(c,"91C4D8","E5E9D8")
    rect(c,0,1200,W,720,"8CA6AC")
    for x in (65,610):
        rect(c,x,440,405,600,"CFE5E9")
        rect(c,x+18,458,369,390,"8DBFD4")
        line(c,[(x+203,458),(x+203,848)],"F8F2DA",12)
        rect(c,x,970,405,70,"597F92")
    rect(c,0,1080,W,88,"E4D5B4")
    for x in (80,280,750,950):
        rect(c,x,1168,28,138,"5C8090")
    for x,col,h in [(715,"42A9A6",160),(805,"F5C25C",112),(900,"72A8D9",190)]:
        rect(c,x,1080-h,48,h,"DAF4EC",.85)
        rect(c,x+5,1080-h*.50,38,h*.50,col,.8)
        line(c,[(x,1080-h),(x+48,1080-h)],D,4)

def micro_world(c,t):
    gradient(c,"72BDD0","C2E6C3")
    for i in range(18):
        x=60+(i*173)%960+12*sin(t*.8+i);y=380+(i*211)%1050
        r=22+(i*13)%75
        dot(c,x,y,r,"4F9F9F",.23)
        dot(c,x,y,r*.78,"D6F3D2",.5)
        dot(c,x+r*.18,y-r*.10,r*.24,"568AA6",.6)
    # Dry foreground for a laboratory cutaway / narrator, not actual microbe scale.
    poly(c,[(0,1200),(1080,1200),(1080,H),(0,H)],"84AEB0")

def ocean_depth(c,t):
    gradient(c,"659CB7","224F72")
    for i in range(7):
        x=50+i*165
        poly(c,[(x,0),(x+50,0),(x+280,1180),(x+140,1180)],"B3E0E9",.12)
    for i in range(26):
        x=(i*169+int(t*12))%W;y=230+(i*131)%1250
        dot(c,x,y,2+i%4,"D2F3F5",.55)
    poly(c,[(0,1550),(220,1430),(480,1530),(730,1410),(1080,1540),(1080,H),(0,H)],"466D81")
    for x,y,r in [(100,1690,55),(810,1590,40),(975,1760,75)]:
        poly(c,[(x-r,y),(x-r*.6,y-r*.8),(x+r*.4,y-r),(x+r,y)],"36556C")
    # No character: scene designer must add a suitable vehicle or swimming rig.

def future_city(c,t):
    gradient(c,"75B9DC","F1E2B4")
    for j in range(15):
        x=j*84-50;h=220+(j*127)%390
        rect(c,x,1110-h,70,h,"57869C" if j%2 else "3D6E86")
        poly(c,[(x,1110-h),(x+34,1070-h),(x+70,1110-h)],"79A8B9")
        for k in range(5):
            rect(c,x+14,1130-h+k*45,42,13,"C3E4E9")
    poly(c,[(0,1120),(1080,1120),(1080,H),(0,H)],"A6B6B6")
    poly(c,[(420,1120),(625,1120),(920,H),(100,H)],"587987")
    for j in range(7):
        y=1180+j*100
        line(c,[(521,y),(513,y+38)],"F8D56E",7)

def desert(c,t):
    gradient(c,"83C4D7","F4DB9E")
    dot(c,870,300,87,"FFF1B8")
    poly(c,[(0,1120),(300,850),(630,1070),(920,870),(1080,1000),(1080,H),(0,H)],"D7AA71")
    poly(c,[(0,1350),(230,1130),(550,1290),(880,1090),(1080,1210),(1080,H),(0,H)],"E9BE83")
    for j in range(12):
        x=(j*173)%W;y=1400+j*39
        line(c,[(x,y),(x+88,y-7),(x+137,y)],"B88A60",4,.56)

def snow(c,t):
    gradient(c,"83BFD8","E3F0EC")
    for j in range(5):
        x=j*270-140
        poly(c,[(x,1200),(x+170,620+(j%2)*100),(x+340,1200)],"81A7B8")
        poly(c,[(x+80,930),(x+170,620+(j%2)*100),(x+255,950),(x+170,880)],"E8F5F2")
    poly(c,[(0,1200),(1080,1180),(1080,H),(0,H)],"DCE9E7")
    for j in range(18):
        x=(j*139)%W;y=1270+j*32
        line(c,[(x,y),(x+68,y-5)],"B8D0D5",4,.7)


# Production adapter. Scene IDs select an actual callable, never eval().
# These environments support a stationary, grounded narrator. Ocean depth
# remains a background layer until a suitable vehicle/underwater rig exists.
LIVE = {
    "lab": (lab, "indoor"),
    "micro_world": (micro_world, "indoor"),
    "future_city": (future_city, "ground"),
    "desert": (desert, "sand"),
    "snow": (snow, "ground"),
}

# New cinematic recipes are opt-in; old references remain valid.
import cinematic_bank as CB
LIVE.update({id:(getattr(CB,id),r["surface"]) for id,r in CB.RECIPES.items() if r["surface"]})

def prepare(beats, fmt):
    if fmt != "short":
        raise ValueError("HOLD bank_sets: portrait only")
    for b in beats:
        ids = b.get("scene_ids", [])
        if len(ids) != 1 or ids[0] not in LIVE:
            raise ValueError("HOLD bank_sets: select one production-ready background ID; underwater requires a dedicated rig")
        actor = next((a for a in b.get("contact",{}).get("actors",[]) if a.get("name")=="cucla"),{})
        if b.get("place") != "jungle" or actor.get("surface") != LIVE[ids[0]][1] or actor.get("action") != "stand":
            raise ValueError("HOLD bank_sets: stationary narrator and matching surface required")
        if b.get("move") in ("run","climb") or b.get("pose") in ("slip_fall","shovel","pickaxe"):
            raise ValueError("HOLD bank_sets: this adapter does not implement action-specific contact")
        b["bank_background"] = ids[0]

def back(c,b,u,t):
    asset=b["bank_background"]
    LIVE[asset][0](c,t)
    return asset

def scene(c,b,u,t):
    # Different established compositions; explicit ground plane and target.
    x,y,h,target = {
        "lab": (300,1268,490,(790,940)),
        "micro_world": (705,1268,490,(350,850)),
        "future_city": (350,1268,490,(720,740)),
        "desert": (650,1270,470,(330,980)),
        "snow": (320,1268,490,(760,800)),
    }.get(b["bank_background"],(300,1268,460,(760,900)))
    return x,y,h,target

def shoes(b,u):
    return None

def cover_background(c,t,asset=None):
    if asset not in LIVE:
        raise ValueError("HOLD bank_sets cover: specify cover.background_id from LIVE")
    LIVE[asset][0](c,t)
