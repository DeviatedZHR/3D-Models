from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
for sc in [s,next(q for q in bpy.data.scenes if q.get('trial')=='A1')]:
 print('scene',sc.name)
 seen=set()
 for o in sc.objects:
  if o.type!='MESH' or o.hide_render:continue
  sh=o.data.shape_keys
  if sh and sh.animation_data and sh.animation_data.action:
   a=sh.animation_data.action
   print('shapes',o.name,a.name,[ (c.data_path,c.evaluate(171)) for c in a.layers[0].strips[0].channelbag(sh.animation_data.action_slot).fcurves])
  for m in o.modifiers:
   if m.type!='NODES' or not m.node_group:continue
   g=m.node_group
   if not g.animation_data or not g.animation_data.action:continue
   a=g.animation_data.action
   print('nodes',o.name,g.name,g.users,a.name,a.users,g.animation_data.action_slot.identifier)
   if g in seen:continue
   seen.add(g)
   print([(n.label,n.outputs[0].path_from_id('default_value')) for n in g.nodes if n.type=='VALUE'])
   for c in a.layers[0].strips[0].channelbag(g.animation_data.action_slot).fcurves:print('curve',c.data_path,c.array_index,len(c.keyframe_points),c.keyframe_points[-1].co[:],c.keyframe_points[-1].interpolation,c.keyframe_points[-1].handle_left_type)
