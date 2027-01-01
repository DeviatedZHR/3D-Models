import bpy,json,sys
import numpy as np
from pathlib import Path
from mathutils import Vector
v=Path(__file__).resolve().parent
for src in [v.parent/'v34/master.blend',v.parents[1]/'References/Perlica.blend']:
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 dg=bpy.context.evaluated_depsgraph_get()
 print('scene',s.name,len(s.objects),len(bpy.data.images),s.render.engine)
 for o in s.objects:
  if o.type!='MESH':continue
  if 'master' in src.name and not o.name.startswith(('双腿','S_actor_endminf_body','31 · 挂颈内裙','31 · 侧裙')):continue
  ev=o.evaluated_get(dg);d=ev.data
  box=np.array([o.matrix_world@Vector(pt) for pt in ev.bound_box])
  print(o.name,len(o.data.vertices),len(d.vertices),o.hide_render,box.min(0).round(4),box.max(0).round(4),[(m.type,m.show_render) for m in o.modifiers],len(o.vertex_groups),[(i.material.name if i.material else '')for i in o.material_slots][:6],len(o.data.uv_layers),len(o.data.polygons))
  if o.name.startswith("双腿"):
   print('LEGS',o.matrix_world,[(i.index,i.name)for i in o.vertex_groups][:23],o.parent,[(c.name,c.hide_render)for c in o.users_collection])
   p=np.array([ev.matrix_world@t.co for t in d.vertices])*1000
   groups=[[(o.vertex_groups[g.group].name,round(g.weight,4)) for g in vert.groups]for vert in d.vertices]
   print('eg',[groups[pt] for pt in [p[:,2].argmax(),abs(p[:,2]-851).argmin(),abs(p[:,2]-913).argmin()]])
   (v/'groups.json').write_text(json.dumps(groups,ensure_ascii=False),'utf8')
 if 'Perlica' in src.name:
  print('imgs',[(i.name,list(i.size),i.packed_file!=None)for i in bpy.data.images][:26])
  print('CAMERA',s.camera)
