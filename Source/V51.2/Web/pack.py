from pathlib import Path
from PIL import Image
import json,base64,hashlib,sys
D=Path(__file__).resolve().parents[1];R=D/'Review';W=D/'Web';T=D/'Temp';V=D.parent/'V51/Review';Y=D/'Delivery'
stats=json.loads((D/'Audit/sections.json').read_bytes())
angles=[0,35,90,135,180,-135,-90,-35]
extra=[('detail-coat',a)for a in [0,35,-35,90]]+[('detail-form',a) for a in [0,90]]
def pack(files,check=False):
    data={};ids={};metrics={}
    for kind,ang in files:
        k=kind+'-'+str(ang);f=(V/('coat-'+str(ang)+'.webp')) if kind=='ref' else (R/(k+'.webp'))
        b=f.read_bytes();n=6 if kind=='ref' else 4;hd=kind.startswith('detail-')
        h=hashlib.sha256(b).hexdigest()
        assert h not in ids,(k,h)
        ids[h]=k
        if check:
            with Image.open(f)as im:
                assert im.format=='WEBP' and im.size==((6528,1084) if hd else (816*n,1116)) and im.mode=='RGBA'
                alpha=im.getchannel('A')
                boxes=[]
                for i in ([0,5] if n==6 else range(n)):
                    unit=1632 if hd else 816
                    box=alpha.crop((unit*i,0,unit*(i+1),im.height)).getbbox()
                    assert box and box[3]-box[1]>900 and (hd or (box[1]>0 and box[3]<1116)),(k,i,box)
                    boxes.append(box)
                metrics[k]=dict(sha256=h,used_boxes=boxes)
        data[k]='data:image/webp;base64,'+base64.b64encode(b).decode('ascii')
    if check:(D/'Audit/plates.json').write_text(json.dumps(metrics,indent=1),'utf8')
    s=(W/'shared.js').read_text('utf8')
    return s.replace('__ARCHIVE__',json.dumps(data,separators=(',',':'))).replace('__STATS__',json.dumps(stats))
if __name__=='__main__':
    if 'board' in sys.argv:
        s=pack([(g,a) for g in ('coat','ref','form') for a in [0,35,90]]+[('detail-coat',35),('detail-form',90)])
        tpl=(W/'board.js').read_text('utf8')
        for k in ('coat','form'):
            (T/(k+'.html')).write_text('<!doctype html><meta charset="utf-8"><body>待生成<script>'+s+'\n'+tpl+'\nrun("'+k+'").catch(e=>document.body.innerText=e.stack);</script></body>','utf8')
    else:
        s=pack([(g,a)for g in ('coat','form','inner','ref') for a in angles]+extra,True)
        tpl=(W/'review.html').read_text('utf8')
        o=Y/'基石少女-V51.2-八向灰模与试衣对照.html'
        text=tpl.replace('/*__EMBED__*/',s)
        assert text.count('data:image/webp;base64,')==38
        o.write_text(text,'utf8')
        print(o,o.stat().st_size)

