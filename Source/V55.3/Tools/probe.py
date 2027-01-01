from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
def info(nt):
 print('----',nt.name)
 for n in nt.nodes:
  if not n.label and n.type not in ('GROUP_OUTPUT','EMISSION','OUTPUT_MATERIAL'):continue
  print(n.label or n.type,[(a.links[0].from_node.label or a.links[0].from_node.name) if a.is_linked else (round(a.default_value,3) if a.type=='VALUE' else tuple(round(j,3) for j in a.default_value) if a.type in ('VECTOR','RGBA') else '-') for a in n.inputs if a.enabled])
exec((base/'Tools/helper.py').read_text('utf8'))
for k,l in [('0010',(0,1,10)),('0422',(0,1,2,3,4,5,6))]:
 for i in l:
  print(k,i,mat(k,i).name)
  info(tree(k,i))
for t in (cheek,iris):info(t)
for m in bpy.data.materials:
 if m.name.startswith('55 · 星芒 / '):
  print(m.name)
  info(m.node_tree)
print('metadata',[(a,s[a]) for a in s.keys() if a.startswith('V55')])
for k in ['0010','0422','0423','0012']:
 q=obj(k).data.shape_keys
 print(k,q, [key.name for key in q.key_blocks],q.animation_data)
print('sample',s.render.resolution_x,s.render.resolution_y,s.camera.name,s.cycles.samples,s.view_settings.view_transform)
