import sys
sys.path.insert(0,'Tools')
from core12 import *
from mathutils.bvhtree import BVHTree
import sleeve12 as sl
rr.load(U/'recover.blend');sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0)
arm=rigof(sc);o=ids(sc)['0953'];print('mod',[(m.type,m.name) for m in o.modifiers]);p=sl.points(o.data)
print(p.min(0),p.max(0))
def mf(n):
 m=sl.mesh(ids(sc)[n]);m.calc_loop_triangles()
 q=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',q.ravel())
 return sl.points(m),q
for fr in [25,37,85,130,150,160]:
 activate(sc,fr);a,f=mf('0940');b,g=mf('0953');M=sl.spin(arm,o)
 tr=BVHTree.FromPolygons(a.tolist(),f.tolist(),all_triangles=True)
 def check(b):
  return tr.overlap(BVHTree.FromPolygons(b.tolist(),g.tolist(),all_triangles=True))
 j=np.array(check(b))
 if not len(j):continue
 co=p[g[j[:,1]]].mean(1);print(fr,len(j),np.round(co.min(0)),np.round(co.max(0)))
 for vec in [[-1,0,0],[-.75,0,-1],[0,-1,-.5]]:
  dx=M@np.asarray(vec)
  print(vec,[len(check(b+i*dx))for i in (1,2,4,6,8,12)])

