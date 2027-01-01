import sys
sys.path.insert(0,'Tools')
from core12 import *
from mathutils.bvhtree import BVHTree
import tension12,sleeve12 as sl
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0)
ob=ids(sc);o=ob['Dress'];print(tension12.apply(sc,ob))
def surf(n):
 m=sl.mesh(ob[n]);m.calc_loop_triangles()
 q=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',q.ravel())
 return sl.points(m),q
activate(sc,1);p,f=surf('Dress');e=np.unique(np.sort(np.concatenate([f[:,(0,1)],f[:,(1,2)],f[:,(2,0)]]),axis=1),axis=0);X,Y,Z=p[e].mean(1).T;l=sl.lengths(p[e[:,0]]-p[e[:,1]]);mask=(Z<1070)&(l>2)
def tree(v,f):return BVHTree.FromPolygons((v*.001).tolist(),f.tolist(),all_triangles=True)
for i in range(130,171):
 activate(sc,i);q,f=surf('Dress');a=tree(q,f)
 j=np.array(a.overlap(a),'i').reshape((-1,2));j=j[j[:,0]<j[:,1]]
 u,w=f[j[:,0]],f[j[:,1]];cnt=(~(u[:,:,None]==w[:,None,:]).any((1,2))).sum()
 rest={n:len(a.overlap(tree(*surf(n)))) for n in ('0972','0973','0940','Middle','Turn','Cascade','0952','0953')}
 r=sl.lengths(q[e[:,0]]-q[e[:,1]])/np.maximum(.001,l)
 if i==160:
  bad=~(u[:,:,None]==w[:,None,:]).any((1,2))
  print('bad',p[np.unique(np.hstack([u[bad],w[bad]]))].round())
  print('max',p[e[(r*mask).argmax()]])
 if i%5==0 or cnt or sum(rest.values()):print(i,cnt,(r[mask]>2).sum(),r[mask].max(),{n:v for n,v in rest.items() if v},flush=True)
