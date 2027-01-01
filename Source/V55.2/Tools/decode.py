from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
import numpy as np
print('start',centers())
o=obj('0538');m=o.data
def info(nt):
 print('----',nt.name)
 for n in nt.nodes:
  if not n.label and n.type not in ('GROUP_OUTPUT','EMISSION','OUTPUT_MATERIAL'):continue
  print(n.label or n.type,[(a.links[0].from_node.label or a.links[0].from_node.name) if a.is_linked else (round(a.default_value,3) if a.type=='VALUE' else tuple(round(j,3) for j in a.default_value) if a.type in ('VECTOR','RGBA') else '-') for a in n.inputs if a.enabled])

for g in bpy.data.node_groups:
 if g.name.startswith(('55 · 银白','55 · 发丝主光')):info(g)
for j,t in enumerate(m.materials):print(j,t.name,len([p for p in m.polygons if p.material_index==j]))
info(m.materials[0].node_tree)
for o1 in s.objects:
 if o1.name.startswith(('轮廓光','37 · 头部光照','主光 · 天光','13 · Studio')):print(o1.name, o1.matrix_world, o1.data.energy if o1.type=='LIGHT' else '')
ev=evaluate(o);print('mesh',len(m.vertices),len(ev.data.vertices),o.matrix_world);print([ (i.name,i.value) for i in m.shape_keys.key_blocks])
p=np.array([v.co for v in m.vertices])*1e3
w=np.array([ev.matrix_world@v.co for v in ev.data.vertices])*1e3
e=np.array([e.vertices[:] for e in m.edges])
m.calc_loop_triangles()
t=np.array([f.vertices[:] for f in m.loop_triangles])
a={k:np.array([v.vector[:]for v in m.attributes[k].data]) for k in ('V32.Depth','V32.Edge','V32.Tangent')}
np.savez(base/'Temp/raw.npz',p=p,w=w,e=e,t=t,**a)
