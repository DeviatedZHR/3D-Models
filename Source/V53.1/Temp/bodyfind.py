from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')];sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,spin,mesh,frame
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='P3');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
import hits53 as hit,body531
p=points(mesh(o));pars=[float(z)for z in args];body531.apply(sc,ob,*pars)
for j in [171,1,170]:
 activate(sc,j)
 def BV(n):
  m=mesh(ob[n]);q=points(m);m.calc_loop_triangles();ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
  return hit.BVHTree.FromPolygons(q.tolist(),ix.tolist(),all_triangles=True),q,ix
 a,b,c=BV('0972');d,e,f=BV('Dress')
 for x,y in a.overlap(d):
  print(j,x,y,'base',p[c[x]].round(1).tolist(),'new',b[c[x]].round(1).tolist(),'dress',e[f[y]].round(1).tolist())
