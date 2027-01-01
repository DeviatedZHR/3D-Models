from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
for o in s.objects:
 if o.type not in ('MESH','CAMERA'):
  print('OB',o.name,o.type,o.parent and o.parent.name,o.parent_bone,[k for k in o.keys()][:15],o.matrix_world.translation[:])
  if o.type=='ARMATURE':
   print('HEAD',[(b.name,b.matrix.to_3x3(),b.bone.matrix_local.to_3x3()) for b in o.pose.bones if b.name=='DEF-Head'])
for id in ('0538','0539','0010'):
 o=obj(id);ev=evaluate(o);print(id,ev.matrix_world,[(a.name,a.data_type) for a in ev.data.attributes if not a.name.startswith('.')][:30])
 print('parent',o.parent and o.parent.name, o.parent_bone)
for g in bpy.data.node_groups:
 if g.name.startswith(('37 · 头部光向','34 · 光照方向','37 · 琉璃与琥珀','34 · 银发｜','37 · 颊面与眼窝')):
  print('NG',g.name,g.users,[(n.label,n.object and n.object.name) for n in g.nodes if n.type=='TEX_COORD'],[(r.data_path,r.driver.is_valid) for r in g.animation_data.drivers] if g.animation_data else '-')
print('drivers',[(d.data_path,d.driver.expression) for d in obj('0010').data.shape_keys.animation_data.drivers][:18])
