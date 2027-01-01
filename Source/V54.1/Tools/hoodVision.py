from pathlib import Path
import id541 as z
from scipy import ndimage as nd
import numpy as np,json,sys
T=z.T
def sample(tag):
 d=np.load(T/f'id541data_{tag}.npz')
 z.p,z.f=d['p'],d['f']
 z.labels=np.array([z.main.index(k) if k in z.main else z.main.index('Other')for k in d['keys']])[d['id']]
 data=[]
 for a in [85,80,90,95,100,-85,-80,-90,-95,-100]:
  for el in [25,33,41,50,58]:
   M,(layers,fi)=z.view(a,el,(0,87,1355),232,660,600)
   vis=z.shown(layers)
   # Only enclosed windows in the central region, no open silhouette or shoulders.
   lab,n=nd.label(vis==9)
   sizes=np.bincount(lab.ravel())
   if a>0:ok=np.where((vis[185:480,206:398]==9))
   else:ok=np.where((vis[185:480,262:454]==9))
   ids=np.unique(lab[ok[0]+185,ok[1]+(206 if a>0 else 262)])
   enclosed=[];masks=[]
   for i in ids:
    if sizes[i]<6:continue
    m=lab==i;yy,xx=np.nonzero(m)
    if yy.min()==0 or xx.min()==0 or xx.max()==659 or yy.max()==599:continue
    b=np.unique(vis[nd.binary_dilation(m)&~m])
    if not 0 in b:continue
    masks.append(m)
    enclosed.append([int(sizes[i]),int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max()),b.tolist()])
   q={'az':a,'el':el,'px':sum(it[0]for it in enclosed),'parts':enclosed};data.append(q)
   zone=T/f'neckMask{a}_{el}.npy'
   if tag=='9dea':np.save(zone,np.any(np.stack(masks),axis=0) if masks else np.zeros_like(vis,bool))
   if zone.exists():
    projection=vis[np.load(zone)]
    q['former_pixels']={z.main[k]:int(np.sum(projection==k))for k in np.unique(projection)}
   if (a,el) in [(85,33),(-80,33)]:
    z.Image.fromarray(z.colors[vis]).save(T/f'fid-{a}-{tag}.png')
 dct={'sha256':str(d['sha']),'method':'F171 660x600, 232 mm. Enclosed background component >= 6 px, touches 0937; intersects fixed rear-neck ROI, excludes silhouette. Not proof of absence of visible inner layer.','views':data,'hits':sum(int(q['px']>0)for q in data),'sum_px':sum(q['px'] for q in data)}
 dct['oldROI']={name:sum(r.get('former_pixels',{}).get(name,0)for r in data) for name in z.main}
 print(dct['oldROI'])
 (T/f'hoodVision_{tag}.json').write_text(json.dumps(dct));print(tag,dct['hits'],dct['sum_px'])
for tag in sys.argv[1:]:sample(tag)
