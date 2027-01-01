import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd().parent/'V52.11/Tools'),str(Path.cwd()/'Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
o=ob['0972'];m=o.data
import body12
import time
x0=time.time()
print(body12.apply(sc,ob));print('elapsed',time.time()-x0)
print('VUs',len(o.data.vertices),len(o.data.shape_keys.key_blocks[0].data))
w=np.array([sum(g.weight for g in v.groups) for v in o.data.vertices])
print('weights',np.min(w),np.max(w))
for name in ['0959','0960']:body12.knee(ob[name],ar)
from mathutils.bvhtree import BVHTree
def probe():
 for i in [0,114,117,120,150,155,157,158,159,160]:
  activate(sc,i)
  dg=C.evaluated_depsgraph_get()
  def tri(o):
   m=o.evaluated_get(dg).data;m.calc_loop_triangles();v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel());f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
   b=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
   return b,v*1000,f
  b,v,f=tri(o)
  if i==0:v0=v.copy()
  print('F',i, [round(k.value,3)for k in m.shape_keys.key_blocks[5:]])
  for name in ['0972','0938','0940','0973','0958','0959','0960','Dress']:
   if name=='0972':bo,q,g=b,v,f
   else:bo,q,g=tri(ob[name])
   hits=[(a,c) for a,c in b.overlap(bo) if bo!=b or a<c and not set(f[a])&set(f[c])]
   if not hits:continue
   if bo==b:vtx=np.unique(f[np.array(hits).ravel()])
   else:vtx=np.unique(f[np.array(hits)[:,0]])
   print(name,len(hits),'p0',v0[vtx].min(0).round(1),v0[vtx].max(0).round(1),'p1',v[vtx].min(0).round(1),v[vtx].max(0).round(1))
   if False:
    for a,c in np.asarray(hits)[::max(1,len(hits)//5)]:
     print([[(o.vertex_groups[t.group].name,round(t.weight,2)) for t in m.vertices[g[0]].groups if t.weight>.02] for g in (f[a],f[c])],v0[f[a]].mean(0).round(1),v0[f[c]].mean(0).round(1))
  if False:
   for bone in ar.pose.bones:
    if bone.name in ('DEF-UpperArm_1.L','DEF-Forearm_1.L','DEF-UpperArm_2.L','DEF-Thigh_1.L','DEF-Thigh_2.L','DEF-Knee_1.L','DEF-Knee_2.L','DEF-Forearm_1.R'):
     print(bone.name,np.round(np.array(bone.head)*1000,1),np.round(np.array(bone.tail)*1000,1),np.round(bone.matrix_basis.to_euler()[:],3))
probe()
