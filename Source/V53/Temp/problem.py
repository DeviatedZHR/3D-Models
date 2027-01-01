import sys,numpy as np
sys.path.insert(0,'D:/model/V53/Tools')
from core53 import *
import hits53 as hit
from sleeve12 import mesh,points
rr.load(D/args[0]);sc=next(s for s in B.scenes if s['trial']=='P3');ob=ids(sc)
for n,t in [('0939','0939'),('0942','0956'),('0938','0938')]:
 activate(sc,0);base=points(mesh(ob[n]))
 ns={}
 for f in range(172):
  activate(sc,f)
  def tree(a):
   m=mesh(ob[a]);m.calc_loop_triangles();ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',ix.ravel())
   q=np.asarray(points(m),dtype='d')*.001
   return q,ix,hit.BVHTree.FromPolygons(q.tolist(),ix.tolist(),all_triangles=True)
  p,ix,a=tree(n);q,iy,b=tree(t)
  for i,j in a.overlap(b):
   if n==t and (i>=j or set(ix[i])&set(iy[j])):continue
   if np.linalg.norm(p[ix[i]][:,None]-q[iy[j]],axis=2).min()<=2e-6:continue
   ns.setdefault(i,[]).append(f)
 for i,fs in ns.items():
  x,y,z=base[ix[i]].T;u=abs(x)-247;v=z-1189
  print(n,i,min(fs),max(fs),len(fs),np.stack([u*.679-v*.735,u*.735+v*.679,y]).round(1).tolist(),flush=True)
