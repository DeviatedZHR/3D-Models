from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
def info(t):
 for n in t.nodes:
  if n.label or n.type in ('EMISSION','BSDF_PRINCIPLED','OUTPUT_MATERIAL','GROUP_OUTPUT'):
   print(n.label,n.type,[a.links[0].from_node.label if a.is_linked else tuple(round(v,3) for v in a.default_value) if a.type in ('VECTOR','RGBA') else round(a.default_value,3) if a.type=='VALUE' else '-' for a in n.inputs if a.enabled][:6])
for o in s.objects:
 if not o.name.startswith('K2 / ') or o.type!='MESH' or o.hide_render:continue
 if any(any(k in m.name for k in ('月白','肩颈','银缎','光羽'))for m in o.data.materials):
  pts=[o.matrix_world@Vector(v) for v in o.bound_box];print('mesh',o.name,round(min(v.z for v in pts),2),round(max(v.z for v in pts),2),[m.name for m in o.data.materials][:3])
for k in ['0009','0935','0948','0610','0612','Metal']:
 tr=obj(k).data.materials[0].node_tree
 print('NODE',k)
 if k=='0612':info(next(n.node_tree for n in tr.nodes if n.type=='GROUP'))
 else:info(tr)
