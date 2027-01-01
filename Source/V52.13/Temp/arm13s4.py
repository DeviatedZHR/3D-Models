import sys
sys.path.insert(0,'Tools');sys.path.insert(0,'Temp')
from core13 import *
import sleeve12 as sl
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='U1')
activate(sc,0);ob=ids(sc);arm=rigof(sc)
import sleeve13extra as z
import hits13 as hh
from mathutils.bvhtree import BVHTree
z.apply(sc,ob)
import arm13stretch;arm13stretch.apply(sc,ob)
for i in range(112,130):
 activate(sc,i)
 def tree(n):
  m=sl.mesh(ob[n]);p=sl.points(m)*.001;m.calc_loop_triangles()
  f=np.empty((len(m.loop_triangles),3),'i')
  m.loop_triangles.foreach_get('vertices',f.ravel())
  return p,f,BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
 d=tree('0943')
 a,b,c=tree('0938'),tree('0939'),tree('0940')
 print(i,hh.hits(*a,*a,unique=True),hh.hits(*a,*tree("0972")),hh.hits(*b,*b,unique=True),hh.hits(*a,*d),hh.hits(*b,*d),hh.hits(*c,*d),hh.hits(*d,*d,unique=True))
