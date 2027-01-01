import bpy,sys,numpy as np,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v36/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1);bpy.context.view_layer.update()
O=s.objects;face=next(o for o in O if o.name.startswith('S_actor_endminf_face'))
K=face.data.shape_keys.key_blocks
def dump(o):
 print(o.name,o.type,[m.name for m in o.material_slots])
 if not o.data.shape_keys:return
 ke=o.data.shape_keys
 for i,k in enumerate(ke.key_blocks):print(i,k.name,round(k.value,3),k.vertex_group)
 if ke.animation_data:
  for fc in ke.animation_data.drivers:
   d=fc.driver
   print(fc.data_path,d.expression,' '.join(t.name+'='+str(t.targets[0].data_path) for t in d.variables))

def read(k):
 x=np.empty((len(k.data),3),'f');k.data.foreach_get('co',x.ravel());return x
dg=bpy.context.evaluated_depsgraph_get();face.modifiers[-1].show_viewport=False;bpy.context.view_layer.update()
e=face.evaluated_get(dg);q=np.array([e.matrix_world@u.co for u in e.data.vertices])*1000
for i in range(11):
 ids=np.unique([u for t in face.data.polygons if t.material_index==i for u in t.vertices]);print(i,len(ids),q[ids].min(0).round(3),q[ids].max(0).round(3))
 if i==1:
  ids1=ids
  print('iris groups',set(face.vertex_groups[g.group].name for k in ids for g in face.data.vertices[k].groups))
  print('q',q[ids[:12]].round(3))
 if i==6:ids6=ids
print('basis',read(K[0])[ids1[:3]],np.array(e.matrix_world))
for k in (12,13,14,16,18,19,27,28,31,33,34,39,40,41,43,51):
 q0=read(K[k])-read(K[0]);pts=(q0@np.array(e.matrix_world)[:3,:3].T)*1000
 print(k,'ir',pts[ids1].min(0).round(3),pts[ids1].max(0).round(3),'sc',pts[ids6].min(0).round(3),pts[ids6].max(0).round(3),'top',pts[[878,867,865,866,869,871,873,874,936,933,932],2].round(2))
for b in O['RIG_FEMEND_HEAD'].pose.bones:
 if 'Eye' in b.name and 'Lash' not in b.name:print(b.name,[c.type for c in b.constraints])
np.savez(p/'base.npz',P=q,I=ids1,S=ids6,B=read(K[0]))
