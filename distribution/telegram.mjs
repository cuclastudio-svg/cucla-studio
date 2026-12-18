import {check,conflict,hash,nonce,tag} from './state.mjs'
import {data,jsonPost} from './oauth.mjs'
import {fbRoute,object,verified} from './delivery.mjs'

const ttLabel='TikTok · Trước khi đăng, mở Tùy chọn khác và bật “Nội dung do AI tạo”.'
const buckets=['Chưa đăng','Đã đăng','Đã bỏ']
const labels={fb:'Facebook',yt:'YouTube',tt:'TikTok',review:'Telegram'}
const state={pending:'chờ gửi',inflight:'đang gửi',poll:'đang kiểm tra',public:'đã công khai',
  private:'riêng tư',unlisted:'không công khai',manual:'cần hoàn tất trong TikTok',confirmed:'chủ kênh xác nhận',
  unknown:'chưa rõ kết quả, khóa gửi lại',failed:'cần kiểm tra',sent:'đã gửi',skipped:'đã bỏ qua'}
const button=(text,...args)=>{
  const callback_data=args.join(':')
  check(new TextEncoder().encode(callback_data).length<=64)
  return {text,callback_data}
}
const home=()=>button('Kho video','home')
const yn=v=>v==null?'chưa chọn':v?'có':'không'
const status=j=>labels[j.p]+' · '+(j.p==='tt'&&j.state==='manual'&&j.phase==='SEND_TO_USER_INBOX'?'đã gửi Inbox · chưa công khai':j.p==='tt'&&j.state==='manual'&&j.phase==='PUBLISH_COMPLETE'?'TikTok báo đã đăng · kiểm tra hiển thị':j.receipt&&j.state==='poll'?'đã nhận, đang xử lý':state[j.state])+
  (j.remote&&j.p!=='review'?' · '+j.remote:'')+(j.error?' · '+j.error:'')
export function owner(e,u){
  const q=u.callback_query,m=q?.message||u.message
  return !!(e.TELEGRAM_OWNER_USER_ID && e.TELEGRAM_REVIEW_CHAT_ID && m?.chat?.type==='private' &&
    String(m.chat.id)===e.TELEGRAM_REVIEW_CHAT_ID && String((q||m).from?.id)===e.TELEGRAM_OWNER_USER_ID &&
    Number.isSafeInteger(u.update_id))
}
export async function telegram(e,method,body){
  const r=await data('https://api.telegram.org/bot'+e.TELEGRAM_BOT_TOKEN+'/'+method,
    body instanceof FormData?{method:'POST',body}:jsonPost(body))
  check(r.ok,'Telegram từ chối')
  return r.result
}
export function targets(db,e,m){
  const accounts={}
  for(const p of ['fb','yt','tt']){
    const a=JSON.parse(db.get('account:'+p))
    if(a && !db.get('invalid:'+p) && (e.RELEASE_MODE==='live'||(p==='yt'&&e.RELEASE_MODE==='private'))){
      if(p==='fb' && fbRoute(m)==='Video Page' && m.media.master.size_bytes>25000000)continue
      if(p==='tt' && m.duration>600)continue
      accounts[p]=a
    }
  }
  if(!accounts.tt && e.RELEASE_MODE==='live')accounts.tt='manual'
  return accounts
}
// A draft may target any nonempty subset of current eligible accounts.
// Always reconstruct the selected accounts from live eligibility at approval.
export function selectedTargets(available,selected){
  check(Array.isArray(selected)&&new Set(selected).size===selected.length&&selected.every(p=>['fb','yt','tt'].includes(p)&&Object.hasOwn(available,p)),'Kênh không còn khả dụng. Chọn lại.')
  return Object.fromEntries(['fb','yt','tt'].filter(p=>selected.includes(p)).map(p=>[p,available[p]]))
}
export class Bot {
  constructor(db,auth,e){this.db=db;this.auth=auth;this.e=e;this.chat=e.TELEGRAM_REVIEW_CHAT_ID}
  send(text,rows=[]){
    return telegram(this.e,'sendMessage',{chat_id:this.chat,text,link_preview_options:{is_disabled:true},
      ...(rows.length?{reply_markup:{inline_keyboard:rows}}:{})})
  }
  async file(v,role,caption,rows=[]){
    const m=v.m,a=m.media[role]
    const o=await object(this.e.MEDIA,a)
    const photo=role==='thumbnail',doc=role==='master'&&m.media.review
    const field=photo?'photo':doc?'document':'video'
    const f=new FormData()
    f.set('chat_id',this.chat)
    f.set('caption',caption)
    if(rows.length)f.set('reply_markup',JSON.stringify({inline_keyboard:rows}))
    if(field==='video'){
      f.set('supports_streaming','true')
      f.set('width',role==='review'?'540':'1080')
      f.set('height',role==='review'?'960':'1920')
      f.set('duration',String(Math.floor(m.duration)))
    }
    const blob=await o.blob()
    f.set(field,blob.slice(0,blob.size,photo?'image/jpeg':'video/mp4'),m.episode+(photo?'.jpg':'.mp4'))
    return telegram(this.e,photo?'sendPhoto':doc?'sendDocument':'sendVideo',f)
  }
  async watch(v){
    const role=v.m.media.review?'review':'master'
    const key='portrait:'+v.id
    const cached=this.db.get(key)
    const result=cached
      ? await telegram(this.e,'sendVideo',{chat_id:this.chat,video:cached,caption:v.m.title})
      : await this.file(v,role,v.m.title)
    const video=result.video
    if(!video?.width || video.width*16!==video.height*9){
      if(cached)this.db.q('DELETE FROM meta WHERE k=?',key)
      return this.original(v)
    }
    if(!cached && video.file_id)this.db.set(key,video.file_id)
    return result
  }
  async original(v){
    // Telegram's player can crop the preview. A document preserves master bytes.
    const m=v.m
    check(m.media.master.size_bytes<=23500000,'Video gốc quá lớn để gửi qua bot. Tải từ GitHub artifact.')
    const f=new FormData()
    f.set('chat_id',this.chat)
    f.set('caption',m.title+' · file gốc 1080×1920, không cắt khung')
    f.set('document',await (await object(this.e.MEDIA,m.media.master)).blob(),m.episode+'-original.mp4')
    return telegram(this.e,'sendDocument',f)
  }
  async card(v){
    const m=v.m,jobs=this.db.jobs(v.id),b=(label,op,...args)=>button(label,op,v.id,v.rev,...args)
    const rows=[[b('▶ Xem clip','watch'),b('Tiêu đề & bìa','copy')]]
    if(m.media.master.size_bytes<=23500000)rows.push([b('Tải video gốc đủ khung','original')])
    if(!v.a){
      if(v.off)rows.push([b('Khôi phục','restore')])
      else {
        if(!v.newer)rows.push([b('Đăng','confirm')])
        rows.push([b('Bỏ video','drop')])
      }
    }
    for(const j of jobs){
      if(j.p!=='review'&&['failed','unknown'].includes(j.state)&&(j.remote||['ready','session'].includes(j.phase)))
        rows.push([b('Kiểm tra lại '+labels[j.p],'retry',j.p)])
    }
    rows.push([home()])
    const caption=[m.title+' · v'+v.version+' · '+v.id,buckets[v.bucket]+(v.newer?' · đã có bản mới':''),
      ...jobs.filter(j=>j.p!=='review').map(status),m.captions.tiktok].join('\n')
    if(!await this.e.MEDIA.head(m.media.thumbnail.object_key))return this.send('Thiếu bìa. '+caption,rows)
    return this.file(v,'thumbnail',caption,rows)
  }
  async menu(bucket=-1,offset=0,query=''){
    const list=this.db.list(query),rows=[]
    if(bucket===-1){
      buckets.forEach((name,i)=>rows.push([button(name+' ('+list.filter(x=>x.bucket===i).length+')','list',i,0)]))
      if(query)rows.push([home()])
      return this.send('Cục Lạ Studio · Kho video'+(query?'\nTìm “'+query+'”':'')+'\nTikTok Inbox được tính vào kho Đã đăng sau khi nhận thành công.',rows)
    }
    const matching=list.filter(x=>x.bucket===bucket)
    for(const x of matching.slice(offset,offset+8))
      rows.push([button((x.newer?'Cũ · ':'')+x.title.slice(0,42)+' · v'+x.version,'open',x.id)])
    if(offset)rows.push([button('← Trước','list',bucket,offset-8)])
    if(offset+8<matching.length)rows.push([button('Tiếp →','list',bucket,offset+8)])
    rows.push([home()])
    return this.send(buckets[bucket]+' · '+matching.length,rows)
  }
  async setup(){
    const rows=[],lines=['Chế độ '+this.e.RELEASE_MODE]
    if(this.e.MEDIA.used)lines.push('Kho đã dùng '+Math.ceil(this.e.MEDIA.used()/1000000)+' / 800 MB')
    for(const p of ['fb','yt','tt']){
      const a=JSON.parse(this.db.get('account:'+p))
      let msg=this.db.get('invalid:'+p)?'cần cấp lại quyền':a?a.name+' · '+a.id:'chưa kết nối'
      try{this.auth.config(p);rows.push([button('Kết nối '+labels[p],'link',p)])}
      catch{msg+=' · thiếu cấu hình ứng dụng'}
      lines.push(labels[p]+' · '+msg)
    }
    return this.send(lines.join('\n'),[...rows,[home()]])
  }
  // Owner's standing settings for the non-commercial, stylized science channel.
  // A single press of Đăng approves this exact master and queues all connected destinations.
  async publish(v,event){
    const {db,e}=this,accounts=targets(db,e,v.m)
    check(e.RELEASE_MODE==='live','Chưa mở quyền đăng. Dùng /status.')
    check(['fb','yt','tt'].every(p=>accounts[p]?.id),'Chưa đủ ba kênh hoặc có kênh hết quyền. Dùng /status.')
    const m=v.m,flags=m.disclosures
    check(flags.commercial!==true&&flags.synthetic!==true&&flags.kids!==true,
      'Video có nhãn đặc biệt, cần kiểm tra trước khi đăng.')
    // The act of clicking Đăng is the owner's approval, including media rights.
    // FB flag means realistic synthetic content, not whether any AI was used.
    const d=db.draft(v.id,v.rev,{accounts,owner:e.TELEGRAM_OWNER_USER_ID,sha:v.sha,
      digest:await hash(v.manifest),rights:true,commercial:false,kids:false,synthetic:false,privacy:'public'})
    db.approve(v.id,v.rev,d.nonce,e.TELEGRAM_OWNER_USER_ID,event,true,accounts)
    return this.send('Đang đăng cả 3 kênh…',[[button('Trạng thái','open',v.id)]])
  }
  async handle(u){
    check(owner(this.e,u),'Sai chủ kênh',403)
    const db=this.db,q=u.callback_query
    if(!q){
      const [cmd,...rest]=(u.message.text||'').trim().split(/\s+/)
      if(cmd==='/status')return this.setup()
      if(cmd==='/khovideo'||cmd==='/start'){
        const query=rest.join(' ').slice(0,100)
        db.set('query',query)
        return this.menu(-1,0,query)
      }
      return this.send('/khovideo hoặc /khovideo khủng long để tìm. /status để kết nối. Xem clip → Đăng. TikTok nhận qua Inbox.',[[home()]])
    }
    const [op,id,r,token,field,value]=q.data.split(':'),rev=Number(r)
    if(op==='home'){db.set('query','');return this.menu()}
    if(op==='list')return this.menu(Number(id),rev,db.get('query')||'')
    if(op==='link')return this.send('Mở trong trình duyệt, đăng nhập đúng kênh. Liên kết dùng một lần trong 10 phút, không chuyển tiếp.',[[{text:'Cấp quyền '+labels[id],url:await this.auth.link(id)}]])
    const v=db.video(id)
    if(op==='open')return this.card(v)
    conflict(rev===v.rev)
    const ready=()=>verified(this.e.MEDIA,v.m)
    if(op==='watch')return this.watch(v)
    if(op==='original')return this.original(v)
    if(op==='copy'){
      const c=v.m.captions
      await this.send(c.fb+'\n\n'+c.yt_title+'\n'+c.yt_desc)
      const f=new FormData()
      f.set('chat_id',this.chat)
      f.set('document',await (await object(this.e.MEDIA,v.m.media.thumbnail)).blob(),'cucla.jpg')
      await telegram(this.e,'sendDocument',f)
      return this.copyTT(v)
    }
    if(op==='drop'||op==='restore')return this.card(db.edit(id,rev,op,op==='restore'&&await ready()))
    if(op==='confirm'){await ready();return this.publish(v,u.update_id)}
    if(['set','yes','cancel'].includes(op))return this.card(v)
    if(op==='retry'){
      check(['fb','yt','tt'].includes(token)&&v.a?.accounts[token])
      db.retry(id+'-'+token)
      return this.send('Đã xếp lại riêng '+labels[token])
    }
    if(op==='mark')return this.send('Đã bật nhãn “Nội dung do AI tạo” và đăng công khai trên TikTok?',[[button('Đã bật AI và đăng','done',id,rev),home()]])
    if(op==='done'){db.manual(id,rev);return this.card(db.video(id))}
    check(false)
  }
  copyTT(v){
    const text=v.m.captions.tiktok
    return this.send(ttLabel+'\n\n'+text,[[{text:'Sao chép tiêu đề TikTok',copy_text:{text}}],[button('Chi tiết','open',v.id)]])
  }
  async notify(j){
    const v=this.db.video(j.vid)
    const jobs=this.db.jobs(v.id).filter(x=>x.p!=='review')
    const done=x=>['public','private','unlisted','confirmed'].includes(x.state)
      || (x.p==='tt'&&x.state==='manual'&&x.remote&&['SEND_TO_USER_INBOX','PUBLISH_COMPLETE'].includes(x.phase))
    const complete=jobs.length===3&&jobs.every(done)
    const failed=['failed','unknown'].includes(j.state)
    if(!complete&&!failed)return
    // Claim a stable aggregate notification only after sending. Individual jobs
    // retain receipts; later alarms can safely recover without publishing twice.
    const key='post-summary:'+v.id
    if(complete&&this.db.get(key))return
    await this.send(v.m.title+'\n'+(complete?'✅ Đã đăng':'⚠️ Có kênh cần kiểm tra')+'\n'+jobs.map(status).join('\n'),
      [[button('Chi tiết','open',v.id)]])
    if(complete)this.db.set(key,'1')
  }
}
