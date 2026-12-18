"""Exactly the approved spoken paragraphs. Same Elio key as production shorts."""
from .chapters import HERE,compile_script
from pathlib import Path
import hashlib,time,json
SCRIPT=HERE/'Incursion_V3.md'
SHA='62635d1a48ebd70758ecf30a5401e24dfa6e7f9289a713f33370827be9c5e443'
def chapters():
    assert hashlib.sha256(SCRIPT.read_bytes()).hexdigest()==SHA
    return compile_script(SCRIPT.read_text())
def words(ch):
    return [s for cue in ch['cues'] for s in cue['spoken']]
def lookup(ch):
    from engine.voice_store import profile,identity,valid
    cfg=json.loads(Path('config/voice.json').read_text())
    cfg['style']=Path('approved-voice/vach_da/style.txt').read_text()
    p=profile('\n'.join(words(ch)),cfg)
    dest=Path('voice-bank/takes')/identity(p)
    return dest/'Elio.wav' if valid(dest,p) else None
if __name__=='__main__':
    from studio.v8.tools.produce import voice
    import wave
    last=0
    for ch in chapters():
        path=lookup(ch)
        if not path:
            time.sleep(max(0,62-(time.monotonic()-last)))
            last=time.monotonic()
            voice('incursion48_'+ch['id'],dict(beats=[dict(spoken=s) for s in words(ch)]))
            path=lookup(ch)
        with wave.open(str(path)) as w:
            seconds=w.getnframes()/w.getframerate()
            print(ch['id'],seconds,path.parent.name,flush=True)
            assert .45*ch['seconds']<seconds<1.8*ch['seconds']
