"""Selective picture revision using a verified previously exported master.
No speech regeneration or re-encoding of untouched beats. Fail closed.
"""
import hashlib,json,math,subprocess,shutil
from pathlib import Path
import numpy as np
import autoalign, review26, continuity27, presence15
from tools import studio14

def run(*args):
    subprocess.run(list(map(str,args)),check=True)
def read(path):
    return json.loads(path.read_bytes())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def frames_hash(path):
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-an','-f','framemd5','-'])
    return [r.split(',')[-1].strip() for r in raw.decode().splitlines() if r and not r.startswith('#')]
def audio_hash(path):
    return subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:a:0','-f','hash','-hash','sha256','-']).decode().strip()
def fetch(data,work):
    rev=data['selective_revision']; root=work/'revision_source'
    root.mkdir(exist_ok=True)
    # gh uses repository-scoped Actions read token; source hash is pinned in story.
    run('gh','run','download',rev['base_run'],'-n','cucla-produce-'+str(rev['base_run']),'-D',root)
    def find(name):
        paths=list(root.rglob(name))
        if len(paths)!=1:raise ValueError('HOLD revision: missing/ambiguous '+name)
        return paths[0]
    master=find('Cucla-'+data['slug']+'.mp4')
    plan_path=find('plan.json');visual=read(find('visual.json'));qc=read(find('qc.json'))
    old=read(plan_path)
    if (sha(master)!=rev['base_master_sha256'] or visual['video_sha256']!=sha(master)
        or visual['plan_sha256']!=sha(plan_path) or qc['technical']['errors']
        or qc['voice_sha256']!=rev['base_voice_sha256']
        or old['slug']!=data['slug'] or old.get('version')!=rev['base_version']):
        raise ValueError('HOLD revision: source identity/QC mismatch')
    presence15.validate(old,visual['rows'])
    return master,old,visual['rows'],find('mix_balance.json'),find('sound.json')

def reveal(b,wav):
    phrase=b['reveal_phrase']; words=phrase.split()
    if not b['spoken'].endswith(phrase):raise ValueError('HOLD reveal: terminal phrase required')
    x,sr=autoalign._read(wav)
    a,z=b['start_frame']/30,b['end_exclusive']/30
    peaks=autoalign.syllables(x,sr)
    peaks=peaks[(peaks>=a)&(peaks<z)]
    if len(peaks)<len(words)+2:raise ValueError('HOLD reveal: no measured phrase peaks')
    first=float(peaks[-len(words)])
    # Prefer the actual pause immediately before the final short sentence.
    gaps=[(p,q) for p,q in autoalign.pauses(x,sr,.12) if a<p<q<=first+.08 and first-q<.65]
    if not gaps:raise ValueError('HOLD reveal: cannot identify final sentence pause')
    gap=max(gaps,key=lambda g:g[1])
    # Conservative timing: after the measured end of silence AND first peak.
    frame=math.ceil(max(gap[1],first)*30)
    if not b['start_frame']<frame<=b['end_exclusive']-15:
        raise ValueError('HOLD reveal: too little time for independent punchline')
    remaining=len(b['spoken'].split())-len(words)
    out=[]
    for start,end,text in b['subtitles']:
        ww=text.split(); part=ww[:remaining];remaining-=len(part)
        if part:
            out.append([start,min(end,frame),' '.join(part)])
    if remaining or not out or any(q-p<15 for p,q,_ in out):
        raise ValueError('HOLD reveal: setup cue too short')
    out.append([frame,b['end_exclusive'],phrase])
    if ' '.join(t for _,_,t in out)!=b['spoken']:
        raise ValueError('HOLD reveal: lost spoken words')
    b['subtitles']=out;b['reveal_frame']=frame
    return {'beat_id':b['beat_id'],'phrase':phrase,'frame':frame,'pause_seconds':gap,
            'first_estimated_syllable_peak':first,'method':'measured silence and syllable peaks; listening still required'}

def build(data,plan,wav,work,limit,write):
    master,old,proofs,mix_report,sound_report=fetch(data,work)
    rev=data['selective_revision']
    if sha(wav)!=rev['base_voice_sha256'] or plan['frames']!=old['frames']:
        raise ValueError('HOLD revision: voice or frame clock changed')
    changed=set(rev['changed_beats'])
    ids={b['beat_id'] for b in plan['beats']}
    if not changed or not changed<=ids or len(plan['beats'])!=len(old['beats']):
        raise ValueError('HOLD revision: invalid changed beats')
    reports=[]
    for b,prior in zip(plan['beats'],old['beats'],strict=True):
        if any(b[k]!=prior[k] for k in ('beat_id','start_frame','end_exclusive','spoken')):
            raise ValueError('HOLD revision: narration/timing changed')
        if b['beat_id'] not in changed and b!=prior:
            raise ValueError('HOLD revision: unexpected change in '+b['beat_id'])
        if b.get('reveal_phrase'):reports.append(reveal(b,wav))
    segments=work/'revision_segments';segments.mkdir(exist_ok=True)
    times=','.join(f"{b['start_frame']/30:.8f}" for b in old['beats'][1:])
    # The old master is a concat of independently encoded GOPs; split only at
    # its existing keyframes, then verify every reused decoded frame.
    run('ffmpeg','-v','error','-y','-i',master,'-map','0:v:0','-c','copy','-f','segment',
        '-segment_times',times,'-segment_time_delta','0.016667','-reset_timestamps','1',segments/'old-%02d.mp4')
    original=frames_hash(master)
    if len(original)!=plan['frames'] or len(list(segments.glob('old-*.mp4')))!=len(old['beats']):
        raise ValueError('HOLD revision: source split did not match beat boundaries')
    rows=[]; clips=[]
    for i,b in enumerate(plan['beats']):
        oldclip=segments/f'old-{i:02d}.mp4'
        a,z=b['start_frame'],b['end_exclusive']
        if frames_hash(oldclip)!=original[a:z]:
            raise ValueError('HOLD revision: source GOP split mismatch '+b['beat_id'])
        if b['beat_id'] in changed:
            # Only selected beats are rendered. Identical canvas/fps/encoder
            # to original; slightly stronger compression keeps Telegram size.
            pp=dict(plan,crf41=19)
            row=studio14.encode((pp,i,segments))
            clip=segments/row['clip']
            print('REVISION RENDER',b['beat_id'],flush=True)
        else:
            clip=oldclip;row=dict(proofs[i],cache32='verified_original_master')
            print('REVISION REUSE',b['beat_id'],flush=True)
        rows.append(dict(row,plan26=review26.stamp(plan)))
        clips.append(clip)
    continuity27.boundaries(rows)
    (segments/'concat.txt').write_text(''.join("file '"+p.name+"'\n" for p in clips))
    run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',segments/'concat.txt','-c:v','copy','-an',work/'silent.mp4')
    run('ffmpeg','-v','error','-y','-i',work/'silent.mp4','-i',master,'-map','0:v:0','-map','1:a:0',
        '-c','copy','-movflags','+faststart',work/'film.mp4')
    if (work/'film.mp4').stat().st_size>limit:raise ValueError('HOLD revision: size exceeds review limit')
    final=frames_hash(work/'film.mp4')
    if len(final)!=len(original) or audio_hash(master)!=audio_hash(work/'film.mp4'):
        raise ValueError('HOLD revision: changed total frames/audio')
    for b in plan['beats']:
        a,z=b['start_frame'],b['end_exclusive']
        if b['beat_id'] not in changed and final[a:z]!=original[a:z]:
            raise ValueError('HOLD revision: untouched frames differ '+b['beat_id'])
    write(work/'proof.json',rows)
    write(work/'plan.json',plan)
    write(work/'visual.json',dict(policy=presence15.VERSION,rows=rows,
        plan_sha256=sha(work/'plan.json'),video_sha256=sha(work/'film.mp4')))
    shutil.copyfile(mix_report,work/'mix_balance.json');shutil.copyfile(sound_report,work/'sound.json')
    write(work/'revision_report.json',dict(base_run=rev['base_run'],source_sha256=sha(master),
        changed_beats=sorted(changed),reused_beats=sorted(ids-changed),
        reused_frames=sum(b['end_exclusive']-b['start_frame'] for b in plan['beats'] if b['beat_id'] not in changed),
        exact_decoded_frame_match=True,exact_decoded_audio_hash_match=True,
        reveal=reports,final_sha256=sha(work/'film.mp4')))
    write(work/'mux.stamp',{'revision':sha(work/'film.mp4')})
    print('SELECTIVE REVISION VERIFIED',len(changed),'rendered',len(ids-changed),'reused',flush=True)
