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
  print(frame,k,counts(v),[counts(v+np.maximum(0,t*.001-a)[:,None]*n)for t in (1,2,3,4,5,6)])

