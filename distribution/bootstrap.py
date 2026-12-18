"""Operator-only setup. Never echo API responses, URLs with tokens, or secrets."""
import base64, hashlib, hmac, json, os, re, subprocess, sys, tempfile, urllib.request, urllib.error
from pathlib import Path

env=os.environ
def derived(label):
    bot=env["TELEGRAM_BOT_TOKEN"]
    require(re.fullmatch(r"\d+:[A-Za-z0-9_-]{24,}",bot),"Check Telegram bot")
    seed=hmac.new(bot.encode(),b"cucla-studio/distribution/v1",hashlib.sha256).digest()
    return hmac.new(seed,label.encode(),hashlib.sha256).digest()
def internal(label):
    return derived(label).hex()
def require(flag,message):
    if not flag:
        raise SystemExit(message)

def call(url,body=None,token=None,allow404=False):
    headers={"Content-Type":"application/json","Accept":"application/json","User-Agent":"CuclaStudio-Distribution/1.0"}
    if token:
        headers["Authorization"]="Bearer "+token
    req=urllib.request.Request(url,None if body is None else json.dumps(body).encode(),headers)
    try:
        with urllib.request.urlopen(req,timeout=45) as r:
            return json.load(r)
    except urllib.error.HTTPError as exc:
        if allow404 and exc.code==404:
            return {}
        hint=""
        if exc.code==403 and url.startswith("https://cucla-review."):
            try:
                label=json.load(exc).get("error")
                if label in ("outer-gate","catalog-gate"):
                    hint=" "+label
            except (ValueError,TypeError):
                pass
        where=" worker" if url.startswith("https://cucla-review.") else " provider"
        ctype=exc.headers.get("Content-Type","").split(";")[0].strip().lower()
        kind=" json" if ctype=="application/json" else " non-json"
        raise SystemExit("HOLD HTTP "+str(exc.code)+where+kind+hint) from None
    except Exception:
        raise SystemExit("HOLD connection, check status before retry") from None

def main():
    base=(env.get("CUCLA_BACKEND_URL") or "https://cucla-review.cucla-studio.workers.dev").rstrip("/")
    require(re.fullmatch(r"https://cucla-review\.[a-z0-9-]+\.workers\.dev",base),"Check Worker URL")
    if sys.argv[1]=="reconcile":
        job=env["JOB_ID"]
        require(re.fullmatch(r"[a-f0-9]{20}-(fb|yt|tt|review)",job),"Invalid job ID")
        r=call(base+"/v1/reconcile",{"id":job},internal("job"))
        require(r.get("ok"),"Check job status")
        print("Checked",job,r["state"])
        return
    cf=env["CLOUDFLARE_API_TOKEN"]
    account=env["CLOUDFLARE_ACCOUNT_ID"]
    require(re.fullmatch("[a-f0-9]{32}",account),"Check account ID")
    api="https://api.cloudflare.com/client/v4/accounts/"+account
    domain=call(api+"/workers/subdomain",token=cf)["result"]["subdomain"]
    require(base=="https://cucla-review."+domain+".workers.dev","Wrong account domain")
    bot=env["TELEGRAM_BOT_TOKEN"]
    require(re.fullmatch(r"\d+:[A-Za-z0-9_-]{24,}",bot),"Check Telegram bot")
    tg="https://api.telegram.org/bot"+bot+"/"
    hook=call(tg+"getWebhookInfo",{})["result"]["url"]
    require(not hook or hook==base+"/v1/telegram/webhook","Bot already connected elsewhere")
    uid=env.get("TELEGRAM_OWNER_USER_ID","").strip()
    if not uid:
        require(not hook,"Save owner ID in protected environment before next deploy")
        pin=env.get("PAIR_CODE","")
        require(re.fullmatch(r"[A-Za-z0-9_-]{16,64}",pin),"Set PAIR_CODE and send /start followed by this code to the new bot")
        entries=call(tg+"getUpdates",{"limit":100,"timeout":0})["result"]
        ids={str(m["from"]["id"]) for u in entries if (m:=u.get("message")) and m["chat"]["type"]=="private"
             and m["chat"]["id"]==m["from"]["id"] and m.get("text")=="/start "+pin}
        require(len(ids)==1,"No unique owner. Check private /start pairing code")
        uid=ids.pop()
        print("Save this numeric TELEGRAM_OWNER_USER_ID in the protected environment for subsequent deploys:",uid)
    require(re.fullmatch(r"[1-9]\d{4,18}",uid),"Check owner ID")
    chat=call(tg+"getChat",{"chat_id":uid})["result"]
    require(chat["type"]=="private" and str(chat["id"])==uid,"Check /start")
    secrets={"CUCLA_INGEST_KEY":internal("ingest"),"CUCLA_JOB_KEY":internal("job"),
             "VAULT_KEY":base64.b64encode(derived("vault")).decode(),
             "TELEGRAM_BOT_TOKEN":bot}
    mode=env["MODE"]
    require(mode in ("review","private","live"),"Check mode")
    if mode=="live":
        require(env.get("LIVE_CONFIRM")=="CUCLA-LIVE","Explicit live activation required")
    secrets.update(BASE_URL=base,RELEASE_MODE=mode,TELEGRAM_OWNER_USER_ID=uid,TELEGRAM_REVIEW_CHAT_ID=uid,
        TELEGRAM_WEBHOOK_SECRET=hmac.new(secrets["CUCLA_JOB_KEY"].encode(),b"telegram-hook",hashlib.sha256).hexdigest(),
        META_GRAPH_VERSION=env.get("META_GRAPH_VERSION") or "v27.0")
    for k in "YT_CLIENT_ID YT_CLIENT_SECRET YT_CHANNEL_ID FB_APP_ID FB_APP_SECRET FB_PAGE_ID TT_CLIENT_KEY TT_CLIENT_SECRET TT_OPEN_ID".split():
        if env.get(k):
            secrets[k]=env[k]
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/"env.json"
        f.write_text(json.dumps(secrets))
        child={k:env[k] for k in ("PATH","HOME","CLOUDFLARE_API_TOKEN","CLOUDFLARE_ACCOUNT_ID")}
        child.update(WRANGLER_SEND_METRICS="false",CI="true")
        subprocess.run(["../node_modules/.bin/wrangler","deploy","--secrets-file",str(f)],env=child,check=True)
    r=call(base+"/v1/setup",{},secrets["CUCLA_JOB_KEY"])
    require(r.get("ok"),"Webhook not ready")
    print("Webhook verified for @"+r["bot"],r["mode"])
    print("TikTok caption card refresh:",json.dumps(r.get("caption_cards",{})))

if __name__=="__main__":
    try:
        main()
    except Exception as e:
        raise SystemExit("HOLD setup "+type(e).__name__) from None
