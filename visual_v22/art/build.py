"""Xuất mọi pose/cảnh/đạo cụ từ nguồn vector và ghi manifest + thư viện (một nguồn dữ liệu chuẩn).

    python visual_v22/art/build.py      (cần rsvg-convert, Pillow, numpy)

Giữ nguyên trạng thái duyệt đã có trong manifest khi ảnh không đổi; ảnh đổi thì quay về nháp chờ duyệt.
"""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from visual_v22.art import kit,cucla,bip,people,scenes  # noqa: E402
V=ROOT/'visual_v22';DRAFT='draft_awaiting_owner_approval'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
VIEW={'front':('front',0,0),'three':('three_quarter_right',315,0),'side':('left_90',90,0),'three_left':('three_quarter_left',45,0),'right90':('right_90',270,0),'rear135':('rear_135',135,0),'rear180':('rear_180',180,0),'high':('front_high',0,40),'low':('front_low',0,-30),'top':('top_down',0,90),'idle':('front',0,0),'surprise':('front',0,0),'front_half':('front',0,0),'briefs':('front',0,0),'bip_back':('rear_180',180,0)}
LYING={'recline','backlie','sleep','bip_sleep'}
def svg_png(text,svg,png,zoom=None):
    svg.write_text(text,encoding='utf-8')
    subprocess.run(['rsvg-convert',*(['-z',str(zoom)] if zoom else []),str(svg),'-o',str(png)],check=True)
def sprite(v,box,folder,name,k=8):
    s=v.svg().replace('viewBox="-12 -8 204 256" width="1632" height="2048"',f'viewBox="{box[0]} {box[1]} {box[2]} {box[3]}" width="{box[2]*k}" height="{box[3]*k}"')
    folder.mkdir(parents=True,exist_ok=True);png=folder/f'{name}.png';svg_png(s,folder/f'{name}.svg',png)
    im=Image.open(png).convert('RGBA');a=np.array(im)[...,3];ys,xs=np.where(a>0)
    if xs.min()==0 or ys.min()==0 or xs.max()==im.width-1 or ys.max()==im.height-1:raise ValueError('pose chạm mép khung vẽ: '+name)
    im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));im.save(png);return im
def main():
    M=V/'manifest.json';m=json.loads(M.read_text(encoding='utf-8'));old={p['id']:p for p in m['poses']}
    was={k:{r['id']:r for r in m.get(k,[])} for k in('backgrounds','props','people')}
    keep=lambda k,i,h:was[k][i]['status'] if was[k].get(i,{}).get('sha256')==h else DRAFT
    rows=[]
    W=(-12,-8,204,256);angles={'three_left':kit.three_left,'right90':kit.right90,'rear135':lambda:kit.back(1),'rear180':lambda:kit.back(0),'high':kit.high,'low':kit.low,'top':kit.top}
    tab=[('cucla',n,f,b) for n,(f,b) in {**cucla.C,**{n:(f,W) for n,f in angles.items()}}.items()]+[('bip',n,f,b) for n,(f,b) in bip.T.items()]
    for actor,n,f,b in tab:
        d=V/'poses'/actor;im=sprite(f(),b,d,n);a=np.array(im)[...,3];foot=np.where(a[-60:]>128)[1]
        view,yaw,pitch=VIEW.get(n,('three_quarter_right',315,0) if actor=='cucla' else ('three_quarter_left',45,0))
        png=d/f'{n}.png';h=sha(png);o=old.get(n,{})
        rows.append({'file':str(png.relative_to(ROOT)),'sha256':h,'bytes':png.stat().st_size,'size':list(im.size),'id':n,'actor':actor,'view':view,'yaw_deg':yaw,'pitch_deg':pitch,'pose':n.replace('bip_',''),
            'contact':'top_view_body_center' if n=='top' else 'body_ground_contact' if n in LYING else 'ground_center',
            'contact_anchor_px':[im.width//2,im.height//2] if n=='top' else [int((foot.min()+foot.max())//2),im.height-1],'px_per_unit':8,
            'status':o.get('status',DRAFT) if o.get('sha256')==h else DRAFT,'has_prop':n=='sleep',
            'source':'vector redraw by Claude from '+('review/cucla_v21_reference.jpg' if actor=='cucla' else 'characters/cast_v3/bip.png')+' at owner request; not owner-supplied art',
            'vector_source':str((d/f'{n}.svg').relative_to(ROOT)),'vector_sha256':sha(d/f'{n}.svg')})
    m['poses']=rows
    plates=[b for b in m['backgrounds'] if b['file'].endswith(('shore_wide.jpg','shore_ground.jpg','shore_high.jpg','shore_reverse.jpg'))]
    lib=json.loads((ROOT/'library/scenes.json').read_text(encoding='utf-8'));lib['assets']=[a for a in lib['assets'] if a['id'] in {p['id'] for p in plates}]
    for n,f in scenes.SC.items():
        dim=(1080,1920)
        s,j,t=(V/'backgrounds'/f'{n}.{x}' for x in('svg','jpg','png'));svg_png(f().svg(*dim),s,t);im=Image.open(t).convert('RGB');im.save(j,quality=93);t.unlink()
        name,tags,surf,world=scenes.META[n]
        plates.append({'file':str(j.relative_to(ROOT)),'sha256':sha(j),'bytes':j.stat().st_size,'size':list(im.size),'id':n,'location':world,'native_aspect':'9:16','status':keep('backgrounds',n,sha(j)),'vector_source':str(s.relative_to(ROOT)),'vector_sha256':sha(s)})
        lib['assets'].append({'id':n,'type':'background','name':name,'tags':[name,*tags.split(','),'V2.2'],'surfaces':surf,'series':['fiction','earth','everyday','micro','physics','extreme'],'camera':['wide'],'world':'v22_'+world,'style':'cinematic_2d_v22','selection_status':'active','status':DRAFT,'source':str(j.relative_to(ROOT)),'thumb':str(j.relative_to(ROOT)),'module':'visual_v22.art.scenes','fn':f.__name__,'call':None,'limits':'Native '+('9:16')+'; không kéo giãn sang khổ khác.'})
    for a in lib['assets']:
        if a['id'] in {p['id'] for p in plates}:a['status']=next(p['status'] for p in plates if p['id']==a['id'])
    m['people']=[]
    for w,(nm,hu) in people.W.items():
        for kind,names,fn in(('body',people.POSES,people.body),('head',people.FACES,people.head)):
            for q in names:
                d=V/'poses'/'people';b=(-90,-50,380,470);k=4.5
                d.mkdir(parents=True,exist_ok=True);svg=d/f'{w}_{kind}_{q}.svg';png=svg.with_suffix('.png')
                svg_png(fn(w,q).svg().replace('viewBox="-12 -8 204 256" width="1632" height="2048"',f'viewBox="{b[0]} {b[1]} {b[2]} {b[3]}" width="{int(b[2]*k)}" height="{int(b[3]*k)}"'),svg,png)
                im=Image.open(png).convert('RGBA');a=np.array(im)[...,3];ys,xs=np.where(a>0);x0,y0,x1,y1=int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1
                if x0==0 or y0==0 or x1==im.width or y1==im.height:raise ValueError('chạm mép '+png.name)
                im.crop((x0,y0,x1,y1)).quantize(255,method=Image.Quantize.FASTOCTREE).save(png);svg.unlink()
                m['people'].append({'id':f'{w}_{kind}_{q}','file':str(png.relative_to(ROOT)),'sha256':sha(png),'bytes':png.stat().st_size,'actor':w,'part':kind,'offset_u':[b[0]+x0/k,b[1]+y0/k],'size_u':[(x1-x0)/k,(y1-y0)/k],'height_u':hu,'status':keep('people',f'{w}_{kind}_{q}',sha(png)),'source':'visual_v22/art/people.py, theo characters/cast_v3/'+w+'.png'})
    m['backgrounds']=plates;m['props']=[]
    for n,(f,w,h) in scenes.PR.items():
        d=V/'props';d.mkdir(exist_ok=True);svg_png(f().svg(w,h),d/f'{n}.svg',d/f'{n}.png',2);p=d/f'{n}.png'
        m['props'].append({'file':str(p.relative_to(ROOT)),'sha256':sha(p),'bytes':p.stat().st_size,'size':list(Image.open(p).size),'id':n,'status':keep('props',n,sha(p)),'vector_source':str((d/f'{n}.svg').relative_to(ROOT)),'vector_sha256':sha(d/f'{n}.svg')})
    M.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'library/scenes.json').write_text(json.dumps(lib,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    L=ROOT/'library/poses.json';q=json.loads(L.read_text(encoding='utf-8'))
    q['policy']='Sinh từ visual_v22/manifest.json bằng art/build.py. Dùng trong story: beat.v22.actors[].pose. No old V41 fallback.'
    q['poses']=[{'id':'v22_'+r['id'],'tags':[r['id'],r['pose'],r['view'],'Cục Lạ' if r['actor']=='cucla' else 'Bíp'],'surfaces':['ground','rock','indoor','sand'],'min_seconds':0.25,'status':r['status'],'asset':r['file'],'contact':r['contact'],'view':r['view']} for r in rows]
    L.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(len(m['people']),'mảnh nhân vật ·',len(rows),'pose ·',len(plates),'cảnh ·',len(m['props']),'đạo cụ')
if __name__=='__main__':main()
