import bpy,math,json,numpy as np,runpy,sys
from mathutils import Vector,Matrix
from pathlib import Path
v=Path(__file__).resolve().parent
p=v.parents[1]/'v36/master.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
R=s.objects['RIG_FEMEND'];B=R.pose.bones['DEF-Head'];F=s.objects['S_actor_endminf_face_01_lod0'];L=s.objects['13 · Studio'];sun=s.objects['主光 · 天光']

print('F',F,[(a.name,a.users)for a in F.data.materials]);print('R',R.matrix_world)
print('head',R.matrix_world@B.matrix);print('obj',F.matrix_world)
print('sun',sun.matrix_world, sun.parent, sun.type, sun.data.type,L.animation_data)
for n in ('34 · 肌肤 · 软分界','34 · 颊面光影与鼻侧半影','34 · 光照方向','34 · 角膜反射与透光'):
 X=bpy.data.materials.get(n) or bpy.data.node_groups[n];g=X.node_tree if isinstance(X,bpy.types.Material) else X;print('NAME',n,'users',X.users)
 for z in g.nodes:
  if z.type in ['TEX_COORD','NEW_GEOMETRY','OBJECT_INFO','GROUP'] or z.label and n=='34 · 颊面光影与鼻侧半影':
   print(z.name,z.label,getattr(z,'node_tree',''),[(l.from_socket.name,l.to_node.name,l.to_node.label,l.to_socket.name)for o in z.outputs for l in o.links])
print('eye geo')
for ob in s.objects:
 if '眼' in ob.name and not ob.hide_render:print(ob.name,ob.type,ob.parent_bone)
for f in [1,221,245,273,325]:
 s.frame_set(f);M=R.matrix_world@B.matrix
 print(f,np.round(np.array(M),5).tolist(),tuple(np.round((M.to_quaternion().inverted()@(sun.matrix_world.to_quaternion()@Vector((0,0,1)))),4)))

