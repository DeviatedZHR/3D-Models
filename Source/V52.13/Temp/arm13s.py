import sys
sys.path.insert(0,'Tools')
import hits13 as hh
import numpy as np
from mathutils.bvhtree import BVHTree
v=np.load('Temp/filmU1.npy',mmap_mode='r')
t=np.load('Temp/trisU1.npy',mmap_mode='r')
d=dict(np.load('Temp/U1.npz'))
for i in [26,48,155,34,35,39,40]:
 g=hh.faces(d,t[i])
 def surf(k):
  sl,f,ff=g[k]
  return v[i][sl],f,BVHTree.FromPolygons((v[i][sl].astype(float)*.001).tolist(),ff,all_triangles=True)
 for a,b in [('0939','0939'),('0938','0940'),('0939','0940')]:
  p,f,c=surf(a);q,z,r=surf(b)
  for j,k in c.overlap(r):
   if a==b and j>=k:continue
   x=p[f[j]];y=q[z[k]]
   if ((x[:,None,:]-y[None,:,:])**2).sum(2).min()<.002**2:continue
   print(i,a,b,f[j],z[k],'F0',v[0][g[a][0]][f[j]].mean(0).round(1))
   if i in [26,155,35]:print(x.round(3),y.round(3))
 if i==26:
  for a in ['0939','0938']:
   p,f,c=surf(a);u=v[:,g[a][0]]
   e=np.unique(np.sort(np.concatenate([f[:,[j,(j+1)%3]] for j in range(3)],0),axis=1),axis=0)
   d0=np.linalg.norm(u[:,e[:,0]]-u[:,e[:,1]],axis=-1)
   ratio=d0[130]/np.maximum(d0[0],.01)
   idx=np.argsort(-ratio)[:3]
   print('strain',a,e[idx],ratio[idx],u[0,e[idx]].mean(1))
