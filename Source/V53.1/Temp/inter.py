import sys
sys.path.insert(0,'D:/model/V53.1/Tools')
from hits531 import *
d=dict(np.load(T/'Q1.npz'));v=np.load(T/'filmQ1.npy',mmap_mode='r');fs=np.load(T/'trisQ1.npy',mmap_mode='r')
for tt,n in enumerate(json.loads((A/'hitsQ1.json').read_bytes())['frames']['coatSelf']):
 if not n:continue
 t=tt+1;sl,f,tr=faces(d,fs[t])['0940'];q=np.asarray(v[t,sl],dtype='d')*.001
 b=BVHTree.FromPolygons(q.tolist(),tr,all_triangles=True)
 for i,j in b.overlap(b):
  if i<j and not(set(f[i])&set(f[j])):
   p=q[f[i]];r=q[f[j]]
   if np.min(np.linalg.norm(p[:,None]-r[None,:],axis=2))>.000002:print(t,i,j,f[i],f[j],(p*1000).round(3),(r*1000).round(3),flush=True)

