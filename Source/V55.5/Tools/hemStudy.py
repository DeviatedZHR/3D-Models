from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1];d=dict(np.load(base/'Temp/skirts.npz'))
def ramp(v,lo,hi):
 t=np.clip((v-lo)/(hi-lo),0,1);return t*t*(3-2*t)
def field(p,body):
 x,y,z=p.T
 l,r=[body[idx,1].mean()-.007415 for idx in [[2314,2194],[8751,8631]]]
 w=ramp(x,-.094,.094)
 front=ramp(y,.065,-.093)
 back=ramp(y,-.028,.087)
 height=np.clip(1.012-z,0,.236)
 pos=(w*max(-l,0)+(1-w)*max(-r,0))*height*2.50
 neg=(w*max(l,0)+(1-w)*max(r,0))*height*1.48
 inflate=(pos+neg)*ramp(abs(x),.06,.165)
 return np.stack([inflate*x*1.71,-pos*front+neg*back,.235*pos*front+.075*neg*back],axis=1)
def tree(n,v,mask=None):
 t=d[n+'t']
 if mask is not None:t=t[mask[t].sum(1)>=2]
 return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
for f in [354,372,382,387,391,393,395,398,403,408,412,417,420,422,429,466]:
 a=d['0972'+str(f)];b=d['0972354'];body=tree('0972',a,(b[:,2]<.955)&(abs(b[:,0])<.205))
 for n in ('dress','Cascade','0940'):
  v=d[n+str(f)];tri=d[n+'t']
  v1=v+field(v,a)
  before=body.overlap(tree(n,v));after=body.overlap(tree(n,v1))
  if before or after:
   print(f,n,len(before),len(after),end=' ')
   if after:
    p=v1[tri[[j for k,j in after]]].mean(1)
    print(np.round(p.min(0)*1000).astype(int),np.round(p.max(0)*1000).astype(int))
   else:print()
