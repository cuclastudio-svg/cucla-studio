"""Register a verified master for owner review only. No publishing credentials."""
import hashlib,json,re,time,urllib.request,urllib.error
from pathlib import Path
from distribution.bootstrap import internal,require
from .delivery import verify
from .master import describe,load,NoRedirect

def selection():
    slug=json.loads(Path('longform/review-request.json').read_text())['release']
    require(re.fullmatch('[a-z0-9_-]{1,60}',slug),'release')
    folder=Path('longform/releases')/slug
    r=json.loads((folder/'release.json').read_text())
    require(r['episode']==slug and all(type(r[k]) is int and r[k]>0 for k in ('source','archive')),'selection')
    return folder,r

def api(route,data,label='job',**headers):
    binary=isinstance(data,bytes)
    url='https://cucla-review.cucla-studio.workers.dev/v1/'+route
    headers.update({'Authorization':'Bearer '+internal(label),'Content-Type':'application/octet-stream' if binary else 'application/json','User-Agent':'CuclaStudio-Distribution/1.0'})
    req=urllib.request.Request(url,data if binary else json.dumps(data).encode(),headers,method='PUT' if binary else 'POST')
    try:
        with urllib.request.build_opener(NoRedirect).open(req,timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise SystemExit(f'HOLD {route.split("/")[0]} HTTP {exc.code}') from None

def main():
    folder,r=selection()
    video=Path('input/master.mp4')
    state=load(Path('checkpoint/index.json'))
    a=describe(video)
    require(a==state['manifest'] and state.get('receipt') and len(a['parts'])==len(state['ids']),'archive mismatch')
    meta=verify(video)
    sha=meta['sha256']
    duration=meta['frames']/30
    require(sha==a['sha256'] and 480<=duration<=1200,'video')
    print('Verified master and archive',duration,len(a['parts']))
    health=api('wide-health',{})
    print('Connected', {k:health.get(k) is True for k in ('yt','fb','handle')})
    require(health.get('mode')=='live' and health.get('yt') and health.get('fb') and health.get('handle'),'HOLD account check')
    q=dict(status='HOLD',publish=False,technical=dict(sha256=sha,decode_ok=True,verified_restore=True,video_s=duration,fps='30/1',resolution=[1920,1080],frames=meta['frames'],video='h264',audio='aac'))
    def asset(name,h,n):
        return dict(object_key=f'cucla/media/{h}/{name}',sha256=h,size_bytes=n)
    media=dict(master=asset('master.mp4',sha,meta['size']))
    for role,name in [('thumbnail','thumb.jpg'),('subtitle','caption.srt'),('qc','qc.json')]:
        data=json.dumps(q).encode() if role=='qc' else (folder/name).read_bytes()
        obj=asset(name,hashlib.sha256(data).hexdigest(),len(data))
        api('assets/'+obj['object_key'],data,'ingest')
        media[role]=obj
    key=f"cucla-{r['episode']}-v{r['version']}-{sha[:24]}"
    parts=[dict(offset=p['offset'],size=p['size'],sha256=p['sha256'],file=f) for p,f in zip(a['parts'],state['ids'],strict=True)]
    m=dict(schema_version=1,studio='cucla',qc_pass=True,review_only=True,editorial='HOLD',
           artifact=dict(repo='cuclastudio-svg/cucla-studio',run_id=r['source'],commit=r['commit'],name='cucla-longform-master'),
           disclosures=dict(rights=False,commercial=False,kids=False,synthetic=False),duration=duration,
           sha256=sha,delivery_key=key,kind='longform',privacy='unlisted',media=media,
           archive=dict(sha256=sha,size=a['size'],verified=True,parts=parts),
           **{k:r[k] for k in ('episode','version','title','preview','captions')})
    request=json.loads(Path('longform/review-request.json').read_text())
    headers={'Idempotency-Key':key}
    if previous := request.get('previous_thumbnail_sha256'):
        require(re.fullmatch('[a-f0-9]{64}',previous),'previous thumbnail')
        headers['If-Match']=previous
    registered=api('videos',m,'ingest',**headers)
    require(registered['id']==sha[:20],'registration')
    for _ in range(30):
        time.sleep(3)
        result=api('wide-health',dict(id=registered['id']))
        if result.get('state')=='sent' and str(result.get('message_id')).isdigit():
            print('REVIEW SENT',result['message_id'])
            return
        require(result.get('state') in ('pending','inflight','poll'),'HOLD check owner inbox')
    raise SystemExit('HOLD verify receipt before retry')

if __name__=='__main__':
    main()
