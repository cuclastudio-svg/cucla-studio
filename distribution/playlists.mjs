import {YT,bearer,data,jsonPost} from './oauth.mjs'
import {check} from './state.mjs'
const validSlug=s=>typeof s==='string'&&/^[a-z0-9_]{1,64}$/.test(s)
const validID=s=>typeof s==='string'&&/^[A-Za-z0-9_-]{10,100}$/.test(s)
// Only additive operations, with persisted uncertainty guards before each POST.
export async function syncPlaylists(db,auth,config,now=Date.now()){
  check(Array.isArray(config.series)&&config.series.length>0&&config.series.length<=15)
  const series=config.series
  check(series.every(s=>validSlug(s.id)&&typeof s.name==='string'&&s.name.length>0&&s.name.length<=100&&typeof s.scope==='string'&&s.scope.length<=300))
  check(new Set(series.map(s=>s.id)).size===series.length&&new Set(series.map(s=>s.name)).size===series.length)
  check(config.legacy&&typeof config.legacy==='object'&&Array.isArray(config.records)&&config.records.length<=300)
  const account=JSON.parse(db.get('account:yt')||'null')
  const result={status:'scope_missing',playlists:[],videos:[]}
  if(!account||!await auth.hasScope('yt',account.id,'https://www.googleapis.com/auth/youtube.force-ssl'))return result
  const token=await auth.access('yt',account.id),headers=bearer(token)
  const channels=await data(YT+'channels?part=id&mine=true',{headers})
  check(channels.items?.length===1&&channels.items[0].id===account.id,'Wrong YouTube channel')
  const all=[]
  let page=''
  for(let i=0;i<20;i++){
    const r=await data(YT+'playlists?'+new URLSearchParams({part:'snippet,status',mine:'true',maxResults:'50',...(page?{pageToken:page}:{})}),{headers})
    all.push(...(r.items||[]));page=r.nextPageToken||''
    if(!page)break
  }
  check(!page,'Playlist inventory incomplete')
  const ids=new Map()
  const cooldownKey='playlist-cooldown:'+account.id
  // Recover only explicit, pinned 429 incidents from live snapshots.
  // A separate marker per incident permits recovery of the later request
  // even if the first migration already ran. Reconcile before any POST.
  for(const incident of [
    {run:'49067823616',id:'civilization',name:'Nếu nhân loại khác đi',until:'2026-12-13T05:41:15Z'},
    {run:'49068105205',id:'history',name:'Nếu lịch sử rẽ hướng',until:'2026-12-13T05:44:35Z'}
  ]){
    const marker='playlist-recovery-v2:'+incident.run+':'+account.id
    if(db.get(marker))continue
    if(!series.some(x=>x.id===incident.id&&x.name===incident.name))continue
    const k='playlist-create:'+account.id+':'+incident.id
    if(['pending','retry429'].includes(db.get(k))&&!all.some(p=>p.snippet?.channelId===account.id&&p.snippet?.title===incident.name)){
      db.set(k,'retry429')
      db.set(cooldownKey,String(Math.max(Number(db.get(cooldownKey)||0),Date.parse(incident.until))))
    }
    db.set(marker,'1')
  }
  let cooldown=Number(db.get(cooldownKey)||0),attempted=0
  const delay=e=>Math.max(3600000,Math.min(86400000,(Number(e.retry)||0)*1000))
  const rateLimited=(key,e)=>{
    if(e.status!==429)return false
    cooldown=now+delay(e)
    db.set(cooldownKey,String(cooldown))
    db.set(key,'retry429')
    return true
  }
  for(const s of series){
    const key='playlist-create:'+account.id+':'+s.id
    const matches=all.filter(p=>p.snippet?.channelId===account.id&&p.snippet?.title===s.name&&validID(p.id))
    if(matches.length>1){result.playlists.push({series:s.id,status:'duplicate_title_hold'});continue}
    if(matches.length===1){
      const p=matches[0];db.set(key,'')
      ids.set(s.id,p.id);result.playlists.push({series:s.id,id:p.id,status:'existing',privacy:p.status?.privacyStatus||null});continue
    }
    const prior=db.get(key)
    if(prior&&prior!=='retry429'){result.playlists.push({series:s.id,status:'uncertain_previous_create_hold'});continue}
    if(now<cooldown){result.playlists.push({series:s.id,status:'rate_limit_cooldown',retry_not_before:new Date(cooldown).toISOString()});continue}
    if(attempted>=3){result.playlists.push({series:s.id,status:'batch_deferred'});continue}
    attempted++
    db.set(key,'pending')
    try{
      const p=await data(YT+'playlists?part=snippet,status',jsonPost({snippet:{title:s.name,description:'Cục Lạ Studio · '+s.scope},status:{privacyStatus:'public'}},headers))
      check(validID(p.id)&&p.snippet?.channelId===account.id)
      db.set(key,p.id);ids.set(s.id,p.id);result.playlists.push({series:s.id,id:p.id,status:'created',privacy:p.status?.privacyStatus||null})
    }catch(e){
      const limited=rateLimited(key,e)
      result.playlists.push({series:s.id,status:limited?'rate_limit_cooldown':'create_unconfirmed_hold',http:e.status||null,...(limited?{retry_not_before:new Date(cooldown).toISOString()}: {})})
      if(!limited)break
    }
  }
  const rows=db.q("SELECT v.episode,v.version,v.sha,v.approval,j.remote FROM videos v JOIN jobs j ON j.vid=v.id WHERE j.p='yt' AND j.state='public' AND j.receipt IS NOT NULL AND j.remote IS NOT NULL ORDER BY v.created DESC LIMIT 50")
    .filter(r=>JSON.parse(r.approval||'null')?.accounts?.yt?.id===account.id&&/^[A-Za-z0-9_-]{11}$/.test(r.remote))
  for(const row of rows){
    const records=config.records.filter(r=>r.episode===row.episode&&r.version===row.version&&r.master_sha256===row.sha)
    const matches=[...new Set(records.map(r=>r.series_id).filter(validSlug))]
    const sid=matches.length===1?matches[0]:matches.length===0&&Object.hasOwn(config.legacy,row.episode)?config.legacy[row.episode]:null
    const playlist=ids.get(sid)
    if(!playlist)continue
    const remote=await data(YT+'videos?'+new URLSearchParams({part:'snippet,status',id:row.remote}),{headers})
    if(!remote.items?.some(v=>v.id===row.remote&&v.snippet?.channelId===account.id&&v.status?.privacyStatus==='public'))continue
    const k='playlist-item:'+playlist+':'+row.remote
    const found=await data(YT+'playlistItems?'+new URLSearchParams({part:'id,snippet',playlistId:playlist,videoId:row.remote,maxResults:'50'}),{headers})
    const entry={episode:row.episode,version:row.version,series:sid,playlist_id:playlist}
    if(found.items?.length){db.set(k,'');result.videos.push({...entry,status:'existing'});continue}
    const prior=db.get(k)
    if(prior&&prior!=='retry429'){result.videos.push({...entry,status:'uncertain_previous_insert_hold'});continue}
    if(now<cooldown){result.videos.push({...entry,status:'rate_limit_cooldown',retry_not_before:new Date(cooldown).toISOString()});continue}
    db.set(k,'pending')
    try{
      const p=await data(YT+'playlistItems?part=snippet',jsonPost({snippet:{playlistId:playlist,resourceId:{kind:'youtube#video',videoId:row.remote}}},headers))
      check(validID(p.id)&&p.snippet?.playlistId===playlist&&p.snippet?.resourceId?.videoId===row.remote)
      db.set(k,p.id);result.videos.push({...entry,status:'inserted'})
    }catch(e){
      const limited=rateLimited(k,e)
      result.videos.push({...entry,status:limited?'rate_limit_cooldown':'insert_unconfirmed_hold',http:e.status||null,...(limited?{retry_not_before:new Date(cooldown).toISOString()}: {})})
      break
    }
  }
  result.status=result.playlists.length===series.length&&result.playlists.every(p=>['existing','created'].includes(p.status))&&result.videos.every(v=>['existing','inserted'].includes(v.status))?'ok':'partial'
  return result
}
