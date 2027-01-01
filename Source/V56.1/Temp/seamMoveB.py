from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree as BV
out=Path(__file__).resolve().parent
a=dict(np.load(out/'seamComp.npz'))
frames=[int(k[4:])for k in a if k.startswith('0940') and k[4:].isdigit()]
keys=['0940','0943','0939','0938','0972','Dress']
t={k:a[k+'t'] for k in keys}
def ramp(x,u,v):
 w=np.clip((x-u)/(v-u),0.,1.);return w*w*(3-2*w)
def trial(target,fs,offsets):
 tri=t['0940'][np.isin(t['0940'],target).any(1)]
 ids,ix=np.unique(tri.ravel(),return_inverse=True);ix=ix.reshape(-1,3);indices=np.where(np.isin(ids,target))[0]
 F=[]
 for f in fs:
  coat=a['0940'+str(f)]
  p=coat[ids];seam=a['0943'+str(f)]
  rise=(coat[171]-coat[170])[2]*1e3
  fac=ramp(rise,8.,12.8) if 169 in target else ramp((coat[54]-coat[951])[1]*1e3,-3.,-20.)
  if fac<.001:continue
  trees={}
  for k in keys[2:]:
   v=a[k+str(f)];u=t[k];q=v[u]
   u=u[((q.min(1)<p.max(0)+.009)&(q.max(1)>p.min(0)-.009)).all(1)]
   if len(u):trees[k]=(BV.FromPolygons(v.tolist(),u.tolist(),all_triangles=True),v[u])
  F.append((f,p,trees,seam,fac))
 def score(offset):
  bad=[]
  for f,p,trees,seam,fac in F:
   v=p.copy();v[indices]+=offset*.001*fac
   b=BV.FromPolygons(v.tolist(),ix.tolist(),all_triangles=True)
   u=seam.copy()
   if 171 in target:u[19]+=offset*.001*fac
   trees['0943']=(BV.FromPolygons(u.tolist(),t['0943'].tolist(),all_triangles=True),u[t['0943']])
   for k,(tree,u) in trees.items():
    for i,j in b.overlap(tree):
     if k=='0943' and np.linalg.norm(v[ix[i]][:,None]-u[j][None],axis=-1).min()<1.e-6:continue
     bad.append((f,k))
  return bad
 for q in offsets:
  r=score(np.array(q))
  print(target,q,len(r),r[:3],flush=True)

for target in [[169],[169,129,173],[169,129],[169,173]]:
 trial(target,frames,[[x,-z,z] for x in [-1,0,1] for z in [1,2,3,4,5,6,8]])
trial([79,82],frames,[[0,y,z] for y in [1.,1.5,2.,2.5] for z in [-1.5,-1.,-.5,0]])
