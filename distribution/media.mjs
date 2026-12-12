import {check,hex} from './state.mjs'

const chunk=512*1024
export const maxBytes=23500000
export class LocalMedia {
  constructor(db){
    this.db=db
    db.q('CREATE TABLE IF NOT EXISTS assets(k TEXT PRIMARY KEY,n INTEGER,h BLOB)')
    db.q('CREATE TABLE IF NOT EXISTS parts(k TEXT,i INTEGER,b BLOB,PRIMARY KEY(k,i))')
  }
  used(){return this.db.q('SELECT coalesce(sum(n),0) total FROM assets')[0].total}
  async head(k){
    const a=this.db.q('SELECT n,h FROM assets WHERE k=?',k)[0]
    return a?{size:a.n,checksums:{sha256:a.h}}:null
  }
  async put(k,body,opts={}){
    const audit=k.startsWith('cucla/audit/')
    const bytes=audit?new TextEncoder().encode(body).buffer:await new Response(body).arrayBuffer()
    const n=bytes.byteLength
    check(n>0&&n<=maxBytes,'Tệp quá lớn',413)
    const h=await crypto.subtle.digest('SHA-256',bytes)
    check(audit||hex(h)===opts.sha256,'Sai SHA',409)
    this.db.tx(()=>{
      if(this.db.q('SELECT 1 FROM assets WHERE k=?',k).length)return
      if(audit){
        for(const old of this.db.q("SELECT k FROM assets WHERE k LIKE 'cucla/audit/%' ORDER BY k DESC LIMIT -1 OFFSET 6")){
          this.db.q('DELETE FROM parts WHERE k=?',old.k)
          this.db.q('DELETE FROM assets WHERE k=?',old.k)
        }
      }
      check(this.used()+n<=(audit?840:800)*1000000,'Kho gần đầy. Dừng nhận tệp.',507)
      for(let i=0;i*chunk<n;i++)
        this.db.q('INSERT INTO parts VALUES(?,?,?)',k,i,bytes.slice(i*chunk,(i+1)*chunk))
      this.db.q('INSERT INTO assets VALUES(?,?,?)',k,n,h)
    })
    return this.head(k)
  }
  async get(k,opts={}){
    const a=await this.head(k)
    if(!a)return null
    const bytes=new Uint8Array(a.size)
    for(let i=0;i*chunk<a.size;i++){
      const part=this.db.q('SELECT b FROM parts WHERE k=? AND i=?',k,i)[0]
      check(part,'Thiếu dữ liệu')
      bytes.set(new Uint8Array(part.b),i*chunk)
    }
    check(hex(await crypto.subtle.digest('SHA-256',bytes))===hex(a.checksums.sha256),'Sai SHA')
    const r=opts.range
    const blob=new Blob([r?bytes.subarray(r.offset,r.offset+r.length):bytes])
    return {...a,body:blob.stream(),blob:async()=>blob,json:async()=>JSON.parse(await blob.text())}
  }
}
