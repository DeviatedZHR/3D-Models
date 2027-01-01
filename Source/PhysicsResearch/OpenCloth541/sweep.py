import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify as m
import numpy as np
m.init()
u=m.full['out']['p'][-1]
w=np.clip(1.-np.linalg.norm((u-[169,-127,905])/[170,175,136],axis=1),0.,1.);w=w*w*(3-2*w)
D=np.arange(128);z=1-2*(D+.5)/len(D);h=(1-z*z)**.5;theta=2.399963*D
dirs=np.stack([h*np.cos(theta),h*np.sin(theta),z],1)
for i in [161,158,156,162]:
 v,f=m.raw('out',i);f=f[(w[f]>0).any(1)]
 b={k:m.tree(*m.raw(k,i))for k in ('mid','side','turn','in','flap','body','short')}
 def ok(d):
  a=m.tree(v+d*w[:,None],f)
  return all(not a.overlap(tree) for tree in b.values()) and not m.selfhit(a,f)
 for dist in [3,5,8,10,13,18,23]:
  ids=[j for j,d in enumerate(dirs)if ok(d*dist)]
  if ids:print(i,dist,len(ids),ids[:8],dirs[ids].mean(0).round(2),flush=True)
  if len(ids)>=18:break