"""Byte-preserving master archive contract, independent of Telegram transport.
16 MiB parts fit cloud Bot API getFile and YouTube non-final chunk alignment.
No network requests, no secrets, no publication.
"""
import hashlib,json,re
from pathlib import Path

PART=16*1024*1024
def sha(data):return hashlib.sha256(data).hexdigest()
def need(ok,why):
    if not ok:raise ValueError("HOLD longform archive: "+why)
def split(master,out,part_bytes=PART):
    master=Path(master);out=Path(out)
    need(type(part_bytes) is int and 0<part_bytes<=PART and part_bytes%(256*1024)==0,"part size")
    need(master.is_file() and master.stat().st_size>0,"master")
    out.mkdir(parents=True,exist_ok=True)
    need(not any(out.iterdir()),"archive output must be empty")
    parts=[];whole=hashlib.sha256();offset=0
    with master.open("rb") as f:
        while data:=f.read(part_bytes):
            i=len(parts);name=f"part-{i:05d}.bin"
            (out/name).write_bytes(data);whole.update(data)
            parts.append(dict(index=i,name=name,offset=offset,size=len(data),sha256=sha(data)))
            offset+=len(data)
    manifest=dict(schema=1,size=offset,sha256=whole.hexdigest(),part_bytes=part_bytes,parts=parts)
    validate(manifest)
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2))
    return manifest
def validate(m):
    need(m.get("schema")==1 and type(m.get("size")) is int and m["size"]>0,"schema")
    need(type(m.get("part_bytes")) is int and 0<m["part_bytes"]<=PART and m["part_bytes"]%(256*1024)==0,"part size")
    need(bool(re.fullmatch("[0-9a-f]{64}",m.get("sha256",""))),"master SHA")
    parts=m.get("parts");need(isinstance(parts,list) and parts,"parts")
    offset=0
    for i,p in enumerate(parts):
        need(p.get("index")==i and p.get("name")==f"part-{i:05d}.bin" and p.get("offset")==offset,"part order")
        need(type(p.get("size")) is int and 0<p["size"]<=m["part_bytes"],"part length")
        need(i==len(parts)-1 or p["size"]==m["part_bytes"],"non-final part alignment")
        need(bool(re.fullmatch("[0-9a-f]{64}",p.get("sha256",""))),"part SHA")
        offset+=p["size"]
    need(offset==m["size"],"total size")
def restore(m,read_part,dest):
    validate(m);dest=Path(dest);need(not dest.exists(),"destination exists")
    temp=dest.with_suffix(dest.suffix+".partial");need(not temp.exists(),"partial exists")
    whole=hashlib.sha256()
    try:
        with temp.open("xb") as out:
            for p in m["parts"]:
                data=read_part(p)
                need(len(data)==p["size"] and sha(data)==p["sha256"],"part bytes "+p["name"])
                whole.update(data);out.write(data)
        need(temp.stat().st_size==m["size"] and whole.hexdigest()==m["sha256"],"master bytes")
        temp.replace(dest)
    finally:
        if temp.exists():temp.unlink()
    return dest
def upload_ranges(m,offset=0):
    """Yield remaining byte ranges; caller must verify server-acknowledged offsets.
    Actual YouTube session initiation and transport are not implemented here.
    """
    validate(m);need(type(offset) is int and 0<=offset<=m["size"],"resume offset")
    need(offset==m["size"] or offset%(256*1024)==0,"resume alignment")
    for p in m["parts"]:
        end=p["offset"]+p["size"]
        if end>offset:
            start=max(offset,p["offset"])
            yield p,start-p["offset"],start,end-1
