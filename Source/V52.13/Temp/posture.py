import sys
sys.path.insert(0,'Tools')
from core13 import *
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from sleeve12 import points,mesh
rr.load(U/(args[0]+'.blend'));sc=next(s for s in B.scenes if s['trial']=='U1');activate(sc,170)
ar=rigof(sc);obs=ids(sc)
pairs='0938/0972 0939/0972 0938/0940 0939/0940 0939/0953 0942/0953 0941/0940 0942/0940 0941/0972 0942/0972 0937/0958 0937/0954 0941/0729 0942/0612 0955/0940 0956/0940'.split()
def get(n):
 m=mesh(obs[n]);m.calc_loop_triangles();f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return BVHTree.FromPolygons((points(m)*.001).tolist(),f.tolist(),all_triangles=True)
d={}
def pose(deg,fore,pitch):
 for sign,side in [(1,'L'),(-1,'R')]:
  for name,ang in [('UpperArm_1',deg),('Forearm_1',fore)]:
   b=ar.pose.bones['DEF-'+name+'.'+side]
   if b.name not in d:d[b.name]=b.rotation_quaternion.copy()
   M=b.bone.matrix_local.to_3x3().normalized()
   R=Matrix.Rotation(math.radians(sign*ang),3,'Y')
   if name=='UpperArm_1': R=Matrix.Rotation(math.radians(pitch),3,'X')@R
   b.rotation_quaternion=(M.transposed()@R@M@d[b.name].to_matrix()).to_quaternion()
 C.view_layer.update();trees={}
 for n in set('/'.join(pairs).split('/')):trees[n]=get(n)
 counts=[len(trees[a].overlap(trees[b])) for a,b in (s.split('/')for s in pairs)]
 q=ar.pose.bones['DEF-Wrist.L'].head
 print(deg,fore,pitch,round(q.x*1000),round(q.y*1000),sum(counts),{k:v for k,v in zip(pairs,counts)if v},flush=True)
for dg in [3.25,2.8,2.2]:
 for fore in [0,-1.5,-3]:
  for pitch in [0,-3,-6,-9,3]:pose(dg,fore,pitch)

