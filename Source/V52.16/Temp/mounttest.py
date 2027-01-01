from pathlib import Path
import sys, os
pth=Path(__file__).resolve().parent.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(pth/'Tools'),str(pth.parent/'V52.15/Tools')]
from core15 import *
rr.load(P)
sc=next(s for s in B.scenes if s.get('trial')=='B3')
ob=ids(sc)
activate(sc,0)

import mount16, hits15
import hits15
sys.path.insert(0,str(pth/'Temp'));import mountcurve
print(mount16.apply(sc,ob),mountcurve.return_hook(sc,ob),flush=True)
from mathutils.bvhtree import BVHTree
l=dict(np.load(pth/'Temp/mountref.npz'))['l']
groups=[np.isin(l,k) for k in [[0,1,7,8,9],[2,3,4],[5,6]]]
frames=[]
def sample(n):
 o=ob[n].evaluated_get(dg)
 m=o.data
 pts=morph10.coords(m.vertices)
 m.calc_loop_triangles()
 tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel())
 return pts,tri,BVHTree.FromPolygons((pts*.001).tolist(),tri.tolist(),all_triangles=True)
for f in (130,136,147):
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 z,t,md=sample('0956')
 for u,v in md.overlap(md):
  if u>=v or set(t[u])&set(t[v]):continue
  p=z[t[u]];q=z[t[v]]
  if np.linalg.norm(p[:,None]-q[None],axis=-1).min()>.002:
   print('pair',f,t[u],t[v],p.round(4),q.round(4))

