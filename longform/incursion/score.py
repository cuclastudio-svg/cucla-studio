"""Seven independently cached stereo beds. Durations are placeholders pending Elio takes."""
from .chapters import compile_script, render_cached, HERE, key
from pathlib import Path
import subprocess,sys
import numpy as np
from scipy.io.wavfile import write
sys.path.insert(0,str(HERE.parents[1]/'studio/v8'))
from quiet33 import instrument, place, SR, THEME, HOME, effect

def generate(index,chapter,dest):
    seconds=chapter['seconds']
    _,bpm,theme,_=chapter['music']
    n=seconds*SR
    dst=np.zeros((n,2),np.float32)
    span=seconds/round(seconds*bpm/240)
    bars=round(seconds/span)
    rng=np.random.default_rng(159+index)
    for bar in range(bars):
        start=bar*span
        u=bar/bars
        bass,l,r,notes=HOME if bar==bars-1 else THEME[(bar+index*3)%len(THEME)]
        if index==5:
            bass,l,r,notes=[(35,54,59,(62,66)),(31,50,59,(59,62)),(30,49,57,(61,64)),(33,52,56,(59,61))][bar%4]
        if bar%8==0:notes=theme
        strength=(.6+.4*np.sin(np.pi*u))*(.9+.1*np.cos(1.23*bar))
        def note(p,offset,length,gain,pan,pluck=False):
            place(dst,round((start+offset*span)*SR),instrument(p,length,pluck)*strength*gain,pan)
        note(bass,0,span+.55,.053,0)
        note(l,.02,span+.5,.026,-.42)
        if bar%4!=2:note(r,.05,span+.45,.022,.38)
        if bar%4!=3:
            for j,p in enumerate(notes):
                offset=[.06,.33,.68] if bar%2==0 else [.18,.49,.76]
                note(p,offset[j],1.95,.057 if index!=5 else .028,(-.22,.22,.07)[j],True)
        if index in [1,2,3,4] and bar%6!=5:
            for k in range(4 if index!=3 or u<.55 else 8):
                at=k/(8 if index==3 and u>=.55 else 4)
                note([l,r,l+7,r][k%4],at,.52,.021*rng.uniform(.65,1.25),.31*(-1)**k,True)
        if index in [3,5] and bar%4!=3:
            for off in [0,.5]:
                place(dst,round((start+off*span)*SR),effect('step',bar)*(.19 if index==3 else .32),0)
    for delay,gain in [(.043,.13),(.093,.09),(.16,.065)]:
        k=round(delay*SR)
        dst[k:]+=gain*dst[:-k,::-1]
    ticks=[(0,0),(1,1),(seconds-1.3,1),(seconds,0)]
    if index==0:ticks[2:2]=[(1.2,0),(3,.4),(24,.96),(36,1),(37,.03),(44,.03),(48,1)]
    if index==3:ticks[2:2]=[(42,1),(44,.02),(45,.02),(46.4,1.2)]
    if index==6:ticks=[(0,0),(2,1),(38,.82),(49,.52),(52,0),(seconds,0)]
    dst*=np.interp(np.arange(n)/SR,*zip(*ticks))[:,None]
    write(dest,SR,np.int16(np.clip(dst*2.7,-1,1)*32767))

def run(out):
    source=key(*[p.read_text() for p in [Path(__file__),HERE.parents[1]/'studio/v8/quiet33.py',HERE.parents[1]/'studio/v8/foley13.py']])
    chapters=compile_script((HERE/'Incursion_V3.md').read_text())
    files=[]
    for i,ch in enumerate(chapters):
        f=render_cached(out/'cache','score',key(ch['score'],source),'wav',lambda p:generate(i,ch,p))
        files.append(f)
    with subprocess.Popen(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-19:TP=-2:LRA=10','-ar','48000','-b:a','192k',str(out/'Incursion_Score_V3.mp3')],stdin=subprocess.PIPE) as enc:
        import wave
        for f in files:
            with wave.open(str(f)) as w:enc.stdin.write(w.readframes(w.getnframes()))
        enc.stdin.close()
        if enc.wait():raise RuntimeError('encode')
if __name__=='__main__':run(Path('output'))
