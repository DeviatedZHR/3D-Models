from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from mathutils.bvhtree import BVHTree
def values(o,dg,debug=False):
 for key,name,subsets in [('0955','0941',[(0,229),(229,453)]),('0956','0942',[(471,695),(238,471)])]:
  ob=o[key];v,f=b16.geom(ob,dg)
  w,t=b16.geom(o[name],dg);tree=b16.tree(w,t)
  for i,(lo,hi)in enumerate(subsets):
   pts=v[lo:hi]
   sub=f[(f.min(1)>=lo)&(f.max(1)<hi)]
   out=tree.find_nearest(pts.mean(0))[1];sgn=np.sign(np.dot(out,pts.mean(0)-w.mean(0)))
   dists=np.array([float(np.dot(p-n[0],n[1])*sgn) for p in pts for n in [tree.find_nearest(p)]])
   n=np.linalg.svd(pts-pts.mean(0),full_matrices=False)[2][-1]
   n*=np.sign(n@(pts.mean(0)-w.mean(0)))
   z=b16.hits(tree,b16.tree(v,sub))
   print(key,i,lo,hi,'cross',len(z),'min, med, max',np.round(np.percentile(dists,[0,50,100]),2),'n',n.round(3),'out',np.round(np.array(out)*sgn,3),flush=True)
if __name__=='__main__':
 s,o=load541()
 for f in [171,37,130,160]:
  s.frame_set(f);print('frame',f)
  values(o,C.evaluated_depsgraph_get())

