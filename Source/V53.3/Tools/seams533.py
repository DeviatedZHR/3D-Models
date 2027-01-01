"""Evaluated attached geometry and independent contact audit."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from core533 import *
from sleeve12 import mesh,points
from hits533 import hits,BVHTree
def tree(m,p):
 q=p*.001;m.calc_loop_triangles();t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return q,t,BVHTree.FromPolygons(q.tolist(),t.tolist(),all_triangles=True)
rr.load(D/args[0])
rep={}
for sc in B.scenes:
 k=sc['trial'];activate(sc,171)
 ob=ids(sc);o=next(x for x in sc.objects if x.get("surface53"))
 assert o.data.materials[0]==ob["Dress"].data.materials[0]
 assert {'Panel','Cut','UVMap'}==set(o.data.uv_layers.keys())
 m=o.data;edges=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',edges.ravel())
 def lengths(a):return np.linalg.norm(a[edges[:,0]]-a[edges[:,1]],axis=1)
 v=[];report={};peak=0.
 for j in range(172):
  activate(sc,j);m=mesh(o);loc=points(m);v.append(loc);t=tree(m,loc)
  if j==1:l0=lengths(loc)
  if j>0:peak=max(peak,float((lengths(loc)[l0>2]/l0[l0>2]).max()))
  if j==171:f=t[1].copy()
  for a in ('self','0972','Metal','0937','0940','Cascade','0953','0948','0949','0950','0010','0538','0539'):
   if a=='self':pair=t
   else:
    other=mesh(ob[a]);pair=tree(other,points(other))
   n=hits(*t,*pair,unique=a=='self')
   if n:report.setdefault(a,[]).append((j,n))
 v=np.stack(v).astype('f')
 if k=='S0':assert np.abs(v-np.load(D.parent/'V53.2/Temp/sewnR1.npz')['v']).max()<.001
 np.savez(U/('sewn'+k+'.npz'),v=v,f=f)
 rep[k]=dict(vertices=len(v[0]),quads=len(o.data.polygons),peak=peak,contacts=report)
 print(k,peak,{k:len(t) for k,t in report.items()},flush=True)
rr.dump(D/'Audit/sewing.json',rep)
