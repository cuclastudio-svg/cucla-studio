import {publicPage} from './public.mjs'
import {LocalMedia,maxBytes} from './media.mjs'
import {Store,check,validate,names,hex} from './state.mjs'
import {Auth,TT,YT,graph,data,jsonPost,bearer} from './oauth.mjs'
import {Bot,telegram,owner} from './telegram.mjs'
import {deliver,verified} from './delivery.mjs'
import {audience} from './audience.mjs'
import {syncPlaylists} from './playlists.mjs'

const response=(body={},status=200)=>Response.json({ok:status<400,...body},{status,headers:{'Cache-Control':'no-store'}})
const err=e=>response({error:e.safe?e.message:'HOLD'},e.safe?e.code:503)
function authorized(actual,key,prefix='Bearer '){
  if(!key||key.length<32||!actual)return false
  const expected=prefix+key
  if(actual.length!==expected.length)return false
  let diff=0
  for(let i=0;i<expected.length;i++)diff|=expected.charCodeAt(i)^actual.charCodeAt(i)
  return diff===0
}
export function gate(req,e){
  const url=new URL(req.url),p=url.pathname
  if(url.origin!==e.BASE_URL)return false
  if(req.method==='GET')return /^\/oauth\/(fb|yt|tt)$/.test(p)
  if(req.method==='POST'&&p==='/v1/telegram/webhook')
    return authorized(req.headers.get('X-Telegram-Bot-Api-Secret-Token'),e.TELEGRAM_WEBHOOK_SECRET,'')
  if(req.method==='PUT'&&p.startsWith('/v1/assets/')||req.method==='POST'&&p==='/v1/videos')
    return authorized(req.headers.get('Authorization'),e.CUCLA_INGEST_KEY)
  return req.method==='POST'&&['/v1/wide-health','/v1/setup','/v1/reconcile','/v1/backup','/v1/tt-health','/v1/audience','/v1/playlists-v2'].includes(p)&&authorized(req.headers.get('Authorization'),e.CUCLA_JOB_KEY)
}
export async function archive(req,e){
  const key=new URL(req.url).pathname.slice('/v1/assets/'.length)
  const [, ,sha,name,...rest]=key.split('/')
  const n=Number(req.headers.get('content-length'))
  check(/^[a-f0-9]{64}$/.test(sha)&&Object.values(names).includes(name)&&!rest.length&&
    key==='cucla/media/'+sha+'/'+name && n>0 && n<=maxBytes && req.body)
  const obj=await e.MEDIA.head(key) ||
    await e.MEDIA.put(key,req.body,{sha256:sha,onlyIf:{etagDoesNotMatch:'*'}}) || await e.MEDIA.head(key)
  check(obj?.size===n && obj.checksums?.sha256 && hex(obj.checksums.sha256)===sha,'Sai checksum',409)
  return response()
}
export default {
  async fetch(req,e){
    try{
      const page=publicPage(req,e)
      if(page)return page
      if(!gate(req,e))return response({error:'outer-gate'},403)
      if(req.method!=='PUT'&&Number(req.headers.get('Content-Length'))>65536)return response({},413)
      return await e.CATALOG.get(e.CATALOG.idFromName('cucla-v1')).fetch(req)
    }catch(ex){return err(ex)}
  }
}
export class Catalog {
  constructor(ctx,e){
    this.ctx=ctx
    this.db=new Store(ctx.storage)
    e=this.e={...e,MEDIA:e.MEDIA??new LocalMedia(this.db)}
    this.auth=new Auth(this.db,e)
    this.bot=new Bot(this.db,this.auth,e)
  }
  async wake(ms=100){
    const time=Date.now()+ms,existing=await this.ctx.storage.getAlarm()
    if(existing===null||existing>time)await this.ctx.storage.setAlarm(time)
  }
  async fetch(req){
    const url=new URL(req.url),p=url.pathname,e=this.e,db=this.db
    try{
      // The entry Worker already checked the public origin. Durable Object URLs can be internal.
      if(!gate(new Request(e.BASE_URL+p,{method:req.method,headers:req.headers}),e))return response({error:'catalog-gate'},403)
      if(req.method==='PUT')return await archive(req,e)
      if(p.startsWith('/oauth/')){
        if(p==='/oauth/tt'){
          const reply=(message,status)=>new Response(message,{status,headers:{
            'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store','Referrer-Policy':'no-referrer'}})
          const q=url.searchParams
          if(['error','error_code','error_description'].some(k=>q.get(k)?.includes('non_sandbox_target')))
            return reply('TikTok · non_sandbox_target. Hãy đăng nhập đúng @cucla.studio và kiểm tra Target Users trong Cucla Studio Test. Sau đó mở /status trên Telegram để lấy liên kết mới.',403)
          if(q.has('error')||!q.get('code')){
            const code=q.get('error')||q.get('error_code')||''
            if(/^[a-z0-9_]{1,60}$/.test(code))return reply('TikTok · '+code+'. TikTok chưa cấp mã đăng nhập. Gửi mã lỗi này cho người quản trị. Dùng /status lấy link mới; nếu quyền thống kê bị từ chối, dùng Kết nối TikTok thông thường.',403)
          }
          if(q.has('error')||!q.get('code'))
            return reply('TikTok chưa cấp mã đăng nhập. Kiểm tra tài khoản TikTok trong Target Users rồi lấy liên kết mới qua /status trên Telegram.',403)
          try{
            const account=await this.auth.callback('tt',url)
            return reply('Đã kết nối TikTok · '+account.name+'. Quay về Telegram, gửi /status để kiểm tra.',200)
          }catch(ex){
            if(ex.safe&&ex.message==='OAuth')
              return reply('Liên kết không hợp lệ, đã dùng hoặc hết hạn. Gửi /status trên Telegram để lấy liên kết mới.',403)
            if(ex.safe&&ex.message.startsWith('TikTok chưa cấp đủ quyền'))return reply(ex.message,403)
            if(ex.provider){
              const guide={
                invalid_client:'Client key hoặc Client secret không khớp ứng dụng Cucla Studio Test.',
                invalid_grant:'Mã đăng nhập không khớp Client key hoặc Redirect URI. Hãy lấy liên kết mới.',
                invalid_scope:'Một quyền yêu cầu chưa được TikTok cấp cho ứng dụng. Kiểm tra Sandbox và thử link kết nối thường.',
                unauthorized_client:'Login Kit hoặc Content Posting API chưa có hiệu lực trong Sandbox.'
              }[ex.provider]||'TikTok từ chối yêu cầu OAuth.'
              return reply('TikTok · '+ex.provider+'. '+guide+(ex.logId?' Log ID '+ex.logId:''),502)
            }
            return reply('TikTok trả token nhưng Worker chưa xác minh được tài khoản. Gửi /status trên Telegram để thử lại.',502)
          }
        }
        if(p==='/oauth/fb'){
          const reply=(message,status)=>new Response(message,{status,headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store','Referrer-Policy':'no-referrer'}})
          if(url.searchParams.has('error')||!url.searchParams.get('code')){
            const raw=url.searchParams.get('error')||''
            const code=/^[a-z0-9_]{1,60}$/.test(raw)?' · '+raw:''
            return reply('Facebook chưa cấp mã đăng nhập'+code+'. Gửi /fbstats trong Telegram và mở link mới bằng Chrome hoặc Safari.',403)
          }
          try{
            const account=await this.auth.callback('fb',url)
            return reply('Đã kết nối Facebook · '+account.name+'. Quay về Telegram.',200)
          }catch(ex){
            if(ex.safe&&ex.message==='OAuth')return reply('Link đã hết hạn hoặc không hợp lệ. Gửi /fbstats để lấy link mới.',403)
            if(ex.safe&&ex.message.startsWith('Facebook chưa cấp đủ quyền'))return reply(ex.message,403)
            return reply('Facebook chưa xác minh được quyền hoặc Trang. Token đang lưu chưa bị ghi đè. Kiểm tra quyền và chọn đúng Trang Cục Lạ.',502)
          }
        }
        const a=await this.auth.callback(p.slice(7),url)
        return new Response('Đã kết nối '+a.name+'. Quay về Telegram, mở /status kiểm tra kênh.',
          {headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store','Referrer-Policy':'no-referrer'}})
      }
      if(p==='/v1/setup'){
        const me=await telegram(e,'getMe',{})
        const hook=await telegram(e,'getWebhookInfo',{})
        const webhook=e.BASE_URL+'/v1/telegram/webhook'
        check(!hook.url||hook.url===webhook,'Bot đang gắn với dịch vụ khác',409)
        const chat=await telegram(e,'getChat',{chat_id:e.TELEGRAM_REVIEW_CHAT_ID})
        check(chat.type==='private' && String(chat.id)===e.TELEGRAM_OWNER_USER_ID && String(chat.id)===e.TELEGRAM_REVIEW_CHAT_ID)
        await telegram(e,'setWebhook',{url:webhook,secret_token:e.TELEGRAM_WEBHOOK_SECRET,allowed_updates:['message','callback_query'],drop_pending_updates:false})
        await telegram(e,'setMyCommands',{commands:[{command:'khovideo',description:'Kho video'},{command:'status',description:'Kết nối tài khoản'},{command:'ttstats',description:'Cấp quyền thống kê TikTok'},{command:'fbstats',description:'Cấp quyền thống kê Facebook'},{command:'ytstats',description:'Cấp quyền playlist và thống kê YouTube'},{command:'help',description:'Cách duyệt và đăng'}]})
        check((await telegram(e,'getWebhookInfo',{})).url===webhook)
        await this.wake()
        const captionCards=await this.bot.refreshReviewCards()
        return response({bot:me.username,mode:e.RELEASE_MODE,caption_cards:captionCards})
      }
      if(p==='/v1/videos'){
        const m=await req.json(),key=req.headers.get('Idempotency-Key')
        validate(m,key)
        await verified(e.MEDIA,m)
        const r=db.register(m,key,req.headers.get('If-Match'))
        await this.wake()
        return response(r,r.duplicate?200:201)
      }
      if(p==='/v1/telegram/webhook'){
        const u=await req.json()
        check(owner(e,u),'Sai chủ kênh',403)
        const q=u.callback_query
        const event=q?{update_id:u.update_id,callback_query:{from:{id:q.from.id},message:{chat:{id:q.message.chat.id,type:'private'}},data:q.data}}:
          {update_id:u.update_id,message:{chat:{id:u.message.chat.id,type:'private'},from:{id:u.message.from.id},text:(u.message.text||'').replace(/^\/start .*/, '/start').slice(0,160)}}
        db.q('INSERT OR IGNORE INTO events VALUES(?,?,?)',String(u.update_id),JSON.stringify(event),Date.now())
        await this.wake()
        if(q)this.ctx.waitUntil(telegram(e,'answerCallbackQuery',{callback_query_id:q.id}).catch(()=>{}))
        return response()
      }
      if(p==='/v1/backup'){
        const {day}=await req.json()
        check(/^\d{4}-\d{2}-\d{2}$/.test(day))
        const obj=await e.MEDIA.get('cucla/audit/'+day+'.json')
        check(obj,'Không có bản sao',404)
        return response({snapshot:await obj.json()})
      }
      // Authenticated read-only diagnostics. Never expose tokens, media URLs or user IDs.
      if(p==='/v1/wide-health'){
        const {id}=await req.json()
        const report={mode:e.RELEASE_MODE}
        if(id){
          check(/^[a-f0-9]{20}$/.test(id))
          const row=db.jobs(id).find(x=>x.p==='review')
          return response({state:row?.state,message_id:row?.remote})
        }
        for(const platform of ['yt','fb']){
          const account=JSON.parse(db.get('account:'+platform))
          report[platform]=false
          if(!account||db.get('invalid:'+platform))continue
          try{
            const headers=bearer(await this.auth.access(platform,account.id))
            if(platform==='yt'){
              const r=await data(YT+'channels?part=id&mine=true',{headers})
              report.yt=r.items?.[0]?.id===account.id
            }else{
              const r=await data(graph(e)+'me?fields=id,username',{headers})
              report.fb=r.id===account.id
              report.handle=r.username?.toLowerCase()==='cucla.studio'
            }
          }catch{}
        }
        return response(report)
      }
      if(p==='/v1/tt-health'){
        const rows=db.q("SELECT state,phase,error,n,remote FROM jobs WHERE p='tt' ORDER BY rowid DESC LIMIT 8")
        const account=JSON.parse(db.get('account:tt'))
        const safe=x=>typeof x==='string'&&/^[a-zA-Z0-9_]{1,80}$/.test(x)?x:null
        const jobs=rows.map(({remote,...j})=>({...j,has_remote:!!remote}))
        // Read the most recent unresolved upload directly from TikTok. Do not
        // create a new upload or expose the remote identifier.
        const i=rows.findIndex(j=>j.remote&&['poll','failed','unknown'].includes(j.state))
        if(i>=0&&account&&!db.get('invalid:tt')){
          try{
            const token=await this.auth.access('tt',account.id)
            const r=await data(TT+'post/publish/status/fetch/',jsonPost({publish_id:rows[i].remote},bearer(token)))
            jobs[i].provider_status=safe(r.data?.status)
            jobs[i].fail_reason=safe(r.data?.fail_reason)
            jobs[i].uploaded_bytes=Number.isSafeInteger(r.data?.uploaded_bytes)?r.data.uploaded_bytes:null
          }catch(ex){jobs[i].provider_error=safe(ex.provider)||'status_unavailable'}
        }
        return response({linked:!!account,invalid:!!db.get('invalid:tt'),jobs})
      }
      if(p==='/v1/audience')return response(await audience(db,this.auth))
      if(p==='/v1/playlists-v2'){
        if(this.playlistBusy)return response({error:'playlist_sync_busy'},409)
        this.playlistBusy=true
        try{return response(await syncPlaylists(db,this.auth,await req.json()))}finally{this.playlistBusy=false}
      }
      if(p==='/v1/reconcile'){
        const {id}=await req.json()
        check(/^[0-9a-f]{20}-(fb|yt|tt|review)$/.test(id))
        const j=db.q('SELECT * FROM jobs WHERE id=?',id)[0]
        check(j,'Không có tác vụ',404)
        if(['unknown','failed'].includes(j.state))db.retry(id)
        await this.wake()
        return response({id,state:db.jobs(j.vid).find(x=>x.id===id).state,receipt:JSON.parse(j.receipt)})
      }
      return response({},404)
    }catch(ex){return err(ex)}
  }
  async housekeeping(){
    const db=this.db,e=this.e,day=new Date().toISOString().slice(0,10)
    if(db.get('backup')!==day){
      // No OAuth tokens, session URIs or pending callbacks in the audit export.
      const videos=db.q('SELECT id,manifest,rev,off,approval,created FROM videos')
      const jobs=db.q('SELECT id,vid,p,state,phase,remote,receipt,n,due FROM jobs')
      const dump=JSON.stringify({schema:1,at:Date.now(),videos,jobs})
      await e.MEDIA.put('cucla/audit/'+day+'.json',dump)
      db.set('backup',day)
    }
    const next=db.q('SELECT id FROM videos WHERE id>? ORDER BY id LIMIT 1',db.get('cursor')||'')[0]
    db.set('cursor',next?.id||'')
    if(next){
      const v=db.video(next.id),k='missing:'+v.id
      try{await verified(e.MEDIA,v.m);db.set(k,'')}
      catch{
        if(db.get(k)!==day){
          await this.bot.send('Thiếu tệp hoặc chưa xác minh được '+v.m.title+' · '+v.id)
          db.set(k,day)
        }
      }
    }
    db.set('checkAt',String(Date.now()+3600000))
  }
  async alarm(){
    const db=this.db
    // Rearm before network calls. An abandoned lease is reconciled without a fresh upload.
    await this.ctx.storage.setAlarm(Date.now()+60000)
    db.recover()
    const event=db.q('SELECT * FROM events WHERE body IS NOT NULL ORDER BY at,rowid LIMIT 1')[0]
    if(event){
      try{await this.bot.handle(JSON.parse(event.body))}
      catch(ex){await this.bot.send(ex.safe?ex.message:'Thao tác chưa hoàn tất. Kiểm tra /khovideo và /status.').catch(()=>{})}
      db.q('UPDATE events SET body=NULL WHERE id=?',event.id)
    }else{
      const row=db.q("SELECT id FROM jobs WHERE state IN ('pending','poll') AND due<=? ORDER BY due,rowid LIMIT 1",Date.now())[0]
      const j=row&&db.claim(row.id)
      if(j)await deliver(db,this.auth,this.e,j,v=>this.bot.card(v))
      else{
        const msg=db.q("SELECT * FROM jobs WHERE state NOT IN ('pending','inflight','skipped','sent') AND notice IS NULL AND (state!='poll' OR receipt IS NOT NULL) LIMIT 1")[0]
        if(msg){
          db.q("UPDATE jobs SET notice='sending' WHERE id=?",msg.id)
          try{
            await this.bot.notify(msg)
            db.q("UPDATE jobs SET notice='sent' WHERE id=?",msg.id)
          }catch{db.q("UPDATE jobs SET notice='unknown' WHERE id=?",msg.id)}
        }else if(Number(db.get('checkAt'))<=Date.now())await this.housekeeping()
      }
    }
    const pending=db.q("SELECT 1 FROM events WHERE body IS NOT NULL UNION ALL SELECT 1 FROM jobs WHERE state NOT IN ('pending','inflight','skipped','sent') AND notice IS NULL AND (state!='poll' OR receipt IS NOT NULL) LIMIT 1").length
    const due=db.q("SELECT MIN(due) due FROM jobs WHERE state IN ('pending','inflight','poll')")[0].due
    const next=pending?Date.now()+1500:Math.min(due??Infinity,Number(db.get('checkAt'))||Date.now()+1000)
    await this.ctx.storage.setAlarm(Math.max(Date.now()+1000,next))
  }
}
