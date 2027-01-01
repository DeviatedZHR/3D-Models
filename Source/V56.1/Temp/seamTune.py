from pathlib import Path
from mathutils.bvhtree import BVHTree as BV
from collections import Counter
import numpy as np,sys
out=Path(__file__).resolve().parent
d=dict(np.load(out/'seamSample.npz'))
lines={'0938':[[99,100,104,105]],'0939':[[747,748,752,753]],'0940':[[2231,2234,2235,2239],[85,105,106,109]],'0943':[[88,82,78,80],[184,190,192,196],[89,83,79,81],[185,191,193,197]]}
keys=list(lines)
tri={k:d[k+'t'] for k in keys};frames=d['frames']
def near(key):
 zones=d[key+'354'][tri[key]]
 mask=(zones[:,:,2].max(1)>1.21)&(zones[:,:,2].min(1)<1.32)&(zones[:,:,1].min(1)<0)
 return tri[key][mask]
tri={k:near(k) for k in keys}
def calc(a=.23,b=.52,gain=1,relax=0,motion=(0,0,0),target=[117,121,122,125],verbose=False):
 hits=Counter();n=0;peak=0
 for f in frames:
  v={k:d[k+str(f)].copy() for k in keys}
  for k,group in lines.items():
   p=v[k]
   for i,j,l,m in group:
    for vertex,h in [(j,a),(l,b)]:
     of=p[i]*(1-h)+p[m]*h-p[vertex]
     p[vertex]+=gain*of
     peak=max(peak,np.linalg.norm(of*gain))
  v['0940'][target]+=np.asarray(motion)*.001
  def tree(k):return BV.FromPolygons(v[k].tolist(),tri[k].tolist(),all_triangles=True)
  tr=tree('0943')
  for k in keys[:3]:
   h=tr.overlap(tree(k))
   if not h:continue
   p,q=np.array(h).T
   u,w=tri[k][q],tri['0943'][p]
   mask=np.linalg.norm(v[k][u][:,:,None]-v['0943'][w][:,None],axis=-1).min((1,2))>1e-6
   for i,j in zip(u[mask],w[mask]):
    pair=(k,tuple(i.tolist()),tuple(j.tolist()))
    if verbose and not hits[pair]:print(f,pair,flush=True)
    hits[pair]+=1;n+=1
 print(a,b,gain,motion,round(peak*1000,3),'hit',n,'type',len(hits),hits.most_common(4),flush=True)
 return hits
if __name__=='__main__':
 for a,b in [(.25,.50),(.33,.66),(.22,.40),(.19,.60),(.23,.48)]:calc(a,b,verbose=a==.25)
 for w in [.7,.85,.96]:calc(.25,.50,w)
