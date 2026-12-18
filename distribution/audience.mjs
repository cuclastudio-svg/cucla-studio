import {YT,TT,graph,bearer,data,jsonPost} from './oauth.mjs'
const num=x=>((typeof x==='string'&&/^\d+$/.test(x))||(typeof x==='number'&&x>=0))&&Number.isSafeInteger(Number(x))?Number(x):null
async function tiktok(db,auth,result,now){
  const account=JSON.parse(db.get('account:tt')||'null')
  const out=result.tiktok={channel:null,public_videos:[],video_list_status:'unavailable',channel_status:'unavailable',coverage:'latest 20 public videos; no assumed episode match'}
  if(!account||db.get('invalid:tt')){result.platforms.tt='not_connected';return}
  let token
  try{token=await auth.access('tt',account.id)}catch{result.platforms.tt='read_unavailable';return}
  try{
    const r=await data(TT+'user/info/?fields=open_id,follower_count,following_count,likes_count,video_count',{headers:bearer(token)})
    const u=r.data?.user
    if(u?.open_id!==account.id)throw Error('account mismatch')
    out.channel={followers:num(u.follower_count),following:num(u.following_count),likes:num(u.likes_count),video_count:num(u.video_count)}
    out.channel_status='ok'
  }catch{out.channel_status='read_unavailable_or_scope_missing'}
  try{
    const fields='id,create_time,title,view_count,like_count,comment_count,share_count'
    const r=await data(TT+'video/list/?fields='+fields,jsonPost({max_count:20},bearer(token)))
    for(const v of (r.data?.videos||[]).slice(0,20)){
      if(typeof v.id!=='string'||!/^\d{10,30}$/.test(v.id)||!Number.isSafeInteger(v.create_time)||v.create_time<=0||v.create_time*1000>now)continue
      out.public_videos.push({video_id:v.id,title:typeof v.title==='string'?v.title.slice(0,150):'',published_at:new Date(v.create_time*1000).toISOString(),views:num(v.view_count),likes:num(v.like_count),comments:num(v.comment_count),shares:num(v.share_count),episode_match:null})
    }
    out.video_list_status='ok'
    out.has_more=r.data?.has_more===true
  }catch{out.video_list_status='read_unavailable_or_scope_missing'}
  result.platforms.tt=out.channel_status==='ok'&&out.video_list_status==='ok'?'ok':out.channel_status==='ok'||out.video_list_status==='ok'?'partial':'read_unavailable_or_scope_missing'
}

function safeDiagnostic(e){
  return {status:'api_error',http:Number.isSafeInteger(e.status)?e.status:null,code:Number.isSafeInteger(e.providerCode)?e.providerCode:null,subcode:Number.isSafeInteger(e.providerSubcode)?e.providerSubcode:null}
}
async function facebook(db,auth,result,now){
  const account=JSON.parse(db.get('account:fb')||'null')
  if(!account||db.get('invalid:fb')){result.platforms.fb='not_connected';return}
  const rows=db.q("SELECT v.episode,v.version,v.sha,v.approval,v.manifest,j.remote FROM videos v JOIN jobs j ON j.vid=v.id WHERE j.p='fb' AND j.state='public' AND j.receipt IS NOT NULL AND j.remote IS NOT NULL ORDER BY v.created DESC LIMIT 12")
    .filter(r=>JSON.parse(r.approval||'null')?.accounts?.fb?.id===account.id&&/^\d+$/.test(r.remote))
  if(!rows.length){result.platforms.fb='no_verified_public_videos';return}
  try{
    const token=await auth.access('fb',account.id),g=graph(auth.e),headers=bearer(token)
    const me=await data(g+'me?fields=id',{headers})
    if(String(me.id)!==account.id)throw Error('page mismatch')
    const read=async row=>{
      try{
        const meta=await data(g+row.remote+'?fields=id,published,created_time',{headers})
        if(String(meta.id)!==row.remote||meta.published!==true||!Number.isFinite(Date.parse(meta.created_time))||Date.parse(meta.created_time)>now)return null
        const duration=JSON.parse(row.manifest).duration
        // Upload route is a hint, not proof of how Meta classified the video.
        const groups=duration>=3&&duration<=90?
          [['fb_reels_total_plays','post_video_avg_time_watched'],['total_video_views','total_video_avg_time_watched']]:
          [['total_video_views','total_video_avg_time_watched'],['fb_reels_total_plays','post_video_avg_time_watched']]
        const diagnostics={}
        const query=async name=>{
          try{
            const r=await data(g+row.remote+'/video_insights?'+new URLSearchParams({metric:name,period:'lifetime'}),{headers})
            const item=r.data?.find(x=>x.name===name&&x.period==='lifetime')
            const value=item?.values?.[0]?.value
            const v=typeof value==='number'&&Number.isFinite(value)&&value>=0?value:num(value)
            diagnostics[name]={status:v===null?'no_value':'ok'}
            return v
          }catch(e){diagnostics[name]=safeDiagnostic(e);return null}
        }
        let [views,avg]=groups[0], [count,watch]=await Promise.all([views,avg].map(query))
        // Fall back only for missing values, preserving metric semantics.
        // No additional requests after an explicit permission/token/rate-limit error.
        const blocked=x=>[190,200,283,80001,4,17,32].includes(x?.code)||x?.http===429
        if(count===null&&!blocked(diagnostics[views])){
          const alt=groups[1][0],v=await query(alt)
          if(v!==null){views=alt;count=v}
        }
        if(watch===null&&!blocked(diagnostics[avg])){
          const alt=groups[1][1],v=await query(alt)
          if(v!==null){avg=alt;watch=v}
        }
        return {platform:'fb',episode:row.episode,version:row.version,master_sha256:row.sha,published_at:meta.created_time,views:num(count),view_metric:views,average_watch_ms:watch,watch_metric:avg,likes:null,comments:null,insight_diagnostics:diagnostics}
      }catch{return null}
    }
    for(let i=0;i<rows.length;i+=3){
      for(const item of await Promise.all(rows.slice(i,i+3).map(read)))if(item)result.videos.push(item)
    }
    const fb=result.videos.filter(v=>v.platform==='fb')
    result.platforms.fb=fb.some(v=>v.views!==null||v.average_watch_ms!==null)?'ok':fb.length?'metrics_unavailable_or_scope_missing':'read_unavailable_or_scope_missing'
  }catch{result.platforms.fb='read_unavailable_or_scope_missing'}
}

export function pacificDate(value){
  const parts=new Intl.DateTimeFormat('en-US',{timeZone:'America/Los_Angeles',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date(value))
  const d=Object.fromEntries(parts.map(x=>[x.type,x.value]))
  return d.year+'-'+d.month+'-'+d.day
}
async function youtubeRetention(auth,account,token,row,now){
  const end=pacificDate(now)
  const start=pacificDate(row.published_at)
  const base={ids:'channel==MINE',startDate:start,endDate:end,filters:'video=='+row.remote}
  const query=async params=>data('https://youtubeanalytics.googleapis.com/v2/reports?'+new URLSearchParams({...base,...params}),{headers:bearer(token)})
  const result={status:'no_data',start_date:start,end_date:end,average_view_seconds:null,average_view_percentage:null,retention:[]}
  try{
    const r=await query({metrics:'averageViewDuration,averageViewPercentage'})
    if(r.columnHeaders?.map(x=>x.name).join(',')==='averageViewDuration,averageViewPercentage'&&r.rows?.[0]){
      const [a,b]=r.rows[0]
      if(Number.isFinite(a)&&a>=0)result.average_view_seconds=a
      if(Number.isFinite(b)&&b>=0)result.average_view_percentage=b
    }
  }catch(e){result.summary_error=safeDiagnostic(e)}
  try{
    const r=await query({dimensions:'elapsedVideoTimeRatio',metrics:'audienceWatchRatio,relativeRetentionPerformance',sort:'elapsedVideoTimeRatio'})
    if(r.columnHeaders?.map(x=>x.name).join(',')==='elapsedVideoTimeRatio,audienceWatchRatio,relativeRetentionPerformance'){
      result.retention=(r.rows||[]).filter(x=>x.length===3&&x.every(Number.isFinite)&&x[0]>=0&&x[0]<=1&&x[1]>=0).map(([fraction,watch_ratio,relative])=>({fraction,watch_ratio,relative}))
    }
  }catch(e){result.retention_error=safeDiagnostic(e)}
  result.status=result.retention.length?'ok':result.average_view_seconds!==null||result.average_view_percentage!==null?'summary_only':result.summary_error||result.retention_error?'unavailable':'no_data'
  return result
}

export async function audience(db,auth,now=Date.now()){
  const account=JSON.parse(db.get('account:yt')||'null')
  const result={schema:1,observed_at:new Date(now).toISOString(),platforms:{yt:'unavailable',fb:'needs_insights_permission',tt:'needs_video_list_permission'},videos:[]}
  await tiktok(db,auth,result,now)
  await facebook(db,auth,result,now)
  if(!account||db.get('invalid:yt'))return result
  const rows=db.q("SELECT v.episode,v.version,v.sha,v.approval,j.remote FROM videos v JOIN jobs j ON j.vid=v.id WHERE j.p='yt' AND j.state='public' AND j.receipt IS NOT NULL AND j.remote IS NOT NULL ORDER BY v.created DESC LIMIT 50")
    .filter(r=>JSON.parse(r.approval||'null')?.accounts?.yt?.id===account.id&&/^[A-Za-z0-9_-]{11}$/.test(r.remote))
  if(!rows.length){result.platforms.yt='no_verified_public_videos';return result}
  try{
    const token=await auth.access('yt',account.id)
    const ids=[...new Set(rows.map(r=>r.remote))]
    const r=await data(YT+'videos?'+new URLSearchParams({part:'snippet,status,statistics',id:ids.join(',')}),{headers:bearer(token)})
    const items=new Map((r.items||[]).filter(x=>x.snippet?.channelId===account.id&&x.status?.privacyStatus==='public').map(x=>[x.id,x]))
    const expanded=await auth.hasScope('yt',account.id,'https://www.googleapis.com/auth/yt-analytics.readonly')
    result.youtube_analytics={scope_granted:expanded,status:expanded?'no_data':'scope_missing'}
    result.youtube_playlist_scope=await auth.hasScope('yt',account.id,'https://www.googleapis.com/auth/youtube.force-ssl')
    let analyticsCount=0
    for(const row of rows){
      const x=items.get(row.remote),date=x?.snippet?.publishedAt
      if(!x||!date||!Number.isFinite(Date.parse(date))||Date.parse(date)>now)continue
      const item={platform:'yt',episode:row.episode,version:row.version,master_sha256:row.sha,
        published_at:date,views:num(x.statistics?.viewCount),likes:num(x.statistics?.likeCount),comments:num(x.statistics?.commentCount)}
      // Bound daily API cost. New uploads may have no processed data yet.
      if(expanded&&analyticsCount++<8)item.analytics=await youtubeRetention(auth,account,token,{...row,published_at:date},now)
      result.videos.push(item)
    }
    result.platforms.yt=result.videos.length?'ok':'no_matching_public_videos'
    if(expanded){const statuses=result.videos.filter(v=>v.analytics).map(v=>v.analytics.status);result.youtube_analytics.status=statuses.includes('ok')?'ok':statuses.includes('summary_only')?'summary_only':statuses.includes('unavailable')?'unavailable':'no_data'}
  }catch{result.platforms.yt='read_unavailable'}
  return result
}
