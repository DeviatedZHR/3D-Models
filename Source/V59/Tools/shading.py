from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
s.frame_set(first)
for t in [obj('0010').data.materials[0].node_tree]+[g for g in bpy.data.node_groups if g.name.startswith(('55 · 头部光向','55 · 面部光影'))]:
 print(t.name)
 for n in t.nodes:
  if n.type=='FRAME':continue
  vs=[]
  for i in n.inputs:
   if not i.enabled:continue
   if i.is_linked:vs.append(i.links[0].from_node.label or i.links[0].from_node.name)
   elif hasattr(i,'default_value'):
    a=i.default_value;vs.append(round(a,3)if type(a)==float else [round(x,3)for x in a] if hasattr(a,'__len__') and not type(a)==str else '-')
  print(n.label or n.name,getattr(n,'operation',''),vs)
 print('-----')
