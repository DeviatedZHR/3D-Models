import sys,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'))
import hits13 as h
h.parts={'s':'0939/0974'};d=dict(np.load('Temp/U1.npz'));v=np.load('Temp/filmU1.npy',mmap_mode='r');f=np.load('Temp/trisU1.npy',mmap_mode='r')
s=json.loads(Path('Audit/seams11.json').read_bytes());seams={n:set(i[t.index(n)]for k,l in s.items()for t in [k.split('_')] if n in t for i in l)for n in ['0939','0974']}
from core13 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='U1');activate(sc,0);ob=ids(sc);o=ob['0939']
bones=np.load('../V52.12/Temp/filmSeq.npz');bn=list(bones['bn']);bt=bones['r'];print(bt.shape)
g=h.faces(d,f[1]);p=v[:,g['0939'][0]];q=v[:,g['0974'][0]]
rt=[]
for idx in (873,876):
 a=o.data.vertices[idx]
 z=[(bn.index(o.vertex_groups[w.group].name),w.weight) for w in a.groups if o.vertex_groups[w.group].name in bn]
 print(idx,z,np.where(np.linalg.norm(p[0]-p[0,idx],axis=1)<.01))
 rt.append(sum(bt[:,i]*w for i,w in z)/sum(w for i,w in z))
rt=np.stack(rt,1)
from itertools import product
indices=[1,130,37,149,120,25,160,85,140,0,155]+list(set(range(171))-{1,130,37,149,120,25,160,85,140,0,155})
def tree(p,a):return h.BVHTree.FromPolygons(p.tolist(),a.tolist(),all_triangles=True)
items=[]
for i in indices:
 sl=g["0939"][0];f0=f[i,g['0939'][1].shape[0]*0:];a=f0[(f0[:,0]>=sl.start)&(f0[:,0]<sl.stop)]-sl.start
 a=a[np.isin(a,[873,876]).any(1)]
 sl=g["0974"][0];b=f0[(f0[:,0]>=sl.start)&(f0[:,0]<sl.stop)]-sl.start
 Q=q[i].astype('d')*.001
 items.append((i,a,b,Q,tree(Q,b)))
good=[];best=999
for u in sorted(product(range(-7,8),repeat=3),key=lambda z:np.linalg.norm(z)):
 shift=np.array(u)*.55
 score=0
 for i,a,b,Q,y in items:
  P0=p[i].astype('d')*.001;P0[[873,876]]+=(rt[i]@shift)*.001
  score+=h.hits(P0,a,tree(P0,a),Q,b,y)
  if score>min(best,8):break
 if score<best:best=score;print('best',best,shift,flush=True)
 if score==0:
  good.append(shift)
  if len(good)>=8:break
print(good)
