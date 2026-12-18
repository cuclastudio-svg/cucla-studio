import {wide,contract} from './wide.mjs'
export const tag = '#cuclastudio #whatif'
export const names = {master:'master.mp4',thumbnail:'thumb.jpg',subtitle:'caption.srt',qc:'qc.json',review:'review.mp4'}
export const repo = 'cuclastudio-svg/cucla-studio'
export const hex = b => Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('')
export const nonce = () => hex(crypto.getRandomValues(new Uint8Array(12)))
export const hash = async s => hex(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)))
export const norm = s=>s.normalize('NFD').replace(/\p{M}/gu,'').replace(/đ/gi,'d').toLowerCase()
export function check(ok,msg='Dữ liệu không hợp lệ',code=422) {
  if (!ok) throw Object.assign(new Error(msg),{safe:true,code})
}
export const conflict = ok=>check(ok,'Bản đã đổi hoặc đã được duyệt. Mở lại /khovideo.',409)
export function validate(m,key) {
  check(m.schema_version===1 && m.studio==='cucla' && m.qc_pass===true && m.review_only===true &&
    m.editorial==='HOLD' && m.artifact?.repo===repo && Number.isSafeInteger(m.artifact.run_id) &&
    m.artifact.run_id>0 && /^[a-f0-9]{40}$/.test(m.artifact.commit) && /^[\w-]{1,100}$/.test(m.artifact.name))
  check(/^[a-z0-9_-]{1,60}$/.test(m.episode) && Number.isInteger(m.version) && m.version>0 &&
    m.version<=999999 && m.sha256===m.media?.master?.sha256 && key===m.delivery_key &&
    key==='cucla-'+m.episode+'-v'+m.version+'-'+m.sha256.slice(0,24))
  check(typeof m.title==='string' && m.title.length>0 && m.title.length<=120 &&
    Number.isFinite(m.duration) && m.duration>0 && m.disclosures?.rights===false)
  const c=m.captions
  if(wide(m))contract(m)
  else {
  check(c && [c.fb,c.yt_desc,c.tiktok].every(s=>typeof s==='string' && s.endsWith('\n\n'+tag) &&
    s.length<650 && !s.slice(0,-tag.length).includes('#') && s.slice(0,-tag.length).trim()))
  check(c.tiktok.length<=256 && typeof c.yt_title==='string' && c.yt_title.trim() && c.yt_title.length<=100 &&
    !/[<>#]/.test(c.yt_title) && !/[<>]/.test(c.yt_desc) &&
    new Set([c.fb,c.yt_title,c.tiktok].map(s=>norm(s.split('#')[0].trim()))).size===3)
  }
  check(['master','thumbnail','subtitle','qc'].every(r=>m.media[r]))
  for (const [role,a] of Object.entries(m.media)) {
    check(Object.hasOwn(names,role) && /^[a-f0-9]{64}$/.test(a.sha256) &&
      a.object_key==='cucla/media/'+a.sha256+'/'+names[role] &&
      Number.isInteger(a.size_bytes) && a.size_bytes>0 &&
      a.size_bytes<=({master:wide(m)?2147483648:23500000,thumbnail:2000000,subtitle:1000000,qc:1500000,review:23500000})[role])
  }
  if(!wide(m))check(m.media.review ? m.media.review.parent===m.sha256 : m.media.master.size_bytes<=23500000)
}
export function verifyQC(q,m) {
  const t=q.technical
  if(wide(m)){
    check(q.status==='HOLD' && q.publish===false && t?.sha256===m.sha256 && t.decode_ok===true &&
      t.verified_restore===true && t.video_s===m.duration && t.fps==='30/1' && t.resolution.join('x')==='1920x1080' &&
      t.frames===Math.round(m.duration*30) && t.video==='h264' && t.audio==='aac','Sai master ngang')
    return
  }
  check(['HOLD','PASS'].includes(q.status) && q.publish===false && t?.sha256===m.sha256 &&
    t.decode_ok===true && Array.isArray(t.errors) && !t.errors.length && t.video_s===m.duration &&
    !t.hold && (t.status??'PASS')==='PASS' && t.video?.codec_name==='h264' && t.audio?.codec_name==='aac' &&
    t.resolution.join('x')==='1080x1920' && t.fps==='30/1' && t.decoded_frames===t.expected_frames &&
    t.checked_lead_frames===t.decoded_frames && t.decoded_frames>0 &&
    'decoded_audio_timing lead_coverage resolution streams frame_count fps duration sync faststart no_black no_freeze loudness true_peak'.split(' ').every(k=>t.checks[k]===true) &&
    Object.values(t.checks).every(v=>v===true),'Kiểm tra kỹ thuật chưa đạt')
}
const schema=[
  'CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT NOT NULL)',
  'CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,body TEXT,at INTEGER)',
  'CREATE TABLE IF NOT EXISTS videos(id TEXT PRIMARY KEY,episode TEXT,version INTEGER,sha TEXT UNIQUE,delivery TEXT UNIQUE,manifest TEXT,rev INTEGER DEFAULT 0,off INTEGER DEFAULT 0,approval TEXT,draft TEXT,created INTEGER,UNIQUE(episode,version))',
  'CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,vid TEXT REFERENCES videos(id),p TEXT,state TEXT,phase TEXT,lease TEXT,due INTEGER,n INTEGER DEFAULT 0,remote TEXT,session TEXT,receipt TEXT,notice TEXT,error TEXT,UNIQUE(vid,p))',
  'CREATE INDEX IF NOT EXISTS due_jobs ON jobs(state,due)',
  'CREATE VIEW IF NOT EXISTS library AS SELECT v.*,CASE WHEN off=1 THEN 2 WHEN EXISTS (SELECT 1 FROM jobs j WHERE j.vid=v.id AND j.receipt IS NOT NULL AND j.p IN (\'fb\',\'yt\',\'tt\')) THEN 1 ELSE 0 END bucket,EXISTS(SELECT 1 FROM videos n WHERE n.episode=v.episode AND n.version>v.version AND n.off=0) newer FROM videos v',
  'CREATE VIEW IF NOT EXISTS library_v2 AS SELECT v.*,CASE WHEN off=1 THEN 2 WHEN EXISTS (SELECT 1 FROM jobs j WHERE j.vid=v.id AND (j.receipt IS NOT NULL AND j.p IN (\'fb\',\'yt\',\'tt\') OR j.p=\'tt\' AND j.state=\'manual\' AND j.remote IS NOT NULL AND j.phase IN (\'SEND_TO_USER_INBOX\',\'PUBLISH_COMPLETE\'))) THEN 1 ELSE 0 END bucket,EXISTS(SELECT 1 FROM videos n WHERE n.episode=v.episode AND n.version>v.version AND n.off=0) newer FROM videos v'
]
export class Store {
  constructor(storage) {
    this.q=(s,...a)=>Array.from(storage.sql.exec(s,...a))
    this.tx=f=>storage.transactionSync(f)
    this.tx(()=>{for(const s of schema)this.q(s)
      check(['1',null].includes(this.get('schema')),'Schema mismatch')
      check(!this.get('auditOnly'),'Offline restore only')
      this.set('schema','1')
    })
  }
  get(k){return this.q('SELECT v FROM meta WHERE k=?',k)[0]?.v??null}
  set(k,v){this.q('INSERT OR REPLACE INTO meta VALUES(?,?)',k,v)}
  video(id){
    const v=this.q('SELECT * FROM library_v2 WHERE id=?',id)[0]
    check(v,'Không tìm thấy video',404)
    return {...v,m:JSON.parse(v.manifest),a:JSON.parse(v.approval),d:JSON.parse(v.draft)}
  }
  jobs(id){return this.q('SELECT * FROM jobs WHERE vid=?',id)}
  list(query=''){
    return this.q('SELECT id,bucket,version,newer,json_extract(manifest,\'$.title\') title FROM library_v2 ORDER BY created DESC,id').filter(r=>norm(r.title).includes(norm(query)))
  }
  add(id,p,state='pending'){
    this.q('INSERT INTO jobs(id,vid,p,state,phase,due) VALUES(?,?,?,?,?,?)',id+'-'+p,id,p,state,'ready',Date.now())
  }
  register(m,key,previousThumbnail=null){
    validate(m,key)
    return this.tx(()=>{
      const rows=this.q('SELECT * FROM videos WHERE delivery=? OR sha=? OR (episode=? AND version=?)',key,m.sha256,m.episode,m.version)
      if(rows.length){
        const r=rows[0],old=JSON.parse(r.manifest)
        const same=x=>JSON.stringify({...x,artifact:null})
        conflict(rows.length===1 && r.delivery===key)
        const review=this.jobs(r.id).find(j=>j.p==='review')
        if(same(old)===same(m))return {id:r.id,duplicate:true,review_state:review.state}

        // A review may replace its cover without duplicating its archived master.
        const withNewCover={...old,media:{...old.media,thumbnail:m.media.thumbnail}}
        conflict(wide(old) === wide(m) && previousThumbnail===old.media.thumbnail.sha256 &&
          same(withNewCover)===same(m) && !r.approval && !r.off && review.state==='sent')
        this.q('UPDATE videos SET manifest=?,rev=rev+1,draft=NULL WHERE id=?',JSON.stringify(withNewCover),r.id)
        this.q("UPDATE jobs SET state='pending',phase='ready',due=?,n=0,lease=NULL,remote=NULL,error=NULL WHERE id=?",
          Date.now(),review.id)
        return {id:r.id,duplicate:false,review_state:'pending'}
      }
      const id=m.sha256.slice(0,20)
      this.q('INSERT INTO videos(id,episode,version,sha,delivery,manifest,created) VALUES(?,?,?,?,?,?,?)',id,m.episode,m.version,m.sha256,key,JSON.stringify(m),Date.now())
      this.add(id,'review')
      return {id,duplicate:false,review_state:'pending'}
    })
  }
  edit(id,rev,op,ready=false){
    return this.tx(()=>{
      const v=this.video(id)
      conflict(v.rev===rev && !v.a && (op==='drop'?!v.off:op==='restore'&&v.off&&ready))
      this.q('UPDATE videos SET off=?,rev=rev+1,draft=NULL WHERE id=?',op==='drop'?1:0,id)
      return this.video(id)
    })
  }
  draft(id,rev,opts){
    return this.tx(()=>{
      const v=this.video(id)
      conflict(v.rev===rev && !v.a && !v.off && !v.newer)
      const d={...opts,rev,nonce:nonce().slice(0,16),expires:Date.now()+600000}
      this.q('UPDATE videos SET draft=? WHERE id=?',JSON.stringify(d),id)
      return d
    })
  }
  approve(id,rev,token,owner,event,ready,accounts){
    return this.tx(()=>{
      const v=this.video(id),d=v.d
      conflict(ready && !v.off && !v.newer && !v.a && v.rev===rev && d?.rev===rev &&
        d.nonce===token && d.expires>Date.now() && d.owner===owner &&
        JSON.stringify(d.accounts)===JSON.stringify(accounts) && d.sha===v.sha)
      check(d.rights===true && d.commercial===false && typeof d.synthetic==='boolean' &&
        (!accounts.yt || (typeof d.kids==='boolean' && ['private','unlisted','public'].includes(d.privacy))) &&
        (!accounts.fb || !d.synthetic) && Object.keys(accounts).length>0,'Cần kiểm tra quyền, nhãn và tài khoản')
      if(wide(v.m))check(d.privacy==='unlisted'&&accounts.yt?.id&&accounts.fb?.id&&!accounts.tt && d.pageLink===true)
      const approval={...d,event,at:Date.now(),captions:v.m.captions,media:v.m.media}
      this.q('UPDATE videos SET approval=?,draft=NULL,rev=rev+1 WHERE id=?',JSON.stringify(approval),id)
      for(const p of Object.keys(accounts)){
        check(['fb','yt','tt'].includes(p))
        if(wide(v.m)&&p==='fb')continue
        this.add(id,p,accounts[p]==='manual'?'manual':'pending')
      }
      return approval
    })
  }
  claim(id,now=Date.now()){
    return this.tx(()=>{
      const j=this.q("SELECT * FROM jobs WHERE id=? AND state IN ('pending','poll') AND due<=?",id,now)[0]
      if(!j)return null
      const v=this.video(j.vid)
      if(v.off || (j.p==='review' && v.a)){
        this.q("UPDATE jobs SET state='skipped' WHERE id=?",id)
        return null
      }
      check(j.p==='review'||v.a?.accounts[j.p])
      j.lease=nonce()
      this.q("UPDATE jobs SET state='inflight',lease=?,due=?,n=n+1 WHERE id=?",j.lease,now+300000,id)
      j.n++
      return j
    })
  }
  save(job,patch){
    return this.tx(()=>{
      const cur=this.q("SELECT * FROM jobs WHERE id=? AND lease=? AND state='inflight'",job.id,job.lease)[0]
      conflict(cur && (!cur.remote || !('remote' in patch) || cur.remote===patch.remote))
      const j={...cur,...patch}
      if(patch.receipt){
        check(j.remote && patch.receipt.id===j.remote && (j.p!=='tt'||patch.receipt.visibility==='owner-confirmed'))
        j.receipt=JSON.stringify(patch.receipt)
      } else j.receipt=cur.receipt
      this.q('UPDATE jobs SET state=?,phase=?,due=?,remote=?,session=?,receipt=?,error=?,notice=? WHERE id=?',
        j.state,j.phase,j.due,j.remote,j.session,j.receipt,j.error,j.notice,j.id)
      if(j.p==='yt' && patch.state==='unlisted' && wide(this.video(j.vid).m)){
        check(!j.error && patch.receipt?.id===j.remote)
        if(!this.jobs(j.vid).some(x=>x.p==='fb'))this.add(j.vid,'fb')
      }
      Object.assign(job,j)
    })
  }
  recover(now=Date.now()){
    for(const j of this.q("SELECT * FROM jobs WHERE state='inflight' AND due<=?",now)){
      const safe=j.phase==='ready' || j.phase==='session' || j.phase==='cover' || j.phase==='status'
      const state=j.n>=8?'failed':safe?'pending':j.remote&&j.p!=='review'?'poll':'unknown'
      this.save(j,{state,error:'Gián đoạn. Kiểm tra trạng thái trước khi gửi lại.',due:now})
    }
  }
  retry(id){
    const j=this.q('SELECT * FROM jobs WHERE id=?',id)[0]
    conflict(j && ['failed','unknown'].includes(j.state) && (j.phase==='ready'||j.remote||j.phase==='session'))
    const phase=j.p==='tt'&&j.remote&&!j.receipt&&j.phase==='upload'&&
      typeof j.error==='string'&&j.error.startsWith('Sai máy chủ tải lên')?'retry-host':j.phase
    this.q("UPDATE jobs SET state=?,phase=?,n=0,due=?,error=NULL,notice=NULL WHERE id=?",j.remote&&j.phase!=='cover'?'poll':'pending',phase,Date.now(),id)
  }
  restartTikTok(job){
    return this.tx(()=>{
      const cur=this.q("SELECT * FROM jobs WHERE id=? AND lease=? AND state='inflight'",job.id,job.lease)[0]
      conflict(cur?.p==='tt'&&cur.phase==='retry-host'&&cur.remote&&!cur.receipt)
      this.set('tt-abandoned:'+cur.id+':'+cur.remote,'1')
      this.q("UPDATE jobs SET state='pending',phase='ready',remote=NULL,session=NULL,lease=NULL,n=0,due=?,notice=NULL,error=NULL WHERE id=?",Date.now(),cur.id)
    })
  }
  manual(id,rev){
    this.tx(()=>{
      const v=this.video(id)
      conflict(v.rev===rev && v.a?.accounts.tt)
      const j=this.jobs(id).find(j=>j.p==='tt')
      conflict(j?.state==='manual'&&!j.receipt)
      const remote=j.remote||'owner-'+id
      this.q("UPDATE jobs SET remote=?,state='confirmed',receipt=?,notice=NULL WHERE id=?",remote,
        JSON.stringify({id:remote,visibility:'owner-confirmed',at:Date.now(),owner:v.a.owner}),j.id)
    })
  }
}
