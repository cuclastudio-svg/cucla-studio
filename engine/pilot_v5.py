import argparse, hashlib, json, wave, subprocess, sys, pathlib, os, math, struct
from voice import generate, wav_info, cache_hit, ROOT
# Voice cache is persisted by the workflow, including script/config hashes.
from soundscape import mix
parser=argparse.ArgumentParser()
parser.add_argument('--stage', choices=['voice','render','offline','all'], default='all')
args=parser.parse_args()
out=pathlib.Path('output/offline' if args.stage=='offline' else 'output'); out.mkdir(parents=True,exist_ok=True)
phrases=['Nếu Trái Đất có hai Mặt Trăng thì sao?', 'Bầu trời sẽ có thêm một người bạn.', 'Nhưng thủy triều có thể trở nên phức tạp hơn.']
scenes=[]; cues=[]; chunks=[]; cursor=0
for i,phrase in enumerate(phrases):
    path=out/f'phrase{i}.wav'
    if args.stage in ('voice','all'): generate(phrase,path)
    elif args.stage=='offline':
        with wave.open(str(path),'wb') as w:
            w.setparams((1,2,24000,0,'NONE','not compressed'))
            w.writeframes(b''.join(struct.pack('<h', int(350*math.sin(2*math.pi*440*n/24000))) for n in range(48000)))
    else:
        cfg=json.loads((ROOT/'config/voice.json').read_text(encoding='utf-8'))
        key=hashlib.sha256(json.dumps([cfg,phrase.strip()],sort_keys=True).encode()).hexdigest()
        if not cache_hit(path,key): raise ValueError('Invalid or stale voice cache: '+str(path))
    with wave.open(str(path)) as f:
        params=f.getparams(); raw=f.readframes(f.getnframes()); dur=f.getnframes()/f.getframerate()
    if i==0: base=params
    assert params[:3]==base[:3]
    chunks.append(raw); end=cursor+dur
    s=dict(start=cursor,end=end,kind=['hook','reveal','explanation'][i],emotion=['curious','wow','thinking'][i],gaze=[1,-1],camera=[[cursor,[1,0,0]],[end,[1.08,0,0]]])
    if i==1: s['reaction_at']=cursor+.3
    scenes.append(s); cues.append(dict(start=cursor,end=end,text=phrase)); cursor=end
if args.stage=='voice': sys.exit(0)
with wave.open(str(out/'voice.wav'),'wb') as f:
    f.setparams(base); f.writeframes(b''.join(chunks))
mix(str(out/'voice.wav'),str(out/'mixed.wav'),[scenes[1]['reaction_at']])
(out/'story.json').write_text(json.dumps(dict(scenes=scenes)))
(out/'cues.json').write_text(json.dumps(cues,ensure_ascii=False))
font=os.environ['CUCLA_FONT']
for fmt in ['short','long']:
    subprocess.run([sys.executable,'engine/render_v5.py','--audio',str(out/'mixed.wav'),'--font',font,'--storyboard',str(out/'story.json'),'--cues',str(out/'cues.json'),'--output',str(out/f'cucla-v5-{fmt}.mp4'),'--format',fmt],check=True)
