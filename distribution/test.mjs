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
  for(const [params,expected] of [['error=non_sandbox_target',/non_sandbox_target/],['error=access_denied&error_description=non_sandbox_target',/non_sandbox_target/],['error=access_denied',/access_denied.*chưa cấp mã/],['error=invalid_scope',/invalid_scope.*chưa cấp mã/],['error=bad%3Cscript%3E',/chưa cấp mã/],['code=demo',/Liên kết/]]){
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
    if(url.includes('inbox/video/init'))return Response.json({data:{publish_id:'upload-test',upload_url:'https://open-upload-i18n.tiktokapis.com/video/?upload_id=test'}})
    if(url.includes('open-upload-i18n.tiktokapis.com')){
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

test('audience uses only matched public YouTube receipts; no write or token returned',async t=>{
  const {db,id,add,approve,c}=setup()
  add();approve()
  db.q("UPDATE jobs SET state='public',remote=?,receipt=? WHERE id=?",'abcdefghijk','{}',id+'-yt')
  c.e.CUCLA_JOB_KEY=key
  c.auth.access=async(p,a)=>{assert.equal(p,'yt');assert.equal(a,'channel');return 'test-token'}
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    assert.match(url,/youtube\/v3\/videos\?/)
    assert.ok(!o.method||o.method==='GET')
    return Response.json({items:[{id:'abcdefghijk',snippet:{channelId:'channel',publishedAt:'2020-01-01T00:00:00Z'},status:{privacyStatus:'public'},statistics:{viewCount:'123',likeCount:'7'}}]})
  })
  const req=k=>new Request(c.e.BASE_URL+'/v1/audience',{method:'POST',headers:{Authorization:'Bearer '+k},body:'{}'})
  assert.equal((await c.fetch(req('bad'))).status,403)
  const result=await (await c.fetch(req(key))).json()
  assert.equal(result.platforms.yt,'ok')
  assert.equal(result.videos[0].views,123)
  assert.equal(result.videos[0].comments,null)
  assert.ok(!JSON.stringify(result).includes('test-token'))
  assert.ok(!JSON.stringify(result).includes('abcdefghijk'))
  db.q("UPDATE jobs SET state='private' WHERE id=?",id+'-yt')
  assert.equal((await (await c.fetch(req(key))).json()).videos.length,0)
})

test('TikTok audience reads public list and channel stats independently of YouTube; never uses upload ID',async t=>{
  const {db,c}=setup()
  db.set('account:yt','null')
  c.auth.access=async(p,id)=>{assert.equal(p,'tt');assert.equal(id,'tt');return 'test-token'}
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    if(url.includes('/user/info/')){
      assert.ok(!o.method||o.method==='GET')
      return Response.json({data:{user:{open_id:'tt',follower_count:19,video_count:1,likes_count:12}}})
    }
    assert.match(url,/\/v2\/video\/list\//)
    assert.equal(o.method,'POST')
    assert.deepEqual(JSON.parse(o.body),{max_count:20})
    return Response.json({data:{videos:[{id:'1234567890123456789',title:'demo',create_time:1700000000,view_count:201,like_count:12,share_count:0}],has_more:false}})
  })
  c.e.CUCLA_JOB_KEY=key
  const req=new Request(c.e.BASE_URL+'/v1/audience',{method:'POST',headers:{Authorization:'Bearer '+key},body:'{}'})
  const r=await (await c.fetch(req)).json()
  assert.equal(r.platforms.tt,'ok')
  assert.equal(r.tiktok.channel.followers,19)
  assert.equal(r.tiktok.public_videos[0].views,201)
  assert.equal(r.tiktok.public_videos[0].comments,null)
  assert.equal(r.tiktok.public_videos[0].shares,0)
  assert.equal(r.tiktok.public_videos[0].episode_match,null)
  assert.equal(r.videos.length,0)
  assert.ok(!JSON.stringify(r).includes('test-token'))
})

test('TikTok base authorization stays independent of optional analytics scopes',async()=>{
  const {db,e}=setup()
  Object.assign(e,{TT_CLIENT_KEY:'client',TT_CLIENT_SECRET:'secret'})
  const auth=new Auth(db,e)
  const base=new URL(await auth.link('tt'))
  const extra=new URL(await auth.link('tt',true))
  assert.equal(base.searchParams.get('scope'),'video.upload,user.info.basic')
  assert.equal(extra.searchParams.get('scope'),'video.upload,user.info.basic,video.list,user.info.stats')
  assert.notEqual(base.searchParams.get('state'),extra.searchParams.get('state'))
})

test('owner status shows analytics button and ttstats opens expanded consent without changing token',async()=>{
  const {db,e}=setup()
  Object.assign(e,{TT_CLIENT_KEY:'client',TT_CLIENT_SECRET:'secret'})
  const auth=new Auth(db,e),bot=new Bot(db,auth,e)
  bot.send=async (message,rows)=>({message,rows})
  const status=await bot.setup()
  assert.ok(status.rows.flat().some(b=>b.callback_data==='analytics:tt'))
  const before=db.get('token:tt')
  const r=await bot.handle({update_id:987,message:{from:{id:12345},chat:{id:12345,type:'private'},text:'/ttstats'}})
  const url=new URL(r.rows[0][0].url)
  assert.equal(url.searchParams.get('scope'),'video.upload,user.info.basic,video.list,user.info.stats')
  assert.equal(db.get('token:tt'),before)
  await assert.rejects(bot.handle({update_id:988,message:{from:{id:54321},chat:{id:54321,type:'private'},text:'/ttstats'}}))
})

test('Facebook expanded consent is independent of the existing posting link',async()=>{
  const {db,e}=setup()
  Object.assign(e,{FB_APP_ID:'123',FB_APP_SECRET:'secret'})
  const auth=new Auth(db,e)
  const base=new URL(await auth.link('fb')),extra=new URL(await auth.link('fb',true))
  assert.equal(base.searchParams.get('scope'),'pages_show_list,pages_read_engagement,pages_manage_posts')
  assert.equal(extra.searchParams.get('scope'),'pages_show_list,pages_read_engagement,pages_manage_posts,read_insights,pages_manage_engagement')
  assert.equal(extra.searchParams.get('auth_type'),'rerequest')
})
test('Facebook audience reads exact public Page receipt, with missing metrics unknown',async t=>{
  const {db,c,add,approve,id}=setup()
  add();approve()
  db.set('account:yt','null');db.set('account:tt','null')
  db.q("UPDATE jobs SET state='public',remote=?,receipt=? WHERE id=?",'998','{}',id+'-fb')
  c.auth.access=async(p,a)=>{assert.equal(p,'fb');assert.equal(a,'88');return 'page-token'}
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    assert.ok(!o.method||o.method==='GET')
    assert.match(url,/graph.facebook.com/)
    if(url.includes('/me?'))return Response.json({id:'88'})
    if(url.includes('/998?'))return Response.json({id:'998',published:true,created_time:'2020-01-01T00:00:00Z'})
    assert.match(url,/\/998\/video_insights/)
    const metric=new URL(url).searchParams.get('metric')
    return Response.json({data:metric==='total_video_views'?[{name:metric,period:'lifetime',values:[{value:234}]}]:[]})
  })
  c.e.CUCLA_JOB_KEY=key
  const req=()=>new Request(c.e.BASE_URL+'/v1/audience',{method:'POST',headers:{Authorization:'Bearer '+key},body:'{}'})
  const r=await (await c.fetch(req())).json()
  assert.equal(r.platforms.fb,'ok')
  assert.equal(r.videos[0].views,234)
  assert.equal(r.videos[0].average_watch_ms,null)
  assert.equal(r.videos[0].view_metric,'total_video_views')
  assert.ok(!JSON.stringify(r).includes('page-token'))
  db.q("UPDATE jobs SET state='private' WHERE id=?",id+'-fb')
  assert.equal((await (await c.fetch(req())).json()).videos.length,0)
})

test('Facebook analytics owner link can be copied into an external browser',async()=>{
  const {db,e}=setup()
  Object.assign(e,{FB_APP_ID:'123',FB_APP_SECRET:'secret'})
  const bot=new Bot(db,new Auth(db,e),e)
  bot.send=async(message,rows)=>({message,rows})
  const r=await bot.handle({update_id:999,message:{from:{id:12345},chat:{id:12345,type:'private'},text:'/fbstats'}})
  const url=r.rows[0][0].url
  assert.ok(r.message.includes(url))
  assert.ok(r.message.includes('Chrome'))
  assert.ok(new URL(url).searchParams.get('scope').includes('read_insights'))
  for(const b of r.rows.flat())if(b.copy_text)assert.ok(b.copy_text.text.length<=256)
})
test('Facebook denial callback reports safe error without echoing private state',async()=>{
  const {c,e}=setup()
  const r=await c.fetch(new Request(e.BASE_URL+'/oauth/fb?error=access_denied&state=PRIVATE'))
  assert.equal(r.status,403)
  const msg=await r.text()
  assert.match(msg,/access_denied/)
  assert.doesNotMatch(msg,/PRIVATE/)
})

test('Meta numeric error code is preserved without retaining provider message',async t=>{
  t.mock.method(globalThis,'fetch',async()=>Response.json({error:{type:'OAuthException',code:200,error_subcode:123,message:'PRIVATE TOKEN'}},{status:400}))
  await assert.rejects(data('https://provider.test'),e=>e.providerCode===200&&e.providerSubcode===123&&!e.message.includes('PRIVATE'))
})
test('Facebook video classification fallback records metric and safe diagnostics',async t=>{
  const {db,c,add,approve,id}=setup()
  add();approve()
  db.set('account:yt','null');db.set('account:tt','null')
  db.q("UPDATE jobs SET state='public',remote=?,receipt=? WHERE id=?",'998','{}',id+'-fb')
  c.auth.access=async()=> 'page-token'
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    assert.ok(!o.method||o.method==='GET')
    if(url.includes('/me?'))return Response.json({id:'88'})
    if(url.includes('/998?'))return Response.json({id:'998',published:true,created_time:'2020-01-01T00:00:00Z'})
    const metric=new URL(url).searchParams.get('metric')
    if(metric==='fb_reels_total_plays')return Response.json({data:[{name:metric,period:'lifetime',values:[{value:432}]}]})
    return Response.json({error:{type:'OAuthException',code:100,message:'PRIVATE TOKEN'}},{status:400})
  })
  c.e.CUCLA_JOB_KEY=key
  const r=await (await c.fetch(new Request(c.e.BASE_URL+'/v1/audience',{method:'POST',headers:{Authorization:'Bearer '+key},body:'{}'}))).json()
  assert.equal(r.platforms.fb,'ok')
  assert.equal(r.videos[0].views,432)
  assert.equal(r.videos[0].view_metric,'fb_reels_total_plays')
  assert.equal(r.videos[0].insight_diagnostics.total_video_views.code,100)
  assert.ok(!JSON.stringify(r).includes('PRIVATE TOKEN'))
})

test('YouTube extended consent combines playlist and analytics without modifying ordinary upload scope',async()=>{
  const {db,e}=setup(),auth=new Auth(db,e),bot=new Bot(db,auth,e)
  bot.send=async(message,rows)=>({message,rows})
  const base=new URL(await auth.link('yt'))
  const before=db.get('token:yt')
  const r=await bot.handle({update_id:1001,message:{from:{id:12345},chat:{id:12345,type:'private'},text:'/ytstats'}})
  const u=new URL(r.rows[0][0].url)
  assert.equal(base.searchParams.get('scope'),'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly')
  assert.deepEqual(u.searchParams.get('scope').split(' '),[...base.searchParams.get('scope').split(' '),'https://www.googleapis.com/auth/youtube.force-ssl','https://www.googleapis.com/auth/yt-analytics.readonly'])
  assert.equal(u.searchParams.get('code_challenge_method'),'S256')
  assert.equal(db.get('token:yt'),before)
  assert.ok(r.message.includes(u.toString()))
  await assert.rejects(bot.handle({update_id:1002,message:{from:{id:54321},chat:{id:54321,type:'private'},text:'/ytstats'}}))
})

test('playlist sync creates only missing exact-title series and inserts public receipt once',async t=>{
  const {db,c,add,approve,id,m}=setup()
  add();approve()
  db.q("UPDATE jobs SET state='public',remote=?,receipt=? WHERE id=?",'abcdefghijk','{}',id+'-yt')
  c.auth.hasScope=async()=>true;c.auth.access=async()=> 'test-token';c.e.CUCLA_JOB_KEY=key
  let playlists=[],items=[],writes=0
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    const u=new URL(url),path=u.pathname
    if(path.endsWith('/channels'))return Response.json({items:[{id:'channel'}]})
    if(path.endsWith('/playlists')){
      if(o.method==='POST'){writes++;const b=JSON.parse(o.body);const p={id:'PL123456789012',snippet:{...b.snippet,channelId:'channel'},status:b.status};playlists.push(p);return Response.json(p)}
      return Response.json({items:playlists})
    }
    if(path.endsWith('/videos'))return Response.json({items:[{id:'abcdefghijk',snippet:{channelId:'channel'},status:{privacyStatus:'public'}}]})
    if(path.endsWith('/playlistItems')){
      if(o.method==='POST'){writes++;const b=JSON.parse(o.body);const p={id:'ITEM123456789',snippet:b.snippet};items.push(p);return Response.json(p)}
      return Response.json({items})
    }
    throw Error('Unexpected endpoint')
  })
  const req=k=>new Request(c.e.BASE_URL+'/v1/playlists-v2',{method:'POST',headers:{Authorization:'Bearer '+k},body:JSON.stringify({series:[{id:'wildlife',name:'Sinh vật',scope:'Động vật'}],legacy:{[m.episode]:'wildlife'},records:[]})})
  assert.equal((await c.fetch(req('bad'))).status,403)
  const a=await (await c.fetch(req(key))).json()
  assert.equal(a.status,'ok');assert.equal(a.playlists[0].status,'created');assert.equal(a.videos[0].status,'inserted')
  const b=await (await c.fetch(req(key))).json()
  assert.equal(b.playlists[0].status,'existing');assert.equal(b.videos[0].status,'existing');assert.equal(writes,2)
})
test('YouTube retention keeps returned bins and distinguishes empty reports',async t=>{
  const {db,c,add,approve,id}=setup()
  add();approve();db.set('account:fb','null');db.set('account:tt','null')
  db.q("UPDATE jobs SET state='public',remote=?,receipt=? WHERE id=?",'abcdefghijk','{}',id+'-yt')
  c.e.CUCLA_JOB_KEY=key;c.auth.hasScope=async()=>true;c.auth.access=async()=> 'test-token'
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    const u=new URL(url)
    if(u.hostname==='youtubeanalytics.googleapis.com'){
      assert.equal(u.searchParams.get('filters'),'video==abcdefghijk')
      const names=u.searchParams.has('dimensions')?['elapsedVideoTimeRatio','audienceWatchRatio','relativeRetentionPerformance']:['averageViewDuration','averageViewPercentage']
      return Response.json({columnHeaders:names.map(name=>({name})),rows:names.length===3?[[.01,1.2,.5],[.5,.6,.4]]:[[40,50]]})
    }
    return Response.json({items:[{id:'abcdefghijk',snippet:{channelId:'channel',publishedAt:'2020-01-01T00:00:00Z'},status:{privacyStatus:'public'},statistics:{viewCount:'123'}}]})
  })
  const r=await (await c.fetch(new Request(c.e.BASE_URL+'/v1/audience',{method:'POST',headers:{Authorization:'Bearer '+key},body:'{}'}))).json()
  assert.equal(r.youtube_analytics.status,'ok');assert.equal(r.videos[0].analytics.average_view_seconds,40);assert.equal(r.videos[0].analytics.retention[0].watch_ratio,1.2)
})

test('playlist rate limit stops writes, reconciles before retry, preserves unknown pending guards',async t=>{
  const {db,c}=setup()
  const {syncPlaylists}=await import('./playlists.mjs')
  c.auth.hasScope=async()=>true;c.auth.access=async()=> 'token'
  const cfg={series:[{id:'space',name:'Space',scope:'Science'},{id:'earth',name:'Earth',scope:'Science'},{id:'human',name:'Human',scope:'Science'}],legacy:{},records:[]}
  db.set('playlist-create:channel:human','pending')
  let writes=0,inventory=[]
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    const u=new URL(url)
    if(u.pathname.endsWith('/channels'))return Response.json({items:[{id:'channel'}]})
    if(o.method==='POST'){
      writes++
      if(writes===1)return Response.json({error:{code:429}},{status:429,headers:{'Retry-After':'3600'}})
      const p={id:'PL123456789012',snippet:{...JSON.parse(o.body).snippet,channelId:'channel'},status:{privacyStatus:'public'}}
      inventory.push(p);return Response.json(p)
    }
    return Response.json({items:inventory})
  })
  const now=Date.parse('2026-12-13T04:00:00Z')
  let a=await syncPlaylists(db,c.auth,cfg,now)
  assert.equal(writes,1);assert.equal(a.playlists[0].status,'rate_limit_cooldown');assert.equal(a.playlists[1].status,'rate_limit_cooldown');assert.equal(a.playlists[2].status,'uncertain_previous_create_hold')
  await syncPlaylists(db,c.auth,cfg,now+1000);assert.equal(writes,1)
  // First request may have materialized despite error: inventory wins.
  inventory.push({id:'PL987654321012',snippet:{title:'Space',channelId:'channel'},status:{privacyStatus:'public'}})
  a=await syncPlaylists(db,c.auth,cfg,now+3600001)
  assert.equal(writes,2);assert.equal(a.playlists[0].status,'existing');assert.equal(a.playlists[1].status,'created');assert.equal(a.playlists[2].status,'uncertain_previous_create_hold')
})

test('playlist v2 recovers both documented 429 incidents but not unrelated pending writes',async t=>{
  const {db,c}=setup()
  const {syncPlaylists}=await import('./playlists.mjs')
  c.auth.hasScope=async()=>true;c.auth.access=async()=> 'token'
  const cfg={series:[{id:'civilization',name:'Nếu nhân loại khác đi',scope:'Science'},{id:'history',name:'Nếu lịch sử rẽ hướng',scope:'Science'},{id:'human',name:'Human',scope:'Science'}],legacy:{},records:[]}
  for(const x of cfg.series)db.set('playlist-create:channel:'+x.id,'pending')
  db.set('playlist-recovery:49067823616:channel','1')
  let writes=0
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    if(new URL(url).pathname.endsWith('/channels'))return Response.json({items:[{id:'channel'}]})
    if(o.method==='POST'){writes++;const b=JSON.parse(o.body);return Response.json({id:'PL1234567890'+writes,snippet:{...b.snippet,channelId:'channel'},status:{privacyStatus:'public'}})}
    return Response.json({items:[]})
  })
  let a=await syncPlaylists(db,c.auth,cfg,Date.parse('2026-12-13T05:43:00Z'))
  assert.equal(writes,0)
  assert.equal(a.playlists[0].status,'rate_limit_cooldown')
  assert.equal(a.playlists[1].retry_not_before,'2026-12-13T05:44:35.000Z')
  assert.equal(a.playlists[2].status,'uncertain_previous_create_hold')
  a=await syncPlaylists(db,c.auth,cfg,Date.parse('2026-12-13T06:17:00Z'))
  assert.equal(writes,2)
  assert.deepEqual(a.playlists.map(x=>x.status),['created','created','uncertain_previous_create_hold'])
})

test('YouTube Analytics reports use Pacific calendar including DST',async()=>{
  const {pacificDate}=await import('./audience.mjs')
  assert.equal(pacificDate('2026-12-13T02:39:18Z'),'2026-12-12')
  assert.equal(pacificDate('2026-12-13T08:00:00Z'),'2026-12-13')
  assert.equal(pacificDate('2026-07-02T06:59:59Z'),'2026-07-01')
  assert.equal(pacificDate('2026-07-02T07:00:00Z'),'2026-07-02')
})

test('wide owner click stages only YouTube, resumes at verified offsets, gates Page on exact unlisted ID',async t=>{
  const {m,db,e,c,id}=setup()
  const chunks=[Buffer.alloc(262144,1),Buffer.from('end')]
  const digest=async b=>Buffer.from(await crypto.subtle.digest('SHA-256',b)).toString('hex')
  const parts=await Promise.all(chunks.map(async (buf,i)=>({offset:i*262144,size:buf.length,sha256:await digest(buf),file:'documentPart'+i})))
  Object.assign(m,{kind:'longform',privacy:'unlisted',duration:573,preview:163,archive:{verified:true,size:262147,sha256:m.sha256,parts}})
  m.media.master.size_bytes=m.archive.size
  m.captions.tags=['hai Trái Đất va chạm']
  m.captions.fb='Câu chuyện giả tưởng'
  const qc={status:'HOLD',publish:false,technical:{sha256:m.sha256,decode_ok:true,verified_restore:true,video_s:573,fps:'30/1',resolution:[1920,1080],video:'h264',audio:'aac',frames:17190}}
  const get=e.MEDIA.get.bind(e.MEDIA)
  e.MEDIA.get=async k=>({...await get(k),json:async()=>qc})
  const add=()=>db.register(m,m.delivery_key)
  m.privacy='public';assert.throws(add);m.privacy='unlisted';add()
  const older=db.video(id)
  const review=db.claim(id+'-review')
  db.save(review,{state:'sent',phase:'delivered',remote:'164'})
  const previous=older.m.media.thumbnail.sha256
  const updated=structuredClone(m)
  updated.media.thumbnail.sha256='b'.repeat(64)
  if(updated.media.thumbnail.sha256===previous)updated.media.thumbnail.sha256='c'.repeat(64)
  updated.media.thumbnail.object_key='cucla/media/'+updated.media.thumbnail.sha256+'/thumb.jpg'
  const changedTitle=structuredClone(updated)
  changedTitle.title+=' changed'
  assert.throws(()=>db.register(changedTitle,m.delivery_key,previous))
  assert.throws(()=>db.register(updated,m.delivery_key))
  assert.equal(db.register(updated,m.delivery_key,previous).review_state,'pending')
  assert.equal(db.register(updated,m.delivery_key,previous).duplicate,true)
  assert.throws(()=>db.register(m,m.delivery_key))
  assert.equal(db.video(id).rev,older.rev+1)
  assert.equal(db.video(id).m.media.thumbnail.sha256,updated.media.thumbnail.sha256)
  m.media.thumbnail=updated.media.thumbnail

  const ytId='abcdefghijk'
  let uploads=0,fb=0,cover=0,privacy='unlisted'
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    if(url.endsWith('/sendMessage'))return Response.json({ok:true,result:{message_id:1}})
    if(url.includes('uploadType=resumable')){
      const body=JSON.parse(o.body)
      assert.equal(body.status.privacyStatus,'unlisted')
      assert.deepEqual(body.snippet.tags,m.captions.tags)
      return new Response('',{headers:{location:'https://www.googleapis.com/session'}})
    }
    if(url.endsWith('/getFile'))return Response.json({ok:true,result:{file_size:chunks[uploads].length,file_path:'documents/test.bin'}})
    if(url.endsWith('/test.bin'))return new Response(chunks[uploads])
    if(url.endsWith('/session')){
      if(!o.body.length)return new Response('',{status:308,headers:{range:'bytes=0-262143'}})
      assert.equal(o.headers['Content-Range'],['bytes 0-262143/262147','bytes 262144-262146/262147'][uploads])
      if(++uploads===1)return new Response('',{status:308})
      return Response.json({id:ytId})
    }
    if(url.includes('thumbnails/set')){cover++;return Response.json({items:[{}]})}
    if(url.includes('videos?part='))return Response.json({items:[{id:ytId,snippet:{channelId:'channel'},status:{privacyStatus:privacy,uploadStatus:'processed'}}]})
    if(url.endsWith('/88/photos')){
      assert.ok(o.body.get('message').endsWith('https://www.youtube.com/watch?v='+ytId))
      fb++;return Response.json({post_id:'88_100'})
    }
    if(url.includes('/88_100?'))return Response.json({id:'88_100',is_published:true})
    throw Error('Unexpected endpoint')
  })
  const bot=c.bot
  await bot.publish(db.video(id),77)
  await assert.rejects(bot.publish(db.video(id),78))
  assert.deepEqual(db.jobs(id).map(j=>j.p).sort(),['review','yt'])
  const step=async p=>{
    const j=db.claim(id+'-'+p,Date.now()+500000)
    assert.ok(j)
    await deliver(db,{access:async()=>'mock'},e,j)
    return db.jobs(id).find(j=>j.p===p)
  }
  await step('yt');await step('yt')
  assert.equal(cover,1);assert.equal(db.jobs(id).length,2)
  privacy='private';assert.equal((await step('yt')).state,'failed');assert.equal(db.jobs(id).length,2)
  privacy='unlisted';db.retry(id+'-yt');assert.equal((await step('yt')).state,'unlisted')
  assert.equal(fb,0)
  await step('fb');assert.equal((await step('fb')).state,'public')
  assert.equal(fb,1);assert.equal(uploads,2);assert.equal(db.jobs(id).some(x=>x.p==='tt'),false)
})

test('portrait pending review: cover-only compare-and-swap keeps master and requires previous hash',()=>{
  const {m,db,id,add}=setup()
  add()
  const review=db.claim(id+'-review')
  db.save(review,{state:'sent',phase:'delivered',remote:'164'})
  const before=db.video(id),previous=m.media.thumbnail.sha256
  const updated=structuredClone(m)
  const sha='f'.repeat(64)
  updated.media.thumbnail={sha256:sha,size_bytes:21,object_key:'cucla/media/'+sha+'/thumb.jpg'}
  const changed=structuredClone(updated);changed.title+=' changed'
  assert.throws(()=>db.register(changed,m.delivery_key,previous))
  assert.throws(()=>db.register(updated,m.delivery_key,'0'.repeat(64)))
  assert.throws(()=>db.register(updated,m.delivery_key))
  assert.equal(db.register(updated,m.delivery_key,previous).review_state,'pending')
  const after=db.video(id)
  assert.equal(after.rev,before.rev+1)
  assert.equal(after.m.media.master.sha256,before.m.media.master.sha256)
  assert.equal(after.m.media.thumbnail.sha256,sha)
  assert.equal(db.register(updated,m.delivery_key,previous).duplicate,true)
  assert.throws(()=>db.register(m,m.delivery_key,sha))
})

test('TikTok signed upload URL accepts regional hosts and rejects impostors',async()=>{
  const {secureTikTok}=await import('./delivery.mjs')
  for(const h of ['open-upload.tiktokapis.com','open-upload-i18n.tiktokapis.com','upload.sg.tiktokapis.com']){
    const u='https://'+h+'/video/?upload_id=a&upload_token=b'
    assert.equal(secureTikTok(u),u)
  }
  for(const u of ['https://upload.sg.tiktokapis.com.evil.test/video/','https://evil.test/video/','http://upload.sg.tiktokapis.com/video/','https://upload.sg.tiktokapis.com:444/video/','https://user@upload.sg.tiktokapis.com/video/'])assert.throws(()=>secureTikTok(u))
})
test('Explicit TikTok host-error retry reconciles zero bytes and preserves other jobs',async t=>{
  const {db,add,id,approve,e}=setup()
  add();approve()
  let j=db.claim(id+'-tt')
  db.save(j,{remote:'old-upload',phase:'upload',state:'failed',error:'Sai máy chủ tải lên'})
  db.retry(j.id)
  j=db.claim(j.id)
  assert.equal(j.phase,'retry-host')
  t.mock.method(globalThis,'fetch',async(url)=>{
    assert.ok(url.includes('status/fetch'))
    return Response.json({data:{status:'PROCESSING_UPLOAD',uploaded_bytes:0}})
  })
  await deliver(db,{access:async()=>''},e,j)
  const next=db.jobs(id).find(x=>x.p==='tt')
  assert.equal(next.state,'pending')
  assert.equal(next.phase,'ready')
  assert.equal(next.remote,null)
  assert.equal(db.get('tt-abandoned:'+j.id+':old-upload'),'1')
  assert.equal(db.jobs(id).find(x=>x.p==='fb').state,'pending')
  assert.equal(db.jobs(id).find(x=>x.p==='yt').state,'pending')
})

test('TikTok copy message is exactly the publish-ready caption',async()=>{
  const {db,e,c,id,add,m}=setup()
  add()
  const bot=new Bot(db,c.auth,e)
  let message,card
  bot.send=async(text,rows)=>{message={text,rows}}
  bot.file=async(v,role,text,rows)=>{card={text,rows}}
  await bot.copyTT(db.video(id))
  assert.equal(message.text,m.captions.tiktok)
  assert.deepEqual(message.rows,[[{text:'Sao chép tiêu đề TikTok',copy_text:{text:m.captions.tiktok}}]])
  await bot.card(db.video(id))
  assert.equal(card.rows.flat().find(b=>b.text==='Sao chép tiêu đề TikTok').copy_text.text,m.captions.tiktok)
  assert.ok(!card.text.includes(m.captions.tiktok))
  assert.match(card.text,/Nội dung do AI tạo/)
})

test('old Telegram card revision can read clean TikTok caption but cannot publish twice',async()=>{
  const {db,e,c,id,add,approve,m}=setup()
  add();approve()
  const bot=new Bot(db,c.auth,e)
  let out
  bot.send=async(text,rows)=>{out={text,rows}}
  const event=op=>({update_id:50,callback_query:{from:{id:Number(uid)},message:{chat:{id:Number(uid),type:'private'}},data:op+':'+id+':0'}})
  await bot.handle(event('tttitle'))
  assert.equal(out.text,m.captions.tiktok)
  assert.equal(out.rows[0][0].copy_text.text,m.captions.tiktok)
  await assert.rejects(bot.handle(event('confirm')))
  assert.equal(db.jobs(id).length,4)
})
test('refresh original review card in place only, preserve master and approval',async t=>{
  const {db,e,c,id,add,approve,m}=setup()
  add()
  const review=db.claim(id+'-review')
  db.save(review,{state:'sent',phase:'delivered',remote:'164'})
  approve()
  const bot=new Bot(db,c.auth,e)
  const before=db.video(id)
  let calls=0
  t.mock.method(globalThis,'fetch',async(url,o)=>{
    assert.ok(url.endsWith('/editMessageCaption'))
    const body=JSON.parse(o.body)
    assert.equal(body.message_id,164)
    assert.equal(String(body.chat_id),uid)
    const buttons=body.reply_markup.inline_keyboard.flat()
    assert.equal(buttons.find(x=>x.text==='Tiêu đề TikTok').callback_data,'tttitle:'+id+':1')
    assert.equal(buttons.find(x=>x.text==='Sao chép tiêu đề TikTok').copy_text.text,m.captions.tiktok)
    assert.ok(!buttons.some(x=>x.text==='Đăng'))
    calls++
    return Response.json({ok:true,result:{message_id:164}})
  })
  assert.deepEqual(await bot.refreshReviewCards(),{updated:1,failed:0,skipped:0})
  assert.deepEqual(await bot.refreshReviewCards(),{updated:0,failed:0,skipped:1})
  assert.equal(calls,1)
  assert.deepEqual(db.video(id).a,before.a)
  assert.equal(db.video(id).sha,before.sha)
  assert.equal(db.jobs(id).length,4)
})
