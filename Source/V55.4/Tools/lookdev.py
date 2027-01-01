from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
a1={m for a in bpy.data.scenes if a!=s for o in a.objects if o.type=='MESH' for m in o.data.materials}
seen=set()
for o in s.objects:
 if o.type!='MESH' or o.hide_render or not o.name.startswith('K2 /'):continue
 for m in o.data.materials:
  if not m or m in seen:continue
  seen.add(m);nt=m.node_tree
  print(o.name,m.name,'a1' if m in a1 else 'b1',[(n.type,n.label,n.inputs[0].links[0].from_node.label if n.inputs and n.inputs[0].is_linked else '')for n in nt.nodes if n.type in ('EMISSION','BSDF_PRINCIPLED','GROUP','OUTPUT_MATERIAL')])
