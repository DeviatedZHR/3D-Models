from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
import numpy as np
print('start',centers())
o=obj('0538');m=o.data
for a in m.attributes:
 if not a.name.startswith('V'):continue
 print(a.name,a.domain,a.data_type)
 if a.data_type=='FLOAT_VECTOR':
  v=np.array([k.vector[:]for k in a.data]);print(np.round(np.percentile(v,[0,15,50,85,95,100],axis=0),2))
print([q.name for q in m.uv_layers],o.matrix_world)
for o in s.objects:
 if o.name.startswith('K2 /') and o.type=='MESH' and not o.hide_render:
  bb=np.array([o.matrix_world@Vector(p) for p in o.bound_box])
  if bb[:,2].max()>1.23 and not o.name.startswith('K2 / 05'):print(o.name,','.join(m.name[:13] for m in o.data.materials)[:28])
def info(nt):
 print('----',nt.name)
 for n in nt.nodes:
  if not n.label and n.type not in ('GROUP_OUTPUT','EMISSION','OUTPUT_MATERIAL'):continue
  print(n.label or n.type,[(a.links[0].from_node.label or a.links[0].from_node.name) if a.is_linked else (round(a.default_value,3) if a.type=='VALUE' else tuple(round(j,3) for j in a.default_value) if a.type in ('VECTOR','RGBA') else '-') for a in n.inputs if a.enabled])
for g in bpy.data.node_groups:
 if g.name.startswith(('55 · 银白','55 · 面部','55 · 虹膜','55 · 头部')):info(g)
for i in (0,1,5,10):info(obj('0010').data.materials[i].node_tree)
for i in (0,1,2):info(obj('0422').data.materials[i].node_tree)
info(obj('0540').data.materials[0].node_tree)
