from shell import *
import base64
from fastview import r
d=np.load(ROOT/'Temp/result.npz');p=d['p'].astype('f');f=d['f'].astype('i');tag=d['tag']
fallback=[]
for k in range(3):
 name='fall'+str(k)
 dest=ROOT/'Temp'/(name+'.webp')
 if not dest.exists():
  img=r.render(p,f if k else f[tag==0],0,1520,800,1100,(0,-20,727),'clay',facecolors=np.where(tag[:,None]>0,[50,173,158],[200,207,220]) if k==2 else None,aa=2)
  r.save(img,name,95)
 fallback.append('data:image/webp;base64,'+base64.b64encode(dest.read_bytes()).decode())
page=(ROOT/'Tools/compare.html').read_text(encoding='utf8')
for j in range(3):page=page.replace('FALL'+str(j),fallback[j])
page=page.replace('__MODEL__',(ROOT/'Temp/viewdata.json').read_text()).replace('__GEOMETRY__',(ROOT/'Audit/geometry.json').read_text(encoding='utf8'))
(ROOT/'Temp/model.html').write_text(page,encoding='utf8')
print('html',len(page))
