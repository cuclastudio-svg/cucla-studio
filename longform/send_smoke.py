"""Send one technical landscape sample to the already-paired owner chat.
No webhook changes, no social posting, no master archive upload.
"""
import json,os,re,subprocess
from pathlib import Path
def main():
    root=Path("work/longform-smoke")
    report=json.loads((root/"smoke_report.json").read_text())
    assert report["status"]=="technical_fixture" and report["dimensions"]==[1920,1080]
    token=os.environ.get("TELEGRAM_BOT_TOKEN","")
    owner=os.environ.get("TELEGRAM_OWNER_USER_ID","")
    if not re.fullmatch(r"\d+:[A-Za-z0-9_-]{24,}",token) or not re.fullmatch(r"\d+",owner):
        raise SystemExit("HOLD: owner chat credentials unavailable")
    file=root/report["proof"]["clip"]
    assert file.is_file() and file.stat().st_size<48_000_000
    # Avoid leaking bot URL/token to logs. Existing owner-only chat.
    import urllib.request
    req=urllib.request.Request("https://api.telegram.org/bot"+token+"/getChat",data=json.dumps({"chat_id":owner}).encode(),headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=30) as response:chat=json.load(response)["result"]
        if str(chat["id"])!=owner or chat["type"]!="private":raise ValueError()
    except Exception:raise SystemExit("HOLD: could not verify private owner chat") from None
    r=subprocess.run(["curl","--silent","--max-time","120","-X","POST","https://api.telegram.org/bot"+token+"/sendVideo",
        "-F","chat_id="+owner,"-F","video=@"+str(file),"-F","width=1920","-F","height=1080",
        "-F","supports_streaming=true","-F","caption=Cục Lạ Longform · FORM V1 · 16:9 full frame · logo góc phải · sub dưới giữa · nhạc mẫu, chưa có giọng. Chỉ duyệt thiết kế, không đăng."],capture_output=True)
    try:
        v=json.loads(r.stdout)
        assert r.returncode==0 and v["ok"] and str(v["result"]["chat"]["id"])==owner
        video=v["result"]["video"];assert video["width"]*9==video["height"]*16
    except Exception:raise SystemExit("HOLD: Telegram delivery not verified; inspect owner chat before retry") from None
    (root/"telegram_smoke_receipt.json").write_text(json.dumps({"sent":True,"message_id":v["result"]["message_id"],"width":video["width"],"height":video["height"],"published":False}))
    print("TELEGRAM LANDSCAPE SAMPLE DELIVERED",video["width"],video["height"])
if __name__=="__main__":main()
