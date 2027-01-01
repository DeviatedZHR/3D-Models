"""Measure fitting cues in carrier coordinates. A scene turn should not look like an arm lift."""
def axes():
 sample(354)
 assert np.max(np.abs(np.array(ks.matrix_world)-np.eye(4)))<1.e-5
 proxies={};count=0
 col=bpy.data.collections.new('Q1 · 姿态测量');s.collection.children.link(col)
 def marker(b,target):
  if b not in proxies:
   e=bpy.data.objects.new('Q1 · '+b,None);col.objects.link(e);e.hide_render=True;e.hide_select=True;e.empty_display_size=.001
   for label,space in [('旧段 · 原场景系','WORLD'),('角色坐标系','POSE')]:
    c=e.constraints.new('COPY_LOCATION');c.target=target;c.subtarget=b;c.target_space=space;
    if space=='POSE' and target==src:
     c.target_space='CUSTOM';c.space_object=carrier
    c.owner_space='WORLD';c.name=label
    if space=='POSE':c.driver_add('influence').driver.expression='1 if frame>=870 else 0'
   proxies[b]=e
  return proxies[b]
 keys=set(o.data.shape_keys for o in list(s.objects) if o.type=='MESH' and not o.hide_render and o.data.shape_keys and not o.name.startswith(('K2 / 00','K2 / 04','K2 / 05','K2 / F1.')))
 # Secondary node trees also read joint positions (collar, shoulder curvature and fittings).
 for ob in list(s.objects):
  if ob.type=='MESH' and ob.data.shape_keys and ob.name.startswith('K2 / 09'):keys.add(ob.data.shape_keys)
 keys.update(bpy.data.shape_keys)
 keys.update(g for g in bpy.data.node_groups if g.type=='GEOMETRY' and g.users)
 for key in sorted(keys,key=lambda k:k.name):
  if not key.animation_data:continue
  for fc in key.animation_data.drivers:
   for v in fc.driver.variables:
    if v.type!='TRANSFORMS':continue
    t=v.targets[0]
    if (t.id==ks or t.id==src) and t.bone_target and t.transform_space=='WORLD_SPACE' and t.transform_type.startswith('LOC_'):
     orig=t.bone_target;t.bone_target='';t.id=marker(orig,t.id);count+=1
 update()
 def discrepancy(f):
  sample(f)
  sk=evaluate(ks)
  return max(((evaluate(o).matrix_world.translation-(sk.pose.bones[b].head if f>=870 else sk.matrix_world@sk.pose.bones[b].head)).length for b,o in proxies.items() if b in sk.pose.bones),default=0.)
 errors=[discrepancy(j) for j in [354,380,540,710,870]]
 print('axis',count,errors,flush=True)
 assert max(errors)<1e-5
 return dict(n=count,refs=sorted(proxies),max_error=max(errors))
def prop_hide():
 # The bench belongs to P1 only. Animate the existing empty's *delta* scale independently of its action.
 root=bpy.data.objects['P1 · 坐垫中心']
 for i in range(3):root.driver_add('delta_scale',i).driver.expression='0 if frame>=870 else 1'
