import sys
sys.path.insert(0,'D:/model/V52.16/Tools')
from core16 import *
from sleeve12 import mesh,points
from mathutils.bvhtree import BVHTree
rr.load(D/args[0]);sc=next(s for s in B.scenes if s['trial']=='C3');ob=ids(sc)
def grab(n):
 m=mesh(ob[n]);p=points(m);m.calc_loop_triangles();f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return p,f,BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
activate(sc,0)
rest={n:grab(n)[0]for n in ['0937']}
for j in [7, 65, 110, 113, 116, 119, 137, 140, 143]:
 activate(sc,j)
 a,b,t=grab('0937')
 for n in rest:
  v,f,t2=grab(n)
  h=[(i,l)for i,l in t.overlap(t2) if ((n!='0937' or i<l)and np.linalg.norm(a[b[i]][:,None]-v[f[l]][None,:],axis=2).min()>.003)]
  if h:
   ix,iy=np.array(h).T;w=rest['0937'][b[ix]].reshape(-1,3)
   print(j,n,len(h),np.round(w.min(0),1),np.round(w.max(0),1),b[ix[:2]].tolist(),f[iy[:2]].tolist(),rest['0937'][b[ix[0]]].mean(0).round(1))
 print(j,[round(k.value,2)for k in ob['0937'].data.shape_keys.key_blocks if '5215' in k.name])
