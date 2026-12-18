import test from 'node:test'
import assert from 'node:assert/strict'
import {DatabaseSync} from 'node:sqlite'
import {readFileSync} from 'node:fs'
import {storage,restore} from './restore.mjs'
import {Store,repo,tag,names} from './state.mjs'
import {deliver,verified,fail} from './delivery.mjs'
import {Auth,data,form,selectStudioPage} from './oauth.mjs'
import {Catalog} from './worker.mjs'
import {owner,selectedTargets,Bot} from './telegram.mjs'

const accounts={fb:{id:'88',name:'Page'},yt:{id:'channel',name:'Channel'},tt:{id:'tt',name:'TikTok'}}
const uid='12345',key='k'.repeat(40)
function setup(){
  const sql=new DatabaseSync(':memory:'),s=storage(sql)
  const media={}
  for(const [i,p] of ['master','thumbnail','qc','subtitle'].entries()){
    const sha256=String(i+1).repeat(64)
    media[p]={sha256,size_bytes:20,object_key:'cucla/media/'+sha256+'/'+names[p]}
  }
  const bundle=process.env.REAL_BUNDLE
  const m=bundle?JSON.parse(readFileSync(bundle+'/media_manifest.json')):{
    schema_version:1,studio:'cucla',qc_pass:true,review_only:true,editorial:'HOLD',media,sha256:media.master.sha256,
    artifact:{repo,run_id:1,commit:'a'.repeat(40),name:'demo'},episode:'demo',version:1,title:'Khủng long',duration:99,
    delivery_key:'cucla-demo-v1-'+'1'.repeat(24),disclosures:{rights:false,synthetic:null,commercial:null,kids:null},
    captions:{yt_title:'YouTube',yt_desc:'Y\n\n'+tag,fb:'F\n\n'+tag,tiktok:'T\n\n'+tag}}
  const qc=bundle?JSON.parse(readFileSync(bundle+'/qc.json')):{status:'HOLD',publish:false,technical:{
    sha256:m.sha256,decode_ok:true,errors:[],video_s:m.duration,video:{codec_name:'h264'},audio:{codec_name:'aac'},
    fps:'30/1',resolution:[1080,1920],decoded_frames:30,expected_frames:30,checked_lead_frames:30,
    checks:Object.fromEntries('decoded_audio_timing lead_coverage resolution streams frame_count fps duration sync faststart no_black no_freeze loudness true_peak'.split(' ').map(k=>[k,true]))}}
  let dump
  const e={BASE_URL:'https://cucla-review.demo.workers.dev',TELEGRAM_OWNER_USER_ID:uid,TELEGRAM_REVIEW_CHAT_ID:uid,
    RELEASE_MODE:'live',CUCLA_INGEST_KEY:key,TELEGRAM_WEBHOOK_SECRET:key,VAULT_KEY:Buffer.alloc(32).toString('base64'),
    YT_CLIENT_ID:'app',YT_CLIENT_SECRET:'test',META_GRAPH_VERSION:'v27.0',
    MEDIA:{async head(k){const a=Object.values(m.media).find(a=>a.object_key===k)
      return {size:a.size_bytes,checksums:{sha256:Buffer.from(a.sha256,'hex')}}},
      async get(k){const b=new Blob([bundle?readFileSync(bundle+'/'+k.split('/').pop()):'test'])
        return {...await this.head(k),body:b.stream(),blob:async()=>b,json:async()=>qc}},
      async put(k,data){dump=JSON.parse(data)}}}
  s.getAlarm=async()=>null;s.setAlarm=async()=>{}
  const c=new Catalog({storage:s,waitUntil(){}},e),db=c.db
  const id=m.sha256.slice(0,20)
  const add=()=>db.register(m,m.delivery_key)
  for(const [p,a] of Object.entries(accounts))db.set('account:'+p,JSON.stringify(a))
  const draft=(acc=accounts)=>db.draft(id,0,{accounts:acc,owner:uid,rights:true,commercial:false,kids:false,synthetic:false,privacy:'private',sha:m.sha256})
  const approve=(d=draft())=>db.approve(id,0,d.nonce,uid,22,true,d.accounts)
  const post=(path,body,secret=key)=>c.fetch(new Request(e.BASE_URL+'/v1/'+path,{method:'POST',headers:{'Authorization':'Bearer '+secret,
    'Idempotency-Key':m.delivery_key,'X-Telegram-Bot-Api-Secret-Token':secret},body:JSON.stringify(body)}))
  return {sql,s,c,db,id,add,draft,approve,m,e,post,dump:()=>dump}
}
test('ingest, webhook authorization and event replay',async()=>{
  const {db,m,post,e}=setup()
  assert.equal((await post('videos',m,'x')).status,403)
  for(const code of [201,200,200])assert.equal((await post('videos',m)).status,code)
  assert.equal(db.list('khung long').length,1)
  assert.equal(db.q('SELECT * FROM jobs').length,1)
  const event={update_id:4,message:{from:{id:12345},chat:{type:'private',id:12345},text:'/start'}}
  assert.equal((await post('telegram/webhook',event,'bad')).status,403)
  assert.equal(owner(e,{...event,callback_query:{from:{id:5},message:event.message}}),false)
  for(let i=0;i<2;i++)assert.equal((await post('telegram/webhook',event)).status,200)
  assert.equal(db.q('SELECT * FROM events').length,1)
  event.message.chat.id=6
  assert.equal((await post('telegram/webhook',event)).status,403)
})
test('metadata conflict, duplicate SHA, version supersession',()=>{
  const {db,m,add,draft}=setup()
  add()
  assert.throws(()=>db.register({...m,title:'New'},m.delivery_key))
  const k='cucla-other-v'+m.version+'-'+m.sha256.slice(0,24)
  assert.throws(()=>db.register({...m,episode:'other',delivery_key:k},k))
  const n=structuredClone(m)
  n.sha256=n.media.master.sha256='a'.repeat(64)
  n.media.master.object_key='cucla/media/'+n.sha256+'/master.mp4'
  n.delivery_key='cucla-'+n.episode+'-v'+(++n.version)+'-'+n.sha256.slice(0,24)
  db.register(n,n.delivery_key)
  assert.throws(draft)
})
test('drop, missing media, restore, stale, expiry, transaction rollback',async()=>{
  const {db,id,add,draft,m,e,approve}=setup()
  add()
  const d=draft()
  db.q('UPDATE videos SET draft=?',JSON.stringify({...d,expires:0}))
  assert.throws(()=>approve(d))
  assert.throws(()=>approve(draft({...accounts,bad:{id:'bad'}})))
  assert.equal(db.video(id).a,null)
  db.edit(id,0,'drop')
  assert.equal(db.list()[0].bucket,2)
  e.MEDIA.head=async()=>null
  await assert.rejects(verified(e.MEDIA,m))
  assert.throws(()=>db.edit(id,1,'restore',false))
  db.edit(id,1,'restore',true)
  assert.throws(()=>approve(d))
  assert.equal(db.jobs(id).length,1)
})
test('two concurrent confirmations, lease timeout, restart, no blind retry',async()=>{
  const {db,add,id,draft,approve,s}=setup()
  add()
  const d=draft()
  assert.equal(db.jobs(id).length,1)
  const race=await Promise.allSettled([1,2].map(async()=>approve(d)))
  assert.equal(race.filter(r=>r.status==='fulfilled').length,1)
  const j=db.claim(id+'-fb')
  assert.equal(db.claim(j.id),null)
  db.save(j,{phase:'publishing'})
  const restart=new Store(s)
  restart.recover(Date.now()+400000)
  assert.throws(()=>db.save(j,{state:'public'}))
  assert.throws(()=>db.retry(j.id))
  assert.equal(db.list()[0].bucket,0)
})
test('rate limit, expiry and key isolation',async t=>{
  const {db,add,id,approve,e}=setup()
  add();approve()
  const j=db.claim(id+'-yt')
  fail(db,j,{status:429,retry:100})
  assert.ok(j.due>=Date.now()+99000)
  const auth=new Auth(db,e)
  await auth.persist('yt',{refresh_token:'secret-demo',expires_in:1},accounts.yt)
  assert.ok(!db.get('token:yt').includes('secret-demo'))
  t.mock.method(globalThis,'fetch',async()=>new Response('',{status:401}))
  await assert.rejects(auth.access('yt',accounts.yt.id))
  assert.equal(db.get('invalid:yt'),'1')
})
test('OAuth links keep independent one-time state',async()=>{
  const {db,e}=setup()
  Object.assign(e,{TT_CLIENT_KEY:'client',TT_CLIENT_SECRET:'secret'})
  const auth=new Auth(db,e)
  const first=new URL(await auth.link('tt')),second=new URL(await auth.link('tt'))
  const a=first.searchParams.get('state'),b=second.searchParams.get('state')
  assert.notEqual(a,b)
  assert.ok(db.get('auth:tt:'+a))
  assert.ok(db.get('auth:tt:'+b))
})
test('receipt before cover, partial results, backup and frozen restore',async t=>{
  const {db,add,id,approve,e,c,dump}=setup()
  add();approve()
  const j=db.claim(id+'-fb')
  let seen=false
  t.mock.method(globalThis,'fetch',async url=>{
    if(url.includes('/me?'))return Response.json({id:'88'})
    if(url.endsWith('/videos'))return Response.json({id:'998'})
    if(url.endsWith('/thumbnails')){
      seen=!!db.jobs(id).find(x=>x.p==='fb').receipt
      throw Error('timeout')
    }
    return Response.json({id:'998',published:true})
  })
  const run=j=>deliver(db,{access:async()=>''},e,j)
  await run(j)
  assert.ok(seen)
  await run(db.claim(j.id,Date.now()+1000000))
  assert.equal(db.jobs(id).find(x=>x.p==='fb').state,'public')
  assert.equal(db.list()[0].bucket,1)
  await c.housekeeping()
  const sql=new DatabaseSync(':memory:')
  const restored=restore(sql,dump())
  assert.equal(restored.list()[0].bucket,1)
  assert.equal(restored.claim(id+'-yt'),null)
  assert.throws(()=>new Store(storage(sql)))
})
test('TikTok Inbox is not public, owner marks once',async t=>{
  const {db,add,id,approve,e}=setup()
  add();approve()
  const j=db.claim(id+'-tt')
  db.save(j,{remote:'upload-code',phase:'status'})
  t.mock.method(globalThis,'fetch',async()=>Response.json({data:{status:'SEND_TO_USER_INBOX'}}))
  await deliver(db,{access:async()=>''},e,j)
  assert.equal(j.state,'manual')
  assert.equal(j.receipt,null)
  assert.equal(db.list()[0].bucket,1)
  db.manual(id,1)
  assert.throws(()=>db.manual(id,1))
  assert.equal(db.list()[0].bucket,1)
})
test('YouTube resumable upload returns private, never public',async t=>{
  const {db,add,id,approve,e}=setup()
  add();approve()
  let starts=0,offset=false
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    if(url.includes('resumable')){
      assert.equal(JSON.parse(o.body).status.containsSyntheticMedia,true)
      starts++
      return new Response('',{headers:{location:'https://www.googleapis.com/session'}})
    }
    if(url.endsWith('/session')){
      const range=o.headers['Content-Range']
      if(range.startsWith('bytes 0-'))throw Error('timeout')
      if(range.startsWith('bytes *'))return new Response(null,{status:308,headers:{range:'bytes=0-4'}})
      offset=range.startsWith('bytes 5-')
      return Response.json({id:'abc'})
    }
    return Response.json({items:[{id:'abc',snippet:{channelId:'channel'},status:{privacyStatus:'private',uploadStatus:'processed'}}]})
  })
  for(let i=0;i<3;i++)await deliver(db,{access:async()=>''},e,db.claim(id+'-yt',Date.now()+1000000))
  assert.ok(offset)
  assert.equal(starts,1)
  assert.equal(db.jobs(id).find(j=>j.p==='yt').state,'private')
})

test('SQLite media verifies chunks and holds at capacity',async()=>{
  const {LocalMedia}=await import('./media.mjs')
  const {hex}=await import('./state.mjs')
  const {db}=setup(),media=new LocalMedia(db)
  const bytes=new Uint8Array(600000)
  bytes.set([42,43],524287)
  const sha256=hex(await crypto.subtle.digest('SHA-256',bytes))
  await assert.rejects(media.put('bad',bytes,{sha256:'wrong'}))
  await media.put('clip',bytes,{sha256})
  await media.put('clip',bytes,{sha256})
  const part=await media.get('clip',{range:{offset:524287,length:2}})
  assert.deepEqual([...new Uint8Array(await (await part.blob()).arrayBuffer())],[42,43])
  assert.equal(media.used(),600000)
  db.q('UPDATE assets SET n=800000000')
  await assert.rejects(media.put('next',bytes,{sha256}),e=>e.code===507)
  assert.equal(await media.head('next'),null)
})

test('Facebook selects the studio by handle when the app ID was copied as Page ID',()=>{
  const env={FB_APP_ID:'111',FB_PAGE_ID:'111'}
  const other={id:'222',username:'other'}
  const studio={id:'333',username:'Cucla.Studio'}
  assert.equal(selectStudioPage([other,studio],env).id,'333')
  assert.throws(()=>selectStudioPage([other],env))
  assert.throws(()=>selectStudioPage([studio],env,'222'))
  assert.equal(selectStudioPage([other,studio],{...env,FB_PAGE_ID:'222'}).id,'222')
})

test('TikTok callback distinguishes sandbox rejection, missing code and invalid state without echoing input',async()=>{
  const {c,e}=setup()
  Object.assign(c.e,{TT_CLIENT_KEY:'demo',TT_CLIENT_SECRET:'demo'})
  for(const [params,expected] of [['error=non_sandbox_target',/non_sandbox_target/],['error=access_denied&error_description=non_sandbox_target',/non_sandbox_target/],['error=access_denied',/chưa cấp mã/],['code=demo',/Liên kết/]]){
    const r=await c.fetch(new Request(e.BASE_URL+'/oauth/tt?'+params+'&state=PRIVATE'))
    assert.equal(r.status,403)
    const msg=await r.text()
    assert.match(msg,expected)
    assert.doesNotMatch(msg,/PRIVATE/)
  }
})

test('OAuth provider errors retain only safe category and log id',async t=>{
  t.mock.method(globalThis,'fetch',async()=>Response.json({error:'invalid_client',error_description:'SECRET',log_id:'abc-123'},{status:400}))
  await assert.rejects(data('https://provider.test'),e=>e.provider==='invalid_client'&&e.logId==='abc-123'&&!e.message.includes('SECRET'))
})

test('OAuth form uses TikTok required exact media type',()=>{
  const req=form({code:'demo'})
  assert.equal(req.headers['Content-Type'],'application/x-www-form-urlencoded')
  assert.equal(req.headers['Cache-Control'],'no-cache')
})

test('explicit per-platform selection, no other channels are queued',()=>{
  const {db,add,id,draft,approve}=setup()
  add()
  assert.deepEqual(selectedTargets(accounts,[]),{})
  assert.deepEqual(selectedTargets(accounts,['tt','fb']),{fb:accounts.fb,tt:accounts.tt})
  assert.throws(()=>selectedTargets(accounts,['fb','fb']))
  assert.throws(()=>selectedTargets({yt:accounts.yt},['fb']))
  assert.throws(()=>approve(draft({})))
  const d=draft(selectedTargets(accounts,['yt']))
  approve(d)
  assert.deepEqual(db.jobs(id).map(j=>j.p).sort(),['review','yt'])
  assert.throws(()=>approve(d))
})
test('one press queues all three with standing defaults and cannot repeat',async()=>{
  const {db,add,id,e}=setup()
  add()
  const bot=new Bot(db,{},e)
  bot.send=async (message,rows)=>({message,rows})
  const result=await bot.publish(db.video(id),22)
  assert.match(result.message,/Đang đăng cả 3/)
  const approval=db.video(id).a
  assert.deepEqual(approval.accounts,accounts)
  assert.equal(approval.privacy,'public')
  assert.equal(approval.kids,false)
  assert.equal(approval.commercial,false)
  assert.equal(approval.rights,true)
  assert.deepEqual(db.jobs(id).map(j=>j.p).sort(),['fb','review','tt','yt'])
  await assert.rejects(bot.publish(db.video(id),23))
})
test('one press blocks if any account is missing or invalid',async()=>{
  const {db,add,id,e}=setup()
  add()
  const bot=new Bot(db,{},e)
  db.set('invalid:tt','1')
  await assert.rejects(bot.publish(db.video(id),22))
  assert.equal(db.jobs(id).length,1)
  assert.equal(db.video(id).a,null)
})

test('TikTok upload sends exact bytes to documented regional host',async t=>{
  const {db,add,id,approve,e,m}=setup()
  add();approve()
  let uploaded=false
  // Fixture master is 20 bytes, matching the response blob.
  const original=e.MEDIA.get.bind(e.MEDIA)
  e.MEDIA.get=async(k,opts)=>k===m.media.master.object_key
    ? {...await e.MEDIA.head(k),body:new Blob([new Uint8Array(20)]).stream(),blob:async()=>new Blob([new Uint8Array(20)])}
    : original(k,opts)
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    if(url.includes('user/info'))return Response.json({data:{user:{open_id:'tt'}}})
    if(url.includes('inbox/video/init'))return Response.json({data:{publish_id:'upload-test',upload_url:'https://upload.us.tiktokapis.com/video/?upload_id=test'}})
    if(url.includes('upload.us.tiktokapis.com')){
      assert.equal(o.method,'PUT')
      assert.equal(o.headers['Content-Length'],'20')
      assert.equal(o.headers['Content-Range'],'bytes 0-19/20')
      assert.equal(o.body.size,20)
      uploaded=true
      return new Response(null,{status:201})
    }
    if(url.includes('status/fetch'))return Response.json({data:{status:'SEND_TO_USER_INBOX'}})
    throw Error('unexpected URL')
  })
  await deliver(db,{access:async()=>''},e,db.claim(id+'-tt'))
  assert.ok(uploaded)
  await deliver(db,{access:async()=>''},e,db.claim(id+'-tt',Date.now()+1000000))
  const j=db.jobs(id).find(j=>j.p==='tt')
  assert.equal(j.phase,'SEND_TO_USER_INBOX')
  assert.equal(j.state,'manual')
  assert.equal(j.receipt,null)
})
