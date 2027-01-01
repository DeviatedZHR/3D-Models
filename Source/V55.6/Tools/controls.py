from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
for k in ['0940','driver','0938','Cascade','0972','0943']:
 ob=get(k);keys=ob.data.shape_keys;ad=keys.animation_data
 if not ad:continue
 print(k,'action',ad.action and ad.action.name, len(ad.drivers))
 if ad.action:
  print([(fc.data_path.split('"')[1], round(fc.evaluate(160),2),round(fc.evaluate(171),2)) for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves])
 print('drivers',[fc.data_path.split('"')[1] for fc in ad.drivers])
for md in get('0940').modifiers:
 if md.type!='NODES':continue
 a=md.node_group.animation_data
 if a:
  for fc in a.drivers:print(md.name,fc.driver.expression,[(v.name,v.type,v.targets[0].data_path[:35],v.targets[0].bone_target) for v in fc.driver.variables])
for k in ['0973','0952','0953']:
 print(k,get(k).parent)
for f in [140,145,150,155,160,162,165,170,171]:
 sample(f);p=ks.pose.bones;print(f,[(n,round((p[n].matrix.to_quaternion()@p[n].bone.matrix_local.to_quaternion().inverted()).to_euler().x,3))for n in ['DEF-Thigh_1.L','DEF-Knee_1.L','DEF-Spine','DEF-Chest','Drape_946_5_1']],round(p['DEF-Spine'].head.z,4))
