from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
a1={m for a in bpy.data.scenes if a!=s for o in a.objects if o.type=='MESH' for m in o.data.materials}
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 if 'Dress' in o.name or '0010' in o.name or 'Middle' in o.name or '0972' in o.name or '0009' in o.name or not o.name.startswith('K2 /'):
  print('OB',o.name,[m.name for m in o.data.materials],[(m.name,m in a1)for m in evaluate(o).data.materials])
for m in bpy.data.materials:
 if not '白' in m.name and not 'Dress' in m.name:continue
 print('M',m.name,m.users)
 if '裙' in m.name:print([(n.type,n.label,n.inputs[0].links[0].from_node.label if n.inputs and n.inputs[0].is_linked else '')for n in m.node_tree.nodes if n.type in ('GROUP','BSDF_PRINCIPLED','EMISSION')])
