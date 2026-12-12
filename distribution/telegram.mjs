import {check,conflict,hash,nonce,tag} from './state.mjs'
import {data,jsonPost} from './oauth.mjs'
import {fbRoute,object,verified} from './delivery.mjs'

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
const status=j=>labels[j.p]+' · '+(j.receipt&&j.state==='poll'?'đã nhận, đang xử lý':state[j.state])+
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
    if(field==='video')f.set('supports_streaming','true')
    f.set(field,await o.blob(),m.episode+(photo?'.jpg':'.mp4'))
    return telegram(this.e,photo?'sendPhoto':doc?'sendDocument':'sendVideo',f)
  }
  async watch(v){
    const role=v.m.media.review?'review':'master',k='clip:'+v.id
    if(this.db.get(k))return telegram(this.e,'sendVideo',{chat_id:this.chat,video:this.db.get(k),caption:v.m.title})
    const r=await this.file(v,role,v.m.title+(role==='review'?' · bản xem nhẹ':''))
    if(r.video?.file_id)this.db.set(k,r.video.file_id)
    return r
  }
  async card(v){
    const m=v.m,jobs=this.db.jobs(v.id),b=(label,op,...args)=>button(label,op,v.id,v.rev,...args)
    const rows=[[b('▶ Xem clip','watch'),b('Tiêu đề & bìa','copy')]]
    if(!v.a){
      if(v.off)rows.push([b('Khôi phục','restore')])
      else {
        if(!v.newer)rows.push([b('Đăng clip','confirm')])
        rows.push([b('Bỏ video','drop')])
      }
    }
    for(const j of jobs){
      if(j.p==='tt'&&j.state==='manual')rows.push([b('Tôi đã đăng TikTok','mark')])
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
      return this.send('Cục Lạ Studio · Kho video'+(query?'\nTìm “'+query+'”':'')+'\nĐã đăng gồm cả video đã được nền tảng nhận. Xem quyền hiển thị ở từng clip.',rows)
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
  async confirm(v,field,value,token){
    const {db,e}=this,acc=targets(db,e,v.m)
    check(Object.keys(acc).length,'Chỉ xem thử. Dùng /status để kiểm tra kết nối.')
    let opts={...v.m.disclosures,owner:e.TELEGRAM_OWNER_USER_ID,accounts:acc,sha:v.sha,
      digest:await hash(v.manifest),privacy:e.RELEASE_MODE==='private'?'private':null}
    if(field){
      conflict(v.d?.nonce===token && v.d.expires>Date.now() && JSON.stringify(v.d.accounts)===JSON.stringify(acc))
      opts={...v.d}
      if(field==='privacy'){
        check(e.RELEASE_MODE==='live'&&['private','unlisted','public'].includes(value))
        opts.privacy=value
      }else{
        check(['kids','synthetic','rights','commercial'].includes(field)&&['0','1'].includes(value))
        opts[field]=value==='1'
      }
    }
    const d=db.draft(v.id,v.rev,opts),c=v.m.captions
    const lines=['Xác nhận đích đăng · v'+v.version+' · '+v.sha.slice(0,12)]
    if(this.e.MEDIA.used)lines.push('Kho đã dùng '+Math.ceil(this.e.MEDIA.used()/1000000)+' / 800 MB')
    for(const p of ['fb','yt','tt']){
      const a=acc[p]
      lines.push('\n'+labels[p]+' · '+(!a?'bỏ qua':a==='manual'?'đăng tay':a.name+' ('+a.id+') · '+
        (p==='fb'?fbRoute(v.m)+' công khai':p==='tt'?'chỉ chuyển vào hộp thư, đăng tay':d.privacy||'chọn quyền hiển thị')))
      if(a)lines.push(p==='fb'?c.fb:p==='yt'?c.yt_title+'\n'+c.yt_desc:c.tiktok)
    }
    const rows=[],b=(name,...args)=>button(name,'set',v.id,v.rev,d.nonce,...args)
    if(acc.yt&&e.RELEASE_MODE==='live')rows.push(['private','unlisted','public'].map((x,i)=>b(['Riêng tư','Ẩn link','Công khai'][i],'privacy',x)))
    for(const [k,title] of [['kids','Dành cho trẻ em'],['synthetic','Mô phỏng chân thực cần nhãn AI'],['commercial','Nội dung thương mại'],['rights','Đã kiểm tra quyền nhạc, hình và nghe duyệt']]){
      if(k==='kids'&&!acc.yt)continue
      lines.push(title+' · '+yn(d[k]))
      rows.push([b(title+' ✓',k,1),b('Không',k,0)])
    }
    if(d.commercial || (d.synthetic&&acc.fb))lines.push('Cần xử lý nhãn bổ sung trên nền tảng. Tạm khóa gửi.')
    else if(d.rights && d.synthetic!==null && d.commercial===false && (!acc.yt||(d.privacy&&d.kids!==null)))
      rows.push([button('✅ Xác nhận gửi các đích trên','yes',v.id,v.rev,d.nonce)])
    rows.push([button('Hủy','cancel',v.id,v.rev,d.nonce)])
    return this.send(lines.join('\n'),rows)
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
      return this.send('/khovideo hoặc /khovideo khủng long để tìm. /status để kết nối. Xem clip → Đăng clip → xác nhận từng thông tin. TikTok cần đăng trong ứng dụng.',[[home()]])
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
    if(op==='confirm'){await ready();return this.confirm(v)}
    if(op==='set')return this.confirm(v,field,value,token)
    if(op==='cancel'){
      conflict(v.d?.nonce===token)
      db.q('UPDATE videos SET draft=NULL WHERE id=?',id)
      return this.send('Đã hủy xác nhận.',[[home()]])
    }
    if(op==='yes'){
      await ready()
      conflict(v.d?.digest===await hash(v.manifest))
      db.approve(id,rev,token,this.e.TELEGRAM_OWNER_USER_ID,u.update_id,true,targets(db,this.e,v.m))
      return this.send('Đã duyệt. Đang xử lý từng kênh.',[[button('Trạng thái','open',id)]])
    }
    if(op==='retry'){
      check(['fb','yt','tt'].includes(token)&&v.a?.accounts[token])
      db.retry(id+'-'+token)
      return this.send('Đã xếp lại riêng '+labels[token])
    }
    if(op==='mark')return this.send('Xác nhận đã tự đăng công khai trên TikTok?',[[button('Đã đăng công khai','done',id,rev),home()]])
    if(op==='done'){db.manual(id,rev);return this.card(db.video(id))}
    check(false)
  }
  copyTT(v){
    const text=v.m.captions.tiktok
    return this.send(text,[[{text:'Sao chép tiêu đề TikTok',copy_text:{text}}],[button('Chi tiết','open',v.id)]])
  }
  async notify(j){
    const v=this.db.video(j.vid)
    await this.send(v.m.title+'\n'+status(j)+(j.p==='yt'&&j.receipt?'\nhttps://youtu.be/'+j.remote:''),
      [[button('Chi tiết','open',v.id)]])
    if(j.p==='tt'&&j.state==='manual'){
      if(!j.remote){
        if(v.m.media.master.size_bytes<=23500000)await this.watch(v)
        else await this.send('Dùng bản master trong gói GitHub, bản xem nhẹ chỉ để duyệt.')
      }
      await this.send(j.phase==='SEND_TO_USER_INBOX'?'Mở thông báo TikTok, chọn bìa và hoàn tất đăng.':j.phase==='PUBLISH_COMPLETE'?'TikTok báo đã đăng. Kiểm tra quyền hiển thị trước khi xác nhận.':'TikTok chưa kết nối. Đăng tay rồi xác nhận ở Chi tiết.')
      await this.copyTT(v)
    }
  }
}
