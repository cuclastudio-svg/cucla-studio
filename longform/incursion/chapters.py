"""Offline chapter preparation. No publication, TTS or network requests."""
import hashlib, json, re, os, tempfile, shutil
from pathlib import Path
from .brief import build
from longform.archive import need

HERE=Path(__file__).parent
SCORE=[
    ("Tín hiệu", 96, [62,66,69], "Mở bằng hai tiếng bíp. Hạ nhạc tại câu đùa xe mười sáu chỗ."),
    ("Lực kéo", 96, [62,69,66], "Pizzicato chia hai phía. Tiếng bánh ghế nối với cú kéo."),
    ("Nước rút", 84, [59,62,66], "Chuyển sang nhịp đung đưa, tiếng phao gõ vào gỗ."),
    ("Đếm ngược", 112, [59,61,62], "Gõ gỗ thưa dần. Ngắt nhịp trước đáp án, sau đó tăng mật độ."),
    ("Bay ngang", 104, [55,59,62], "Nốt lướt cao đi theo trái bóng, hạ âm vực khi hết quỹ đạo."),
    ("Tiếp xúc", 72, [50,57,61], "Dây trầm và tiếng nén, nhường khoảng trống cho lời. Không có âm nổ ngoài không gian."),
    ("Giữ máy", 72, [69,66,62], "Đảo ba nốt đầu. Để tiếng biển và giọng ở hai giây kết.")
]

def key(*items):
    return hashlib.sha256(json.dumps(items,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def render_cached(root, kind, token, suffix, produce):
    """Publish a completely written chapter into immutable, independently keyed storage."""
    need(kind in ('voice','picture','score') and re.fullmatch('[a-f0-9]{64}',token)
         and suffix in ('mp4','wav','json'), 'invalid cache target')
    folder=Path(root)/kind/token
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/('media.'+suffix)
    proof=folder/(suffix+'.sha256')
    def checksum(path):
        with path.open('rb') as f:
            return hashlib.file_digest(f,'sha256').hexdigest()
    if dest.is_file() and proof.is_file() and checksum(dest)==proof.read_text():
        return dest
    with tempfile.TemporaryDirectory(dir=folder) as d:
        tmp=Path(d)/dest.name
        produce(tmp)
        need(tmp.is_file() and tmp.stat().st_size>0,'empty chapter')
        digest=Path(d)/proof.name
        digest.write_text(checksum(tmp))
        os.replace(tmp,dest)
        os.replace(digest,proof)
    return dest

def compile_script(text, voice_profile='Elio-draft', engine='incursion-3'):
    plan=build()
    for line in text.split('\n---')[0].splitlines():
        if not line.startswith(('#','>','**','Thời lượng','Dự kiến')):
            need(not re.search(r"(?i)\bnó\b",line),'narrator pronoun')
    chunks=re.split(r'^## \d+ · ',text.split('\n---')[0],flags=re.M)[1:]
    need(len(chunks)==len(SCORE)==len(plan['chapters']),'chapter count')
    timeline=[]
    cursor=0
    for block,chapter,music in zip(chunks,plan['chapters'],SCORE):
        marks=[]
        for s in block.splitlines()[1:]:
            if not s.strip():continue
            if s.startswith('> '):
                mm,ss=s[2:7].split(':')
                when=int(mm)*60+int(ss)
                need(cursor<=when<cursor+chapter['seconds'] and (not marks or when>marks[-1]['second']),'cue order')
                marks.append(dict(second=when,direction=s[10:],spoken=[]))
            else:
                marks[-1]['spoken'].append(s)
        need(marks[0]['second']==cursor and all(x['spoken'] for x in marks),'missing lines')
        spoken='\n'.join(s for b in marks for s in b['spoken'])
        voice=key(voice_profile,spoken)
        start=cursor
        cursor+=chapter['seconds']
        for i,mark in enumerate(marks):
            stop=marks[i+1]['second'] if i+1<len(marks) else cursor
            mark['frames_estimate']=(stop-mark['second'])*30
        timeline.append(dict(id=chapter['id'],start=start,seconds=chapter['seconds'],voice=voice,
             picture=key(engine,marks,voice),score=key(music,chapter['seconds']),music=music,cues=marks))
    need(cursor==570,'running time')
    return timeline

def final_keys(chapter, wav, engine_digest, style_digest):
    # The final cache must depend on actual audio bytes (timing) and render inputs.
    with Path(wav).open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    return dict(picture=key(chapter['picture'],digest,engine_digest),score=key(chapter['score'],digest,style_digest))

if __name__=='__main__':
    text=(HERE/'Incursion_V3.md').read_text()
    chapters=compile_script(text)
    for chapter in chapters:
        print(chapter['id'],len(chapter['cues']),sum(len(s.split()) for x in chapter['cues'] for s in x['spoken']))
    (HERE/'timeline.json').write_text(json.dumps(dict(approval='draft',voice_generated=False,chapters=chapters),ensure_ascii=False,indent=2)+'\n')
