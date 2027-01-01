from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree as BV
base=Path(__file__).resolve().parent
a=dict(np.load(base/'seamComp.npz'))
keys=['0940','0943','0939','0938','0972','Dress']
t={k:a[k+'t']for k in keys}
def trial(target,frames):
 tri=t['0940'][np.isin(t['0940'],target).any(1)]
 ids,ix=np.unique(tri.ravel(),return_inverse=True)
 ix=ix.reshape(-1,3);indices=np.where(np.isin(ids,target))[0]
 F=[]
 for f in frames:
  p=a['0940'+str(f)][ids]
  trees={}
  for k in keys[1:]:
   v=a[k+str(f)];u=t[k];q=v[u]
   u=u[((q.min(1)<p.max(0)+.009)&(q.max(1)>p.min(0)-.009)).all(1)]
   if len(u):trees[k]=(BV.FromPolygons(v.tolist(),u.tolist(),all_triangles=True),v[u])
  F.append((f,p,trees))
 def score(offset):
  bad=0
  for f,p,trees in F:
   v=p.copy();v[indices]+=offset*.001
   b=BV.FromPolygons(v.tolist(),ix.tolist(),all_triangles=True)
   for k,(tree,u) in trees.items():
    for i,j in b.overlap(tree):
     if k=='0943' and np.linalg.norm(v[ix[i]][:,None]-u[j][None],axis=-1).min()<1.e-6:continue
     bad+=1
  return bad
 print('target',target)
 for i in range(3):
  print(i,[(s,score(np.eye(3)[i]*s)) for s in [-6,-4,-3,-2,-1,-.5,-.25,0,.25,.5,1,2,3,4,6]])

tr=[1165,1166,1167,1280,1281,1282,1283,1299,1300,1301]
trial([2226],tr)
trial([2226,2227],tr)
trial([2233],tr)
trial([2236],tr)
trial([2233,2236],tr)
