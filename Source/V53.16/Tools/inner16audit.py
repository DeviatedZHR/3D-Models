"""C1/D1 readback edge loops and independent coverage statistics."""
from pathlib import Path
import json,numpy as np,sys,hashlib
R=Path(__file__).resolve().parents[1];A=R.parent/'V53.15';T=R/'Temp'
sys.path[:0]=[str(A/'Tools'),str(R.parent/'V53.14/Tools')]
from tailor14 import loops,L
from cutmesh15 import k,rim_samples,distances
def run(tag):
 src=A/'Temp' if tag=='C1' else T
 d=np.load(src/f'{tag}_dress.npz')
 body=np.load(src/f'{tag}.npy',mmap_mode='r')[:,len(k.v):len(k.v)+len(k.q)]
 p=d['p'];f=d['f'];meta={}
 for key,j in [('front',171),('back',171),('raise',37)]:
  check=np.load(T/f'inner16-{tag}-{key}.npz')
  assert check['sha'].item()==sha
  assert np.max(abs(check['p']-p[j]))<.0005
  assert np.array_equal(check['f'],f)
 mesh={'dress':(p,f),'body':(body,k.T),'coat':(p,f)}
 samples=rim_samples(mesh,range(172))
 stats=distances(mesh,[171])['171']['inner']['shell']
 rn=[b for b in loops(f) if p[171,b,2].min()>1200 and len(b)>120]
 assert len(rn)==2,rn
 meta['edges']=sum(map(len,rn))
 meta['areaWithin1']=stats[8]
 meta['areaP90']=stats[2]
 meta['totalAreaCM2']=stats[9]
 meta['rimMax']=max(row[5]for regs in samples.values()for row in regs.values())
 meta['rimMaxArm']=max(row[5]for regs in samples.values()for key,row in regs.items() if key.startswith('arm'))
 angles=[]
 for b in rn:
  v=p[:,b].astype('d');x=v-np.roll(v,1,axis=1);y=np.roll(v,-1,axis=1)-v
  angles.append(np.degrees(np.arccos(np.clip((x*y).sum(-1)/L(x)/L(y),-1,1))))
 g=np.hstack(angles)
 meta['angle']=[dict(p95=round(float(np.percentile(v,95)),5),peak=round(float(v.max()),5),over25=int(np.sum(v>25)))for v in g]
 meta['half']={}
 for h in [1280,1290,1300,1310,1320,1330,1340,1350,1360,1370,1380,1390]:
  waves=[]
  for b in rn:
   a=p[171,b].astype('d');c=np.roll(a,-1,axis=0);keep=(a[:,2]>=h)!=(c[:,2]>=h)
   w=a[keep]+(c[keep]-a[keep])*((h-a[keep,2])/(c[keep,2]-a[keep,2]))[:,None]
   waves.append(abs(w[[np.argmin(w[:,1]),np.argmax(w[:,1])],0]))
  meta['half'][str(h)]=np.mean(waves,axis=0).round(5).tolist()
 print(tag,meta['half']['1370'],meta['areaWithin1'],meta['areaP90'],meta['rimMax'],meta['angle'][171],meta['angle'][37],max(q['over25']for q in meta['angle']),flush=True)
 return meta
sha=hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
ans=dict(sha=sha,C1=run('C1'),D1=run('D1'),legend='half values are the mean of the two absolute X offsets from the centerline, at a given neutral Z in mm. Order front (lesser Y), rear (greater Y). Turn uses the change of travel direction at consecutive boundary vertices. Distances use the original V53.15 protocols, allowing four interval midpoints and endpoints of each free boundary edge.')
(R/'Audit/inner16.json').write_text(json.dumps(ans,indent=1),'utf8')

