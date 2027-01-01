import bpy,sys,json
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parents[1]
def tree(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
d=dict(np.load(base/'Temp/cuffprobe.npz'))
def dist(x,t):
 nearest=[t.find_nearest(u)for u in x]
 p=np.array([a[0]for a in nearest])
 n=np.array([a[1]for a in nearest])
 return n,np.sum(n*(x-p),1)
def ramp(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
for frame in [int(k[5:]) for k in d if k.startswith('0935_')]:
 f='_'+str(frame);p=d['0972'+f];b=tree(p,d['0972t'])
 for side,(k,arm,blue) in enumerate([('0935','0938','0941'),('0936','0939','0942')]):
  v=d[k+f];u=d[arm+f];w=d[blue+f]
  r=tree(u,d[arm+'t']);s=tree(w,d[blue+'t'])
  def counts(x):
   q=tree(x,d[k+'t'])
   return tuple(len(q.overlap(a))for a in [b,r,s])

  n,a=dist(v,b)
  if frame not in (354,1690,1373):continue
  q=tree(v+np.maximum(0,.004-a)[:,None]*n,d[k+'t'])
  print(frame,k)
  for y,key,geo in [(u,arm,r),(w,blue,s)]:
   hits=q.overlap(geo)
   if not hits:continue
   i,j=np.array(hits).T
   ids=np.unique(d[key+'t'][j])
   print(key,len(hits),'ids',ids,'skin',np.round(dist(y[ids],b)[1]*1000,1),'cuff',np.round(dist(y[ids],q)[1]*1000,1))
   print('base',np.round(d[key+'_354'][ids]*1000).astype(int).tolist())
