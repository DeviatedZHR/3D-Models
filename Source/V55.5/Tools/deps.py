from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/actions.py').read_text('utf8'))
for o in s.objects:
 if o.type!='MESH':continue
 if o.name.startswith(('B1','S1','K2 / 0940','K2 / 0953','K2 / Cascade','K2 / Middle','K2 / Turn','K2 / 0973','K2 / 0612')):
  print(o.name,o.matrix_world.translation[:],len(o.data.vertices))
  for md in o.modifiers:
   if md.type=='NODES':
    objs=[n.inputs[0].default_value.name for n in md.node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.inputs[0].default_value]
    if objs:print(md.name,objs)
