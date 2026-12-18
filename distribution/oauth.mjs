import {check,nonce} from './state.mjs'

export const TT='https://open.tiktokapis.com/v2/'
export const YT='https://www.googleapis.com/youtube/v3/'
export const graph=e=>'https://graph.facebook.com/'+e.META_GRAPH_VERSION+'/'
export const bearer=t=>({Authorization:'Bearer '+t})
export const jsonPost=(data,headers={})=>({method:'POST',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify(data)})
export const form=data=>({method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','Cache-Control':'no-cache'},body:new URLSearchParams(data)})
function attachProvider(err,o={}){
  const raw=typeof o.error==='string'?o.error:o.error?.type||o.error?.code
  err.provider=typeof raw==='string'&&/^[a-z_]{1,40}$/.test(raw)?raw:'provider_error'
  if(Number.isSafeInteger(o.error?.code))err.providerCode=o.error.code
  if(Number.isSafeInteger(o.error?.error_subcode))err.providerSubcode=o.error.error_subcode
  err.logId=typeof o.log_id==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(o.log_id)?o.log_id:''
  return err
}
export async function request(url,opts={},pass=[]){
  const r=await fetch(url,{...opts,redirect:'manual',signal:AbortSignal.timeout(100000)})
  if(!r.ok&&!pass.includes(r.status)){
    const err=new Error('HTTP '+r.status)
    err.status=r.status
    err.retry=Number(r.headers.get('retry-after'))||0
    const detail=await r.clone().json().catch(()=>({}))
    throw attachProvider(err,detail)
  }
  return r
}
export async function data(url,opts){
  const r=await request(url,opts), o=await r.json()
  if(o.error && o.error.code!=='ok')throw attachProvider(new Error('provider'),o)
  return o
}
const enc=new TextEncoder()
const base=b=>btoa(String.fromCharCode(...new Uint8Array(b)))
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
export async function vault(e,key,value,open=false){
  const k=await crypto.subtle.importKey('raw',bytes(e.VAULT_KEY),'AES-GCM',false,['encrypt','decrypt'])
  const [iv,body]=open?value.split('.'): [base(crypto.getRandomValues(new Uint8Array(12)))]
  const params={name:'AES-GCM',iv:bytes(iv),additionalData:enc.encode(key)}
  if(open)return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt(params,k,bytes(body))))
  return iv+'.'+base(await crypto.subtle.encrypt(params,k,enc.encode(JSON.stringify(value))))
}
const providers={
  yt:['https://accounts.google.com/o/oauth2/v2/auth','https://oauth2.googleapis.com/token',
    'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly'],
  tt:['https://www.tiktok.com/v2/auth/authorize/',TT+'oauth/token/','video.upload,user.info.basic'],
  fb:['','','pages_show_list,pages_read_engagement,pages_manage_posts']
}
export function selectStudioPage(pages, env, linkedId) {
  const explicit = env.FB_PAGE_ID && env.FB_PAGE_ID !== env.FB_APP_ID
  const expected = explicit ? env.FB_PAGE_ID : linkedId
  const matches = pages.filter(page => expected
    ? page.id === expected
    : page.username?.toLowerCase() === 'cucla.studio')
  check(matches.length === 1 && /^\d+$/.test(matches[0].id),
    'Chọn Trang cucla.studio khi cấp quyền Facebook.')
  return matches[0]
}

export class Auth {
  constructor(db,e){this.db=db;this.e=e;this.refreshes=new Map()}
  config(p){
    const e=this.e
    check(Object.hasOwn(providers,p))
    const [url,token,scope]=providers[p]
    const id={yt:e.YT_CLIENT_ID,tt:e.TT_CLIENT_KEY,fb:e.FB_APP_ID}[p]
    const secret={yt:e.YT_CLIENT_SECRET,tt:e.TT_CLIENT_SECRET,fb:e.FB_APP_SECRET}[p]
    check(id&&secret&&(p!=='fb'||(/^v\d+\.0$/.test(e.META_GRAPH_VERSION)&&(!e.FB_PAGE_ID||/^\d+$/.test(e.FB_PAGE_ID)))),
      'Chưa cấu hình ứng dụng '+p)
    return {url:url||'https://www.facebook.com/'+e.META_GRAPH_VERSION+'/dialog/oauth',
      token:token||graph(e)+'oauth/access_token',scope,client:{[p==='tt'?'client_key':'client_id']:id},
      secret, redirect_uri:e.BASE_URL+'/oauth/'+p}
  }
  async link(p,analytics=false){
    check(!analytics||['tt','fb','yt'].includes(p))
    const {url,client,scope,redirect_uri}=this.config(p)
    const requested=analytics?scope+({tt:',video.list,user.info.stats',fb:',read_insights,pages_manage_engagement',yt:' https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/yt-analytics.readonly'}[p]):scope
    const state=nonce()+nonce(), verifier=nonce()+nonce()
    const params={...client,scope:requested,redirect_uri,response_type:'code',state}
    if(p==='fb'&&analytics)params.auth_type='rerequest'
    if(p==='yt')Object.assign(params,{access_type:'offline',prompt:'consent',code_challenge_method:'S256',
      code_challenge:base(await crypto.subtle.digest('SHA-256',enc.encode(verifier))).replaceAll('+','-').replaceAll('/','_').replace(/=+$/,'')})
    this.db.set('auth:'+p+':'+state,await vault(this.e,p,{state,verifier,analytics,expires:Date.now()+600000}))
    return url+'?'+new URLSearchParams(params)
  }
  async callback(p,url){
    const cfg=this.config(p),state=url.searchParams.get('state')||''
    check(/^[a-f0-9]{48}$/.test(state) && url.origin+url.pathname===cfg.redirect_uri,'OAuth',403)
    const k='auth:'+p+':'+state,raw=this.db.get(k)
    check(raw,'OAuth',403)
    const saved=await vault(this.e,p,raw,true), code=url.searchParams.get('code')
    check(saved.state===state&&saved.expires>Date.now()&&code&&this.db.get(k)===raw,'OAuth',403)
    this.db.set(k,'')
    const body={...cfg.client,client_secret:cfg.secret,redirect_uri:cfg.redirect_uri,code}
    if(p!=='fb')body.grant_type='authorization_code'
    if(p==='yt')body.code_verifier=saved.verifier
    let t=await data(cfg.token,form(body))
    check(t.access_token)
    let id,name
    if(p==='fb'){
      const long=await data(cfg.token,form({...cfg.client,client_secret:cfg.secret,grant_type:'fb_exchange_token',fb_exchange_token:t.access_token}))
      if(saved.analytics){
        const granted=await data(graph(this.e)+'me/permissions',{headers:bearer(long.access_token)})
        check(['pages_show_list','pages_read_engagement','pages_manage_posts','read_insights','pages_manage_engagement'].every(s=>granted.data?.some(x=>x.permission===s&&x.status==='granted')),'Facebook chưa cấp đủ quyền đăng và thống kê; không lưu token mới.')
      }
      const pages=await data(graph(this.e)+'me/accounts?fields=id,name,username,tasks,access_token&limit=100',{headers:bearer(long.access_token)})
      const page=selectStudioPage(pages.data,this.e,JSON.parse(this.db.get('account:fb'))?.id)
      check(page?.tasks?.includes('CREATE_CONTENT')&&page.access_token)
      id=page.id;name=page.name;t={access_token:page.access_token}
    }else if(p==='yt'){
      const channels=await data(YT+'channels?part=snippet&mine=true',{headers:bearer(t.access_token)})
      check(channels.items.length===1 && t.refresh_token && t.scope?.includes('youtube.upload'))
      id=channels.items[0].id;name=channels.items[0].snippet.title
      const linked=JSON.parse(this.db.get('account:yt')||'null')
      check(!linked||linked.id===id,'Kết nối lại đúng kênh YouTube hiện có.')
      check(!this.e.YT_CHANNEL_ID||this.e.YT_CHANNEL_ID===id)
      if(saved.analytics)check(cfg.scope.split(' ').concat(['https://www.googleapis.com/auth/youtube.force-ssl','https://www.googleapis.com/auth/yt-analytics.readonly']).every(x=>t.scope?.split(' ').includes(x)),'YouTube chưa cấp đủ quyền đăng, playlist và thống kê; không lưu token mới.')
    }else{
      check(t.refresh_token && t.scope?.split(',').includes('video.upload') && t.open_id)
      if(saved.analytics)check(['video.upload','user.info.basic','video.list','user.info.stats'].every(s=>t.scope.split(',').includes(s)),'TikTok chưa cấp đủ quyền upload và thống kê; không lưu token mới.')
      const info=await data(TT+'user/info/?fields=open_id,display_name',{headers:bearer(t.access_token)})
      id=t.open_id;name=info.data.user.display_name
      const linked=JSON.parse(this.db.get('account:tt')||'null')
      check(!linked||linked.id===id,'Kết nối lại đúng tài khoản TikTok hiện có.')
      check(info.data.user.open_id===id && (!this.e.TT_OPEN_ID||this.e.TT_OPEN_ID===id))
    }
    check(id && name)
    const account={id,name:String(name).replace(/[\r\n]/g,' ').slice(0,80)}
    await this.persist(p,t,account)
    return account
  }
  async persist(p,t,account){
    const enc=await vault(this.e,p,{...t,account,exp:Date.now()+(t.expires_in||3600)*1000})
    this.db.tx(()=>{
      this.db.set('token:'+p,enc)
      this.db.set('account:'+p,JSON.stringify(account))
      this.db.set('invalid:'+p,'')
    })
  }
  async hasScope(p,id,scope){
    const raw=this.db.get('token:'+p)
    if(!raw||this.db.get('invalid:'+p))return false
    try{
      const t=await vault(this.e,p,raw,true)
      return t.account?.id===id&&String(t.scope||'').split(/[ ,]+/).includes(scope)
    }catch{return false}
  }
  async access(p,id){
    if(!this.refreshes.has(p)){
      this.refreshes.set(p,this.refresh(p,id).finally(()=>this.refreshes.delete(p)))
    }
    const result=await this.refreshes.get(p)
    check(result.account.id===id)
    return result.access_token
  }
  async refresh(p,id){
    const k='token:'+p,raw=this.db.get(k)
    check(raw && !this.db.get('invalid:'+p),'Cần kết nối lại '+p)
    const t=await vault(this.e,p,raw,true)
    check(t.account.id===id,'Tài khoản đã đổi')
    if(p==='fb'||t.exp>Date.now()+120000)return t
    const cfg=this.config(p)
    try{
      const r=await data(cfg.token,form({...cfg.client,client_secret:cfg.secret,grant_type:'refresh_token',refresh_token:t.refresh_token}))
      check(r.access_token && (p!=='tt'||r.open_id===id) && this.db.get(k)===raw)
      const next={...t,...r,refresh_token:r.refresh_token||t.refresh_token}
      await this.persist(p,next,t.account)
      return next
    }catch(err){
      if(err.status===400||err.status===401)this.db.set('invalid:'+p,'1')
      throw err
    }
  }
}
