import {Store,validate,check} from './state.mjs'
import {DatabaseSync} from 'node:sqlite'
import {readFileSync,writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'

// Recovery is deliberately isolated. No pending work can be replayed from a snapshot.
export const storage=db=>({
  sql:{exec:(s,...args)=>db.prepare(s).all(...args)},
  transactionSync(f){
    db.exec('BEGIN IMMEDIATE')
    try{const result=f(); db.exec('COMMIT');return result}
    catch(e){db.exec('ROLLBACK');throw e}
  }
})
export function restore(sql,dump){
  const db=new Store(storage(sql))
  db.tx(()=>{
    check(dump.schema===1&&!db.list().length&&!db.q('SELECT * FROM jobs').length)
    db.set('auditOnly','1')
    for(const v of dump.videos){
      const m=JSON.parse(v.manifest)
      validate(m,m.delivery_key)
      check(v.id===m.sha256.slice(0,20))
      db.q('INSERT INTO videos(id,episode,version,sha,delivery,manifest,rev,off,approval,created) VALUES(?,?,?,?,?,?,?,?,?,?)',
        v.id,m.episode,m.version,m.sha256,m.delivery_key,v.manifest,v.rev,v.off,v.approval,v.created)
    }
    for(const j of dump.jobs){
      check(j.id===j.vid+'-'+j.p&&(!j.receipt||JSON.parse(j.receipt).id===j.remote))
      db.q('INSERT INTO jobs(id,vid,p,state,phase,remote,receipt,n,due) VALUES(?,?,?,?,?,?,?,?,?)',
        j.id,j.vid,j.p,'frozen',j.phase,j.remote,j.receipt,j.n,j.due)
    }
  })
  return db
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const dump=JSON.parse(readFileSync(process.argv[2]))
  writeFileSync(process.argv[3],'',{flag:'wx',mode:0o600})
  const sql=new DatabaseSync(process.argv[3])
  restore(sql,dump)
  sql.close()
}
