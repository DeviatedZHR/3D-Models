from pathlib import Path
import json,hashlib
import numpy as np
import cv2

p=Path(__file__).resolve().parent
v=p.parents[1]/'V42'
spec=p.parent/'Work/views43.json'
J=lambda f:json.loads(f.read_text('utf-8-sig'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a,b=[J(p/f'{tag}_receipt.json') for tag in 'AB']
plan=J(spec)
assert {x['id'] for x in plan}==a['frames'].keys()==b['frames'].keys()
assert sha(v/a['source'])==a['sha256']
assert sha(spec)==a['views_sha']==b['views_sha']
assert all(sha(v/'Site'/n)==h for n,h in b['input'].items())
assert b['quality']=='normal' and b['stats']['textureFiles']['Material_upper_body.webp']['w']==2048
R={}
for t in plan:
    id=t['id']
    masks=[]
    bounds={}
    for tag,rec in zip('AB',(a,b)):
        f=p.parent/'Review'/tag/(id+'.png')
        frame=rec['frames'][id]
        assert all(frame[k]==v for k,v in t.items())
        assert sha(f)==frame['png_sha']
        im=cv2.imdecode(np.fromfile(str(f),dtype='uint8'),cv2.IMREAD_UNCHANGED)
        assert im.shape==(t['h'],t['w'],4)
        m=im[:,:,3]>=128
        assert m.sum()>1000
        assert im[m,:3].std()>5
        ys,xs=np.where(m)
        bounds[tag]=[int(z) for z in (xs.min(),ys.min(),xs.max(),ys.max())]
        masks.append(m)
    m,n=masks
    R[id]={'bboxes':bounds,'alpha128_IoU':round(float((m&n).sum()/(m|n).sum()),6)}
s={'master_sha256':a['sha256'],'master':a['source'],'spec_sha256':sha(spec),'view_count':len(plan),'max_master_sun_angular_error_deg':max(f['angular_error_deg'] for f in a['frames'].values()),'min_alpha128_IoU':min(r['alpha128_IoU'] for r in R.values()),'median_alpha128_IoU':float(np.median([r['alpha128_IoU'] for r in R.values()])),'results':R}
(p/'verification.json').write_text(json.dumps(s,ensure_ascii=False,indent=1),'utf8')
print({k:v for k,v in s.items() if k!='results'})
print(sorted([(k,r['alpha128_IoU']) for k,r in R.items()],key=lambda t:t[1]))
