// Long episodes only. Use the same owner checks, encrypted OAuth store and job leases as Shorts.
import {check,hex} from './state.mjs'
import {request,data,bearer,jsonPost,graph,YT} from './oauth.mjs'
export const wide=m=>m.kind==='longform'
export function contract(m){
  const a=m.archive,c=m.captions
  check(m.duration>=540 && m.duration<=1200 && m.privacy==='unlisted' &&
    m.preview>0 && Number.isSafeInteger(m.preview) && a?.sha256===m.sha256 &&
    a.size===m.media.master.size_bytes && a.verified===true && a.parts?.length>0 &&
    Array.isArray(a.parts) && a.parts.length<=128 && !m.media.review)
  let total=0
  for(const [i,p] of a.parts.entries()){
    check(p.offset===total && Number.isInteger(p.size) && p.size>0 && p.size<=16777216 &&
      (i===a.parts.length-1||p.size%262144===0) && /^[a-f0-9]{64}$/.test(p.sha256) &&
      /^[A-Za-z0-9_-]{12,512}$/.test(p.file))
    total+=p.size
  }
  check(total===a.size && Array.isArray(c.tags) && c.tags.length>0 && c.tags.every(x=>typeof x==='string'&&x.trim()&&!/[<>]/.test(x)) &&
    c.tags.join(',').length+2*c.tags.length<500 && typeof c.fb==='string' && c.fb.trim() && c.fb.length<1400 && !/https?:/i.test(c.fb) &&
    typeof c.yt_desc==='string' && c.yt_desc.trim() && new TextEncoder().encode(c.yt_desc).length<=5000 && !/[<>]/.test(c.yt_desc) &&
    typeof c.yt_title==='string' && c.yt_title.trim() && c.yt_title.length<=100 && !/[<>#]/.test(c.yt_title))
}
export async function slice(e,m,offset){
  const p=m.archive.parts.find(x=>offset>=x.offset&&offset<x.offset+x.size)
  check(p,'Vị trí tải lên không khớp')
  const key=e.TELEGRAM_BOT_TOKEN
  const file=await data('https://api.telegram.org/bot'+key+'/getFile',jsonPost({file_id:p.file}))
  const path=file.result?.file_path
  check(file.ok && file.result.file_size===p.size && /^documents\/[\w.-]+$/.test(path),'Thiếu phần video trong kho lưu trữ')
  const r=await request('https://api.telegram.org/file/bot'+key+'/'+path)
  const bytes=await r.arrayBuffer()
  check(bytes.byteLength===p.size && hex(await crypto.subtle.digest('SHA-256',bytes))===p.sha256,'Sai mã kiểm tra phần video')
  return new Uint8Array(bytes,offset-p.offset)
}
export async function verifyYT(t,a,id){
  const obj=await data(YT+'videos?part=status,snippet&id='+encodeURIComponent(id),{headers:bearer(t)})
  const item=obj.items?.[0]
  check(item?.id===id && item.snippet.channelId===a.accounts.yt.id && item.status.privacyStatus==='unlisted' &&
    item.status.uploadStatus==='processed','YouTube chưa xử lý xong hoặc sai quyền hiển thị')
}
export async function page(db,auth,e,j,m,t,a,save,file){
  const y=db.jobs(j.vid).find(row=>row.p==='yt')
  check(y?.state==='unlisted' && /^[\w-]{11}$/.test(y.remote) && !y.error && a.privacy==='unlisted' &&
    JSON.parse(db.get('account:yt'))?.id===a.accounts.yt.id,'Chưa xác minh YouTube')
  const pageId=a.accounts.fb.id
  check(/^\d+$/.test(pageId),'Sai Trang')
  if(j.remote){
    const post=await data(graph(e)+j.remote+'?fields=id,is_published,permalink_url',{headers:bearer(t)})
    check(post.id===j.remote && post.is_published===true,'Chưa xác nhận bài trên Trang')
    return save({state:'public',phase:'done',notice:null,error:null,receipt:{id:j.remote,visibility:'public',at:Date.now(),youtube:y.remote}})
  }
  check(j.phase==='ready','Cần đối soát bài Facebook trước khi gửi lại.')
  await verifyYT(await auth.access('yt',a.accounts.yt.id),a,y.remote)
  const form=new FormData()
  form.set('source',await file.blob(),'thumbnail.jpg')
  form.set('published','true')
  form.set('message',m.captions.fb+'\n\nXem trọn tập tại đây 👇\nhttps://www.youtube.com/watch?v='+y.remote)
  save({phase:'sending'})
  const r=await data(graph(e)+pageId+'/photos',{method:'POST',headers:bearer(t),body:form})
  check(typeof r.post_id==='string' && /^\d+_\d+$/.test(r.post_id) && r.post_id.startsWith(pageId+'_'),'Kiểm tra bài Facebook, chưa có mã bài. Không tự gửi lại.')
  save({phase:'status',remote:r.post_id,state:'poll',due:Date.now()+5000,notice:null,error:null})
}
