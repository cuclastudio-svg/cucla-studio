"""Opt-in private Telegram archive test, no real video, no social posting.
Send exactly two labeled synthetic chunks; download both and verify whole SHA.
No token, channel ID, file_id or temporary URL is written to artifact/log.
"""
import hashlib,json,os,re,sys,tempfile,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from longform.archive import split,restore
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
client=urllib.request.build_opener(NoRedirect)
def main():
    token=os.environ.get("TELEGRAM_BOT_TOKEN","")
    owner=os.environ.get("TELEGRAM_OWNER_USER_ID","")
    archive=os.environ.get("TELEGRAM_LONGFORM_ARCHIVE_CHAT_ID","")
    if not re.fullmatch(r"\d+:[A-Za-z0-9_-]{24,}",token) or not re.fullmatch(r"\d+",owner) or not re.fullmatch(r"-100\d+",archive):
        raise ValueError("configure private archive channel ID and existing bot secrets")
    base="https://api.telegram.org/bot"+token+"/"
    def call(method,body,ctype="application/json"):
        req=urllib.request.Request(base+method,data=body,headers={"Content-Type":ctype})
        try:
            with client.open(req,timeout=110) as r:result=json.load(r)
        except Exception:raise ValueError("Telegram "+method+" failed; inspect archive before repeating") from None
        if not result.get("ok"):raise ValueError("Telegram "+method+" rejected")
        return result["result"]
    def api(method,**params):return call(method,json.dumps(params).encode())
    chat=api("getChat",chat_id=archive)
    bot=api("getMe")
    member=api("getChatMember",chat_id=archive,user_id=bot["id"])
    own=api("getChatMember",chat_id=archive,user_id=int(owner))
    if (str(chat["id"])!=archive or chat["type"]!="channel" or chat.get("username")
        or chat.get("active_usernames") or member.get("status")!="administrator" or not member.get("can_post_messages")
        or own.get("status")!="creator" or api("getChatMemberCount",chat_id=archive)!=2):
        raise ValueError("archive must be private, owner-created, only owner and bot, bot can post")
    def upload(p,path):
        boundary="cucla-longform-fixture-boundary"
        fields={"chat_id":archive,"caption":"Cục Lạ Longform • TEST dữ liệu "+p["name"]+" (không phải video)"}
        head=b"".join(("--"+boundary+"\r\nContent-Disposition: form-data; name=\""+k+"\"\r\n\r\n"+v+"\r\n").encode() for k,v in fields.items())
        head+=("--"+boundary+"\r\nContent-Disposition: form-data; name=\"document\"; filename=\""+p["name"]+"\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode()
        result=call("sendDocument",head+path.read_bytes()+("\r\n--"+boundary+"--\r\n").encode(),"multipart/form-data; boundary="+boundary)
        if str(result["chat"]["id"])!=archive or result["document"]["file_size"]!=p["size"]:raise ValueError("archive upload receipt mismatch")
        return result["document"]["file_id"]
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);master=root/"fixture.bin"
        # deterministic synthetic 17 MiB; no personal data or copyrighted media
        block=hashlib.sha256(b"cucla-longform-roundtrip-v1").digest()*32768
        with master.open("wb") as out:
            for i in range(17):out.write(block)
        m=split(master,root/"parts")
        ids={}
        for p in m["parts"]:
            ids[p["index"]]=upload(p,root/"parts"/p["name"])
            time.sleep(1)
        def read_part(p):
            f=api("getFile",file_id=ids[p["index"]])
            path=f["file_path"]
            if not re.fullmatch(r"[A-Za-z0-9_./-]+",path) or ".." in path or path.startswith("/"):raise ValueError("invalid file path")
            try:
                with client.open("https://api.telegram.org/file/bot"+token+"/"+path,timeout=110) as response:data=response.read(p["size"]+1)
            except Exception:raise ValueError("archive download failed") from None
            return data
        restored=restore(m,read_part,root/"restored.bin")
        assert restored.stat().st_size==m["size"]
        result=dict(status="verified_test_only",parts=len(m["parts"]),bytes=m["size"],sha256=m["sha256"],exact_roundtrip=True,published=False)
        out=ROOT/"work/longform-archive-probe";out.mkdir(parents=True,exist_ok=True)
        (out/"report.json").write_text(json.dumps(result,indent=2))
        print("TELEGRAM ARCHIVE ROUNDTRIP VERIFIED",result["parts"],"parts",result["bytes"],"bytes; test only",flush=True)
if __name__=="__main__":
    try:main()
    except Exception as ex:
        # Never echo an HTTP exception, URL, token or chat ID.
        print("HOLD: archive preflight/transport failed; check private channel permissions and any test documents.",file=sys.stderr)
        sys.exit(1)
