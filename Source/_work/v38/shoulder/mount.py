import bpy,numpy as np
from pathlib import Path
import runpy
def apply(s,factors=(1.,1.,1.,1.)):
 old=s.frame_current;s.frame_set(1)
 B=runpy.run_path(str(Path(__file__).resolve().parent/'apply.py'))
 arm=s.objects[B['N'][1]];world=B['world'];pts=B['pts'];L=bpy.context.view_layer
 ids=[152,153,156,158]
 orig=world(arm)[ids]
 target=arm.vertex_groups['V36-Rigid-UpperArm_1.L']
 for i,x in zip(ids,factors):
  gs={g.group:g.weight for g in arm.data.vertices[i].groups}
  for idx,w in gs.items():
   group=arm.vertex_groups[idx]
   v=(1.-x)*w+(x if idx==target.index else 0)
   if v:group.add([i],v,'REPLACE')
   else:group.remove([i])
 for it in range(6):
  arm.data.update();L.update()
  ds=orig-world(arm)[ids];err=float(np.linalg.norm(ds,axis=1).max())
  if err<.0005:break
  pos=pts(arm);pos[ids]+=ds@np.linalg.inv(np.array(arm.matrix_world)[:3,:3]).T*.001
  arm.data.vertices.foreach_set('co',np.ascontiguousarray(pos,'f').ravel())
 assert err<.01
 s.frame_set(old);L.update()
 return dict(vertices=ids,factors=factors,rest_error_mm=err)
