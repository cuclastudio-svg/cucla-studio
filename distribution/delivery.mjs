import {wide,slice,page} from './wide.mjs'
import {check,hex,verifyQC} from './state.mjs'
import {vault,TT,YT,bearer,jsonPost,data,graph,request} from './oauth.mjs'

export const fbRoute=m=>m.duration>=3 && m.duration<=90?'Reels':'Video Page'
export async function verified(bucket,m){
  for(const a of Object.values(m.media)){
    if(wide(m)&&a===m.media.master)continue
    const head=await bucket.head(a.object_key)
    check(head && head.size===a.size_bytes && head.checksums?.sha256 &&
      hex(head.checksums.sha256)===a.sha256,'Thiếu tệp hoặc sai SHA. Khôi phục đúng bản gốc.',409)
  }
  const q=await bucket.get(m.media.qc.object_key)
  check(q,'Thiếu QC',409)
  verifyQC(await q.json(),m)
  return true
}
export async function object(bucket,a,range){
  const o=await bucket.get(a.object_key,range?{range}:undefined)
  check(o?.body && o.size===a.size_bytes && hex(o.checksums.sha256)===a.sha256,'Sai tệp')
  return o
}
function secure(url,hosts){
  const u=new URL(url)
  check(u.protocol==='https:' && !u.username && !u.password && hosts.includes(u.host),'Sai máy chủ tải lên')
  return url
}
export function secureTikTok(url){
  const u=new URL(url)
  // TikTok returns a signed URL; accept only its upload hosts, not arbitrary origins.
  const host=/^(?:open-upload(?:-[a-z0-9-]+)?|upload(?:\.[a-z0-9-]+)?)\.tiktokapis\.com$/
  check(u.protocol==='https:' && !u.username && !u.password && !u.port && host.test(u.hostname),
    'Sai máy chủ tải lên'+(/^[a-z0-9.-]{1,120}$/.test(u.hostname)?': '+u.hostname:''))
  return url
}
const media=(e,m,range)=>object(e.MEDIA,m.media.master,range)
const wait=(j,extra={})=>({state:j.n>=8?'failed':'poll',due:Date.now()+Math.min(900,15*2**j.n)*1000,...extra})
const proof=(id,visibility)=>({id,visibility,at:Date.now()})
async function uploadCover(e,p,j,m,t){
  const file=await object(e.MEDIA,m.media.thumbnail)
  if(p==='yt'){
    const o=await data('https://youtube.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+encodeURIComponent(j.remote),
      {method:'POST',headers:{...bearer(t),'Content-Type':'image/jpeg'},body:file.body})
    check(o.items?.length)
  }else{
    const f=new FormData()
    f.set('source',await file.blob(),'cover.jpg')
    f.set('is_preferred','true')
    const o=await data(graph(e)+j.remote+'/thumbnails',{method:'POST',headers:bearer(t),body:f})
    check(o.success)
  }
}
async function accepted(e,j,m,t,id,save){
  check(typeof id==='string' && /^[\w-]+$/.test(id))
  save({remote:id,session:null,phase:'cover',receipt:proof(id,'accepted')})
  return cover(e,j,m,t,save)
}
async function cover(e,j,m,t,save){
  let error=null
  if(wide(m)){
    await uploadCover(e,'yt',j,m,t)
    return save({state:'poll',phase:'status',due:Date.now()+5000,error:null,notice:null})
  }
  try{await uploadCover(e,j.p,j,m,t)}
  catch{error='Bìa chưa xác minh. Chọn lại trên nền tảng.'}
  save(wait(j,{phase:'status',error,notice:null}))
}
async function yt(e,j,m,t,a,save){
  const auth=bearer(t), n=m.media.master.size_bytes
  if(j.remote){
    const r=await data(YT+'videos?part=status,snippet&id='+encodeURIComponent(j.remote),{headers:auth})
    const v=r.items?.[0]
    check(v?.id===j.remote && v.snippet?.channelId===a.accounts.yt.id)
    if(['failed','rejected','deleted'].includes(v.status.uploadStatus))
      return save({state:'failed',error:'YouTube từ chối hoặc đã xóa video'})
    if(wide(m)){
      check(v.status.privacyStatus==='unlisted','Sai quyền YouTube, đã giữ Facebook')
      if(v.status.uploadStatus!=='processed')return save({state:j.n>m.archive.parts.length+50?'failed':'poll',due:Date.now()+30000})
    }
    if(v.status.uploadStatus!=='processed')return save(wait(j))
    check(['public','private','unlisted'].includes(v.status.privacyStatus))
    return save({state:v.status.privacyStatus,receipt:proof(j.remote,v.status.privacyStatus),notice:null})
  }
  const hosts=['www.googleapis.com','youtube.googleapis.com','upload.youtube.com']
  let url,start=0
  if(j.session){
    url=secure(await vault(e,j.id,j.session,true),hosts)
    const r=await request(url,{method:'PUT',headers:{...auth,'Content-Range':'bytes */'+n},body:new Uint8Array(0)},[308])
    if(r.status!==308)return accepted(e,j,m,t,(await r.json()).id,save)
    const range=r.headers.get('range')
    if(range){check(/^bytes=0-\d+$/.test(range));start=Number(range.split('-')[1])+1}
    if(start>=n)return save(wait(j))
  }else{
    check(j.phase==='ready')
    const body={snippet:{...(wide(m)?{tags:m.captions.tags}:{}),title:m.captions.yt_title,description:m.captions.yt_desc,categoryId:'27',defaultLanguage:'vi',defaultAudioLanguage:'vi'},
      status:{privacyStatus:a.privacy,selfDeclaredMadeForKids:a.kids,containsSyntheticMedia:true}}
    save({phase:'init'})
    const init=await request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
      jsonPost(body,{...auth,'X-Upload-Content-Length':String(n),'X-Upload-Content-Type':'video/mp4'}))
    url=secure(init.headers.get('location'),hosts)
    save({phase:'session',session:await vault(e,j.id,url)})
  }
  if(wide(m)){
    check(start<n && j.n<=m.archive.parts.length*3+10,'Kiểm tra phiên tải YouTube')
    const body=await slice(e,m,start)
    const end=start+body.byteLength-1
    const r=await request(url,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Range':'bytes '+start+'-'+end+'/'+n},body},[308])
    if(r.status===308)return save({state:'poll',phase:'session',due:Date.now()+1100,error:null})
    check(end===n-1,'Thiếu phần cuối')
    return accepted(e,j,m,t,(await r.json()).id,save)
  }
  const o=await media(e,m,{offset:start,length:n-start})
  const r=await request(url,{method:'PUT',headers:{...auth,'Content-Type':'video/mp4','Content-Range':'bytes '+start+'-'+(n-1)+'/'+n},body:o.body},[308])
  if(r.status===308)return save(wait(j))
  return accepted(e,j,m,t,(await r.json()).id,save)
}
async function fb(e,j,m,t,a,save){
  const page=a.accounts.fb.id,auth=bearer(t),g=graph(e)
  const endpoint=g+page+'/video_reels',title=m.captions.fb.split('\n')[0]
  if(j.remote && j.phase!=='uploaded'){
    const v=await data(g+j.remote+'?fields=status,published',{headers:auth})
    check(String(v.id)===j.remote)
    if(v.published===true)return save({state:'public',phase:'status',receipt:proof(j.remote,'public'),notice:null})
    if(['error','expired','upload_failed'].includes(v.status?.video_status)||v.status?.publishing_phase?.status==='error')
      return save({state:'failed',error:'Meta báo lỗi, giữ mã để kiểm tra'})
    if(j.phase==='upload'&&v.status?.uploading_phase?.status==='complete')save({phase:'uploaded'})
    else return save(wait(j))
  }
  if(!j.remote){
    check(j.phase==='ready')
    const me=await data(g+'me?fields=id',{headers:auth})
    check(String(me.id)===page,'Sai Page')
    const o=await media(e,m)
    if(fbRoute(m)==='Video Page'){
      check(m.media.master.size_bytes<=25000000,'Video Page vượt giới hạn bộ nhớ đã kiểm tra')
      const body=new FormData()
      body.set('source',await o.blob(),'master.mp4')
      body.set('title',title)
      body.set('description',m.captions.fb)
      body.set('published','true')
      save({phase:'publishing'})
      const post=await data('https://graph-video.facebook.com/'+e.META_GRAPH_VERSION+'/'+page+'/videos',{method:'POST',headers:auth,body})
      return accepted(e,j,m,t,post.id,save)
    }
    save({phase:'init'})
    const init=await data(endpoint,jsonPost({upload_phase:'start'},auth))
    check(/^\d+$/.test(init.video_id))
    save({remote:String(init.video_id),phase:'upload'})
    const up=await data(secure(init.upload_url,['rupload.facebook.com']),{method:'POST',
      headers:{Authorization:'OAuth '+t,offset:'0',file_size:String(o.size),'Content-Type':'application/octet-stream'},body:o.body})
    check(up.success)
    save({phase:'uploaded'})
  }
  check(j.phase==='uploaded')
  save({phase:'finishing'})
  const r=await data(endpoint,jsonPost({upload_phase:'finish',video_id:j.remote,video_state:'PUBLISHED',title,description:m.captions.fb},auth))
  check(r.success)
  return accepted(e,j,m,t,j.remote,save)
}
async function tt(db,e,j,m,t,a,save){
  const auth=bearer(t), n=m.media.master.size_bytes
  if(j.remote){
    const r=await data(TT+'post/publish/status/fetch/',jsonPost({publish_id:j.remote},auth))
    const s=r.data?.status
    if(['SEND_TO_USER_INBOX','PUBLISH_COMPLETE'].includes(s))
      return save({state:'manual',phase:s,session:null,notice:null,error:null})
    // Only an explicit retry of a locally rejected upload URL can replace an ID.
    // Reconcile the old provider ID first; never restart an ambiguous upload.
    if(j.phase==='retry-host' && !j.receipt &&
       ((s==='PROCESSING_UPLOAD' && r.data?.uploaded_bytes===0) ||
        (s==='FAILED' && (r.data?.uploaded_bytes===0 || r.data?.uploaded_bytes==null))))
      return db.restartTikTok(j)
    if(s==='FAILED'){
      const reason=r.data?.fail_reason
      const safe=typeof reason==='string'&&/^[a-z0-9_]{1,80}$/.test(reason)?reason:'unknown_reason'
      return save({state:'failed',error:'TikTok: '+safe,notice:null})
    }
    return save(wait(j))
  }
  check(m.duration<=600 && j.phase==='ready','Kiểm tra thời lượng TikTok')
  const info=await data(TT+'user/info/?fields=open_id',{headers:auth})
  check(info.data.user.open_id===a.accounts.tt.id,'Sai TikTok')
  const size=n<=64000000?n:16000000, count=Math.floor(n/size)
  save({phase:'init'})
  const o=await data(TT+'post/publish/inbox/video/init/',jsonPost({source_info:{source:'FILE_UPLOAD',video_size:n,
    chunk_size:size,total_chunk_count:count}},auth))
  const {publish_id,upload_url}=o.data
  check(typeof publish_id==='string'&&publish_id.length)
  save({remote:publish_id,phase:'upload'})
  const url=secureTikTok(upload_url)
  for(let i=0;i<count;i++){
    const start=i*size,end=i===count-1?n:start+size
    const chunk=await media(e,m,{offset:start,length:end-start})
    // Worker streams may be chunked; TikTok requires a known byte count.
    const bytes=await chunk.blob()
    check(bytes.size===end-start,'TikTok: sai kích thước chunk')
    await request(url,{method:'PUT',headers:{'Content-Type':'video/mp4','Content-Length':String(bytes.size),'Content-Range':'bytes '+start+'-'+(end-1)+'/'+n},body:bytes})
  }
  save({state:'poll',phase:'status',due:Date.now()+2000,error:null})
}
export function fail(db,j,err){
  const auth=[401,403].includes(err.status), limit=err.status===429
  const provider=typeof err.provider==='string'&&/^[a-z_]{1,40}$/.test(err.provider)?err.provider:null
  const ttReason=j.p==='tt'&&provider&&provider!=='provider_error'?'TikTok: '+provider:null
  const terminal=auth||j.n>=8||[400,404,410].includes(err.status)||err.safe
  const retryable=j.phase==='ready'||j.phase==='session'||j.phase==='cover'||j.phase==='uploaded'||j.remote
  const refused=(limit||auth)&&!j.remote&&!j.session
  const state=terminal?'failed':refused||retryable?(j.remote?'poll':'pending'):'unknown'
  const delay=Math.max(30*2**Math.min(j.n,5),Number(err.retry)||0)+Math.random()*8
  db.save(j,{state,due:Date.now()+Math.ceil(delay*1000),phase:refused?'ready':j.phase,
    notice:null,error:ttReason||(auth?'Hãy cấp lại quyền':err.safe?err.message:err.status?'HTTP '+err.status:'Chưa xác minh phản hồi')})
}
export async function deliver(db,auth,e,j,review){
  const v=db.video(j.vid),m=v.m
  const save=patch=>db.save(j,patch)
  try{
    if(!j.remote||j.phase==='cover')await verified(e.MEDIA,m)
    if(j.p==='review'){
      save({phase:'sending'})
      const sent=await review(v)
      check(sent?.message_id)
      return save({state:'sent',remote:String(sent.message_id),phase:'delivered',error:null})
    }
    check(v.a?.sha===m.sha256 && v.a.owner===e.TELEGRAM_OWNER_USER_ID,'Sai chủ kênh')
    const account=v.a.accounts[j.p]
    check(account?.id && account.id===JSON.parse(db.get('account:'+j.p))?.id,'Tài khoản thay đổi')
    check(e.RELEASE_MODE==='live'||(e.RELEASE_MODE==='private'&&j.p==='yt'&&v.a.privacy==='private'),'Đang khóa đăng')
    if(wide(m))check(v.a.privacy==='unlisted' && v.a.pageLink===true && ['yt','fb'].includes(j.p))
    const t=await auth.access(j.p,account.id)
    if(wide(m)&&j.p==='fb')return await page(db,auth,e,j,m,t,v.a,save,await object(e.MEDIA,m.media.thumbnail))
    if(j.phase==='cover')return await cover(e,j,m,t,save)
    if(j.p==='tt')return await tt(db,e,j,m,t,v.a,save)
    await ({fb,yt})[j.p](e,j,m,t,v.a,save)
  }catch(err){
    if([401,403].includes(err.status)&&j.p!=='review'&&(j.p!=='tt'||err.status===401||['scope_not_authorized','access_token_invalid'].includes(err.provider)))db.set('invalid:'+j.p,'1')
    fail(db,j,err)
  }
}
