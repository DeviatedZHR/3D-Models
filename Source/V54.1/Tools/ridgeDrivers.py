import bpy,sys,collections
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],load_ui=False,use_scripts=False)
B=bpy.data;C=bpy.context
trees={i.as_pointer():i for i in B.node_groups}
active=set()
for s in B.scenes:
 C.window.scene=s;s.frame_set(37);C.view_layer.update()
 for o in s.objects:
  if o.name.startswith('S1 / 0972'):print('S1',s.name,o.name,o.hide_render,o.hide_viewport,o.visible_get(),[(c.name,c.hide_render,c.hide_viewport)for c in o.users_collection])
  if o.hide_render:continue
  active.add(o)
  if getattr(o.data,'shape_keys',None):active.add(o.data.shape_keys)
  for m in o.modifiers:
   if m.type=='NODES' and m.show_render and m.node_group:active.add(m.node_group)
  for m in o.material_slots:
   if m.material and m.material.node_tree:active.add(m.material.node_tree)
for a in B.all_ids:
 if t:=getattr(a,'node_tree',None):trees[t.as_pointer()]=t
last=set()
while active!=last:
 last=active.copy()
 for t in last:
  for n in getattr(t,'nodes',()):
   if n.type=='GROUP' and n.node_tree and not n.mute:active.add(n.node_tree)
for a in trees.values():
 d=[f for f in getattr(a.animation_data,'drivers',()) if not f.is_valid or not f.driver.is_valid]
 if d:
  f=d[0]
  print('active' if a in active else 'inactive',a.name,len(d),a.users,collections.Counter((f.mute,f.driver.is_valid,f.is_valid,f.driver.is_simple_expression)for f in d),f.data_path, f.driver.expression,[(t.id and t.id.name,t.bone_target,t.data_path)for v in f.driver.variables for t in v.targets])

