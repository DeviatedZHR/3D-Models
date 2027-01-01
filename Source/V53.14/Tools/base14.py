import sys, bpy,numpy as np
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b14 import initial,temp
sc,oo,src=initial()
sc.frame_set(171);dg=bpy.context.evaluated_depsgraph_get()
z={}
for key in ['Dress','0972','0940','Facing']:
 ob=oo[key];m=ob.evaluated_get(dg).data;m.calc_loop_triangles()
 p=np.array([ob.matrix_world@v.co for v in m.vertices])*1000
 t=np.array([tuple(f.vertices)for f in m.loop_triangles])
 print(key,len(p),len(t),len(m.polygons),'mats',[(i.name) for i in m.materials][:6],list(m.attributes.keys())[-9:])
 z[key+'p']=p;z[key+'t']=t;z[key+'n']=np.array([v.normal[:]for v in m.vertices])
 if key=='Dress':
  print([a.name for a in ob.modifiers]);print('mat',Counter(f.material_index for f in m.polygons));print('mesh',len(ob.data.vertices),len(ob.data.polygons))
  for a in m.uv_layers:z[a.name]=np.array([d.uv[:]for d in a.data])[np.array([tuple(f.loops)for f in m.loop_triangles])]
  print('groups',[(g.name,g.index)for g in ob.vertex_groups][-12:])
 for mod in ob.modifiers:
  if mod.type=='NODES':
   for node in mod.node_group.nodes:
    if node.type=='OBJECT_INFO'and node.inputs[0].default_value and ('Dress'in node.inputs[0].default_value.name or '基准面'in node.inputs[0].default_value.name):print(mod.name,node.inputs[0].default_value.name)
np.savez(temp/'base.npz',**z)
