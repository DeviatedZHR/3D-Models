import sys,os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core12 import *
from mathutils.bvhtree import BVHTree
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc);ar=rigof(sc);o=ob['0939']
def data(n):
 m=ob[n].evaluated_get(C.evaluated_depsgraph_get()).data;m.calc_loop_triangles()
 p=morph10.coords(m.vertices)
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return p,f,BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
def hits(a,b=None):
 p,t,g=a;q,u,h=b if b is not None else a
 j=np.array(g.overlap(h),int)
 if not len(j):return []
 if b is None:
  j=j[j[:,0]<j[:,1]]
 if not len(j):return []
 a=p[t[j[:,0]]];b=q[u[j[:,1]]]
 keep=np.linalg.norm(a[:,:,None,:]-b[:,None,:,:],axis=3).min((1,2))>.002
 return j[keep].tolist()

def shift(j,x,y,z):
 from mathutils import Vector
 for k in o.data.shape_keys.key_blocks:k.data[j].co+=Vector((x,y,z))*.001
 o.data.update();o.data.shape_keys.update_tag()
for j,x,y,z in [(597,-1,0,-.4),(597,0,-.5,0),(597,0,.5,0),(601,1,0,.4),(601,.6,0,.35),(596,1.,0,.6),(596,1.4,.2,.6),(597,-1,-.3,-.4),(597,-2,0,-1)]:
 shift(j,x,y,z);result=[]
 for f in [0,1,13,25,37,85,120,130,150,160]:
  activate(sc,f);p,t,g=data('0939');hit=hits((p,t,g));result.append((len(hit),sum(any(i in t[a] or i in t[b] for i in [597,601,596,603])for a,b in hit)))
  if not f:print(j,x,y,z,hit[:5],end=' ')
 print(result)
 shift(j,-x,-y,-z)

