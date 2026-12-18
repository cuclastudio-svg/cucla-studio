"""Paleo Realism metadata gate. Visual/scientific review still requires real evidence."""
from urllib.parse import urlparse

# Preserve already-produced Arthropleura V5; no automatic rerender of an existing master.
GRANDFATHERED={("arthropleura",5)}
FIELDS=("name","anatomy","material","motion","scale","habitat","uncertainty")

def validate(story):
    p=story.get("paleo_realism")
    applies=story.get("series_id")=="prehistoric" or story.get("ancient_life") is True or p is not None
    if not applies:
        return True
    if p is None and (story.get("slug"),story.get("version")) in GRANDFATHERED:
        return True
    def require(ok,msg):
        if not ok:
            raise ValueError("HOLD Paleo Realism: "+msg)
    require("L047" in (story.get("learning_applied") or []),"apply L047")
    require(isinstance(p,dict),"declare paleo_realism")
    mode=p.get("mode")
    require(mode in ("reconstruction","fossil_only","no_subject"),"choose mode")
    if mode=="no_subject":
        require(story.get("ancient_life") is not True,"ancient_life cannot use no_subject")
        require(isinstance(p.get("rationale"),str) and p["rationale"].strip(),"explain absence of biological subject")
        return True
    subjects=p.get("subjects")
    require(isinstance(subjects,list) and bool(subjects),"declare subjects")
    for s in subjects:
        require(isinstance(s,dict),"subject must be an object")
        for k in FIELDS:
            require(isinstance(s.get(k),str) and s[k].strip(),f"subject requires {k}")
        refs=s.get("references")
        require(isinstance(refs,list) and bool(refs) and all(isinstance(x,str) and urlparse(x).scheme in ("http","https") and urlparse(x).netloc for x in refs),"cite actual reference URLs")
    return True
