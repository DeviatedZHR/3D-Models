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

dump(face);dump(O['眼睫 · 13 .L'])
for o in O:
 if o.hide_render:continue
 if o.type in ('MESH','CURVE') and any(x in o.name for x in ('眼','虹','瞳','高光','睫','眉','iris','Eye','光斑')):print(o.name,o.parent_bone)
print([(k,face[k])for k in face.keys()][:5])
