from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
exec((base/'Tools/curl.py').read_text('utf8'))
from mathutils.bvhtree import BVHTree
import numpy as np
o=obj('0538');print('vg',[(v.index,v.name) for v in o.vertex_groups],[(m.name,m.type) for m in o.modifiers],o.parent)
print('mesh',o.name,o.matrix_world,o.matrix_parent_inverse)
ev=evaluate(o);geo=ev.data;geo.calc_loop_triangles()
P=np.array([ev.matrix_world@v.co for v in geo.vertices])*1000.
bvh=BVHTree.FromPolygons(P.tolist(),[p.vertices[:] for p in geo.loop_triangles],all_triangles=True)
for sign in [-1,1]:
 print('side',sign)
 for z in range(1610,1400,-10):
  r=[]
  for x in range(54,119,8):
   pt,n,i,d=bvh.ray_cast(Vector((sign*x,-300,z)),Vector((0,1,0)))
   r.append(int(pt[1]) if pt else 0)
  print(z,r)
 for z in [1575,1535,1480,1430]:
  pt,n,i,d=bvh.ray_cast(Vector((sign*77,-300,z)),Vector((0,1,0)))
  if pt:print(z,[(v.group,round(v.weight,3))for v in o.data.vertices[geo.loop_triangles[i].vertices[0]].groups])
print('mats',[m.name for m in o.data.materials])
for j in [171,85,37,160]:
 s.frame_set(j);update()
 a=o.modifiers[0].object;ar=evaluate(a)
 def deform(n):
  b=ar.pose.bones[n];return np.array(ar.matrix_world@b.matrix@b.bone.matrix_local.inverted()@ar.matrix_world.inverted())
 print(j,deform('DEF-Head'),np.round([np.abs(deform(v.name)-deform('DEF-Head')).max() for v in o.vertex_groups if 'Temple' in v.name],4))
print('bones',[(b.name,b.matrix) for b in o.modifiers[0].object.pose.bones if b.name.lower()=='def-head'])
