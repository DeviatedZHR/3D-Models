from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
for o in (ks,src,carrier):
 print(o.name,'act',o.animation_data.action,[(t.name,[st.action.name for st in t.strips]) for t in o.animation_data.nla_tracks])
u=ks.animation_data.nla_tracks[0].strips[0]
print('ks keys',set(f.data_path for f in u.action.layers[0].strips[0].channelbag(u.action_slot).fcurves))
for k in ['0940','Dress','driver','0938','0943','Cascade','0612']:
 o=get(k)
 print('obj',k)
 for mod in o.modifiers:
  if mod.type=='NODES':
   g=mod.node_group
   a=g.animation_data;act=a.action if a else None
   if act or a and a.drivers:print(mod.name,act and act.name,len(a.drivers))
for f in [171,145,160]:
 sample(f)
 for k in ['0940','Dress','driver','0938','0943','Cascade','0612']:
  o=get(k);key=o.data.shape_keys
  if key:print(f,k,[(v.name,round(v.value,2))for v in key.key_blocks if abs(v.value)>.001 and not v.mute])
 for k in ['0940','Dress','driver','Cascade','0972','0612','0635','0953']:
  v,t=surface(k)
  if k=='0972':v=v[(v[:,2]>.47)&(v[:,1]>.01)&(abs(v[:,0])<.165)]
  print('range',k,coords(v.min(0)),coords(v.max(0)),coords(v[v[:,2].argmin()]))
 print('root',src.pose.bones['全ての親'].location[:])
 for n in ['DEF-Spine','DEF-Chest','DEF-Thigh_1.L','DEF-Knee_1.L','DEF-Foot.L','DEF-UpperArm_1.L','DEF-Forearm_1.L','DEF-Wrist.L']:
  p=ks.pose.bones[n];print(n,coords(p.head),np.round((p.matrix.to_quaternion()@p.bone.matrix_local.to_quaternion().inverted()).to_euler()[:],3))
