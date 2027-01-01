"""Carry shoulder skin with the upper yoke in pose space. No keyed poses or sleeve edits."""
import bpy, numpy as np,runpy
from pathlib import Path
def apply(s):
 A=runpy.run_path(str(Path(__file__).resolve().parent/'apply.py'))
 step=A['step']
 o=s.objects['肩颈 · 挂领内侧']
 assert len(o.users_scene)==1
 prev=s.frame_current;s.frame_set(1)
 sub=next(m for m in o.modifiers if m.type=='SUBSURF')
 v=sub.show_viewport;sub.show_viewport=False
 def sample():
  bpy.context.view_layer.update()
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  return np.array([e.matrix_world@a.co for a in e.data.vertices])*1000.
 P=sample();assert len(P)==len(o.data.vertices)
 src=[(kb,np.array([p.co[:] for p in kb.data]))for kb in o.data.shape_keys.key_blocks]
 def offset(d):
  for kb,co in src:
   kb.data.foreach_set('co',np.ascontiguousarray(co+d*.001,'f').ravel())
  o.data.vertices.foreach_set('co',np.ascontiguousarray(src[0][1]+d*.001,'f').ravel())
  o.data.shape_keys.update_tag();o.data.update()
 n=0
 for point,q in zip(o.data.vertices,P):
  x,y,z=q;t=step(67.,104.,abs(x))*step(-46.,-2.,y)*step(1190,1240,z)
  if t<=0:continue
  n+=1;side='L' if x>0 else 'R'
  row=A['shoulder'](q,side)
  upper='DEF-UpperArm_1.'+side;sh='DEF-Shoulder.'+side
  if upper in row:
   transfer=row[upper]*.55*(1-step(-3.,37.,y))
   row[sh]=row.get(sh,0.)+transfer;row[upper]-=transfer
  row={k:w*t for k,w in row.items()}
  for g in list(point.groups):
   key=o.vertex_groups[g.group].name;row[key]=row.get(key,0)+g.weight*(1-t)
  for key,w in row.items():
   assert abs(sum(row.values())-1)<1e-5
   a=o.vertex_groups.get(key) or o.vertex_groups.new(name=key)
   if w>0:a.add([point.index],float(w),'REPLACE')
   else:a.remove([point.index])
 X=sample();J=[]
 for axis in np.eye(3):
  offset(axis);J.append(sample()-X)
 inv=np.linalg.inv(np.stack(J,axis=-1));ds=np.zeros_like(P)
 for k in range(4):
  ds+=np.einsum('ijk,ik->ij',inv,P-X)
  offset(ds);X=sample()
  if np.linalg.norm(P-X,axis=1).max()<.0006:break
 err=float(np.linalg.norm(P-X,axis=1).max());assert err<.015,err
 sub.show_viewport=v;s.frame_set(prev)
 return dict(n=n,Aerr_mm=err)



