import bpy,numpy as np,sys,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
v=p.parents[1]/'v36'
bpy.ops.wm.open_mainfile(filepath=str(v/'master.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
o=s.objects['S_actor_endminf_face_01_lod0']
R=s.objects['RIG_FEMEND_HEAD']

for sc in bpy.data.scenes:
 bpy.context.window.scene=sc
 print('SCENE',sc.name)
 for q in sc.objects:
  if q.name.startswith('RIG_FEMEND_HEAD'):
   print(q.name,[(a.name,np.round(a.location[:],5).tolist(), np.round(a.matrix_basis.to_quaternion().angle,3).item())for a in q.pose.bones if abs(np.array(a.matrix_basis)-np.eye(4)).max()>.00001 and 'Eye'not in a.name][:20])
  if q.name.startswith('S_actor_endminf_face_01_lod0'):print('SHAPES',[k.name for k in q.data.shape_keys.key_blocks if k.name not in o.data.shape_keys.key_blocks], [m.name for m in q.data.materials][:3])
bpy.context.window.scene=s
for b in R.pose.bones:
 if b.name in ['ACT-JawOpen','ACT-LipControlPrimary','ACT-LipControlBottom','ACT-LipControlTop']:
  print(b.name,'h',b.head[:],'poseM',np.array(R.matrix_world@b.matrix).round(3).tolist(),'constraints',[(q.type,q.name)for q in b.constraints])
for m in o.data.materials[:1]:
 print('skin',[(n.type,n.name,n.label)for n in m.node_tree.nodes if n.type in ('VALTORGB','ATTRIBUTE','GROUP','TEX_IMAGE','VERTEX_COLOR')])