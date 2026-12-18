"""Import exact draft sprites from the supplied ZIP or text pack; never activate them.
Usage: python characters/views_v1/import_pack.py path/to/Cuc_La_Bip_Goc_Nhin_V1.zip
"""
import argparse, base64, hashlib, json, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
HERE=pathlib.Path(__file__).resolve().parent
def blob_sha(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def expected():
    reg=json.loads((HERE/"registry.json").read_text(encoding="utf-8"))
    return {v["path"]:v["git_blob_sha"] for c in reg["characters"].values() for v in c["draft_views"].values()}
def read_bundle(path,want):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            return {name:z.read(name) for name in want}
    lines=iter(path.read_text(encoding="utf-8").splitlines())
    if next(lines,None)!="CUCLA_VIEW_PACK_V1":
        raise ValueError("unknown bundle")
    found={}
    for line in lines:
        if not line.startswith("FILE "): continue
        _,name,sha,n,chunks=line.split()
        if name not in want or name in found or want[name]!=sha: raise ValueError("unexpected path/hash "+name)
        data=base64.b64decode("".join(next(lines) for _ in range(int(chunks))),validate=True)
        if len(data)!=int(n): raise ValueError("length mismatch "+name)
        found[name]=data
    return found
def install(path):
    want=expected(); assets=read_bundle(path,want)
    if set(assets)!=set(want): raise ValueError("incomplete pack")
    for name,data in assets.items():
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or blob_sha(data)!=want[name]: raise ValueError("invalid PNG or hash "+name)
        dest=ROOT/name
        if dest.exists() and dest.read_bytes()!=data: raise ValueError("refuse overwrite "+name)
    for name,data in assets.items():
        dest=ROOT/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists(): dest.write_bytes(data)
    print("Imported",len(assets),"draft sprites. Production remains HOLD until QA/approval.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("bundle",type=pathlib.Path);install(p.parse_args().bundle)
