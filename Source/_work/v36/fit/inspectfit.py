import bpy,numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parent
b=p.parents[1]/'v35'
bpy.ops.wm.open_mainfile(filepath=str(b/'master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda o:o.name);bpy.context.window.scene=s
for o in s.objects:
 if o.hide_render or not o.name.startswith(('肩颈','31 · 立领','31 · 挂颈','31 · 挂领','锁骨')):continue
 if o.type!='MESH':print('curve',o.name,o.parent,o.parent_bone);continue
 print(o.name,o.matrix_world,len(o.data.vertices),[(x.type,x.show_viewport,x.show_render,getattr(x,'levels',None),getattr(x,'render_levels',None))for x in o.modifiers],[(g.index,g.name)for g in o.vertex_groups],o.data.shape_keys)
 if o.name.startswith('肩颈'):
  print('KEYS',[(k.name,k.value)for k in o.data.shape_keys.key_blocks])
  o.modifiers[-1].show_viewport=False;bpy.context.view_layer.update()
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());E=np.array([ev.matrix_world@v.co for v in ev.data.vertices])*1000
  P=np.array([o.matrix_world@v.co for v in o.data.vertices])*1000;F=np.array([list(x.vertices)for x in o.data.loop_triangles]);G=np.zeros((len(P),len(o.vertex_groups)))
  for v in o.data.vertices:
   for g in v.groups:G[v.index,g.group]=g.weight
  np.savez(p/'body.npz',P=P,F=F,G=G,E=E)
