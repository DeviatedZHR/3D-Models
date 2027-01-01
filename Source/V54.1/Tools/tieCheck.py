import numpy as np,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1];T=R/'Temp';D=np.load(T/'tieGeom.npz');X=np.load(T/'tiePoints.npz')
keys=['Metal','Pin','Seat','0948','0949','0950']
ts={};F={};P={}
for k in keys:
 p=X[k]if k in X else D[k+'p'];f=D[k+'f']
 ts[k]=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
 P[k]=p;F[k]=f
for i,k in enumerate(keys[3:]):
 f=F[k]
 for q in keys[:4+i]:
  h=np.array(ts[k].overlap(ts[q]),int).reshape(-1,2)
  if k==q:
   h=h[h[:,0]<h[:,1]]
   b=X[k+'w'][f]
   h=h[(b[h[:,0],:,None]!=b[h[:,1],None,:]).all((1,2))]
  if len(h):
   print(k,q,len(h),np.unique(f[h[:,0]]),np.unique(F[q][h[:,1]])[:30])
   if k==q:print(f[h[:5,0]],f[h[:5,1]])
