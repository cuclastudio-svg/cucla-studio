"""Send a single streamable 16:9 rendition only to the configured private owner."""
from pathlib import Path
import json,os,urllib.request,sys
from longform.master import NoRedirect
from .finish48 import info
def send(cover=False):
    token=os.environ['TELEGRAM_BOT_TOKEN'];owner=os.environ['TELEGRAM_OWNER_USER_ID']
    base='https://api.telegram.org/bot'+token+'/'
    opener=urllib.request.build_opener(NoRedirect)
    def post(name,data,mime='application/json'):
        req=urllib.request.Request(base+name,data,{'Content-Type':mime})
        with opener.open(req,timeout=240) as response:
            obj=json.load(response)
        assert obj['ok']
        return obj['result']
    recipient=post('getChat',json.dumps(dict(chat_id=owner)).encode())
    assert recipient['type']=='private' and str(recipient['id'])==owner
    assert post('getMe',b'{}')['username'].lower()=='cuclastudio_review_bot'
    if cover:
        boundary=os.urandom(24).hex()
        data=Path('longform/incursion/cover48.jpg').read_bytes()
        form=f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{owner}\r\n--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="Cucla_48h_Thumbnail.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()+data+f'\r\n--{boundary}--\r\n'.encode()
        msg=post('sendDocument',form,'multipart/form-data; boundary='+boundary)
        assert msg['chat']['type']=='private' and str(msg['chat']['id'])==owner and msg['document']['file_size']==len(data)
        print('COVER RECEIPT',msg['message_id'],len(data))
        return
    path=Path('output/Cucla_48h_Telegram.mp4');thumb=Path('output/thumb.jpg')
    v=info(path)[0];w,h=v['width'],v['height'];d=round(float(v['duration']))
    assert (w,h)==(960,540) and path.stat().st_size<48900000 and thumb.stat().st_size<200000
    boundary=os.urandom(26).hex()
    chunks=[]
    def add(name,value,extra=''):
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"{extra}\r\n\r\n'.encode()+value+b'\r\n')
    for name,val in dict(chat_id=owner,width=w,height=h,duration=d,supports_streaming='true',
        caption=f'Cục Lạ • Còn 48 giờ trước khi hai Trái Đất va chạm\nGiả tưởng | {d//60}:{d%60:02d} • 16:9 • Bản cắt mở đầu').items():
        add(name,str(val).encode())
    add('thumbnail',thumb.read_bytes(),'; filename="thumb.jpg"\r\nContent-Type: image/jpeg')
    add('video',path.read_bytes(),'; filename="Cucla_48h.mp4"\r\nContent-Type: video/mp4')
    chunks.append(f'--{boundary}--\r\n'.encode())
    msg=post('sendVideo',b''.join(chunks),'multipart/form-data; boundary='+boundary)
    assert msg['chat']['type']=='private' and str(msg['chat']['id'])==owner
    video=msg['video'];prev=video.get('thumbnail') or {}
    receipt=dict(message_id=msg['message_id'],width=video['width'],height=video['height'],seconds=video['duration'],preview=[prev.get('width'),prev.get('height')])
    print('OWNER RECEIPT',receipt,flush=True)
    Path('telegram.json').write_text(json.dumps(receipt))
    assert (video['width'],video['height'])==(w,h) and abs(video['duration']-d)<=1
if __name__=='__main__':
    try:send('cover' in sys.argv)
    except Exception as e:sys.exit('Check owner receipt before retry: '+type(e).__name__)
